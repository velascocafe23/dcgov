# Databricks notebook source
# MAGIC %md
# MAGIC # Verificar el reflejo del contrato en Unity Catalog
# MAGIC
# MAGIC Corre despues de `pipeline_bronze_silver.py` y lee de vuelta, del catalogo real,
# MAGIC lo que la carga dejo escrito:
# MAGIC
# MAGIC - las propiedades `dcgov.*` de Silver y de la cuarentena (contrato, version, huella, ejecucion);
# MAGIC - la etiqueta `dcgov_reglas` en cada columna de Silver que el contrato gobierna;
# MAGIC - el linaje de Bronze a Silver y a la cuarentena, por tabla y por columna, en las
# MAGIC   tablas de sistema `system.access.table_lineage` y `system.access.column_lineage`.
# MAGIC
# MAGIC Deja el informe en `<volumen>/verificacion_catalogo.json` y lo imprime. Si alguna
# MAGIC comprobacion falla, el trabajo termina en error despues de escribirlo.

# COMMAND ----------

# MAGIC %pip install -q pyyaml jsonschema
# MAGIC %restart_python

# COMMAND ----------

import hashlib
import json
import os
import sys

sys.path.insert(0, os.path.abspath("../src"))

dbutils.widgets.text("catalogo", "az_dbk_sva")  # noqa: F821
dbutils.widgets.text("esquema", "dcgov")  # noqa: F821
dbutils.widgets.text("fuente", "eevv_2023")  # noqa: F821
dbutils.widgets.text("contrato", "/Volumes/az_dbk_sva/dcgov/eevv/contrato_l4.yaml")  # noqa: F821

CAT = dbutils.widgets.get("catalogo")  # noqa: F821
ESQ = dbutils.widgets.get("esquema")  # noqa: F821
FUENTE = dbutils.widgets.get("fuente")  # noqa: F821
CONTRATO = dbutils.widgets.get("contrato")  # noqa: F821

from databricks.sdk import WorkspaceClient  # noqa: E402

from dcgov.contrato import cargar  # noqa: E402
from dcgov.operacion.catalogo_uc import verificar_reflejo  # noqa: E402

ws = WorkspaceClient()


def api(ruta, parametros):
    """GET a la API REST del espacio de trabajo: respaldo del linaje sin system.access."""
    return ws.api_client.do("GET", ruta, query=parametros)


contrato = cargar(CONTRATO)
with open(CONTRATO, "rb") as f:
    huella = hashlib.sha256(f.read()).hexdigest()

informe = verificar_reflejo(
    spark,  # noqa: F821
    catalogo=CAT,
    esquema=ESQ,
    fuente=FUENTE,
    contrato=contrato,
    huella=huella,
    api=api,
)
texto = json.dumps(informe, ensure_ascii=False, indent=2)
destino = f"{CONTRATO.rsplit('/', 1)[0]}/verificacion_catalogo.json"
dbutils.fs.put(destino, texto, True)  # noqa: F821

print(texto)
print(f"\ninforme en {destino}")
for nombre, c in informe["comprobaciones"].items():
    print(
        f"  {'OK   ' if c.get('ok') else 'FALLA'} {nombre}" + (f" · {c['error']}" if c.get("error") else "")
    )

if not informe["todo_ok"]:
    raise RuntimeError("el reflejo en Unity Catalog no esta completo; el detalle esta arriba y en el informe")
