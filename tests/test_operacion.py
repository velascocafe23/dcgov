"""El paso de Bronze a Silver, con Spark y DQX reales.

Son las pruebas mas caras de la suite y las unicas que levantan Spark, por eso
van marcadas: `pytest -m "not spark"` las salta. Valen lo que cuestan, porque el
enrutamiento y la cuarentena solo se pueden dar por buenos viendo a DQX aplicar
un contrato de verdad sobre filas de verdad.
"""

from pathlib import Path

import pytest

from dcgov.contrato import cargar, enriquecer, reglas_dqx
from dcgov.operacion import COLUMNAS_INCUMPLIMIENTO, Ejecucion, detalle_por_regla, metricas, separar

pytestmark = pytest.mark.spark

RAIZ = Path(__file__).resolve().parents[1]
CONTRATO = RAIZ / "contratos/eevv_2023/ejemplo_lenguaje.odcs.yaml"


@pytest.fixture(scope="module")
def spark():
    pyspark = pytest.importorskip("pyspark")
    sesion = (
        pyspark.sql.SparkSession.builder.master("local[1]")
        .appName("dcgov-pruebas")
        .config("spark.ui.enabled", "false")
        .config("spark.sql.shuffle.partitions", "1")
        .getOrCreate()
    )
    yield sesion
    sesion.stop()


@pytest.fixture(scope="module")
def contrato():
    return cargar(CONTRATO)


@pytest.fixture
def ejecucion():
    return Ejecucion(
        fuente="eevv_2023",
        contrato_id="urn-dcgov-eevv-nacimientos-2023-ejemplo",
        contrato_version="0.1.0",
        contrato_huella="a" * 64,
        id="eevv_2023-prueba",
    )


@pytest.fixture
def carga(spark):
    """Cinco filas: tres conformes y dos que incumplen una regla del contrato.

    La fila 4 viola la regla del parto (cesarea + partera + domicilio) y la 5 el
    dominio del mes, de modo que la cuarentena debe recibir dos filas distintas
    por dos reglas distintas.
    """
    columnas = "row_id string, tipo_parto string, aten_par string, sit_parto string, mes string"
    return spark.createDataFrame(
        [
            ("1", "1", "1", "1", "3"),
            ("2", "2", "1", "1", "7"),
            ("3", "1", "5", "2", "12"),
            ("4", "2", "5", "2", "6"),
            ("5", "1", "1", "1", "77"),
        ],
        columnas,
    )


@pytest.fixture
def resultado(spark, carga, contrato):
    """La carga pasada por DQX con las reglas del contrato, ya enriquecidas."""
    from unittest.mock import MagicMock

    from databricks.labs.dqx.engine import DQEngine

    reglas = [r for r in enriquecer(reglas_dqx(contrato), contrato) if r["name"] != "dcgov_r002"]
    return DQEngine(workspace_client=MagicMock(), spark=spark).apply_checks_by_metadata(carga, reglas)


def test_el_enrutamiento_separa_por_criticidad(resultado, ejecucion):
    conformes, cuarentena = separar(resultado, ejecucion)
    assert sorted(f.row_id for f in conformes.collect()) == ["1", "2", "3"]
    assert sorted({f.row_id for f in cuarentena.collect()}) == ["4", "5"]
    assert "_errors" not in conformes.columns


def test_cada_fila_desviada_remite_a_su_regla_y_a_su_fuente(resultado, ejecucion):
    """Lo que distingue a esta cuarentena: la fila lleva su regla y su documento."""
    _, cuarentena = separar(resultado, ejecucion)
    por_fila = {f.row_id: f for f in cuarentena.collect()}

    parto = por_fila["4"]
    assert parto.dcgov_regla == "dcgov_r001"
    assert parto.dcgov_localizadores == "V1794,V1790,V1783"
    assert set(parto.dcgov_columnas.split(",")) == {"tipo_parto", "aten_par", "sit_parto"}
    assert por_fila["5"].dcgov_regla == "dcgov_r003"
    assert all(
        f.dcgov_version_contrato == "0.1.0" and f.dcgov_ejecucion == "eevv_2023-prueba"
        for f in por_fila.values()
    )


def test_la_cuarentena_conserva_el_esquema_de_la_fuente(carga, resultado, ejecucion):
    """Una tabla por fuente: las columnas originales siguen ahi, legibles."""
    _, cuarentena = separar(resultado, ejecucion)
    assert cuarentena.columns == [*carga.columns, *COLUMNAS_INCUMPLIMIENTO]
    assert por_valor(cuarentena, "4", "tipo_parto") == "2"


def por_valor(df, row_id, columna):
    return df.filter(df.row_id == row_id).select(columna).first()[0]


def test_las_metricas_miden_la_ejecucion(resultado, ejecucion):
    conformes, cuarentena = separar(resultado, ejecucion)
    m = metricas(resultado, conformes, cuarentena, ejecucion)
    assert (m["filas_entrada"], m["filas_conformes"], m["filas_cuarentena"]) == (5, 3, 2)
    assert m["tasa_cuarentena"] == 0.4
    assert m["contrato_version"] == "0.1.0"
    assert m["filas_con_advertencia"] == 0  # las advertencias se cuentan aunque no desvien


def test_el_detalle_por_regla_lleva_la_version_del_contrato(resultado, ejecucion):
    """Sin esa dimension, un cambio en los datos y uno en las reglas se confunden."""
    _, cuarentena = separar(resultado, ejecucion)
    filas = {f.dcgov_regla: f for f in detalle_por_regla(cuarentena, ejecucion).collect()}
    assert filas["dcgov_r001"].filas == 1 and filas["dcgov_r003"].filas == 1
    assert all(f.contrato_version == "0.1.0" for f in filas.values())


def test_una_carga_sin_incumplimientos_no_abre_cuarentena(spark, contrato, ejecucion):
    from unittest.mock import MagicMock

    from databricks.labs.dqx.engine import DQEngine

    limpia = spark.createDataFrame(
        [("1", "1", "1", "1", "3")],
        "row_id string, tipo_parto string, aten_par string, sit_parto string, mes string",
    )
    reglas = [r for r in enriquecer(reglas_dqx(contrato), contrato) if r["name"] != "dcgov_r002"]
    res = DQEngine(workspace_client=MagicMock(), spark=spark).apply_checks_by_metadata(limpia, reglas)
    conformes, cuarentena = separar(res, ejecucion)
    assert conformes.count() == 1 and cuarentena.count() == 0


def test_la_ejecucion_fija_el_contrato_para_toda_la_carga():
    """La version se resuelve al inicio: una carga no se valida con dos versiones."""
    e = Ejecucion(fuente="eevv_2023", contrato_id="urn-x", contrato_version="1.2.0", contrato_huella="b" * 64)
    assert e.id.startswith("eevv_2023-") and len(e.id) > len("eevv_2023-")
    assert e.propiedades_tabla["dcgov.contrato.version"] == "1.2.0"
    assert e.propiedades_tabla["dcgov.ejecucion"] == e.id
