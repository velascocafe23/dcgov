"""Cuarentena, observabilidad y el paso de Bronze a Silver.

La operacion del framework, descrita en el capitulo 6 del informe y decidida en
ADR-005. Una carga entra por Bronze, se valida contra el contrato de su fuente y
sale por uno de dos caminos: las filas conformes a Silver, las no conformes a la
cuarentena de esa fuente, acompanadas de la regla que incumplieron y del
documento que la sustenta. Nada se descarta en silencio.

Tres decisiones de ADR-005 se cumplen aqui y no en la configuracion:

- Una tabla de cuarentena por fuente, con el esquema original de la fuente mas
  las columnas del incumplimiento.
- El enrutamiento lo decide la criticidad: una regla `error` desvia la fila, una
  `warn` la deja pasar y queda registrada en las metricas.
- Las tablas se leen y escriben por su nombre en el catalogo, nunca por la ruta
  de sus archivos, porque Unity Catalog no captura el linaje de columnas cuando
  la fuente o el destino se referencian por ruta (Databricks, 2026).
"""

from __future__ import annotations

import datetime as dt
from dataclasses import dataclass
from typing import Any

COLUMNAS_INCUMPLIMIENTO = (
    "dcgov_regla",
    "dcgov_criticidad",
    "dcgov_columnas",
    "dcgov_mensaje",
    "dcgov_localizadores",
    "dcgov_contrato",
    "dcgov_version_contrato",
    "dcgov_ejecucion",
)
"""Lo que la cuarentena agrega a la fila original. Un revisor tiene que poder
pasar de una fila desviada a la regla que la desvio y de ahi al parrafo del
documento que la sustenta, sin salir de la tabla."""


@dataclass(frozen=True)
class Ejecucion:
    """Identidad de una corrida de validacion. Fija la version del contrato al inicio.

    Una carga nunca se valida con dos versiones distintas: el identificador y la
    version se resuelven antes de leer la primera fila y acompanan a cada
    deteccion y a cada metrica.
    """

    fuente: str
    contrato_id: str
    contrato_version: str
    contrato_huella: str
    id: str = ""

    def __post_init__(self):
        if not self.id:
            marca = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
            object.__setattr__(self, "id", f"{self.fuente}-{marca}")

    @property
    def propiedades_tabla(self) -> dict[str, str]:
        """Lo que se graba en las propiedades de las tablas Silver y de cuarentena.

        Permite saber, consultando solo el catalogo, bajo que contrato se produjo
        cada tabla.
        """
        return {
            "dcgov.contrato.id": self.contrato_id,
            "dcgov.contrato.version": self.contrato_version,
            "dcgov.contrato.huella": self.contrato_huella,
            "dcgov.ejecucion": self.id,
        }


def separar(resultado: Any, ejecucion: Ejecucion) -> tuple[Any, Any]:
    """Divide el resultado de DQX en conformes y cuarentena, y arma la cuarentena.

    Recibe el DataFrame que devuelve `apply_checks_by_metadata`, con sus columnas
    `_errors` y `_warnings`: un arreglo de incumplimientos, cada uno con el
    nombre de la regla, su mensaje, las columnas implicadas y los metadatos que
    `dcgov.contrato.enriquecer` le puso. Una fila con al menos un error va a la
    cuarentena, con una fila por incumplimiento; las advertencias no la desvian
    pero quedan en las metricas.

    La procedencia no se vuelve a buscar en el contrato: viaja en los metadatos
    que DQX propaga a cada fila marcada (ADR-004), que es justamente para lo que
    se inyectan antes de aplicar las reglas.
    """
    from pyspark.sql import functions as F

    tiene_error = F.coalesce(F.size(F.col("_errors")), F.lit(0)) > 0
    conformes = resultado.filter(~tiene_error).drop("_errors", "_warnings")

    originales = [c for c in resultado.columns if c not in ("_errors", "_warnings")]
    detalle = F.col("dcgov_detalle")
    cuarentena = (
        resultado.filter(tiene_error)
        .select(*originales, F.explode(F.col("_errors")).alias("dcgov_detalle"))
        .withColumn("dcgov_regla", detalle["name"])
        .withColumn("dcgov_criticidad", F.lit("error"))
        .withColumn("dcgov_columnas", F.concat_ws(",", detalle["columns"]))
        .withColumn("dcgov_mensaje", detalle["message"])
        .withColumn(
            "dcgov_localizadores", F.coalesce(detalle["user_metadata"]["dcgov_localizadores"], F.lit(""))
        )
        .withColumn("dcgov_contrato", F.lit(ejecucion.contrato_id))
        .withColumn("dcgov_version_contrato", F.lit(ejecucion.contrato_version))
        .withColumn("dcgov_ejecucion", F.lit(ejecucion.id))
    )
    return conformes, cuarentena.select(*originales, *COLUMNAS_INCUMPLIMIENTO)


