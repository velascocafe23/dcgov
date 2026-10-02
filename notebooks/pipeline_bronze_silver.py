# Databricks notebook source
# MAGIC %md
# MAGIC # Pipeline Bronze → Silver con validacion por contrato
# MAGIC
# MAGIC La operacion del framework (capitulo 6, ADR-005). Una carga llega a Bronze tal
# MAGIC como la entrega la fuente; antes de pasar a Silver se valida contra el contrato
# MAGIC vigente y se separa en dos caminos:
# MAGIC
# MAGIC - las filas conformes continuan a **Silver**;
# MAGIC - las no conformes se desvian a la **cuarentena de esa fuente**, con la regla
# MAGIC   que incumplieron y el documento que la sustenta.
# MAGIC
# MAGIC Todas las tablas se leen y escriben **por su nombre en el catalogo**, nunca por
# MAGIC la ruta de sus archivos: Unity Catalog no captura el linaje de columnas cuando
# MAGIC la fuente o el destino se referencian por ruta.

# COMMAND ----------

# MAGIC %pip install -q "databricks-labs-dqx[datacontract]>=0.16" jsonschema
# MAGIC %restart_python

# COMMAND ----------

import os
import sys

sys.path.insert(0, os.path.abspath("../src"))

dbutils.widgets.text("catalogo", "az_dbk_sva")
dbutils.widgets.text("esquema", "dcgov")
dbutils.widgets.text("fuente", "eevv_2023")
dbutils.widgets.text("contrato", "/Volumes/az_dbk_sva/dcgov/eevv/contrato_l4.yaml")
dbutils.widgets.text("origen", "")  # parquet a cargar en Bronze; vacio = Bronze ya existe

CAT = dbutils.widgets.get("catalogo")
ESQ = dbutils.widgets.get("esquema")
FUENTE = dbutils.widgets.get("fuente")
CONTRATO = dbutils.widgets.get("contrato")
ORIGEN = dbutils.widgets.get("origen")

BRONZE = f"{CAT}.{ESQ}.{FUENTE}_bronze"
SILVER = f"{CAT}.{ESQ}.{FUENTE}_silver"
CUARENTENA = f"{CAT}.{ESQ}.{FUENTE}_cuarentena"
METRICAS = f"{CAT}.{ESQ}.validaciones"
DETALLE = f"{CAT}.{ESQ}.incumplimientos"

spark.sql(f"CREATE SCHEMA IF NOT EXISTS {CAT}.{ESQ}")

# COMMAND ----------

# MAGIC %md
# MAGIC ## 1 · El contrato manda, y se valida antes de usarlo
# MAGIC
# MAGIC Si el contrato no es valido, la carga se detiene: un contrato con una regla sin
# MAGIC procedencia no puede gobernar datos.

# COMMAND ----------

import hashlib

from dcgov.contrato import cargar, enriquecer, reglas_dqx, validar

contrato = cargar(CONTRATO)
defectos = validar(contrato)
if defectos:
    for d in defectos:
        print(" ", d)
    raise ValueError(f"el contrato {CONTRATO} tiene {len(defectos)} defectos; la carga se detiene")

with open(CONTRATO, "rb") as f:
    huella = hashlib.sha256(f.read()).hexdigest()
print(f"contrato {contrato['id']} v{contrato['version']} · huella {huella[:16]} · valido")

# COMMAND ----------

# MAGIC %md
# MAGIC ## 2 · Bronze: los datos tal como llegan

# COMMAND ----------

if ORIGEN:
    spark.read.parquet(ORIGEN).write.mode("overwrite").saveAsTable(BRONZE)
bronze = spark.table(BRONZE)
print(f"{BRONZE}: {bronze.count():,} filas x {len(bronze.columns)} columnas")

# COMMAND ----------

# MAGIC %md
# MAGIC ## 3 · DQX compila el contrato y dcgov le devuelve la procedencia
# MAGIC
# MAGIC El generador nativo conserva el contrato de origen pero no sus
# MAGIC `customProperties`; `enriquecer` reincorpora el identificador de cada regla y
# MAGIC sus localizadores a los metadatos que DQX propaga a cada fila marcada.

# COMMAND ----------

from databricks.labs.dqx.engine import DQEngine
from databricks.labs.dqx.profiler.generator import DQGenerator
from databricks.sdk import WorkspaceClient

ws = WorkspaceClient()
compiladas = DQGenerator(workspace_client=ws, spark=spark).generate_rules_from_contract(
    contract_file=CONTRATO, generate_predefined_rules=True, process_text_rules=False,
    generate_schema_validation=False,
)
reglas = enriquecer([r for r in compiladas if r["name"] in {x["name"] for x in reglas_dqx(contrato)}], contrato)
print(f"{len(reglas)} reglas con procedencia")

# COMMAND ----------

# MAGIC %md
# MAGIC ## 4 · Validar y separar

# COMMAND ----------

from dcgov.operacion import Ejecucion, detalle_por_regla, escribir_tabla, etiquetar_columnas, metricas, separar

ejecucion = Ejecucion(
    fuente=FUENTE, contrato_id=contrato["id"], contrato_version=contrato["version"], contrato_huella=huella
)
resultado = DQEngine(workspace_client=ws, spark=spark).apply_checks_by_metadata(bronze, reglas)
conformes, cuarentena = separar(resultado, ejecucion)

resumen = metricas(resultado, conformes, cuarentena, ejecucion)
print(f"entrada {resumen['filas_entrada']:,} · Silver {resumen['filas_conformes']:,} · "
      f"cuarentena {resumen['filas_cuarentena']:,} ({resumen['tasa_cuarentena']:.2%})")

# COMMAND ----------

# MAGIC %md
# MAGIC ## 5 · Escribir, etiquetar y publicar metricas
# MAGIC
# MAGIC Las propiedades de tabla dejan en el catalogo bajo que contrato se produjo cada
# MAGIC tabla; las etiquetas marcan las columnas gobernadas y por que regla.

# COMMAND ----------

escribir_tabla(conformes, SILVER, ejecucion, modo="overwrite")
escribir_tabla(cuarentena, CUARENTENA, ejecucion, modo="append")
etiquetadas = etiquetar_columnas(spark, SILVER, contrato)

import pandas as pd

spark.createDataFrame(pd.DataFrame([resumen])).write.mode("append").saveAsTable(METRICAS)
detalle = detalle_por_regla(cuarentena, ejecucion)
detalle.write.mode("append").saveAsTable(DETALLE)

print(f"{SILVER} · {CUARENTENA} · {len(etiquetadas)} columnas etiquetadas")
display(detalle)

# COMMAND ----------

# MAGIC %md
# MAGIC ## 6 · Una fila en cuarentena remite a su regla y a su documento
# MAGIC
# MAGIC Es la prueba de que la procedencia sobrevive el recorrido completo: de la
# MAGIC fila desviada a la regla, de la regla al identificador de la variable y de ahi
# MAGIC al parrafo del documento del productor.

# COMMAND ----------

display(
    spark.table(CUARENTENA)
    .select("row_id", "dcgov_regla", "dcgov_columnas", "dcgov_localizadores", "dcgov_version_contrato", "dcgov_mensaje")
    .limit(20)
)
