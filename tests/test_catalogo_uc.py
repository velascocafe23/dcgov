"""La verificacion del reflejo en Unity Catalog, contra un catalogo simulado.

La verificacion real corre en el espacio de trabajo (`make verificar-catalogo`).
Aqui se prueba que lee lo que debe y que no da por bueno lo que no esta: un
catalogo simulado responde a las mismas consultas, primero completo y despues
con cada pieza rota por separado.
"""

from __future__ import annotations

import hashlib
import re
from pathlib import Path

import pytest

from dcgov.contrato import cargar
from dcgov.operacion import CLAVE_ETIQUETA, columnas_gobernadas, etiquetar_columnas
from dcgov.operacion.catalogo_uc import nombres, verificar_reflejo
from dcgov.operacion.pipeline import valor_etiqueta

RAIZ = Path(__file__).resolve().parents[1]
CONTRATO = RAIZ / "docs/resultados/sesion10/autoria/contrato_l4.yaml"
T = nombres("cat", "esq", "eevv_2023")


@pytest.fixture(scope="module")
def contrato() -> dict:
    return cargar(CONTRATO)


@pytest.fixture(scope="module")
def huella() -> str:
    return hashlib.sha256(CONTRATO.read_bytes()).hexdigest()


class _Resultado:
    def __init__(self, filas):
        self._filas = filas

    def collect(self):
        return self._filas


class _Catalogo:
    """Responde a las consultas de la verificacion como lo haria Unity Catalog."""

    def __init__(self, contrato, huella, *, sin=(), error_en=None):
        self.sin = set(sin)
        self.error_en = error_en
        props = {
            "dcgov.contrato.id": contrato["id"],
            "dcgov.contrato.version": contrato["version"],
            "dcgov.contrato.huella": huella,
            "dcgov.ejecucion": "eevv_2023-abc",
            "delta.minReaderVersion": "1",
        }
        self.propiedades = {T["silver"]: dict(props), T["cuarentena"]: dict(props)}
        self.etiquetas = {c: valor_etiqueta(r) for c, r in columnas_gobernadas(contrato).items()}
        self.aristas = [(T["bronze"], T["silver"]), (T["bronze"], T["cuarentena"])]
        self.columnas_con_linaje = list(columnas_gobernadas(contrato)) + ["row_id"]

    def sql(self, consulta: str):
        if self.error_en and self.error_en in consulta:
            raise PermissionError("User does not have SELECT on system.access")
        if consulta.startswith("SHOW TBLPROPERTIES"):
            tabla = consulta.split()[-1]
            props = dict(self.propiedades[tabla])
            if "huella" in self.sin and tabla == T["silver"]:
                props["dcgov.contrato.huella"] = "otra"
            return _Resultado([{"key": k, "value": v} for k, v in props.items()])
        if "information_schema.column_tags" in consulta:
            assert f"tag_name = '{CLAVE_ETIQUETA}'" in consulta
            etiquetas = dict(self.etiquetas)
            if "etiqueta" in self.sin:
                etiquetas.pop(sorted(etiquetas)[0])
            return _Resultado([{"column_name": c, "tag_value": v} for c, v in etiquetas.items()])
        if "system.access.table_lineage" in consulta:
            aristas = [a for a in self.aristas if not ("arista" in self.sin and a[1] == T["cuarentena"])]
            return _Resultado([{"origen": o, "destino": d} for o, d in aristas])
        if "system.access.column_lineage" in consulta:
            cols = [] if "linaje_col" in self.sin else self.columnas_con_linaje
            return _Resultado([{"columna": c} for c in cols])
        raise AssertionError(f"consulta inesperada: {consulta}")


def _verificar(spark, contrato, huella):
    return verificar_reflejo(
        spark, catalogo="cat", esquema="esq", fuente="eevv_2023", contrato=contrato, huella=huella
    )


def test_un_catalogo_completo_pasa_las_cinco_comprobaciones(contrato, huella):
    informe = _verificar(_Catalogo(contrato, huella), contrato, huella)
    assert informe["todo_ok"], informe
    assert set(informe["comprobaciones"]) == {
        "propiedades_silver",
        "propiedades_cuarentena",
        "etiquetas_de_columna",
        "linaje_de_tablas",
        "linaje_de_columnas",
    }
    etiquetas = informe["comprobaciones"]["etiquetas_de_columna"]
    assert etiquetas["esperadas"] == etiquetas["leidas"] == len(columnas_gobernadas(contrato)) > 10


