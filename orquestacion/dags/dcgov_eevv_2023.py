"""DAG de Airflow: un DAG por fuente, cuatro tareas (ADR-005).

    detectar carga ─> validar contrato ─> ejecutar en Databricks ─> publicar metricas

La validacion del contrato va **antes** de tocar los datos y detiene el DAG si
falla: un contrato con una regla sin procedencia no puede gobernar una carga. La
version del contrato queda fijada al inicio de la ejecucion, de modo que una
carga nunca se valida con dos versiones distintas.

El DAG no transforma datos: invoca el trabajo de Databricks que lo hace. Asi la
unidad de ejecucion sigue siendo el Lakehouse y Airflow solo decide cuando y en
que orden, que es la division de responsabilidades que fija el capitulo 6.
"""

from __future__ import annotations

import os

import pendulum
from airflow.decorators import dag, task
from airflow.exceptions import AirflowFailException
from airflow.providers.databricks.operators.databricks import DatabricksRunNowOperator

FUENTE = os.environ.get("DCGOV_FUENTE", "eevv_2023")
CATALOGO = os.environ.get("DCGOV_CATALOGO", "az_dbk_sva")
ESQUEMA = os.environ.get("DCGOV_ESQUEMA", "dcgov")
VOLUMEN = os.environ.get("DCGOV_VOLUMEN", f"/Volumes/{CATALOGO}/{ESQUEMA}/eevv")
CONTRATO = f"{VOLUMEN}/contrato_l4.yaml"
CONEXION = os.environ.get("DCGOV_CONEXION_DATABRICKS", "databricks_default")
JOB_PIPELINE = os.environ.get("DCGOV_JOB_PIPELINE", "")
UMBRAL_ALERTA = float(os.environ.get("DCGOV_UMBRAL_CUARENTENA", "0.05"))
NOMBRE_JOB = "[dcgov] Pipeline Bronze-Silver con validacion por contrato (sesion 7)"


@dag(
    dag_id=f"dcgov_{FUENTE}",
    description=f"Validacion Bronze-Silver de {FUENTE} contra su contrato de datos",
    schedule="@daily",
    start_date=pendulum.datetime(2026, 1, 1, tz="America/Bogota"),
    catchup=False,
    max_active_runs=1,
    tags=["dcgov", "calidad", FUENTE],
)
def pipeline_dcgov():
    @task
    def detectar_carga() -> str:
        """Hay una carga nueva en Bronze? Sin ella el DAG no sigue.

        Se pregunta al Volume a traves del SDK y no al sistema de ficheros del
        worker: los Volumes de Unity Catalog no estan montados donde corre
        Airflow, de modo que la comprobacion local fallaba siempre fuera de
        Databricks (hallazgo T-16 de la ronda 1 del comite).
        """
        from databricks.sdk import WorkspaceClient

        ws = WorkspaceClient()
        entradas = [
            f.path
            for f in ws.files.list_directory_contents(VOLUMEN)
            if f.path.endswith(".parquet") and not f.is_directory
        ]
        if not entradas:
            raise AirflowFailException(f"no hay carga nueva en {VOLUMEN}")
        return sorted(entradas)[-1]

    @task
    def validar_contrato() -> dict:
        """El contrato vigente, validado contra ODCS y el perfil de procedencia.

        Si no es valido, el DAG se detiene aqui y los datos no se tocan. Devuelve
        la version y la huella, que fijan el contrato para toda la ejecucion.

        El contrato se descarga del Volume con el SDK, como la carga en
        `detectar_carga`: la version anterior lo abria con `open()` sobre la ruta
        /Volumes/..., que no existe en el worker de Airflow, y la tarea fallaba
        siempre fuera de Databricks. La prueba de integracion del DAG lo encontro.
        La huella se calcula sobre los mismos bytes que se validan.
        """
        import hashlib
        import tempfile

        from databricks.sdk import WorkspaceClient

        from dcgov.contrato import cargar, validar

        datos = WorkspaceClient().files.download(CONTRATO).contents.read()
        with tempfile.NamedTemporaryFile(suffix=".yaml", delete=False) as copia:
            copia.write(datos)
        contrato = cargar(copia.name)
        defectos = validar(contrato)
        if defectos:
            raise AirflowFailException(
                f"el contrato {CONTRATO} tiene {len(defectos)} defectos: " + "; ".join(defectos[:5])
            )
        huella = hashlib.sha256(datos).hexdigest()
        return {"id": contrato["id"], "version": contrato["version"], "huella": huella}

    validado = validar_contrato()

    ejecutar = DatabricksRunNowOperator(
        task_id="validar_y_enrutar",
        databricks_conn_id=CONEXION,
        job_id=JOB_PIPELINE or None,
        job_name=None if JOB_PIPELINE else NOMBRE_JOB,
        notebook_params={
            "fuente": FUENTE,
            "contrato": CONTRATO,
            "catalogo": CATALOGO,
            "esquema": ESQUEMA,
            # El pin del contrato viaja al job: sin estos dos, el notebook
            # re-leia el YAML y cualquiera con escritura en el Volume podia
            # cambiarlo entre la validacion y la carga (T-04).
            "contrato_version": "{{ ti.xcom_pull(task_ids='validar_contrato')['version'] }}",
            "contrato_huella": "{{ ti.xcom_pull(task_ids='validar_contrato')['huella'] }}",
        },
    )

    @task
    def publicar_metricas(contrato: dict) -> dict:
        """Publica el resumen y alerta si la tasa de cuarentena supera el umbral.

        La alerta no detiene nada: senala que la fuente cambio o que el contrato
        quedo desactualizado, y abre el paso siguiente del ciclo de vida.
        """
        from databricks.sdk import WorkspaceClient

        ws = WorkspaceClient()
        # Tres niveles: con Unity Catalog, un nombre de dos niveles resuelve
        # contra el catalogo por defecto del warehouse, que no tiene por que ser
        # este. La tarea leia otra tabla o ninguna (T-12).
        consulta = (
            "SELECT tasa_cuarentena, filas_cuarentena, filas_entrada "
            f"FROM {CATALOGO}.{ESQUEMA}.validaciones WHERE fuente = :fuente "
            "ORDER BY momento DESC LIMIT 1"
        )
        filas = ws.statement_execution.execute_statement(
            statement=consulta,
            warehouse_id=os.environ["DCGOV_WAREHOUSE_ID"],
            parameters=[{"name": "fuente", "value": FUENTE}],
        ).result.data_array
        if not filas:
            raise AirflowFailException("la ejecucion no dejo metricas")
        tasa = float(filas[0][0])
        resumen = {"contrato": contrato["version"], "tasa_cuarentena": tasa, "alerta": tasa > UMBRAL_ALERTA}
        if resumen["alerta"]:
            print(f"ALERTA · {FUENTE}: {tasa:.2%} de la carga fue a cuarentena (umbral {UMBRAL_ALERTA:.0%})")
        return resumen

    detectar_carga() >> validado >> ejecutar >> publicar_metricas(validado)


dcgov_dag = pipeline_dcgov()
