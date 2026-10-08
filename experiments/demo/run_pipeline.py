"""El paso de Bronze a Silver, ejecutado de verdad y sin Databricks.

    python experiments/demo/run_pipeline.py [--filas 50000] [--salida docs/resultados/operacion]

Levanta Spark en local, aplica con DQX el contrato de ejemplo del lenguaje sobre
un corpus de cincuenta mil filas y enruta el resultado: las conformes a Silver,
las no conformes a la cuarentena de la fuente con la regla que las desvio y el
localizador del documento que la sustenta.

Lo que la corrida demuestra no es que Spark funcione, sino tres cosas que el
capitulo de operacion afirma y que de otro modo quedarian en el papel:

1. El enrutamiento es exacto. El corpus se construye limpio y se corrompe con un
   ledger que anota que fila incumple que regla. Al final se compara la
   cuarentena contra el ledger: una fila desviada que no este en el ledger es un
   falso positivo del *motor*, no de la regla, y aqui debe haber cero.
2. Cada fila desviada remite a su documento. La procedencia no se vuelve a
   buscar en el contrato: viaja en los metadatos que DQX propaga (ADR-004).
3. La cuarentena conserva el esquema de la fuente, de modo que un revisor pueda
   leer la fila desviada sin unirla con nada.

Las salidas de esta corrida son las que alimentan las figuras del bloque de
operacion del informe, de modo que repetirla repite las figuras.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from unittest.mock import MagicMock

import pandas as pd

from dcgov.contrato import cargar, enriquecer, reglas_dqx
from dcgov.operacion import (
    Ejecucion,
    clave_de_fila,
    detalle_por_regla,
    metricas,
    no_evaluables_por_regla,
    recensar,
    separar,
)
from dcgov.seeds import rng

CONTRATO = Path("contratos/eevv_2023/ejemplo_lenguaje.odcs.yaml")
SALIDA = Path("docs/resultados/operacion")

# Cuantas filas corromper por regla. Son conocidas de antemano: es lo que permite
# verificar el enrutamiento en vez de confiar en el.
PLAN = {"dcgov_r001": 180, "dcgov_r002": 240, "dcgov_r003": 95}
SOLAPE = 40
NO_CONVERTIBLES = 30
"""Filas con un valor no numerico donde la regla R002 espera un conteo.

