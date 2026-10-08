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

# MAGIC %pip install -q "databricks-labs-dqx[datacontract]==0.16.0" jsonschema
# MAGIC %restart_python

# COMMAND ----------

import os
import sys

sys.path.insert(0, os.path.abspath("../src"))

dbutils.widgets.text("catalogo", "az_dbk_sva")
dbutils.widgets.text("esquema", "dcgov")
dbutils.widgets.text("fuente", "eevv_2023")
dbutils.widgets.text("contrato", "/Volumes/az_dbk_sva/dcgov/eevv/contrato_l4.yaml")
dbutils.widgets.text("origen", "")  # tabla o ruta a cargar en Bronze; vacio = Bronze ya existe
# El orquestador fija la version y la huella del contrato ANTES de lanzar el job.
# Si lo que llega no coincide con lo que hay en el Volume, alguien lo cambio entre
# una cosa y la otra y la carga se detiene: una carga no se valida con dos
# versiones del contrato (ADR-005, hallazgo T-04 de la ronda 1 del comite).
dbutils.widgets.text("contrato_version", "")
dbutils.widgets.text("contrato_huella", "")

CAT = dbutils.widgets.get("catalogo")
ESQ = dbutils.widgets.get("esquema")
FUENTE = dbutils.widgets.get("fuente")
CONTRATO = dbutils.widgets.get("contrato")
ORIGEN = dbutils.widgets.get("origen")
VERSION_ESPERADA = dbutils.widgets.get("contrato_version")
HUELLA_ESPERADA = dbutils.widgets.get("contrato_huella")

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
if HUELLA_ESPERADA and HUELLA_ESPERADA != huella:
    raise ValueError(
        f"el contrato cambio entre la validacion del orquestador y esta carga: "
        f"se esperaba {HUELLA_ESPERADA[:16]} y hay {huella[:16]}"
    )
if VERSION_ESPERADA and VERSION_ESPERADA != contrato["version"]:
    raise ValueError(f"version del contrato {contrato['version']}, se esperaba {VERSION_ESPERADA}")
print(f"contrato {contrato['id']} v{contrato['version']} · huella {huella[:16]} · valido y fijado")

# COMMAND ----------

# MAGIC %md
# MAGIC ## 2 · Bronze: los datos tal como llegan

# COMMAND ----------

# `COPY INTO` y no `spark.read.parquet(...).saveAsTable(...)`: leer por ruta
# rompe el linaje de columna aguas arriba de Bronze, que es justo lo que ADR-005
# exige conservar. Con COPY INTO el destino se nombra y la ingesta es idempotente.
#
# Bronze se crea con el esquema que declara el contrato y no vacia, por dos
# razones que son la misma: COPY INTO con `mergeSchema = false` exige que el
# esquema de entrada y el de destino coincidan -una tabla sin columnas nunca
# coincide-, y dejar que lo infiera el fichero seria absorber el cambio de
# esquema que el apartado 2.1.2 nombra como causa del problema (N-03, ronda 2).
from dcgov.operacion import columnas_declaradas, comprobar_esquema  # noqa: E402

if ORIGEN:
    columnas = ", ".join(f"{c} STRING" for c in columnas_declaradas(contrato, FUENTE))
    spark.sql(f"CREATE TABLE IF NOT EXISTS {BRONZE} ({columnas}) USING DELTA")
    spark.sql(f"COPY INTO {BRONZE} FROM '{ORIGEN}' FILEFORMAT = PARQUET COPY_OPTIONS ('mergeSchema' = 'false')")
bronze = spark.table(BRONZE)
print(f"{BRONZE}: {bronze.count():,} filas x {len(bronze.columns)} columnas")

# El cambio de esquema se detecta y se registra; no basta con imprimirlo, porque
# lo que solo sale por el log de un cuaderno no lo ve nadie (T-11, ronda 2).
avisos_esquema = comprobar_esquema(bronze, contrato, tabla=FUENTE)
for aviso in avisos_esquema:
    print("  esquema:", aviso)
faltantes = [a for a in avisos_esquema if a.startswith("el contrato declara")]
if faltantes:
    raise ValueError(
        "la carga no trae columnas que el contrato declara, de modo que las reglas que las "
        f"usan no se podrian evaluar: {faltantes[0]}"
    )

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

import json

from dcgov.operacion import (
    Ejecucion,
    clave_de_fila,
    detalle_por_regla,
    etiquetar_columnas,
    filas_de_recenso,
    fusionar,
    informe_de_recenso,
    metricas,
    no_evaluables_por_regla,
    recensar,
    separar,
)

