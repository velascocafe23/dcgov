#!/usr/bin/env python3
"""Corre la superficie de autoria de dcgov sobre una fuente ajena, de principio a fin.

    .venv/bin/python experiments/adopcion/correr.py experiments/adopcion/fuentes/secop_ii.yaml

Es el estudio de adopcion: la pregunta no es cuantos fallos detecta (para eso
haria falta una taxonomia y un corpus corrompido por fuente, que es el segundo
caso de estudio), sino si el proceso corre sobre una fuente que no es EEVV con
lo que cualquiera tiene a mano: un CSV publico y su diccionario de datos. Lo que
se mide es lo que el proceso produce sin intervencion: propuestas, lo que la
compuerta de forma descarta y por que, lo que el censo devuelve, lo que entra al
contrato, cuantas reglas relacionan dos o mas columnas, y si el contrato valida
contra el estandar.

El modelo es el mismo del experimento (`databricks-claude-sonnet-4-5`, a traves
del punto de servicio de Databricks, con la autenticacion de la CLI). El censo
corre en Spark con el modo ANSI, el mismo dialecto que la instruccion declara y
que el contrato va a ejecutar; DuckDB no sirve aqui porque no entiende
TRY_TO_DATE ni RLIKE. Spark es local si el entorno lo permite; si el entorno
trae databricks-connect (que sustituye a pyspark por una compilacion que solo
abre sesiones remotas), el censo corre en una sesion serverless de Databricks
con la misma configuracion, y el resumen dice cual de los dos fue. Todo lo que
sale va a `docs/resultados/adopcion/<fuente>/`: acta, respuestas crudas, cola
de revision, contrato, reproches del validador y resumen.
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
import yaml

RAIZ = Path(__file__).resolve().parents[2]
if str(RAIZ / "src") not in sys.path:
    sys.path.insert(0, str(RAIZ / "src"))

from dcgov.autoria import ProponenteLLM, Superficie, aplicador_spark, escribir  # noqa: E402
from dcgov.autoria.censo import UMBRAL  # noqa: E402
from dcgov.autoria.contexto import INSTRUCCION_BASE, contexto_desde_texto, instruccion_para  # noqa: E402
from dcgov.contrato.perfil import validar  # noqa: E402

MODELO = "databricks-claude-sonnet-4-5"
# El bloque de dialecto de la instruccion del experimento, sin la primera frase,
# que nombra la tabla de nacimientos. Lo que sigue es del motor, no de la fuente.
DIALECTO = INSTRUCCION_BASE.split("\n\n", 1)[1]


def sesion_spark() -> tuple[object, str]:
    """Spark local con ANSI; si el entorno trae databricks-connect, una sesion
    serverless en Databricks con la misma configuracion. Devuelve la sesion y
    el nombre del motor, que va al resumen."""
    from pyspark.sql import SparkSession

    try:
        s = (
            SparkSession.builder.master("local[*]")
            .appName("dcgov-adopcion")
            .config("spark.sql.ansi.enabled", "true")
            .config("spark.ui.enabled", "false")
            .config("spark.driver.memory", "4g")
            .getOrCreate()
        )
        # Databricks SQL trae TRY_TO_DATE y el dialecto de la instruccion la
        # usa; Spark 4 de la fundacion no. Se define con la misma semantica
        # (NULL si no parsea) para que el censo local no descarte por el motor
        # lo que Databricks censaria.
        s.sql(
            "CREATE OR REPLACE TEMPORARY FUNCTION TRY_TO_DATE(s STRING, f STRING DEFAULT 'yyyy-MM-dd') "
            "RETURNS DATE RETURN CAST(try_to_timestamp(s, f) AS DATE)"
        )
        return s, "spark local (TRY_TO_DATE definida)"
    except RuntimeError as e:
        if "Databricks Connect" not in str(e):
            raise
    from databricks.connect import DatabricksSession

    s = DatabricksSession.builder.serverless(True).getOrCreate()
    s.conf.set("spark.sql.ansi.enabled", "true")
    return s, "databricks serverless (connect)"


def main(argv: list[str]) -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("fuente")
    p.add_argument("--sin-pares", action="store_true", help="solo la llamada individual")
    p.add_argument(
        "--respuesta", help="fichero con una respuesta fija del modelo (pruebas y repeticiones sin modelo)"
    )
    args = p.parse_args(argv)
    decl = yaml.safe_load(Path(args.fuente).read_text(encoding="utf8"))
    nombre = decl["fuente"]
    datos = RAIZ / "data" / "adopcion" / nombre
    salida = RAIZ / "docs" / "resultados" / "adopcion" / nombre
    salida.mkdir(parents=True, exist_ok=True)
    if not (datos / "muestra.parquet").exists():
        print(
            f"falta {datos / 'muestra.parquet'}: corra antes experiments/adopcion/preparar.py",
            file=sys.stderr,
        )
        return 1

    documento = (datos / "documento.txt").read_text(encoding="utf8")
    meta = json.loads((datos / "meta.json").read_text(encoding="utf8"))
    frame = pd.read_parquet(datos / "muestra.parquet")
    columnas = [c for c in frame.columns if c != "row_id"]
    localizadores = {f"C{n}" for n in range(1, len(columnas) + 1)}

    instruccion = instruccion_para(decl["tabla"], decl.get("convenciones", "")) + DIALECTO
    contexto = contexto_desde_texto(
        f"{nombre}.diccionario", documento, columnas, instruccion=instruccion, fichero=nombre
    )

    spark, motor = sesion_spark()
    # Esquema explicito, todo texto: una columna enteramente nula no deja a
    # Spark inferir un tipo, y la muestra ya viaja como texto.
    from pyspark.sql.types import StringType, StructField, StructType

    esquema = StructType([StructField(c, StringType(), True) for c in frame.columns])
    filas = frame.astype(object).where(frame.notna(), None)
    filas = filas.map(lambda v: None if v is None else str(v))
    df = spark.createDataFrame(filas, schema=esquema)
    df.cache()
    n = df.count()

    if args.respuesta:
        from dcgov.autoria import ProponenteFijo

        proponente = ProponenteFijo(Path(args.respuesta).read_text(encoding="utf8"), "[]")
        modelo = f"fijo:{Path(args.respuesta).name}"
    else:
        proponente = ProponenteLLM(ProponenteLLM.cliente_paciente(), MODELO)
        modelo = MODELO
    superficie = Superficie(
        contexto=contexto,
        proponente=proponente,
        aplicador=aplicador_spark(df),
        muestra=f"muestra de {nombre}, {n:,} filas",
        umbral=UMBRAL,
    )

    def guardar_respuestas():
        (salida / "respuesta_cruda.txt").write_text(superficie.respuesta or "", encoding="utf8")
        for paso, texto in getattr(superficie, "respuestas", {}).items():
            (salida / f"respuesta_{paso}.txt").write_text(texto or "", encoding="utf8")

    try:
        superficie.proponer(localizadores=localizadores)
        guardar_respuestas()
        if not args.sin_pares:
            superficie.proponer_pares()
            guardar_respuestas()
    finally:
        guardar_respuestas()
    (salida / "entrada.txt").write_text(contexto.prompt(), encoding="utf8")

    superficie.censar()
    superficie.revisar_automatico(
        "adopcion", "Estudio de adopción: se acepta lo que el censo avala.", modo="evaluacion"
    )
    contrato = superficie.publicar(decl["tabla"], f"urn:dcgov:{nombre}", decl["titulo"], "0.1.0")
    escribir(contrato, salida / "contrato.odcs.yaml")
    reproches = validar(contrato)
    (salida / "validador.txt").write_text("\n".join(reproches) + ("\n" if reproches else ""), encoding="utf8")
    (salida / "acta.json").write_text(
        json.dumps(superficie.acta(), ensure_ascii=False, indent=2), encoding="utf8"
    )
    pd.DataFrame(superficie.cola()).to_csv(salida / "cola_revision.csv", index=False)

    props = superficie.propuestas
    aceptadas = [q for q in props if (q.censo or {}).get("veredicto") == "aceptada"]
    devueltas = [q for q in props if (q.censo or {}).get("veredicto") == "revisar"]
    descartadas = [q for q in props if q.descarte]
    motivos: dict[str, int] = {}
    for q in descartadas:
        clave = str(q.descarte).split(":")[0]
        motivos[clave] = motivos.get(clave, 0) + 1
    resumen = {
        "fuente": nombre,
        "titulo": decl["titulo"],
        "productor": decl["productor"],
        "pais": decl.get("pais"),
        "sector": decl.get("sector"),
        "licencia": decl["licencia"],
        "corrida": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "modelo": modelo,
        "motor": motor,
        "filas": n,
        "columnas": len(columnas),
        "campos_documentados": meta.get("campos_documentados"),
        "huella_documento": contexto.huella_documento,
        "huella_entrada": contexto.huella_entrada,
        "propuestas": len(props),
        "por_paso": {
            paso: sum(1 for q in props if getattr(q, "paso", "individual") == paso)
            for paso in ("individual", "pares")
        },
        "descartadas_por_forma": len(descartadas),
        "motivos_de_descarte": motivos,
        "devueltas_por_el_censo": len(devueltas),
        "aceptadas": len(aceptadas),
        "aceptadas_entre_campos": sum(1 for q in aceptadas if len(q.columnas) > 1),
        "aceptadas_con_cita": sum(1 for q in aceptadas if q.citas),
        "columnas_gobernadas": len({c for q in aceptadas for c in q.columnas}),
        "contrato_valida": not reproches,
        "reproches_del_validador": len(reproches),
        "segundos_modelo": round(superficie.corrida.segundos, 1),
        "llamadas": superficie.corrida.llamadas,
    }
    (salida / "resumen.json").write_text(json.dumps(resumen, ensure_ascii=False, indent=2), encoding="utf8")
    print(
        json.dumps({k: v for k, v in resumen.items() if k not in ("llamadas",)}, ensure_ascii=False, indent=2)
    )
    spark.stop()
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