Estan por el hallazgo T-05 de la ronda 1 del comite. Spark 4 y DBR 17 traen el
modo ANSI activo, y con el un `CAST` sobre un valor no convertible no devuelve
nulo: lanza `CAST_INVALID_INPUT` y aborta la carga entera. Con `TRY_CAST` la
expresion queda no evaluable, la fila no se marca y la carga sigue. Estas filas
existen para que la diferencia se vea en la corrida y no solo en el argumento:
sin la correccion, este guion no termina."""
"""Filas que incumplen dos reglas a la vez. Existen para probar que la
cuarentena recibe una fila por incumplimiento y no una por fila: sin ellas, el
`explode` de `_errors` pasaria inadvertido."""


def corpus(n: int) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Un corpus limpio por construccion y el ledger de lo que se le corrompio.

    Limpio *por construccion* y no por inspeccion: los hijos nacidos vivos se
    derivan de los embarazos y de la multiplicidad, de modo que la relacion que
    la regla R002 vigila se cumple en todas las filas antes de inyectar.
    """
    g = rng("demo:pipeline")
    multiplicidad = g.choice(["1", "2", "3"], size=n, p=[0.97, 0.025, 0.005])
    embarazos = g.integers(1, 6, size=n)
    hijos = [int(e) - 1 + int(m) for e, m in zip(embarazos, multiplicidad)]
    marco = pd.DataFrame(
        {
            "row_id": [str(i) for i in range(n)],
            "n_hijosv": [str(min(h, 20)) for h in hijos],
            "n_emb": [str(e) for e in embarazos],
            "mul_parto": multiplicidad.tolist(),
            "tipo_parto": g.choice(["1", "2", "3"], size=n, p=[0.6, 0.35, 0.05]).tolist(),
            "aten_par": g.choice(["1", "2", "3", "5"], size=n, p=[0.8, 0.1, 0.07, 0.03]).tolist(),
            "sit_parto": g.choice(["1", "2", "3"], size=n, p=[0.97, 0.02, 0.01]).tolist(),
            "mes": g.choice([str(m) for m in range(1, 13)], size=n).tolist(),
            "sexo": g.choice(["1", "2"], size=n).tolist(),
        }
    )

    # Ninguna fila limpia debe disparar R001 ni R002: se saneia la combinacion
    # prohibida antes de inyectar, para que el conteo final sea atribuible.
    prohibida = (marco.tipo_parto == "2") & (marco.aten_par == "5") & (marco.sit_parto == "2")
    marco.loc[prohibida, "sit_parto"] = "1"

    libres = list(marco.index)
    g.shuffle(libres)
    cursor, ledger = 0, []
    for regla, cuantas in PLAN.items():
        objetivo = libres[cursor : cursor + cuantas]
        cursor += cuantas
        _corromper(marco, objetivo, regla)
        ledger.extend({"row_id": marco.at[i, "row_id"], "regla": regla} for i in objetivo)

    # Las filas con un valor no convertible: no violan ninguna regla -la
    # expresion no llega a decidir sobre ellas- pero bastan para tumbar la carga
    # si la regla usa CAST en vez de TRY_CAST.
    ilegibles = libres[cursor : cursor + NO_CONVERTIBLES]
    cursor += NO_CONVERTIBLES
    # Se les pone tambien el resto de la condicion de R002, de modo que la
    # expresion llegue de verdad a la conversion en las treinta filas y no solo
    # en las que por azar cumplian lo demas.
    marco.loc[ilegibles, ["n_emb", "mul_parto"]] = ["1", "1"]
    marco.loc[ilegibles, "n_hijosv"] = ""

    # El solape: filas ya corrompidas por R003 que ademas se corrompen por R001.
    solapadas = [i for i in libres[PLAN["dcgov_r001"] + PLAN["dcgov_r002"] : cursor]][:SOLAPE]
    _corromper(marco, solapadas, "dcgov_r001")
    ledger.extend({"row_id": marco.at[i, "row_id"], "regla": "dcgov_r001"} for i in solapadas)

    return marco, pd.DataFrame(ledger).sort_values(["regla", "row_id"]).reset_index(drop=True)


def _corromper(marco: pd.DataFrame, filas, regla: str) -> None:
    """Pone en las filas indicadas la violacion exacta que la regla vigila."""
    if regla == "dcgov_r001":
        marco.loc[filas, ["tipo_parto", "aten_par", "sit_parto"]] = ["2", "5", "2"]
    elif regla == "dcgov_r002":
        marco.loc[filas, ["n_emb", "mul_parto"]] = ["1", "1"]
        marco.loc[filas, "n_hijosv"] = "3"
    elif regla == "dcgov_r003":
        marco.loc[filas, "mes"] = "77"