def metricas(resultado: Any, conformes: Any, cuarentena: Any, ejecucion: Ejecucion) -> dict:
    """Resumen de una ejecucion: lo que entro, lo que paso, lo que se desvio y lo que se advirtio.

    Las advertencias no desvian ninguna fila, pero se cuentan: una regla `warn`
    que empieza a dispararse es la senal de que la fuente cambio o de que el
    contrato quedo corto, y sin esta cuenta esa senal se perderia.
    """
    from pyspark.sql import functions as F

    entradas = resultado.count()
    salidas = conformes.count()
    desviadas = cuarentena.select("row_id").distinct().count() if "row_id" in cuarentena.columns else 0
    advertidas = (
        resultado.filter(F.coalesce(F.size(F.col("_warnings")), F.lit(0)) > 0).count()
        if "_warnings" in resultado.columns
        else 0
    )
    return {
        "ejecucion": ejecucion.id,
        "fuente": ejecucion.fuente,
        "contrato_id": ejecucion.contrato_id,
        "contrato_version": ejecucion.contrato_version,
        "filas_entrada": entradas,
        "filas_conformes": salidas,
        "filas_cuarentena": desviadas,
        "filas_con_advertencia": advertidas,
        "tasa_cuarentena": round(desviadas / entradas, 6) if entradas else 0.0,
        "momento": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
    }


def detalle_por_regla(cuarentena: Any, ejecucion: Ejecucion) -> Any:
    """Incumplimientos por regla, con la version del contrato como dimension.

    Es lo que alimenta el tablero: sin la version, un cambio en los datos y un
    cambio en las reglas se confunden en la misma serie.
    """
    from pyspark.sql import functions as F

    return (
        cuarentena.groupBy("dcgov_regla", "dcgov_localizadores")
        .agg(F.count("*").alias("incumplimientos"), F.countDistinct("row_id").alias("filas"))
        .withColumn("ejecucion", F.lit(ejecucion.id))
        .withColumn("fuente", F.lit(ejecucion.fuente))
        .withColumn("contrato_version", F.lit(ejecucion.contrato_version))
        .orderBy(F.desc("incumplimientos"))
    )


def escribir_tabla(df: Any, nombre: str, ejecucion: Ejecucion, modo: str = "append") -> str:
    """Escribe por nombre de tabla y graba el contrato en sus propiedades.

    Escribir por nombre y no por ruta es lo que permite que Unity Catalog
    registre el linaje de Bronze a Silver y a cuarentena hasta el nivel de
    columna, sin instrumentacion propia.
    """
    df.write.mode(modo).option("mergeSchema", "true").saveAsTable(nombre)
    spark = df.sparkSession
    for clave, valor in ejecucion.propiedades_tabla.items():
        spark.sql(f"ALTER TABLE {nombre} SET TBLPROPERTIES ('{clave}' = '{valor}')")
    return nombre


def etiquetar_columnas(spark: Any, nombre: str, contrato: dict) -> list[str]:
    """Etiqueta en el catalogo las columnas que intervienen en reglas del contrato.

    Deja en Unity Catalog el rastro de que una columna esta gobernada y por que
    regla, de modo que quien explore el catalogo lo vea sin abrir el contrato.
    """
    from ..contrato.perfil import _es_de_dcgov, _reglas

    por_columna: dict[str, list[str]] = {}
    for _tabla, columna, regla in _reglas(contrato):
        if not _es_de_dcgov(regla):
            continue
        objetivo = regla["implementation"]["check"].get("arguments", {})
        for col in objetivo.get("columns", []) or ([columna] if columna else []):
            por_columna.setdefault(col, []).append(regla["id"])
    for col, reglas in sorted(por_columna.items()):
        spark.sql(f"ALTER TABLE {nombre} ALTER COLUMN {col} SET TAGS ('dcgov.reglas' = '{','.join(reglas)}')")
    return sorted(por_columna)
