#!/usr/bin/env python3
"""Genera el tablero AI/BI de Databricks (`.lvdash.json`) desde una plantilla.

Por que generado y no escrito a mano: un `.lvdash.json` lleva el catalogo y el
esquema **dentro de cada consulta**, y el despliegue del bundle no sustituye
variables dentro de un fichero de tablero. Un tablero escrito a mano queda
clavado a `az_dbk_sva.dcgov` y no sirve a nadie mas, que es exactamente lo que
la entrega de reproducibilidad pretende evitar.

    python observabilidad/generar_tablero.py                        # el del proyecto
    python observabilidad/generar_tablero.py --catalogo mi_catalogo --esquema gobierno

El tablero tiene dos paginas, y esa division es deliberada:

- **Resultados del experimento**: que vio cada linea base contra la misma
  verdad-terreno. Es la tabla de la sustentacion, y sale de las tablas y no de
  un CSV pegado en una diapositiva.
- **La frontera en operacion**: que paso con las cargas reales en el paso
  Bronze-Silver. Es el tablero de gobierno, el que mira quien responde por los
  datos y no por la tesis.

Las dos leen vistas distintas y ninguna cifra se repite entre paginas.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

ANCHO = 6
"""La rejilla de Lakeview tiene seis columnas. Un widget mas ancho se recorta."""


def campos(*nombres: str) -> list[dict]:
    return [{"name": n, "expression": f"`{n}`"} for n in nombres]


def consulta(dataset: str, *nombres: str) -> list[dict]:
    return [
        {
            "name": "main_query",
            "query": {"datasetName": dataset, "fields": campos(*nombres), "disaggregated": True},
        }
    ]


def texto(nombre: str, markdown: str, y: int, alto: int = 2, x: int = 0, ancho: int = ANCHO) -> dict:
    return {
        "widget": {"name": nombre, "textbox_spec": markdown},
        "position": {"x": x, "y": y, "width": ancho, "height": alto},
    }


def tabla(nombre, dataset, columnas, titulo, y, *, x=0, ancho=ANCHO, alto=7) -> dict:
    return {
        "widget": {
            "name": nombre,
            "queries": consulta(dataset, *[c[0] for c in columnas]),
            "spec": {
                "version": 1,
                "widgetType": "table",
                # Lakeview exige esta propiedad en la tabla: sin ella rechaza el
                # widget entero («spec must have required property
                # 'allowHTMLByDefault'»), y la pagina sale en blanco (9 de
                # octubre de 2026, primera publicacion en el espacio de trabajo).
                "allowHTMLByDefault": False,
                "invisibleColumns": [],
                "itemsPerPage": 25,
                "paginationSize": "default",
                "condensed": True,
                "withRowNumber": False,
                "encodings": {
                    "columns": [
                        {
                            "fieldName": campo,
                            "displayName": etiqueta,
                            "booleanValues": ["false", "true"],
                            "type": "string",
                            "displayAs": "string",
                            "visible": True,
                            "order": orden,
                            "title": etiqueta,
                            "allowSearch": False,
                            "alignContent": "left",
                            "allowHTML": False,
                            "highlightLinks": False,
                            "useMonospaceFont": False,
                            "preserveWhitespace": False,
                        }
                        for orden, (campo, etiqueta) in enumerate(columnas)
                    ]
                },
                "frame": {"showTitle": True, "title": titulo},
            },
        },
        "position": {"x": x, "y": y, "width": ancho, "height": alto},
    }


def barras(
    nombre, dataset, campo_x, campo_y, titulo, y, *, x=0, ancho=3, alto=6, color=None, etiquetas=()
) -> dict:
    usados = [campo_x, campo_y] + ([color] if color else [])
    codificaciones = {
        "x": {"fieldName": campo_x, "scale": {"type": "categorical"}, "displayName": etiquetas[0]},
        "y": {"fieldName": campo_y, "scale": {"type": "quantitative"}, "displayName": etiquetas[1]},
    }
    if color:
        codificaciones["color"] = {"fieldName": color, "scale": {"type": "categorical"}, "displayName": color}
    return {
        "widget": {
            "name": nombre,
            "queries": consulta(dataset, *usados),
            "spec": {
                "version": 3,
                "widgetType": "bar",
                "encodings": codificaciones,
                "frame": {"showTitle": True, "title": titulo},
            },
        },
        "position": {"x": x, "y": y, "width": ancho, "height": alto},
    }


def lineas(
    nombre, dataset, campo_x, campo_y, color, titulo, y, *, x=0, ancho=ANCHO, alto=6, etiquetas=()
) -> dict:
    return {
        "widget": {
            "name": nombre,
            "queries": consulta(dataset, campo_x, campo_y, color),
            "spec": {
                "version": 3,
                "widgetType": "line",
                "encodings": {
                    "x": {
                        "fieldName": campo_x,
                        "scale": {"type": "categorical"},
                        "displayName": etiquetas[0],
                    },
                    "y": {
                        "fieldName": campo_y,
                        "scale": {"type": "quantitative"},
                        "displayName": etiquetas[1],
                    },
                    "color": {
                        "fieldName": color,
                        "scale": {"type": "categorical"},
                        "displayName": etiquetas[2],
                    },
                },
                "frame": {"showTitle": True, "title": titulo},
            },
        },
        "position": {"x": x, "y": y, "width": ancho, "height": alto},
    }


CABECERA_RESULTADOS = """# Resultados del experimento