def sesion():
    from pyspark.sql import SparkSession

    return (
        SparkSession.builder.master("local[2]")
        .appName("dcgov-pipeline")
        .config("spark.ui.enabled", "false")
        .config("spark.sql.shuffle.partitions", "4")
        .getOrCreate()
    )


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--filas", type=int, default=50_000)
    p.add_argument("--salida", default=str(SALIDA))
    args = p.parse_args()
    salida = Path(args.salida)
    salida.mkdir(parents=True, exist_ok=True)

    marco, ledger = corpus(args.filas)
    esperadas = len(ledger)
    print(f"({NO_CONVERTIBLES} filas llevan un valor no convertible: la regla no debe decidir sobre ellas)")
    print(
        f"Bronze: {len(marco):,} filas · {ledger.row_id.nunique():,} corrompidas "
        f"en {esperadas:,} incumplimientos"
    )

    contrato = cargar(CONTRATO)
    reglas = enriquecer(reglas_dqx(contrato), contrato)
    print(f"contrato {contrato['id']} v{contrato['version']} · {len(reglas)} reglas\n")

    spark = sesion()
    try:
        from databricks.labs.dqx.engine import DQEngine

        bronce = spark.createDataFrame(marco)
        ejecucion = Ejecucion(
            fuente="eevv_2023_demo",
            contrato_id=contrato["id"],
            contrato_version=contrato["version"],
            contrato_huella="0" * 64,
            clave=clave_de_fila(contrato),
            # La carga se identifica por lo que la define: cuantas filas, con que
            # plan y con que semilla. Repetir la corrida da el mismo identificador.
            carga=f"sintetico:{args.filas}:{sorted(PLAN.items())}:{SOLAPE}:{NO_CONVERTIBLES}",
        )
        resultado = DQEngine(workspace_client=MagicMock(), spark=spark).apply_checks_by_metadata(
            bronce, reglas
        )
        conformes, cuarentena = separar(resultado, ejecucion)

        m = metricas(resultado, conformes, cuarentena, ejecucion)
        detalle = detalle_por_regla(cuarentena, ejecucion).toPandas()
        incumplimientos = cuarentena.select(
            "row_id", "dcgov_regla", "dcgov_columnas", "dcgov_localizadores", "dcgov_mensaje"
        ).toPandas()
        # La cuarentena entera, con el esquema de la fuente y sus columnas de
        # procedencia y estado: es lo que la mesa de gobierno
        # (docs/portal/gobierno.html) carga para decidir fila a fila.
        cuarentena_exportada = cuarentena.limit(200).toPandas()
        # Sobre cuantas filas no decide nada cada regla: las no convertibles del
        # plan tienen que aparecer aqui y no en la cuarentena ni en Silver sin rastro.
        ciegas = no_evaluables_por_regla(bronce, reglas)
        desviadas = recensar(bronce, contrato, resultado=resultado)
    finally:
        spark.stop()

    # La verificacion: la cuarentena contra el ledger, por fila y por regla.
    obtenidas = {(f.row_id, f.dcgov_regla) for f in incumplimientos.itertuples()}
    anotadas = {(f.row_id, f.regla) for f in ledger.itertuples()}
    verificacion = {
        "incumplimientos_esperados": esperadas,
        "incumplimientos_detectados": len(obtenidas),
        "no_detectados": sorted(f"{r}:{g}" for r, g in anotadas - obtenidas)[:20],
        "no_esperados": sorted(f"{r}:{g}" for r, g in obtenidas - anotadas)[:20],
        "exacto": anotadas == obtenidas,
        "filas_solapadas": SOLAPE,
        "filas_no_convertibles": NO_CONVERTIBLES,
        "filas_no_evaluables_por_regla": ciegas,
        "ejecucion_reproducible": ejecucion.reproducible,
        "ejecucion_id": ejecucion.id,
        "reglas_desviadas": [d.regla for d in desviadas],
    }

    print("Ejecucion")
    for clave in (
        "filas_entrada",
        "filas_conformes",
        "filas_cuarentena",
        "filas_con_advertencia",
        "tasa_cuarentena",
    ):
        print(f"  {clave:24} {m[clave]:,}" if isinstance(m[clave], int) else f"  {clave:24} {m[clave]:.4%}")
    print("\nFilas sobre las que una regla no decide (expresion nula)")
    print("  " + (", ".join(f"{k}: {v:,}" for k, v in ciegas.items()) if ciegas else "ninguna"))
    print("\nRecenso del contrato contra esta carga")
    print(
        "  "
        + (
            ", ".join(f"{d.regla}: {d.motivo}" for d in desviadas)
            if desviadas
            else "ninguna regla dejo de describir la fuente"
        )
    )
    print("\nIncumplimientos por regla")
    print(detalle[["dcgov_regla", "dcgov_localizadores", "incumplimientos", "filas"]].to_string(index=False))

    (salida / "metricas.json").write_text(
        json.dumps(
            {"ejecucion": m, "verificacion": verificacion, "plan": PLAN}, indent=2, ensure_ascii=False
        ),
        encoding="utf-8",
    )
    detalle.to_csv(salida / "incumplimientos_por_regla.csv", index=False)
    incumplimientos.head(200).to_csv(salida / "muestra_cuarentena.csv", index=False)
    cuarentena_exportada.to_csv(salida / "cuarentena.csv", index=False)
    ledger.to_csv(salida / "ledger.csv", index=False)

    veredicto = "exacto" if verificacion["exacto"] else "DISCREPANCIA"
    print(
        f"\nEnrutamiento contra el ledger: {veredicto} "
        f"({len(obtenidas):,} de {esperadas:,}; falsos positivos del motor: {len(obtenidas - anotadas)})"
    )
    print(f"-> {salida}")
    if not verificacion["exacto"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
