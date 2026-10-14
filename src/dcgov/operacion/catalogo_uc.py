"""Leer de vuelta lo que la operacion dejo en Unity Catalog.

El paso de Bronze a Silver escribe tres cosas en el catalogo (6.4.6, ADR-005):

- las propiedades de las tablas Silver y de cuarentena, que dicen bajo que
  contrato, version y huella se produjeron;
- una etiqueta `dcgov_reglas` en cada columna de Silver que el contrato gobierna,
  con las reglas que la miran;
- el linaje de Bronze a Silver y a la cuarentena, que Unity Catalog captura solo
  porque las tablas se leen y escriben por su nombre y no por su ruta.

Las pruebas corren sobre Spark local, donde nada de eso existe: `SET TAGS` no se
ejecuta y no hay tablas de sistema. Por eso el informe lo declaraba codificado y
sin verificar. Esto lo verifica contra un catalogo real, despues de una carga, y
devuelve un informe que se puede versionar:

    from dcgov.operacion.catalogo_uc import verificar_reflejo
    informe = verificar_reflejo(spark, catalogo="az_dbk_sva", esquema="dcgov",
                                fuente="eevv_2023", contrato=contrato, huella=huella)

Cada comprobacion es independiente y una que no se puede hacer (por ejemplo, las
tablas de sistema sin permiso de lectura) se informa con su error en vez de
tumbar a las demas: un permiso que falta no es lo mismo que un reflejo que falta.
"""

from __future__ import annotations

import datetime as dt
from typing import Any

from .pipeline import CLAVE_ETIQUETA, columnas_gobernadas, valor_etiqueta

PROPIEDADES = ("dcgov.contrato.id", "dcgov.contrato.version", "dcgov.contrato.huella", "dcgov.ejecucion")


def nombres(catalogo: str, esquema: str, fuente: str) -> dict[str, str]:
    """Los nombres de tres niveles que usa el cuaderno del pipeline."""
    base = f"{catalogo}.{esquema}.{fuente}"
    return {"bronze": f"{base}_bronze", "silver": f"{base}_silver", "cuarentena": f"{base}_cuarentena"}


def _filas(spark: Any, sql: str) -> list[Any]:
    return list(spark.sql(sql).collect())


def _campo(fila: Any, nombre: str, posicion: int) -> Any:
    try:
        return fila[nombre]
    except (KeyError, TypeError, IndexError, ValueError):
        return fila[posicion]


def comprobar_propiedades(spark: Any, tabla: str, contrato: dict, huella: str) -> dict:
    """Las cuatro propiedades dcgov.* de la tabla, y si nombran este contrato."""
    leidas = {
        str(_campo(f, "key", 0)): str(_campo(f, "value", 1))
        for f in _filas(spark, f"SHOW TBLPROPERTIES {tabla}")
    }
    propias = {k: leidas.get(k) for k in PROPIEDADES}
    faltan = [k for k, v in propias.items() if v is None]
    esperado = {
        "dcgov.contrato.id": str(contrato["id"]),
        "dcgov.contrato.version": str(contrato["version"]),
        "dcgov.contrato.huella": huella,
    }
    distintas = {
        k: {"leido": propias[k], "esperado": v} for k, v in esperado.items() if propias[k] not in (None, v)
    }
    return {
        "ok": not faltan and not distintas,
        "propiedades": propias,
        "faltan": faltan,
        "distintas": distintas,
    }


def comprobar_etiquetas(spark: Any, catalogo: str, esquema: str, tabla: str, contrato: dict) -> dict:
    """Las etiquetas dcgov_reglas de las columnas de Silver frente a lo que el contrato gobierna."""
    nombre_tabla = tabla.rsplit(".", 1)[-1]
    filas = _filas(
        spark,
        f"SELECT column_name, tag_value FROM {catalogo}.information_schema.column_tags "
        f"WHERE schema_name = '{esquema}' AND table_name = '{nombre_tabla}' "
        f"AND tag_name = '{CLAVE_ETIQUETA}'",
    )
    leidas = {str(_campo(f, "column_name", 0)).lower(): str(_campo(f, "tag_value", 1)) for f in filas}
    esperadas = {col.lower(): valor_etiqueta(reglas) for col, reglas in columnas_gobernadas(contrato).items()}
    faltan = sorted(set(esperadas) - set(leidas))
    sobran = sorted(set(leidas) - set(esperadas))
    distintas = sorted(c for c in set(esperadas) & set(leidas) if esperadas[c] != leidas[c])
    return {
        "ok": not faltan and not distintas,
        "esperadas": len(esperadas),
        "leidas": len(leidas),
        "faltan": faltan,
        "sobran": sobran,
        "distintas": distintas,
    }


API_LINAJE_TABLAS = "/api/2.0/lineage-tracking/table-lineage"
API_LINAJE_COLUMNAS = "/api/2.0/lineage-tracking/column-lineage"


def _aristas_sistema(spark: Any, t: dict[str, str]) -> set[tuple[str, str]]:
    destinos = (t["silver"].lower(), t["cuarentena"].lower())
    filas = _filas(
        spark,
        "SELECT DISTINCT lower(source_table_full_name) AS origen, lower(target_table_full_name) AS destino "
        "FROM system.access.table_lineage "
        f"WHERE lower(target_table_full_name) IN ('{destinos[0]}', '{destinos[1]}') "
        "AND source_table_full_name IS NOT NULL",
    )
    return {(str(_campo(f, "origen", 0)), str(_campo(f, "destino", 1))) for f in filas}