# `carga` identifica QUE se esta validando, y de ella sale el identificador de la
# ejecucion. Es lo que hace que un reintento produzca el mismo identificador y que
# la escritura sea idempotente de verdad (N-01, ronda 2).
version_bronze = spark.sql(f"DESCRIBE HISTORY {BRONZE} LIMIT 1").first()["version"]
ejecucion = Ejecucion(
    fuente=FUENTE,
    contrato_id=contrato["id"],
    contrato_version=contrato["version"],
    contrato_huella=huella,
    clave=clave_de_fila(contrato),
    carga=f"{BRONZE}@v{version_bronze}",
)
print(f"ejecucion {ejecucion.id} sobre {BRONZE} version {version_bronze}")
# El reparto lo hace la biblioteca; lo que `separar` anade es lo que esta no
# puede dar, que es la procedencia de la regla incumplida en cada fila desviada.
#
# UNA sola aplicacion del contrato por carga. La version anterior aplicaba aqui y
# otra vez dentro de `separar`, de modo que cada carga se validaba dos veces y las
# metricas se calculaban sobre una pasada distinta de la que produjo las dos
# salidas (ronda 6). `reparto.marcadas` es esa unica pasada; la leen las
# metricas, las reglas ciegas y el recenso. No se cachea: el computo serverless
# no admite PERSIST (la corrida del 8 de octubre de 2026 se cayo ahi), y la
# consistencia entre lecturas la da que sea la misma pasada, no el cache.
motor = DQEngine(workspace_client=ws, spark=spark)
reparto = separar(bronze, ejecucion, motor=motor, reglas=reglas)
conformes, cuarentena = reparto
resultado = reparto.marcadas

resumen = metricas(resultado, conformes, cuarentena, ejecucion)
print(f"entrada {resumen['filas_entrada']:,} · Silver {resumen['filas_conformes']:,} · "
      f"cuarentena {resumen['filas_cuarentena']:,} ({resumen['tasa_cuarentena']:.2%})")

# Sobre cuantas filas no decide nada cada regla. Una fila no evaluable pasa a
# Silver como conforme, de modo que sin esta cuenta una regla que gobierna el
# cinco por ciento de la carga se ve igual que una que la gobierna entera.
ciegas = no_evaluables_por_regla(resultado, reglas)
resumen["filas_no_evaluables"] = sum(ciegas.values())
resumen["avisos_esquema"] = len(avisos_esquema)
for nombre, cuantas in sorted(ciegas.items(), key=lambda kv: -kv[1]):
    print(f"  {nombre}: no decide sobre {cuantas:,} filas ({cuantas / resumen['filas_entrada']:.1%})")

# COMMAND ----------

# MAGIC %md
# MAGIC ## 5 · Escribir, etiquetar y publicar metricas
# MAGIC
# MAGIC Las propiedades de tabla dejan en el catalogo bajo que contrato se produjo cada
# MAGIC tabla; las etiquetas marcan las columnas gobernadas y por que regla.

# COMMAND ----------

# `fusionar` y no `append`: un reintento del orquestador no debe duplicar la
# carga, y `overwrite` sobre Silver borraria las cargas anteriores (T-01).
fusionar(conformes, SILVER, ejecucion, llaves=(ejecucion.clave, "dcgov_ejecucion"))
fusionar(cuarentena, CUARENTENA, ejecucion)
etiquetadas = etiquetar_columnas(spark, SILVER, contrato)

import pandas as pd

spark.createDataFrame(pd.DataFrame([resumen])).write.mode("append").saveAsTable(METRICAS)
detalle = detalle_por_regla(cuarentena, ejecucion)
detalle.write.mode("append").saveAsTable(DETALLE)

# Y el recenso: que reglas del contrato vigente dejaron de describir la fuente.
# La tasa de cada regla se mide sobre las filas que no incumplen ninguna otra -de
# modo que un lote sucio no acuse a reglas que siguen siendo correctas- y su
# cobertura sobre la carga entera, que no se encoge porque otras reglas fallen.
desviadas = recensar(resultado, contrato, resultado=resultado)
if desviadas:
    print(f"\nAVISO · {len(desviadas)} regla(s) dejaron de describir la fuente:")
    for d in desviadas:
        print(f"  {d.regla} ({d.localizadores}): {d.motivo}")
    print("  No es un fallo de la carga: es el contrato que envejecio. Enmienda pendiente de revision.")
# Una fila por regla desviada y no una columna con el JSON: el tablero no puede
# agrupar por regla dentro de una cadena, y sin eso el recenso quedaba escrito pero
# invisible (ronda 6). El JSON completo se conserva aparte, por si hace falta.
informe = informe_de_recenso(desviadas, FUENTE, contrato["version"])
spark.createDataFrame(pd.DataFrame(filas_de_recenso(informe))).write.mode("append").saveAsTable(
    f"{CAT}.{ESQ}.recensos"
)
# El JSON va al lado del contrato, en el volumen que ya existe: escribirlo en un
# volumen `contratos` aparte exigia crearlo a mano, y la corrida del 8 de octubre
# de 2026 llego hasta aqui con todo escrito y se cayo en esta linea.
dbutils.fs.put(  # noqa: F821 - lo provee el entorno del cuaderno
    f"{CONTRATO.rsplit('/', 1)[0]}/recensos/{ejecucion.id}.json", json.dumps(informe), True
)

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
    .select(
        ejecucion.clave,
        "dcgov_regla",
        "dcgov_columnas",
        "dcgov_localizadores",
        "dcgov_version_contrato",
        "dcgov_estado",
        "dcgov_mensaje",
    )
    .where("dcgov_estado = 'pendiente'")
    .limit(20)
)
