"""El DAG de Airflow, ejecutado de punta a punta con Airflow real y Databricks simulado.

Airflow es el de verdad (`dag.test()` corre las cuatro tareas en orden, con sus
XCom y sus plantillas); lo que se simula es el espacio de trabajo: el SDK de
Databricks responde con un Volume que tiene una carga y el contrato, y el
operador que lanza el job registra con que parametros lo habria lanzado.

Lo que se prueba es lo que el capitulo 6 y ADR-005 afirman del orquestador:

- el DAG carga sin errores y tiene las cuatro tareas en su orden;
- el contrato se valida antes de tocar los datos, y uno invalido detiene el DAG
  sin lanzar el job;
- la version y la huella del contrato validado viajan al job, de modo que una
  carga no se valida con dos versiones distintas;
- sin carga nueva, el DAG no sigue;
- la tasa de cuarentena se lee de la tabla de metricas y alerta sobre el umbral.

Corre solo donde Airflow esta instalado (el trabajo `orquestacion` de la
integracion continua); en los demas se salta.
"""

from __future__ import annotations

import hashlib
import io
import os
import tempfile
from pathlib import Path

import pytest
import yaml

RAIZ = Path(__file__).resolve().parents[1]
CONTRATO = RAIZ / "docs/resultados/sesion10/autoria/contrato_l4.yaml"

_HOME = tempfile.mkdtemp(prefix="airflow-dcgov-")
os.environ.setdefault("AIRFLOW_HOME", _HOME)
os.environ.setdefault("AIRFLOW__CORE__LOAD_EXAMPLES", "False")
os.environ.setdefault("AIRFLOW__CORE__UNIT_TEST_MODE", "True")
os.environ.setdefault("AIRFLOW__DATABASE__SQL_ALCHEMY_CONN", f"sqlite:///{_HOME}/airflow.db")
os.environ["DCGOV_WAREHOUSE_ID"] = "almacen-de-prueba"
os.environ["DCGOV_JOB_PIPELINE"] = "4242"

airflow = pytest.importorskip("airflow")
pytestmark = pytest.mark.airflow

import pendulum  # noqa: E402
from airflow.models import DagBag  # noqa: E402
from airflow.providers.databricks.operators.databricks import DatabricksRunNowOperator  # noqa: E402
from airflow.utils.state import DagRunState, TaskInstanceState  # noqa: E402

DAG_ID = "dcgov_eevv_2023"
TAREAS = ("detectar_carga", "validar_contrato", "validar_y_enrutar", "publicar_metricas")


@pytest.fixture(scope="module", autouse=True)
def base_de_datos():
    from airflow.utils import db

    db.resetdb()
    yield


@pytest.fixture(scope="module")
def dag():
    bolsa = DagBag(dag_folder=str(RAIZ / "orquestacion/dags"), include_examples=False)
    assert not bolsa.import_errors, bolsa.import_errors
    return bolsa.get_dag(DAG_ID)


class _Fichero:
    def __init__(self, path, is_directory=False):
        self.path = path
        self.is_directory = is_directory


class _Espacio:
    """Lo que el DAG ve del espacio de trabajo a traves de `databricks.sdk`."""

    def __init__(self, contrato: bytes, cargas=("corrupto.parquet",), tasa=0.0437):
        espacio = self

        class _Files:
            def list_directory_contents(self, ruta):
                return [_Fichero(f"{ruta}/{c}") for c in cargas] + [_Fichero(f"{ruta}/recensos", True)]

            def download(self, ruta):
                espacio.descargados.append(ruta)
                return type("Descarga", (), {"contents": io.BytesIO(contrato)})()

        class _Sentencias:
            def execute_statement(self, statement, warehouse_id, parameters):
                espacio.consultas.append((statement, warehouse_id, parameters))
                datos = [[str(tasa), "2191", "50101"]]
                return type("R", (), {"result": type("D", (), {"data_array": datos})()})()

        self.files = _Files()
        self.statement_execution = _Sentencias()
        self.descargados: list[str] = []
        self.consultas: list = []

    def __call__(self, *a, **k):  # WorkspaceClient() devuelve este mismo espacio
        return self