def _aristas_api(api: Any, t: dict[str, str]) -> set[tuple[str, str]]:
    aristas = set()
    for destino in (t["silver"], t["cuarentena"]):
        respuesta = api(API_LINAJE_TABLAS, {"table_name": destino, "include_entity_lineage": "false"}) or {}
        for arriba in respuesta.get("upstreams") or []:
            info = arriba.get("tableInfo") or {}
            if info.get("name"):
                origen = f"{info.get('catalog_name')}.{info.get('schema_name')}.{info['name']}".lower()
                aristas.add((origen, destino.lower()))
    return aristas


def _columnas_sistema(spark: Any, t: dict[str, str], gobernadas: set[str]) -> set[str]:
    filas = _filas(
        spark,
        "SELECT DISTINCT lower(target_column_name) AS columna FROM system.access.column_lineage "
        f"WHERE lower(target_table_full_name) = '{t['silver'].lower()}' "
        f"AND lower(source_table_full_name) = '{t['bronze'].lower()}'",
    )
    return {str(_campo(f, "columna", 0)) for f in filas}


def _columnas_api(api: Any, t: dict[str, str], gobernadas: set[str]) -> set[str]:
    bronze = t["bronze"].lower()
    con_linaje = set()
    for columna in sorted(gobernadas):
        respuesta = api(API_LINAJE_COLUMNAS, {"table_name": t["silver"], "column_name": columna}) or {}
        for arriba in respuesta.get("upstream_cols") or []:
            origen = f"{arriba.get('catalog_name')}.{arriba.get('schema_name')}.{arriba.get('table_name')}"
            if origen.lower() == bronze:
                con_linaje.add(columna)
    return con_linaje


def _con_respaldo(sistema, respaldo, api: Any) -> tuple[Any, dict]:
    """Primero las tablas de sistema; si no se pueden leer y hay API, la API de linaje.

    Las tablas de sistema piden permiso sobre system.access, que un usuario sin
    privilegios de administrador del metastore no suele tener; la API de linaje
    solo pide permiso sobre las tablas consultadas. Se informa de cual salio.
    """
    try:
        return sistema(), {"fuente": "system.access"}
    except Exception as e:  # noqa: BLE001
        if api is None:
            raise
        return respaldo(), {
            "fuente": "API lineage-tracking",
            "sistema_no_disponible": f"{type(e).__name__}: {str(e)[:160]}",
        }


def comprobar_linaje_tablas(spark: Any, t: dict[str, str], api: Any = None) -> dict:
    """Las aristas Bronze -> Silver y Bronze -> cuarentena del linaje de Unity Catalog."""
    aristas, origen = _con_respaldo(lambda: _aristas_sistema(spark, t), lambda: _aristas_api(api, t), api)
    necesarias = [(t["bronze"].lower(), d.lower()) for d in (t["silver"], t["cuarentena"])]
    faltan = [f"{o} -> {d}" for o, d in necesarias if (o, d) not in aristas]
    return {
        "ok": not faltan,
        **origen,
        "aristas": [f"{o} -> {d}" for o, d in sorted(aristas)],
        "faltan": faltan,
    }


def comprobar_linaje_columnas(spark: Any, t: dict[str, str], contrato: dict, api: Any = None) -> dict:
    """Las columnas gobernadas de Silver con linaje desde Bronze."""
    gobernadas = {c.lower() for c in columnas_gobernadas(contrato)}
    con_linaje, origen = _con_respaldo(
        lambda: _columnas_sistema(spark, t, gobernadas), lambda: _columnas_api(api, t, gobernadas), api
    )
    sin_linaje = sorted(gobernadas - con_linaje)
    return {
        "ok": bool(con_linaje) and not sin_linaje,
        **origen,
        "columnas_con_linaje": len(con_linaje),
        "gobernadas": len(gobernadas),
        "gobernadas_sin_linaje": sin_linaje,
    }


def verificar_reflejo(
    spark: Any, *, catalogo: str, esquema: str, fuente: str, contrato: dict, huella: str, api: Any = None
) -> dict:
    """El informe completo: cada comprobacion con su resultado o con su error.

    `api(ruta, parametros) -> dict` hace un GET a la API REST del espacio de trabajo;
    con ella el linaje se lee aunque las tablas de sistema no esten disponibles.
    """
    t = nombres(catalogo, esquema, fuente)
    pasos = {
        "propiedades_silver": lambda: comprobar_propiedades(spark, t["silver"], contrato, huella),
        "propiedades_cuarentena": lambda: comprobar_propiedades(spark, t["cuarentena"], contrato, huella),
        "etiquetas_de_columna": lambda: comprobar_etiquetas(spark, catalogo, esquema, t["silver"], contrato),
        "linaje_de_tablas": lambda: comprobar_linaje_tablas(spark, t, api),
        "linaje_de_columnas": lambda: comprobar_linaje_columnas(spark, t, contrato, api),
    }
    comprobaciones: dict[str, dict] = {}
    for nombre, paso in pasos.items():
        try:
            comprobaciones[nombre] = paso()
        except Exception as e:  # noqa: BLE001 - un permiso que falta se informa, no tumba el resto
            comprobaciones[nombre] = {"ok": False, "error": f"{type(e).__name__}: {str(e)[:300]}"}
    return {
        "momento": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
        "tablas": t,
        "contrato": {"id": contrato["id"], "version": contrato["version"], "huella": huella},
        "comprobaciones": comprobaciones,
        "todo_ok": all(c.get("ok") for c in comprobaciones.values()),
    }
