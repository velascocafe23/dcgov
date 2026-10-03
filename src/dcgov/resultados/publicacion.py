"""De los ficheros de una corrida a tres tablas que un tablero puede leer.

El cuaderno de lineas base deja su salida como ficheros en el volumen:
`comparativa.csv`, un `por_instancia_<linea>.csv` por linea y `notas.json`.
Eso sirve para citar una cifra en el informe y no sirve para mirar la serie: no
hay forma de preguntarle a un CSV si la precision de L1 subio entre dos
corridas, ni de cuales de las dos midio contra la misma verdad-terreno.

Este modulo normaliza esa salida a tres relaciones -corridas, lineas,
instancias- con la **suma del ledger en cada fila**. Esa columna es la que
hace honesto el tablero. El recall de dos corridas con ledgers distintos no se
puede comparar: no es la misma pregunta medida dos veces, son dos preguntas. El
tablero agrupa por ella y una serie que cruza de un ledger a otro sale partida,
que es exactamente lo que debe pasar.

Es el mismo criterio que `observabilidad/tablero.sql` aplica a la version del
contrato, y por la misma razon: sin la dimension que identifica el instrumento,
un cambio en el instrumento y un cambio en lo medido producen la misma curva.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

ORIGEN_DE_LINEA = {
    "L1": "perfilador de DQX sobre los datos",
    "L2": "LLM con estadisticas de los datos, sin documento",
    "L3": "metadatos estructurales del DDI",
    "L4": "dcgov: LLM + DDI + citas + censo + revision",
    "L5": "mismo LLM y mismo DDI, sin el proceso de dcgov",
}
"""Que representa cada linea. Viaja con los datos porque el tablero se lee sin
el informe al lado, y «L3» no dice nada por si solo."""

_COLUMNAS_COMPARATIVA = {
    "Herramienta": "linea",
    "Recall": "recall",
    "Precision": "precision",
    "FP (filas limpias)": "fp_filas_limpias",
    "FP sobre trampas": "fp_trampas",
    "Detecciones": "detecciones",
}


@dataclass(frozen=True)
class Publicacion:
    """Las tres relaciones de una corrida, listas para escribir."""

    corridas: pd.DataFrame
    lineas: pd.DataFrame
    instancias: pd.DataFrame

    def __iter__(self):
        return iter((self.corridas, self.lineas, self.instancias))


def momento_de_corrida(nombre: str) -> datetime | None:
    """`20261003T0130Z` -> instante. El nombre del directorio es la marca.

    Devuelve `None` si el nombre no la lleva: una corrida recogida a mano puede
    estar en un directorio llamado `sesion4`, y perder la fila entera por no
    poder fechar el directorio seria peor que publicarla sin fecha.
    """
    try:
        return datetime.strptime(nombre, "%Y%m%dT%H%M%SZ").replace(tzinfo=timezone.utc)
    except ValueError:
        return None


def _cubiertas(tabla: pd.DataFrame) -> tuple[int, int]:
    return int(tabla["covered"].sum()), len(tabla)


def publicar(
    directorio: str | Path,
    *,
    corrida: str | None = None,
    campos_por_instancia: dict[str, tuple] | None = None,
) -> Publicacion:
    """Lee una corrida del disco y devuelve sus tres relaciones.

    `campos_por_instancia` es opcional y viene del registro de la taxonomia.
    Cuando se pasa, cada instancia publica **cuantos campos relaciona**, que es
    la columna sobre la que descansa la afirmacion central del trabajo: las
    lineas que inducen de los datos no cubren ninguna instancia de dos o mas
    campos. Sin esa columna el tablero muestra cobertura y no muestra de que.
    """
    ruta = Path(directorio)
    nombre = corrida or ruta.name
    momento = momento_de_corrida(nombre)
    notas = json.loads((ruta / "notas.json").read_text()) if (ruta / "notas.json").exists() else {}
    suma = notas.get("ledger_checksum", "")
    comun = {"corrida": nombre, "momento": momento, "ledger_checksum": suma}

    comparativa = pd.read_csv(ruta / "comparativa.csv")
    faltan = set(_COLUMNAS_COMPARATIVA) - set(comparativa.columns)
    if faltan:
        raise ValueError(f"{ruta / 'comparativa.csv'} no trae {sorted(faltan)}")
    lineas = comparativa.rename(columns=_COLUMNAS_COMPARATIVA)[list(_COLUMNAS_COMPARATIVA.values())]
    lineas = lineas.assign(**comun)
    lineas["origen_reglas"] = lineas["linea"].map(ORIGEN_DE_LINEA).fillna("sin declarar")

    filas_instancia, cobertura = [], {}
    for fichero in sorted(ruta.glob("por_instancia_*.csv")):
        linea = fichero.stem.removeprefix("por_instancia_")
        tabla = pd.read_csv(fichero)
        cobertura[linea] = _cubiertas(tabla)
        for fila in tabla.itertuples(index=False):
            campos = (campos_por_instancia or {}).get(fila.tipo)
            filas_instancia.append(
                {
                    **comun,
                    "linea": linea,
                    "instancia": fila.tipo,
                    "estrategias": fila.estrategias,
                    "inyectadas": int(fila.n_injected),
                    "detectadas": int(fila.n_detected),
                    "recall": float(fila.recall),
                    "cubierta": bool(fila.covered),
                    "campos_que_relaciona": len(campos) if campos else None,
                }
            )
    instancias = pd.DataFrame(filas_instancia)

    # `Tipos cubiertos` viene como texto («11/31») porque esa columna se escribio
    # para que se lea en una tabla del informe. El tablero necesita numeros, y
    # los recalcula de `por_instancia_*.csv` en vez de partir la cadena: si las
    # dos fuentes no coinciden, es que una de las dos no corresponde a esta
    # corrida y vale mas que falle aqui.
    lineas["instancias_cubiertas"] = lineas["linea"].map(lambda x: cobertura.get(x, (None, None))[0])
    lineas["instancias_totales"] = lineas["linea"].map(lambda x: cobertura.get(x, (None, None))[1])
    for _, fila in comparativa.iterrows():
        declarado, linea = fila.get("Tipos cubiertos"), fila["Herramienta"]
        if isinstance(declarado, str) and "/" in declarado and linea in cobertura:
            if tuple(int(x) for x in declarado.split("/")) != cobertura[linea]:
                visto = cobertura[linea]
                raise ValueError(
                    f"{ruta.name}: {linea} declara {declarado} instancias cubiertas en comparativa.csv "
                    f"y por_instancia_{linea}.csv dice {visto[0]}/{visto[1]}"
                )

    corridas = pd.DataFrame(
        [
            {
                **comun,
                "n_filas": notas.get("n_filas"),
                "lineas_medidas": ",".join(sorted(lineas["linea"])),
                "instancias_totales": next(iter(cobertura.values()), (None, None))[1],
                "notas": json.dumps(notas, ensure_ascii=False, default=str),
            }
        ]
    )
    return Publicacion(corridas=corridas, lineas=lineas, instancias=instancias)


def publicar_varias(directorios: list[str | Path], **kwargs) -> Publicacion:
    """Une varias corridas. Es lo que convierte tres cifras en una serie."""
    partes = [publicar(d, **kwargs) for d in directorios]
    if not partes:
        raise ValueError("sin corridas que publicar")
    return Publicacion(
        corridas=pd.concat([p.corridas for p in partes], ignore_index=True),
        lineas=pd.concat([p.lineas for p in partes], ignore_index=True),
        instancias=pd.concat([p.instancias for p in partes], ignore_index=True),
    )


TABLAS = ("resultados_corridas", "resultados_lineas", "resultados_instancias")


def escribir_delta(publicacion: Publicacion, spark, catalogo: str, esquema: str) -> dict[str, int]:
    """Escribe las tres tablas en Unity Catalog, reemplazando la corrida.

    Se borra por `corrida` y se inserta, en vez de sobrescribir la tabla: el
    tablero es una serie y perder las corridas anteriores al republicar una la
    rompe. Y en vez de insertar sin borrar, porque republicar la misma corrida
    dos veces la contaria dos veces en cada promedio del tablero.
    """
    escritas = {}
    for nombre, marco in zip(TABLAS, publicacion):
        if marco.empty:
            continue
        completo = f"{catalogo}.{esquema}.{nombre}"
        datos = spark.createDataFrame(marco)
        if spark.catalog.tableExists(completo):
            corridas = ", ".join(f"'{c}'" for c in sorted(set(marco["corrida"])))
            spark.sql(f"DELETE FROM {completo} WHERE corrida IN ({corridas})")
            datos.write.mode("append").saveAsTable(completo)
        else:
            datos.write.mode("overwrite").option("overwriteSchema", "true").saveAsTable(completo)
        escritas[nombre] = len(marco)
    return escritas