@pytest.fixture
def lanzados(monkeypatch):
    """El operador del job registra los parametros con que lo habria lanzado."""
    registro: list[dict] = []

    def ejecutar(self, context):
        registro.append(dict(self.json))
        return 987654

    monkeypatch.setattr(DatabricksRunNowOperator, "execute", ejecutar)
    return registro


def _correr(dag, monkeypatch, espacio, hora):
    import databricks.sdk

    monkeypatch.setattr(databricks.sdk, "WorkspaceClient", espacio)
    corrida = dag.test(execution_date=pendulum.datetime(2026, 10, 14, hora, tz="UTC"))
    estados = {ti.task_id: ti.state for ti in corrida.get_task_instances()}
    return corrida, estados


def test_el_dag_carga_y_tiene_las_cuatro_tareas_en_orden(dag):
    assert set(dag.task_ids) == set(TAREAS)
    for antes, despues in zip(TAREAS, TAREAS[1:]):
        assert despues in dag.get_task(antes).downstream_task_ids
    # la version del contrato llega a la publicacion por XCom, no releyendo el YAML
    assert "publicar_metricas" in dag.get_task("validar_contrato").downstream_task_ids


def test_una_corrida_completa_fija_el_contrato_y_lo_lleva_al_job(dag, monkeypatch, lanzados):
    datos = CONTRATO.read_bytes()
    espacio = _Espacio(datos)
    corrida, estados = _correr(dag, monkeypatch, espacio, 1)

    assert corrida.state == DagRunState.SUCCESS, estados
    assert all(e == TaskInstanceState.SUCCESS for e in estados.values()), estados
    # el contrato se leyo del Volume a traves del SDK, no del disco del worker
    assert espacio.descargados and espacio.descargados[0].endswith("/contrato_l4.yaml")

    contrato = yaml.safe_load(datos)
    (lanzado,) = lanzados
    parametros = lanzado["notebook_params"]
    assert lanzado["job_id"] == "4242"
    assert parametros["contrato_version"] == str(contrato["version"])
    assert parametros["contrato_huella"] == hashlib.sha256(datos).hexdigest()

    ti = next(t for t in corrida.get_task_instances() if t.task_id == "publicar_metricas")
    resumen = ti.xcom_pull(task_ids="publicar_metricas")
    assert resumen == {"contrato": contrato["version"], "tasa_cuarentena": 0.0437, "alerta": False}
    (consulta, almacen, _), *_ = espacio.consultas
    assert "az_dbk_sva.dcgov.validaciones" in consulta and almacen == "almacen-de-prueba"


def test_un_contrato_invalido_detiene_el_dag_antes_de_tocar_los_datos(dag, monkeypatch, lanzados):
    contrato = yaml.safe_load(CONTRATO.read_bytes())
    # una regla sin procedencia: el perfil la rechaza
    regla = contrato["schema"][0]["quality"][0]
    regla.pop("authoritativeDefinitions", None)
    corrida, estados = _correr(dag, monkeypatch, _Espacio(yaml.safe_dump(contrato).encode()), 2)

    assert corrida.state == DagRunState.FAILED
    assert estados["validar_contrato"] == TaskInstanceState.FAILED
    assert estados["validar_y_enrutar"] == TaskInstanceState.UPSTREAM_FAILED
    assert not lanzados  # el job no se lanzo


def test_sin_carga_nueva_el_dag_no_sigue(dag, monkeypatch, lanzados):
    corrida, estados = _correr(dag, monkeypatch, _Espacio(CONTRATO.read_bytes(), cargas=()), 3)
    assert corrida.state == DagRunState.FAILED
    assert estados["detectar_carga"] == TaskInstanceState.FAILED
    assert not lanzados


def test_una_tasa_sobre_el_umbral_alerta_sin_detener(dag, monkeypatch, lanzados):
    corrida, _ = _correr(dag, monkeypatch, _Espacio(CONTRATO.read_bytes(), tasa=0.08), 4)
    assert corrida.state == DagRunState.SUCCESS
    ti = next(t for t in corrida.get_task_instances() if t.task_id == "publicar_metricas")
    assert ti.xcom_pull(task_ids="publicar_metricas")["alerta"] is True
