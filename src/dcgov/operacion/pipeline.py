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

La ronda 1 del comite de revision (`revision/actas/`) corrigio aqui cuatro
defectos que tenian el mismo origen: el modulo daba por buenas condiciones del
arnes experimental que una fuente real no cumple. La clave de fila ya no se
supone, el esquema ya no se absorbe en silencio, la cuarentena lleva estado y la
etiqueta usa una clave que Unity Catalog admite.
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
    "dcgov_estado",
    "dcgov_detectado_en",
)
"""Lo que la cuarentena agrega a la fila original. Un revisor tiene que poder
pasar de una fila desviada a la regla que la desvio y de ahi al parrafo del
documento que la sustenta, sin salir de la tabla.

`dcgov_estado` existe porque la cuarentena no se vacia sola: sin una columna que
distinga lo pendiente de lo remediado, la cola de trabajo crece sin fin y el
ciclo que ADR-005 describe no se puede cerrar."""

ESTADO_INICIAL = "pendiente"
ESTADOS = ("pendiente", "remediada", "descartada")
"""El ciclo de una fila desviada. Nadie la saca de la cuarentena: alguien decide
sobre ella, y la decision queda escrita."""

CLAVE_POR_DEFECTO = "row_id"


class SinClaveDeFila(ValueError):
    """La fuente no trae la columna que identifica cada fila.

    Se levanta en vez de seguir con una metrica de cero. Antes de la ronda 1 del
    comite, `metricas` devolvia cero filas en cuarentena cuando la columna
    faltaba: el tablero mostraba una carga limpia con la cuarentena llena y la
    alerta no disparaba nunca. Un fallo silencioso en la pieza cuyo proposito es
    que nada falle en silencio.
    """


def clave_de_fila(contrato: dict, por_defecto: str = CLAVE_POR_DEFECTO) -> str:
    """La columna que identifica una fila de esta fuente, segun el contrato.

    Se declara en `customProperties` con la propiedad `dcgovClaveFila`. Sin ella
    se usa la convencion del arnes, que es lo unico razonable para un corpus
    experimental y lo unico inaceptable para una fuente real: por eso
    `verificar_clave` la exige igualmente en la tabla.
    """
    for cp in contrato.get("customProperties") or []:
        if cp.get("property") == "dcgovClaveFila":
            return str(cp["value"])
    return por_defecto


def verificar_clave(df: Any, clave: str) -> None:
    """Falla si la tabla no trae la clave de fila declarada."""
    if clave not in df.columns:
        raise SinClaveDeFila(
            f"la carga no trae la columna {clave!r} que identifica cada fila; "
            "declare la suya en el contrato con la propiedad 'dcgovClaveFila' "
            "o generela al leer Bronze. Sin ella, ninguna fila desviada se puede "
            "contar ni remediar."
        )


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
    clave: str = CLAVE_POR_DEFECTO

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

    verificar_clave(resultado, ejecucion.clave)

    tiene_error = F.coalesce(F.size(F.col("_errors")), F.lit(0)) > 0
    originales = [c for c in resultado.columns if c not in ("_errors", "_warnings")]
    conformes = resultado.filter(~tiene_error).drop("_errors", "_warnings")
    conformes = conformes.withColumn("dcgov_ejecucion", F.lit(ejecucion.id))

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
        .withColumn("dcgov_estado", F.lit(ESTADO_INICIAL))
        .withColumn("dcgov_detectado_en", F.current_timestamp())
    )
    return conformes, cuarentena.select(*originales, *COLUMNAS_INCUMPLIMIENTO)


def metricas(resultado: Any, conformes: Any, cuarentena: Any, ejecucion: Ejecucion) -> dict:
    """Resumen de una ejecucion: lo que entro, lo que paso, lo que se desvio y lo que se advirtio.

    Las advertencias no desvian ninguna fila, pero se cuentan: una regla `warn`
    que empieza a dispararse es la senal de que la fuente cambio o de que el
    contrato quedo corto, y sin esta cuenta esa senal se perderia.
    """
    from pyspark.sql import functions as F

    verificar_clave(cuarentena, ejecucion.clave)

    entradas = resultado.count()
    salidas = conformes.count()
    desviadas = cuarentena.select(ejecucion.clave).distinct().count()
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

    verificar_clave(cuarentena, ejecucion.clave)
    return (
        cuarentena.groupBy("dcgov_regla", "dcgov_localizadores")
        .agg(F.count("*").alias("incumplimientos"), F.countDistinct(ejecucion.clave).alias("filas"))
        .withColumn("ejecucion", F.lit(ejecucion.id))
        .withColumn("fuente", F.lit(ejecucion.fuente))
        .withColumn("contrato_version", F.lit(ejecucion.contrato_version))
        .orderBy(F.desc("incumplimientos"))
    )


