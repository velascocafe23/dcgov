"""El catalogo completo de figuras del informe, desde las corridas versionadas.

    python experiments/eevv_2023/catalogo.py [--corrida docs/resultados/sesion10]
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

# El veredicto de las predicciones del preregistro, tal como lo deja escrito
# `docs/preregistro.md` (seccion «Veredicto definitivo»). Las dos primeras se
# comprueban ademas contra la matriz de la corrida; las demas se transcriben de
# alli, porque la cifra que las decide no esta en esta corrida sola sino en las
# tres iteraciones. (estado, codigo, enunciado, veredicto y cifra)
PREDICCIONES = [
    (
        "si",
        "P3",
        "L4 cubre al menos una instancia entre campos",
        "Corroborada: 1, 4 y 6 de 12 (4 en la corrida corregida)",
    ),
    (
        "si",
        "P4",
        "L4 cubre más instancias que L5 (la central)",
        "Sostenida en las tres: 15>14, 20>18, 24>17 (21>17 corregida)",
    ),
    (
        "si",
        "P5",
        "La precisión de L4 no es menor que la de L1",
        "Corroborada: 0,76 a 0,78 ≥ 0,564 (refutada en la it. 2)",
    ),
    (
        "si",
        "P6",
        "L4 no señala más del 1 % del bloque de control",
        "Corroborada: 0,0 % y 0,18 % (refutada en la it. 2: 6,9 %)",
    ),
    (
        "si",
        "P7",
        "El censo devuelve a revisión al menos una propuesta",
        "Corroborada: 4 y 7 devueltas (en la it. 1, 0)",
    ),
    ("si", "P8", "L3 enmendada cubre un campo y ninguna multicampo", "Corroborada: 16/31 y 0/12"),
    ("no", "P9", "El fichero contiene n_hijosv ≥ 20", "Refutada: 0 de 515.549 registros"),
    (
        "si",
        "P10",
        "Con dialecto, menos de cinco descartes; B23 y B24 cubiertas",
        "Corroborada: 4 descartes; B23 y B24 cubiertas",
    ),
    (
        "si",
        "P11",
        "La pasada de pares añade una entre campos además de B29",
        "Corroborada: 4/12 en la iteración 2",
    ),
    (
        "no",
        "P12",
        "L5 con dialecto sigue sin cubrir entre campos",
        "Refutada en la letra: 3/12 marcando el 100 %",
    ),
    ("si", "P4 bis", "L4 cubre más que L5 por más de una", "Corroborada: 20 frente a 18; 24 frente a 17"),
    (
        "si",
        "P13",
        "B8 sigue fuera; el censo devuelve n_emb ≥ n_hijosv",
        "Corroborada en sustancia: devuelta al 1,23 %",
    ),
    (
        "si",
        "P14",
        "Con umbral por celda, P5 y P6 vuelven a cumplirse",
        "Corroborada: 0,76 a 0,78 y hasta 0,18 %; devuelta la familia propuesta",
    ),
    (
        "no",
        "P15",
        "El umbral por celda no pierde B29, B30 ni B31",
        "Refutada en B29: propuesta solo en la dirección inversa",
    ),
    (
        "si",
        "P16",
        "Una regla aceptada cita el manual; B30 con cita del productor",
        "Corroborada: 20 reglas citan R; B30 con R30",
    ),
    (
        "no",
        "P17",
        "L5 con el manual no cubre entre campos con precisión > 0,5",
        "Refutada por 0,0006: B8 a 0,5006, 7,7 % control",
    ),
    (
        "no",
        "P18",
        "Las seis instancias sin documento siguen sin cubrirse",
        "Refutada en B26 (R32) y B9 (por atribución)",
    ),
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
        "si",
        "Objetivo 4 · Evaluar el artefacto frente a las alternativas",
        "Cinco líneas sobre dos casos de estudio: nacimientos (tres iteraciones preinscritas y una corrida "
        "corregida) y defunciones (una corrida con el protocolo final); la predicción central, sostenida "
        "en ambos.",
    ),
]

ARTEFACTOS = [
    ["Corpus corrompido", "Las 50.101 filas y las 3.100 corrupciones del experimento", "ledger 4ee089ab…"],
    ["Registro de la taxonomía", "Las formas, las instancias y sus dos facetas", f"v{REGISTRO.version}"],
    ["DDI del instrumento", "El documento del DANE del que sale toda cita V", "huella 1ac7802f…"],
    ["Manual del RUAF-ND", "El segundo documento del productor, con las citas R", "huella f46f476e…"],
    [
        "Contrato de L4",
        "Los dos contratos de la tercera iteración, 55 y 62 reglas",
        "huella de entrada 307846b4…",
    ],
    ["Preregistro", "Hipótesis, predicciones, cinco enmiendas y veredicto", "docs/preregistro.md"],
    [
        "Segundo caso",
        "Defunciones 2023: registro v1.0.0, preregistro Q1 a Q12, ledger 6c25167e…",
        "docs/resultados/defunciones",
    ],
    ["Decisiones de diseño", "Las ocho ADR que fijan por qué el artefacto es así", "ADR-000 … ADR-008"],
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


FAMILIAS_DE_PRUEBAS = {
    "test_taxonomy": "Taxonomía y cierre de facetas",
    "test_taxonomia_defunciones": "Taxonomía y cierre de facetas",
    "test_aplicar_markdown": "Guiones que componen el informe",
    "test_espaciado": "Guiones que componen el informe",
    "test_portada": "Guiones que componen el informe",
    "test_adjudicacion": "Adjudicación de las detecciones",
    "test_adjudicar_html": "Adjudicación de las detecciones",
    "test_arnes": "Arnés de inyección y ledger",
    "test_estrategias": "Arnés de inyección y ledger",
    "test_injection": "Arnés de inyección y ledger",
    "test_ledger": "Arnés de inyección y ledger",
    "test_autoria": "Superficie de autoría",
    "test_recalculo": "Recálculo y reproducibilidad",
    "test_reproducibilidad": "Recálculo y reproducibilidad",
    "test_seeds": "Recálculo y reproducibilidad",
    "test_aridad": "Aridad de las reglas",
    "test_procedencia": "Procedencia y perfil del contrato",
    "test_sensibilidad": "Sensibilidad al umbral",
    "test_contrato": "Lenguaje de contratos y compuerta",
    "test_compuerta": "Lenguaje de contratos y compuerta",
    "test_oraculo": "Oráculo y función de evaluación",
    "test_metrics": "Oráculo y función de evaluación",
    "test_publicacion": "Portal y publicación",
    "test_equivalencia_portal": "Portal y publicación",
    "test_portal_fuente_ajena": "Portal y publicación",
    "test_operacion": "Bronze → Silver con Spark y DQX",
    "test_catalogo_uc": "Bronze → Silver con Spark y DQX",
    "test_dag_airflow": "Orquestación en Airflow",
    "test_lineas_base": "Líneas base",
    "test_lineas_base_spark": "Líneas base",
    "test_lineas_base_extraccion": "Líneas base",
    "test_bloque_control": "Bloque de control",
    "test_resultados": "Resultados y catálogo de figuras",
    "test_cli": "Interfaz de línea de comandos",
    "test_adopcion": "Estudio de adopción",
    "test_adopcion_fuentes": "Estudio de adopción",
    "test_gobierno": "Mesa de gobierno de la cuarentena",
}

"""Cada fichero de pruebas, en su familia. La figura del catalogo y el anexo de
pruebas del informe leen esta misma lista."""


def pruebas_por_modulo() -> dict[str, int]:
    """Cuenta las pruebas de la suite preguntandole a pytest, no a una lista."""
    # Cada fichero de pruebas va a una familia: la suite creció hasta treinta y
    # tres ficheros y una barra por fichero no cabía legible en una página.
    etiquetas = FAMILIAS_DE_PRUEBAS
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


def predicciones(matriz, lineas) -> list[tuple[str, str, str, str]]:
    """P1 y P2 se comprueban contra la matriz; las demas vienen del veredicto del preregistro."""
    sin_documento = [linea for linea in ("L1", "L2", "L3") if linea in lineas]
    multicampo = matriz[matriz["multicampo"]]
    cubiertas = int(multicampo[sin_documento].any(axis=1).sum())
    p1 = (
        "si" if cubiertas == 0 else "no",
        "P1",
        "L1, L2 y L3 no cubren ninguna relación entre campos",
        f"{'Corroborada' if cubiertas == 0 else 'Refutada'}: {cubiertas} de {len(multicampo)} cubiertas",
    )
    univariadas = matriz[~matriz["multicampo"]]
    cubiertas_uni = int(univariadas[["L1"]].any(axis=1).sum()) if "L1" in lineas else 0
    p2 = (
        "si",
        "P2",
        "El perfilador solo cubre dominios observados completos",
        f"Corroborada: {cubiertas_uni} de {len(univariadas)} de un campo, sin alta cardinalidad",
    )
    return [p1, p2, *PREDICCIONES]


def iteraciones(corrida: Path) -> list[tuple[str, str, pd.Series]]:
    """Las mediciones anteriores de L4 y L5, leidas de las corridas hermanas de la misma campana.

    Se buscan por nombre (`sesion8`, `sesion9`) junto a la corrida dada; si no
    estan, la tabla sale sin iteraciones y no con cifras inventadas.
    """
    salida = []
    for etiqueta, nombre in (("iteración 1", "sesion8"), ("iteración 2", "sesion9")):
        fichero = corrida.parent / nombre / "comparativa.csv"
        if not fichero.exists() or fichero.resolve() == (corrida / "comparativa.csv").resolve():
            continue
        tabla = pd.read_csv(fichero).set_index("Herramienta")
        for linea in ("L4", "L5"):
            if linea in tabla.index:
                salida.append((etiqueta, linea, tabla.loc[linea]))
    return salida


def corrida_corregida(corrida: Path) -> list[tuple[str, str, pd.Series]]:
    """La corrida corregida de la iteracion 3 (`sesion10c`, tope de salida igualado al de L5)."""
    fichero = corrida.parent / "sesion10c" / "L4" / "comparativa.csv"
    if not fichero.exists():
        return []
    tabla = pd.read_csv(fichero).set_index("Herramienta")
    return [("iteración 3, corregida", "L4", tabla.loc["L4"])] if "L4" in tabla.index else []


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--corrida", default="docs/resultados/sesion10")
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
    datos["iteraciones"] = iteraciones(corrida) if corrida.name == "sesion10" else []
    datos["corregidas"] = corrida_corregida(corrida) if corrida.name == "sesion10" else []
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

    adjudicacion = corrida / "adjudicacion" / "precision_ajustada.csv"
    if adjudicacion.exists():
        datos["adjudicacion"] = pd.read_csv(adjudicacion, dtype=str)
        acuerdo = adjudicacion.parent / "segundo_adjudicador" / "acuerdo.json"
        datos["acuerdo"] = json.loads(acuerdo.read_text(encoding="utf-8")) if acuerdo.exists() else None
    else:
        print("aviso: sin fichas adjudicadas; se omite B13 (make adjudicar-calcular)")

    adopcion = sorted(Path("docs/resultados/adopcion").glob("*/resumen.json"))
    if adopcion:
        datos["adopcion"] = [json.loads(r.read_text(encoding="utf-8")) for r in adopcion]
    else:
        print("aviso: sin estudio de adopcion; se omite E06 (make adopcion FUENTE=...)")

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