Cinco formas de proponer reglas de calidad, medidas contra **la misma
verdad-terreno** con **la misma funcion de evaluacion**. Cada cifra sale de una
corrida registrada: ninguna se escribe a mano.

`ledger_checksum` es la columna que hay que mirar antes que cualquier otra. Dos
corridas con sumas distintas midieron contra verdades-terreno distintas, y
comparar su recall no es repetir una medicion: son dos mediciones de cosas
distintas."""

CABECERA_OPERACION = """# La frontera Bronze-Silver en operacion

Lo que paso con las cargas reales: cuantas filas pasaron, cuantas quedaron en
cuarentena y bajo que version del contrato.

La version del contrato es la dimension central. Sin ella, un cambio en los
datos y un cambio en las reglas dibujan la misma curva, y la pregunta que el
responsable de gobierno necesita responder -cual de los dos cambio- no tiene
respuesta."""


def tablero(catalogo: str, esquema: str) -> dict:
    def q(vista: str, orden: str = "") -> list[str]:
        return [f"SELECT * FROM {catalogo}.{esquema}.{vista}{(' ' + orden) if orden else ''}"]

    datasets = [
        {
            "name": "comparativa",
            "displayName": "Comparativa de lineas base",
            "queryLines": q("v_comparativa"),
        },
        # Las barras no pueden sumar corridas: con tres verdades-terreno en el
        # volumen, «precision por linea» daba 3 para L2 (9 de octubre de 2026).
        # Estos dos conjuntos leen solo la corrida vigente de cada linea sobre
        # la verdad-terreno mas reciente.
        {
            "name": "comparativa_vigente",
            "displayName": "Comparativa de la verdad-terreno vigente",
            "queryLines": [
                f"SELECT * FROM {catalogo}.{esquema}.v_comparativa WHERE ledger_checksum = "
                f"(SELECT ledger_checksum FROM {catalogo}.{esquema}.v_corridas ORDER BY momento DESC LIMIT 1)"
            ],
        },
        {
            "name": "aridad",
            "displayName": "Cobertura por aridad, corrida vigente de cada linea",
            "queryLines": [
                f"SELECT a.* FROM {catalogo}.{esquema}.v_cobertura_por_aridad a "
                f"JOIN {catalogo}.{esquema}.v_comparativa c ON a.linea = c.linea AND a.corrida = c.corrida "
                f"WHERE c.ledger_checksum = (SELECT ledger_checksum FROM {catalogo}.{esquema}.v_corridas "
                "ORDER BY momento DESC LIMIT 1)"
            ],
        },
        {
            "name": "matriz",
            "displayName": "Matriz instancia x linea",
            "queryLines": q("v_matriz_de_cobertura"),
        },
        {
            "name": "sin_cubrir",
            "displayName": "Instancias que nadie alcanza",
            "queryLines": q("v_instancias_sin_cubrir"),
        },
        {
            "name": "evolucion",
            "displayName": "Evolucion por corrida",
            "queryLines": q("v_evolucion_de_lineas"),
        },
        {"name": "corridas", "displayName": "Corridas", "queryLines": q("v_corridas")},
        {"name": "estado", "displayName": "Estado actual de cada fuente", "queryLines": q("v_estado_actual")},
        {
            "name": "tasa",
            "displayName": "Tasa de cuarentena en el tiempo",
            "queryLines": q("v_tasa_en_el_tiempo"),
        },
        {
            "name": "reglas_incumplidas",
            "displayName": "Reglas mas incumplidas",
            "queryLines": q("v_reglas_mas_incumplidas"),
        },
        {
            "name": "cobertura_columnas",
            "displayName": "Columnas con y sin regla",
            "queryLines": q("v_cobertura_de_columnas"),
        },
    ]

    pagina_resultados = {
        "name": "resultados",
        "displayName": "Resultados del experimento",
        "layout": [
            texto("cabecera_resultados", CABECERA_RESULTADOS, y=0, alto=3),
            tabla(
                "tabla_comparativa",
                "comparativa",
                [
                    ("linea", "Linea"),
                    ("origen_reglas", "De donde salen sus reglas"),
                    ("recall", "Recall"),
                    ("precision", "Precision"),
                    ("fp_filas_limpias", "FP en filas limpias"),
                    ("fp_trampas", "FP sobre trampas"),
                    ("instancias_cubiertas", "Instancias cubiertas"),
                    ("instancias_totales", "De"),
                    ("detecciones", "Detecciones"),
                    ("ledger_checksum", "Verdad-terreno"),
                ],
                "La tabla de la sustentacion",
                y=3,
                alto=8,
            ),
            barras(
                "recall_por_linea",
                "comparativa_vigente",
                "linea",
                "recall",
                "Recall por linea",
                y=11,
                x=0,
                etiquetas=("Linea", "Recall"),
            ),
            barras(
                "precision_por_linea",
                "comparativa_vigente",
                "linea",
                "precision",
                "Precision por linea",
                y=11,
                x=3,
                etiquetas=("Linea", "Precision"),
            ),
            texto(
                "nota_aridad",
                "## El resultado que decide la hipotesis\n\nUna instancia que relaciona dos o mas\n"
                "campos no esta en el esquema ni en las estadisticas: esta en la prosa del\n"
                "documento. Si las lineas que inducen de los datos cubren esa columna, la\n"
                "contribucion de este trabajo no hace falta.",
                y=17,
                alto=3,
            ),
            barras(
                "cobertura_aridad",
                "aridad",
                "aridad",
                "cubiertas",
                "Instancias cubiertas, por cuantos campos relacionan",
                y=20,
                x=0,
                alto=7,
                color="linea",
                etiquetas=("Campos que relaciona la instancia", "Instancias cubiertas"),
            ),
            tabla(
                "tabla_sin_cubrir",
                "sin_cubrir",
                [
                    ("instancia", "Instancia"),
                    ("campos_que_relaciona", "Campos"),
                    ("inyectadas", "Inyectadas"),
                    ("mejor_recall", "Mejor recall"),
                ],
                "Fallos que ninguna linea alcanza",
                y=20,
                x=3,
                ancho=3,
                alto=7,
            ),
            tabla(
                "tabla_matriz",
                "matriz",
                [
                    ("instancia", "Instancia"),
                    ("campos_que_relaciona", "Campos"),
                    ("linea", "Linea"),
                    ("inyectadas", "Inyectadas"),
                    ("detectadas", "Detectadas"),
                    ("recall", "Recall"),
                    ("cubierta", "Cubierta"),
                ],
                "Quien cubre que, instancia por instancia",
                y=27,
                alto=9,
            ),
            lineas(
                "evolucion_recall",
                "evolucion",
                "corrida",
                "recall",
                "linea",
                "Recall por corrida, dentro del mismo ledger",
                y=36,
                etiquetas=("Corrida", "Recall", "Linea"),
            ),
            tabla(
                "tabla_corridas",
                "corridas",
                [
                    ("corrida", "Corrida"),
                    ("momento", "Momento"),
                    ("ledger_checksum", "Verdad-terreno"),
                    ("n_filas", "Filas"),
                    ("lineas_medidas", "Lineas medidas"),
                    ("modelo_l2", "Modelo de L2"),
                    ("modelo_l5", "Modelo de L5"),
                ],
                "Que midio cada corrida",
                y=42,
                alto=6,
            ),
        ],
    }

    pagina_operacion = {
        "name": "operacion",
        "displayName": "La frontera en operacion",
        "layout": [
            texto("cabecera_operacion", CABECERA_OPERACION, y=0, alto=3),
            tabla(
                "tabla_estado",
                "estado",
                [
                    ("fuente", "Fuente"),
                    ("contrato_version", "Version del contrato"),
                    ("filas_entrada", "Entraron"),
                    ("filas_conformes", "A Silver"),
                    ("filas_cuarentena", "A cuarentena"),
                    ("filas_con_advertencia", "Con advertencia"),
                    ("tasa_cuarentena", "Tasa"),
                    ("ultima_ejecucion", "Ultima carga"),
                ],
                "Como salio la ultima carga de cada fuente",
                y=3,
                alto=6,
            ),
            lineas(
                "serie_tasa",
                "tasa",
                "dia",
                "tasa_media",
                "contrato_version",
                "Tasa de cuarentena, por version del contrato",
                y=9,
                etiquetas=("Dia", "Tasa de cuarentena", "Version del contrato"),
            ),
            tabla(
                "tabla_reglas",
                "reglas_incumplidas",
                [
                    ("fuente", "Fuente"),
                    ("regla", "Regla"),
                    ("incumplimientos", "Incumplimientos"),
                    ("filas_afectadas", "Filas"),
                    ("localizadores", "Donde lo dice el documento"),
                ],
                "Reglas mas incumplidas, con su fuente documental",
                y=15,
                ancho=3,
                alto=8,
            ),
            tabla(
                "tabla_cobertura_columnas",
                "cobertura_columnas",
                [
                    ("tabla", "Tabla"),
                    ("columna", "Columna"),
                    ("estado", "Estado"),
                    ("reglas", "Reglas que la gobiernan"),
                ],
                "Que columnas gobierna el contrato y cuales no",
                y=15,
                x=3,
                ancho=3,
                alto=8,
            ),
        ],
    }

    return {"datasets": datasets, "pages": [pagina_resultados, pagina_operacion]}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--catalogo", default="az_dbk_sva")
    parser.add_argument("--esquema", default="dcgov")
    parser.add_argument("--salida", default="observabilidad/resultados.lvdash.json")
    args = parser.parse_args()
    destino = Path(args.salida)
    destino.write_text(json.dumps(tablero(args.catalogo, args.esquema), indent=2, ensure_ascii=False) + "\n")
    paginas = tablero(args.catalogo, args.esquema)["pages"]
    widgets = sum(len(p["layout"]) for p in paginas)
    print(f"{destino}: {len(paginas)} paginas, {widgets} widgets, sobre {args.catalogo}.{args.esquema}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