@pytest.mark.parametrize(
    ("rota", "comprobacion"),
    [
        ("huella", "propiedades_silver"),
        ("etiqueta", "etiquetas_de_columna"),
        ("arista", "linaje_de_tablas"),
        ("linaje_col", "linaje_de_columnas"),
    ],
)
def test_cada_pieza_que_falta_se_detecta_y_solo_esa(contrato, huella, rota, comprobacion):
    informe = _verificar(_Catalogo(contrato, huella, sin=[rota]), contrato, huella)
    assert not informe["todo_ok"]
    fallidas = [n for n, c in informe["comprobaciones"].items() if not c["ok"]]
    assert fallidas == [comprobacion]


def test_un_permiso_que_falta_se_informa_sin_tumbar_las_demas(contrato, huella):
    informe = _verificar(
        _Catalogo(contrato, huella, error_en="system.access.table_lineage"), contrato, huella
    )
    linaje = informe["comprobaciones"]["linaje_de_tablas"]
    assert not linaje["ok"] and "PermissionError" in linaje["error"]
    assert informe["comprobaciones"]["propiedades_silver"]["ok"]
    assert informe["comprobaciones"]["etiquetas_de_columna"]["ok"]


def test_la_verificacion_espera_exactamente_lo_que_el_pipeline_etiqueta(contrato):
    """Una sola definicion: lo que `etiquetar_columnas` escribe es lo que se verifica."""

    class _Registro:
        def __init__(self):
            self.sentencias = []

        def sql(self, s):
            self.sentencias.append(s)

    reg = _Registro()
    escritas = etiquetar_columnas(reg, T["silver"], contrato)
    assert escritas == list(columnas_gobernadas(contrato))
    for col, sentencia in zip(escritas, reg.sentencias):
        assert re.search(rf"ALTER COLUMN {re.escape(col)} SET TAGS \('{CLAVE_ETIQUETA}' = ", sentencia)


class _ApiDeLinaje:
    """La API REST de linaje, como responde el espacio de trabajo."""

    def __init__(self, contrato, *, sin_cuarentena=False):
        self.gobernadas = set(columnas_gobernadas(contrato))
        self.sin_cuarentena = sin_cuarentena
        self.llamadas = []

    def __call__(self, ruta, parametros):
        self.llamadas.append((ruta, parametros))
        cat, esq, bronze = T["bronze"].split(".")
        if ruta.endswith("/table-lineage"):
            if self.sin_cuarentena and parametros["table_name"] == T["cuarentena"]:
                return {"upstreams": []}
            return {"upstreams": [{"tableInfo": {"name": bronze, "catalog_name": cat, "schema_name": esq}}]}
        if ruta.endswith("/column-lineage"):
            col = parametros["column_name"]
            ok = col in self.gobernadas
            cols = (
                [{"name": col, "catalog_name": cat, "schema_name": esq, "table_name": bronze}] if ok else []
            )
            return {"upstream_cols": cols}
        raise AssertionError(ruta)


def test_sin_permiso_en_system_access_el_linaje_se_lee_de_la_api(contrato, huella):
    catalogo = _Catalogo(contrato, huella, error_en="system.access")
    api = _ApiDeLinaje(contrato)
    informe = verificar_reflejo(
        catalogo, catalogo="cat", esquema="esq", fuente="eevv_2023", contrato=contrato, huella=huella, api=api
    )
    assert informe["todo_ok"], informe
    for nombre in ("linaje_de_tablas", "linaje_de_columnas"):
        c = informe["comprobaciones"][nombre]
        assert c["fuente"] == "API lineage-tracking" and "PermissionError" in c["sistema_no_disponible"]
    assert informe["comprobaciones"]["linaje_de_columnas"]["columnas_con_linaje"] == len(api.gobernadas)


def test_la_api_tambien_detecta_una_arista_que_falta(contrato, huella):
    catalogo = _Catalogo(contrato, huella, error_en="system.access")
    informe = verificar_reflejo(
        catalogo,
        catalogo="cat",
        esquema="esq",
        fuente="eevv_2023",
        contrato=contrato,
        huella=huella,
        api=_ApiDeLinaje(contrato, sin_cuarentena=True),
    )
    linaje = informe["comprobaciones"]["linaje_de_tablas"]
    assert not linaje["ok"] and linaje["faltan"] == [f"{T['bronze']} -> {T['cuarentena']}"]
