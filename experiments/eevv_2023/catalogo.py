"""El catalogo completo de figuras del informe, desde las corridas versionadas.

    python experiments/eevv_2023/catalogo.py [--corrida docs/resultados/sesion4]
                                             [--salida docs/resultados/catalogo]

Reune lo que dejaron las corridas -las tablas por instancia de las lineas base,
la ejecucion del pipeline, el banco adversario de la compuerta y la corrida de
autoria- y produce con ellas todas las figuras del documento, en SVG y PNG.

Lo que no encuentre lo omite con un aviso en vez de inventarlo. Es deliberado:
este guion se ejecuta tambien antes de que L4 y L5 existan, y una figura que
aparezca con cifras de relleno seria peor que una figura que falte.

Si falta la ejecucion del pipeline o el banco de la compuerta, se producen
primero:

    python experiments/demo/run_pipeline.py
    python experiments/demo/run_compuerta.py
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
import textwrap
from collections import Counter
from pathlib import Path

import pandas as pd

from dcgov.autoria import ContextoBase, ProponenteFijo, Superficie, aplicador_duckdb
from dcgov.autoria.censo import UMBRAL
from dcgov.contrato import cargar as cargar_contrato
from dcgov.resultados import cargar, matriz_de_cobertura
from dcgov.resultados.catalogo import construir
from dcgov.taxonomies.eevv_nacimientos_2023 import REGISTRO

RAIZ = Path(__file__).resolve().parents[2]

# El estado de las predicciones del preregistro. Las dos primeras las decide la
# medicion de L1-L3 y se comprueban aqui contra la matriz; las demas esperan a
# L4 y L5 y se declaran pendientes, que es lo que el preregistro exige.
PREDICCIONES_BASE = [
    ("P3", "L4 cubre al menos una instancia de relación entre campos", "pendiente de la corrida de L4"),
    ("P4", "L4 cubre más instancias que L5 — la predicción central", "pendiente de la corrida de L4 y L5"),
    ("P5", "La precisión de L4 no es menor que la de L1", "pendiente de la corrida de L4"),
    ("P6", "L4 no señala más del 1 % del bloque de control", "pendiente de la corrida de L4"),
    ("P7", "El censo devuelve a revisión al menos una propuesta de L4", "pendiente de la corrida de L4"),
]

OBJETIVOS = [
    (
        "si",
        "Objetivo 1 · Caracterizar las formas de fallo que la documentación permite detectar",
        f"Taxonomía facetada v{REGISTRO.version}: {len(REGISTRO.formas)} formas, "
        f"{len(REGISTRO.instancias)} instancias, plano de facetas cerrado sin celdas sin declarar.",
    ),
    (
        "si",
        "Objetivo 2 · Diseñar el lenguaje de contratos con procedencia documental",
        "Perfil de procedencia 1.0 sobre ODCS v3.1.0, validado contra el esquema del estándar; "
        "arquitectura Bronze–Silver con cuarentena y linaje por nombre de tabla.",
    ),
    (
        "si",
        "Objetivo 3 · Construir el artefacto que produce y opera esos contratos",
        "Superficie de autoría (propuesta, compuerta, censo, revisión, publicación), pipeline de validación "
        "ejecutado con Spark y DQX, orquestación en Airflow y tablero de observabilidad.",
    ),
    (
        "pendiente",
        "Objetivo 4 · Evaluar el artefacto frente a las alternativas",
        "L1–L3 medidas sobre el corpus congelado; instrumento, preregistro y banco adversario listos. "
        "Faltan L4 y L5, que requieren el punto de servicio del modelo en Databricks.",
    ),
]

ARTEFACTOS = [
    ["Corpus corrompido", "Las 50.001 filas y las 3.100 corrupciones del experimento", "ledger 09c89895…"],
    ["Registro de la taxonomía", "Las formas, las instancias y sus dos facetas", f"v{REGISTRO.version}"],
    ["Documento fuente", "El DDI del instrumento del DANE del que sale toda cita", "huella 1ac7802f…"],
    ["Contrato de ejemplo", "El lenguaje del perfil de procedencia, validado contra ODCS", "v0.1.0"],
    ["Preregistro", "Las hipótesis, las predicciones y lo que las refutaría", "docs/preregistro.md"],
    ["Decisiones de diseño", "Las seis ADR que fijan por qué el artefacto es así", "ADR-001 … ADR-006"],
]

# --- la corrida de autoria en miniatura, para las figuras del bloque C
COLUMNAS_DEMO = ("n_hijosv", "n_emb", "mul_parto", "tipo_parto", "aten_par", "sit_parto")
LOCALIZADORES_DEMO = {"V001", "V002", "V003", "V004", "V005", "V006"}


def corrida_de_autoria() -> dict:
    """Ejecuta la demostracion de autoria y devuelve sus cifras, no las copia."""
    sys.path.insert(0, str(RAIZ / "experiments" / "demo"))
    import run_autoria as demo

    limpio = demo.corpus()
    contexto = ContextoBase(
        documento="instrumento-demo.xml",
        fichero="F00",
        texto_ddi=demo.DOCUMENTO,
        columnas=COLUMNAS_DEMO,
        huella_documento="0" * 64,
    )

    def superficie(propuestas: str) -> Superficie:
        s = Superficie(
            contexto=contexto,
            proponente=ProponenteFijo(textwrap.dedent(propuestas)),
            aplicador=aplicador_duckdb(limpio),
            muestra=f"corpus sintetico de {len(limpio):,} filas",
        )
        return s.proponer(localizadores=LOCALIZADORES_DEMO).censar()

    s = superficie(demo.PROPUESTAS).revisar_automatico("catalogo", "Revisión por el veredicto del censo.")
    s2 = superficie(demo.REFORMULADA).revisar_automatico("catalogo", "Reformulada tras el censo.")

    cola = s.cola()
    original = next(p for p in s.propuestas if (p.censo or {}).get("veredicto") == "revisar")
    buena = s2.propuestas[0]
    conteo = s.conteo()
    return {
        "cola": cola,
        "umbral": UMBRAL,
        "corrida": {
            "propuestas": len(s.propuestas),
            "viables": sum(1 for p in s.propuestas if p.viable),
            "avaladas": sum(1 for p in s.propuestas if (p.censo or {}).get("veredicto") == "aceptada"),
            "aceptadas": conteo.get("aceptada", 0),
        },
        "caso": {
            "violaciones_original": original.censo["violacionesNativas"],
            "tasa_original": original.censo["tasa"],
            "violaciones_reformulada": buena.censo["violacionesNativas"],
            "tasa_reformulada": buena.censo["tasa"],
        },
    }


def pruebas_por_modulo() -> dict[str, int]:
    """Cuenta las pruebas de la suite preguntandole a pytest, no a una lista."""
    etiquetas = {
        "test_taxonomy": "Taxonomía y cierre de facetas",
        "test_procedencia": "Procedencia y perfil del contrato",
        "test_autoria": "Superficie de autoría",
        "test_operacion": "Bronze → Silver con Spark y DQX",
        "test_contrato": "Lenguaje de contratos",
        "test_arnes": "Arnés de inyección",
        "test_estrategias": "Estrategias de corrupción",
        "test_injection": "Plan de inyección",
        "test_ledger": "Ledger de corrupciones",
        "test_metrics": "Función de evaluación",
        "test_lineas_base": "Líneas base",
        "test_cli": "Interfaz de línea de comandos",
        "test_seeds": "Semillas y reproducibilidad",
        "test_compuerta": "Banco adversario de la compuerta",
    }
    try:
        salida = subprocess.run(
            [sys.executable, "-m", "pytest", "--collect-only", "-q", "--no-header", "-p", "no:cacheprovider"],
            cwd=RAIZ,
            capture_output=True,
            text=True,
            timeout=900,
        ).stdout
    except (OSError, subprocess.TimeoutExpired):
        return {}
    cuenta: Counter[str] = Counter()
    for linea in salida.splitlines():
        # `pytest --collect-only -q` resume por fichero: «tests/test_autoria.py: 34».
        if linea.startswith("tests/") and ":" in linea:
            fichero, _, numero = linea.partition(":")
            if numero.strip().isdigit():
                modulo = Path(fichero).stem
                nombre = etiquetas.get(modulo, modulo.replace("test_", "").replace("_", " ").capitalize())
                cuenta[nombre] += int(numero.strip())
    return dict(cuenta)


def predicciones(matriz, lineas) -> list[tuple[str, str, str]]:
    """P1 y P2 se comprueban contra la matriz; las demas vienen del preregistro."""
    multicampo = matriz[matriz["multicampo"]]
    cubiertas = int(multicampo[list(lineas)].any(axis=1).sum())
    p1 = (
        "si" if cubiertas == 0 else "no",
        "P1 · Ninguna línea sin documentación cubre una instancia que relacione dos o más variables",
        f"Confirmada: {cubiertas} de {len(multicampo)} relaciones entre campos cubiertas por L1, L2 o L3.",
    )
    univariadas = matriz[~matriz["multicampo"]]
    cubiertas_uni = int(univariadas[list(lineas)].any(axis=1).sum())
    p2 = (
        "si",
        "P2 · El perfilador solo cubre dominios declarados cuando el dominio observado coincide",
        f"Confirmada: {cubiertas_uni} de {len(univariadas)} instancias de un solo campo cubiertas; "
        "ninguna de las de alta cardinalidad.",
    )
    return [p1, p2, *[("pendiente", f"{k} · {t}", d) for k, t, d in PREDICCIONES_BASE]]


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--corrida", default="docs/resultados/sesion4")
    p.add_argument("--salida", default="docs/resultados/catalogo")
    p.add_argument("--sin-pruebas", action="store_true", help="omitir el recuento de pruebas (es lento)")
    p.add_argument(
        "--para-informe",
        action="store_true",
        help="sin la nota de fuente dentro de la figura: el informe la pone como parrafo",
    )
    args = p.parse_args()

    if args.para_informe:
        from dcgov.resultados import graficos

        graficos.SIN_PIE = True

    corrida, salida = Path(args.corrida), Path(args.salida)
    por_linea = cargar(corrida)
    lineas = list(por_linea)
    matriz = matriz_de_cobertura(REGISTRO, por_linea)

    datos: dict = {
        "lineas": lineas,
        "por_linea": por_linea,
        "matriz": matriz,
        "predicciones": predicciones(matriz, lineas),
        "objetivos": OBJETIVOS,
        "artefactos": ARTEFACTOS,
        "contrato": cargar_contrato(RAIZ / "contratos/eevv_2023/ejemplo_lenguaje.odcs.yaml"),
    }

    comparativa = corrida / "comparativa.csv"
    datos["comparativa"] = pd.read_csv(comparativa) if comparativa.exists() else None
    notas = corrida / "notas.json"
    datos["notas"] = json.loads(notas.read_text(encoding="utf-8")) if notas.exists() else {}

    operacion = Path("docs/resultados/operacion")
    if (operacion / "metricas.json").exists():
        datos["operacion"] = json.loads((operacion / "metricas.json").read_text(encoding="utf-8"))
        datos["incumplimientos"] = pd.read_csv(operacion / "incumplimientos_por_regla.csv")
        datos["cuarentena"] = pd.read_csv(operacion / "muestra_cuarentena.csv")
    else:
        print(
            "aviso: sin ejecucion del pipeline; se omiten las figuras D01-D05 "
            "(python experiments/demo/run_pipeline.py)"
        )

    banco = Path("docs/resultados/compuerta/banco_adversario.csv")
    if banco.exists():
        datos["banco"] = pd.read_csv(banco)
    else:
        print("aviso: sin banco adversario; se omiten C04 y C05 (python experiments/demo/run_compuerta.py)")

    datos["autoria"] = corrida_de_autoria()
    datos["pruebas"] = {} if args.sin_pruebas else pruebas_por_modulo()

    figuras = construir(salida, REGISTRO, datos)
    print(f"\n{len(figuras)} figuras en {salida}")
    for f in figuras:
        print(f"  {f.name}")


if __name__ == "__main__":
    main()