def comprobar_esquema(df: Any, contrato: dict, tabla: str | None = None) -> list[str]:
    """Columnas que el contrato declara y la carga no trae, o al reves.

    Se comprueba y no se absorbe. Escribir con `mergeSchema` haria que una
    columna nueva de la fuente entrara a Silver sin que nadie se enterara, y el
    informe nombra el cambio de esquema no controlado como la primera causa del
    problema que el trabajo aborda: dejarlo pasar en el artefacto seria incoherente.
    """
    declaradas = {
        p["name"]
        for e in contrato.get("schema") or []
        for p in e.get("properties") or []
        if (tabla in (None, e.get("name")))
    }
    presentes = set(df.columns)
    faltan = sorted(declaradas - presentes)
    sobran = sorted(presentes - declaradas - {"_errors", "_warnings"})
    avisos = []
    if faltan:
        avisos.append(f"el contrato declara columnas que la carga no trae: {', '.join(faltan)}")
    if sobran:
        avisos.append(f"la carga trae columnas que el contrato no declara: {', '.join(sobran)}")
    return avisos


def escribir_tabla(df: Any, nombre: str, ejecucion: Ejecucion, modo: str = "append") -> str:
    """Escribe por nombre de tabla y graba el contrato en sus propiedades.

    Escribir por nombre y no por ruta es lo que permite que Unity Catalog
    registre el linaje de Bronze a Silver y a cuarentena hasta el nivel de
    columna, sin instrumentacion propia.

    El modo por defecto es `append` y no `overwrite`: Silver acumula cargas. Una
    version anterior de este modulo sobrescribia Silver en cada ejecucion, de modo
    que la segunda carga borraba la primera; el DAG corre a diario y el defecto
    habria vaciado el historico sin aviso.
    """
    if modo == "overwrite":
        raise ValueError(
            "escribir Silver en modo 'overwrite' destruye las cargas anteriores. "
            "Use 'append', o 'fusionar' si la carga puede repetirse."
        )
    df.write.mode(modo).saveAsTable(nombre)
    spark = df.sparkSession
    for clave, valor in ejecucion.propiedades_tabla.items():
        spark.sql(f"ALTER TABLE {nombre} SET TBLPROPERTIES ('{clave}' = '{_literal(valor)}')")
    return nombre


def fusionar(df: Any, nombre: str, ejecucion: Ejecucion, llaves: tuple[str, ...] = ()) -> str:
    """Escribe de forma idempotente: repetir una ejecucion no duplica filas.

    Un reproceso es normal -un reintento del orquestador, una carga que se vuelve
    a lanzar- y con `append` puro cada reintento duplicaba la cuarentena entera.
    """
    llaves = llaves or (ejecucion.clave, "dcgov_regla", "dcgov_ejecucion")
    spark = df.sparkSession
    if not spark.catalog.tableExists(nombre):
        return escribir_tabla(df, nombre, ejecucion)
    temporal = f"_dcgov_entrada_{abs(hash(ejecucion.id)) % 10**8}"
    df.createOrReplaceTempView(temporal)
    condicion = " AND ".join(f"d.{k} = o.{k}" for k in llaves if k in df.columns)
    spark.sql(f"MERGE INTO {nombre} d USING {temporal} o ON {condicion} WHEN NOT MATCHED THEN INSERT *")
    spark.catalog.dropTempView(temporal)
    for clave, valor in ejecucion.propiedades_tabla.items():
        spark.sql(f"ALTER TABLE {nombre} SET TBLPROPERTIES ('{clave}' = '{_literal(valor)}')")
    return nombre


CLAVE_ETIQUETA = "dcgov_reglas"
"""La clave de la etiqueta de columna en Unity Catalog.

Sin punto: las claves de etiqueta de Unity Catalog no admiten `.` ni varios
otros caracteres, de modo que la version anterior -`dcgov.reglas`- fallaba en el
primer `ALTER TABLE ... SET TAGS` contra un catalogo real. El defecto sobrevivio
porque las pruebas corren sobre Spark local, donde `SET TAGS` no se ejecuta."""

LIMITE_ETIQUETA = 256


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
        # `columns` en plural para las reglas entre campos, `column` en singular
        # para las de una sola: DQX usa las dos formas y antes solo se leia una.
        columnas = objetivo.get("columns") or ([objetivo["column"]] if objetivo.get("column") else [])
        for col in columnas or ([columna] if columna else []):
            por_columna.setdefault(col, []).append(regla["id"])
    etiquetadas = []
    for col, reglas in sorted(por_columna.items()):
        valor = ",".join(reglas)
        if len(valor) > LIMITE_ETIQUETA:  # el catalogo lo rechazaria entero
            valor = valor[: LIMITE_ETIQUETA - 1].rsplit(",", 1)[0] + ",…"
        spark.sql(
            f"ALTER TABLE {nombre} ALTER COLUMN {col} SET TAGS ('{CLAVE_ETIQUETA}' = '{_literal(valor)}')"
        )
        etiquetadas.append(col)
    return etiquetadas


def _literal(valor: str) -> str:
    """Escapa un valor para interpolarlo en SQL. Un apostrofo no rompe la carga."""
    return str(valor).replace("\\", "\\\\").replace("'", "\\'")
