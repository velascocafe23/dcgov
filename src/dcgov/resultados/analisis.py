"""Analisis de los resultados del experimento.

Convierte las salidas crudas de una corrida -una tabla por instancia por cada
linea base- en las tablas y figuras del capitulo de resultados. El cruce con el
registro de la taxonomia es lo que hace al analisis interesante: una tabla de
cobertura por instancia dice cuanto detecto cada linea, pero cruzada con la
procedencia y el alcance de cada instancia dice *que clase* de fallo alcanza
cada una, que es la pregunta de la tesis.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from ..taxonomy import Registro

ORDEN_PROCEDENCIA = ["DISTRIBUCION", "DEFINICION_VARIABLE", "CATALOGO_EXTERNO", "DEFINICIONES_CRUZADAS"]
ORDEN_ALCANCE = ["UNIVARIADO", "INTRAFILA", "INTRATABLA", "REFERENCIAL"]

ETIQUETA_PROCEDENCIA = {
    "DISTRIBUCION": "P0 · la distribución observada",
    "DEFINICION_VARIABLE": "P1 · la definición de la variable",
    "CATALOGO_EXTERNO": "P2 · un catálogo de autoridad externa",
    "DEFINICIONES_CRUZADAS": "P3 · dos definiciones del mismo hecho",
}
ETIQUETA_ALCANCE = {
    "UNIVARIADO": "Un solo campo",
    "INTRAFILA": "Entre campos de la fila",
    "INTRATABLA": "Entre filas",
    "REFERENCIAL": "Contra un catálogo",
}


def _nombre(valor) -> str:
    """El nombre del miembro de un enum, venga como enum o como texto."""
    return getattr(valor, "name", str(valor).rsplit(".", 1)[-1])


def mapa_de_instancias(registro: Registro) -> pd.DataFrame:
    """Una fila por instancia, con la forma a la que pertenece y sus dos facetas."""
    filas = []
    for forma in registro.formas:
        for inst in forma.instancias:
            filas.append(
                {
                    "instancia": inst.id,
                    "forma": forma.id,
                    "forma_nombre": forma.nombre,
                    "procedencia": _nombre(forma.procedencia),
                    "alcance": _nombre(forma.alcance),
                    "campos": len(inst.campos),
                    "multicampo": len(inst.campos) > 1,
                    "fundamentada": inst.fundamentado,
                }
            )
    return pd.DataFrame(filas)


def cargar(directorio: str | Path, lineas=("L1", "L2", "L3", "L4", "L5")) -> dict[str, pd.DataFrame]:
    """Las tablas por instancia que encuentre en el directorio de una corrida."""
    base = Path(directorio)
    salida = {}
    for linea in lineas:
        ruta = base / f"por_instancia_{linea}.csv"
        if ruta.exists():
            salida[linea] = pd.read_csv(ruta)
    if not salida:
        raise FileNotFoundError(f"ninguna tabla por instancia en {base}")
    return salida


def matriz_de_cobertura(registro: Registro, por_linea: dict[str, pd.DataFrame]) -> pd.DataFrame:
    """Instancias en las filas, lineas base en las columnas, cobertura en la celda.

    Es la vista que responde la pregunta central de un vistazo: que clase de
    fallo alcanza cada linea. Se ordena por procedencia y alcance, no
    alfabeticamente, porque el patron solo se ve con ese orden.
    """
    mapa = mapa_de_instancias(registro)
    evaluadas = set().union(*(set(d["tipo"]) for d in por_linea.values()))
    m = mapa[mapa["instancia"].isin(evaluadas)].copy()

    for linea, datos in por_linea.items():
        cobertura = datos.set_index("tipo")["covered"]
        recall = datos.set_index("tipo")["recall"]
        m[linea] = m["instancia"].map(cobertura).fillna(False).astype(bool)
        m[f"{linea}_recall"] = m["instancia"].map(recall).fillna(0.0)

    m["orden_p"] = m["procedencia"].map({p: i for i, p in enumerate(ORDEN_PROCEDENCIA)})
    m["orden_a"] = m["alcance"].map({a: i for i, a in enumerate(ORDEN_ALCANCE)})
    return m.sort_values(["orden_p", "orden_a", "forma", "instancia"]).drop(columns=["orden_p", "orden_a"])


def _resumen(matriz: pd.DataFrame, columna: str, lineas) -> pd.DataFrame:
    filas = []
    for valor, grupo in matriz.groupby(columna, sort=False):
        fila = {columna: valor, "instancias": len(grupo)}
        for linea in lineas:
            fila[linea] = int(grupo[linea].sum())
        filas.append(fila)
    return pd.DataFrame(filas)


def por_procedencia(matriz: pd.DataFrame, lineas) -> pd.DataFrame:
    """Cuantas instancias cubre cada linea, segun de donde deba salir la regla.

    La prediccion de la taxonomia se lee aqui: una linea que induce sus reglas de
    los datos solo deberia cubrir instancias de la primera procedencia.
    """
    tabla = _resumen(matriz.assign(p=matriz["procedencia"]), "p", lineas).rename(columns={"p": "procedencia"})
    tabla["etiqueta"] = tabla["procedencia"].map(ETIQUETA_PROCEDENCIA)
    orden = {p: i for i, p in enumerate(ORDEN_PROCEDENCIA)}
    return tabla.sort_values("procedencia", key=lambda s: s.map(orden)).reset_index(drop=True)


def por_alcance(matriz: pd.DataFrame, lineas) -> pd.DataFrame:
    """Cuantas instancias cubre cada linea, segun cuantos campos mire la regla."""
    tabla = _resumen(matriz.assign(a=matriz["alcance"]), "a", lineas).rename(columns={"a": "alcance"})
    tabla["etiqueta"] = tabla["alcance"].map(ETIQUETA_ALCANCE)
    orden = {a: i for i, a in enumerate(ORDEN_ALCANCE)}
    return tabla.sort_values("alcance", key=lambda s: s.map(orden)).reset_index(drop=True)


def relaciones_entre_campos(matriz: pd.DataFrame, lineas) -> pd.DataFrame:
    """Solo las instancias que relacionan dos o mas campos: la prediccion central."""
    cols = ["instancia", "forma_nombre", "campos", *lineas]
    return matriz[matriz["multicampo"]][cols].reset_index(drop=True)


def brecha(matriz: pd.DataFrame, lineas) -> dict:
    """Las cifras que resumen el experimento en una frase."""
    multicampo = matriz[matriz["multicampo"]]
    return {
        "instancias_evaluadas": len(matriz),
        "instancias_multicampo": len(multicampo),
        "cubiertas_por_alguna": int(matriz[list(lineas)].any(axis=1).sum()),
        "multicampo_cubiertas": int(multicampo[list(lineas)].any(axis=1).sum()),
        "por_linea": {linea: int(matriz[linea].sum()) for linea in lineas},
        "multicampo_por_linea": {linea: int(multicampo[linea].sum()) for linea in lineas},
    }


def tabla_para_informe(comparativa: pd.DataFrame) -> pd.DataFrame:
    """La tabla comparativa con los nombres de columna del documento."""
    nombres = {
        "Herramienta": "Línea base",
        "Recall": "Cobertura de detección",
        "Precision": "Precisión",
        "FP (filas limpias)": "FP en filas limpias",
        "FP sobre trampas": "FP en casos de control",
        "Tipos cubiertos": "Instancias cubiertas",
        "Detecciones": "Detecciones",
    }
    tabla = comparativa.rename(columns={k: v for k, v in nombres.items() if k in comparativa.columns}).copy()
    for col in ("Cobertura de detección", "Precisión", "FP en filas limpias", "FP en casos de control"):
        if col in tabla.columns:
            tabla[col] = tabla[col].map(lambda v: "—" if pd.isna(v) else f"{v:.1%}".replace(".", ","))
    return tabla
