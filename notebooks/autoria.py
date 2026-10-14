# Databricks notebook source
# MAGIC %md
# MAGIC # Superficie de autoria de dcgov
# MAGIC
# MAGIC Produce el contrato de datos a partir de la documentacion de la fuente, en
# MAGIC cuatro pasos: el modelo propone reglas con sus citas, el censo las contrasta
# MAGIC con el corpus limpio, una persona revisa con esa evidencia a la vista y lo
# MAGIC aceptado se publica como contrato ODCS con procedencia (ADR-006).
# MAGIC
# MAGIC El contrato que produce esta corrida es la linea base **L4** del experimento.
# MAGIC El modelo recibe el contexto base y nada mas: ni la taxonomia, ni el ledger,
# MAGIC ni el corpus corrompido. Lo que recibe queda guardado con su huella.
# MAGIC
# MAGIC Requiere en el volumen: `limpio.parquet`. El DDI se lee del repositorio.

# COMMAND ----------

# MAGIC %pip install -q "databricks-labs-dqx[datacontract]>=0.16" duckdb jsonschema
# MAGIC %restart_python

# COMMAND ----------

import json
import os
import sys

sys.path.insert(0, os.path.abspath("../src"))

dbutils.widgets.text("volumen", "/Volumes/az_dbk_sva/dcgov/eevv")
dbutils.widgets.text("modelo", "databricks-claude-sonnet-4-5")
dbutils.widgets.text("ddi", "../docs/fuentes/COL-DANE-EEVV-2023.xml")
dbutils.widgets.text("manual", "../docs/fuentes/MINSALUD-RUAF-ND.nacimientos.txt")  # vacio: sin segundo documento
dbutils.widgets.text("reescritura", "no")  # Enmienda 5: retirada; "si" la vuelve a activar
dbutils.widgets.text("fichero", "F35")
dbutils.widgets.text("tabla", "nacimientos")  # segundo caso: "defunciones", con fichero F38
dbutils.widgets.text("revisor", "Sebastián Velasco Ardila")
dbutils.widgets.text("modo", "evaluacion")
dbutils.widgets.text("umbral", "0.01")
dbutils.widgets.text("tope_tokens", "16000")  # segundo caso: 32000 (Enmienda 1 de su preregistro)

VOL = dbutils.widgets.get("volumen")
MODELO = dbutils.widgets.get("modelo")
DDI = os.path.abspath(dbutils.widgets.get("ddi"))
FICHERO = dbutils.widgets.get("fichero")
TABLA = dbutils.widgets.get("tabla")
REVISOR = dbutils.widgets.get("revisor")
MODO = dbutils.widgets.get("modo")
UMBRAL = float(dbutils.widgets.get("umbral"))
TOPE_TOKENS = int(dbutils.widgets.get("tope_tokens"))
SALIDA = f"{VOL}/autoria"
os.makedirs(SALIDA, exist_ok=True)

# COMMAND ----------

# MAGIC %md
# MAGIC ## 1 · Contexto base
# MAGIC
# MAGIC Lo unico que vera el proponente: el documento del productor y el esquema de
# MAGIC la tabla. La huella identifica el texto exacto que recibe el modelo.

# COMMAND ----------

from databricks.sdk import WorkspaceClient

from dcgov.autoria import ProponenteLLM, Superficie, aplicador_spark, contexto_desde_ddi, escribir

limpio = spark.read.parquet(f"{VOL}/limpio.parquet")
# Enmienda 5: el manual del RUAF-ND como segundo documento, con localizadores R.
# Lo reciben L4 y L5 por igual; es documento, no proceso.
from dcgov.autoria.contexto import instruccion_eevv, manual_ruaf

MANUAL = dbutils.widgets.get("manual").strip()
adicionales = [manual_ruaf(os.path.abspath(MANUAL))] if MANUAL else []
contexto = contexto_desde_ddi(
    DDI, FICHERO, limpio.columns, adicionales=adicionales, instruccion=instruccion_eevv(TABLA)
)
print(f"documentos: DDI ({contexto.huella_documento[:12]})" + "".join(f" + {d.nombre} ({d.huella[:12]}, {len(d.localizadores)} localizadores)" for d in adicionales))

print(f"documento   {contexto.documento} · fichero {contexto.fichero}")
print(f"columnas    {len(contexto.columnas)}")
print(f"entrada     {len(contexto.prompt()):,} caracteres · huella {contexto.huella_entrada[:16]}")
print(f"corpus      {limpio.count():,} filas")

# COMMAND ----------

# MAGIC %md
# MAGIC ## 2 y 3 · El modelo propone, el censo contrasta
# MAGIC
# MAGIC El censo ejecuta cada propuesta sobre el corpus **limpio** y cuenta cuantos
# MAGIC registros ya la violan. Una tasa alta casi nunca significa datos malos: suele
# MAGIC senalar una regla mal formulada, y por eso vuelve a revision.

# COMMAND ----------

ws = ProponenteLLM.cliente_paciente()  # espera lo que tarda el modelo; WorkspaceClient() corta a los 60 s
superficie = Superficie(
    contexto=contexto,
    proponente=ProponenteLLM(ws, MODELO, max_tokens=TOPE_TOKENS),
    aplicador=aplicador_spark(limpio),
    muestra=f"corpus limpio de {FICHERO}, {limpio.count():,} filas",
    umbral=UMBRAL,
)
# Los localizadores salen del mismo DDI que el contexto, por la ruta ya resuelta:
# el cuaderno corre desde `notebooks/` y una ruta relativa al repositorio no vale.
from dcgov.fuentes import variables_ddi

# La respuesta cruda se guarda ANTES de leerla: si el analisis falla, lo que el
# modelo dijo queda en el volumen y no solo en una traza. La primera autoria con
# respuesta de la sesion 8 fallo al leer y no dejo la respuesta en ningun sitio.
os.makedirs(SALIDA, exist_ok=True)


def guardar_respuestas():
    with open(f"{SALIDA}/respuesta_cruda.txt", "w") as f:
        f.write(superficie.respuesta or "")
    for paso, texto in getattr(superficie, "respuestas", {}).items():
        with open(f"{SALIDA}/respuesta_{paso}.txt", "w") as f:
            f.write(texto or "")


# Enmienda 4 (2026-10-08): tres llamadas, cada una con su huella en el acta.
#   1. individual: la de siempre;
#   2. pares: el mismo documento, pidiendo solo relaciones entre variables;
#   3. reescritura: las descartadas por forma vuelven con su motivo, y la
#      compuerta decide otra vez. L4 se reporta con y sin esta tercera.
# Cada respuesta se guarda ANTES de seguir: si una lectura falla, lo que el
# modelo dijo queda en el volumen y no solo en una traza.
try:
    superficie.proponer(localizadores={v.id for v in variables_ddi(DDI, FICHERO)})
    guardar_respuestas()
    superficie.proponer_pares()
    guardar_respuestas()
    if dbutils.widgets.get("reescritura").strip().lower() == "si":
        superficie.reescribir_descartadas()
finally:
    guardar_respuestas()
superficie.censar()
for paso in ("individual", "pares", "reescrita"):
    de_este = [p for p in superficie.propuestas if p.paso == paso]
    print(f"{paso:11s} {len(de_este):3d} propuestas, {sum(p.viable for p in de_este):3d} pasan la forma")

print(f"modelo      {superficie.corrida.modelo} · {superficie.corrida.segundos:.1f} s")
print(f"propuestas  {len(superficie.propuestas)} · {superficie.conteo()}")

# COMMAND ----------

# MAGIC %md
# MAGIC ### La cola de revision
# MAGIC
# MAGIC Una fila por propuesta, con su evidencia: que columnas relaciona, que cita del
# MAGIC documento y que encontro el censo.

# COMMAND ----------

import pandas as pd

cola = pd.DataFrame(superficie.cola())
display(cola)

# COMMAND ----------

# MAGIC %md
# MAGIC ## 4 · Revision
# MAGIC
# MAGIC En `modo=evaluacion` la revision se limita a aceptar lo que el censo avala,
# MAGIC sin modificar ni agregar: el revisor conoce la taxonomia contra la que se mide
# MAGIC el contrato, y cualquier intervencion adicional se la trasladaria (5.1.6).
# MAGIC
# MAGIC En `modo=operacion`, decide propuesta por propuesta con
# MAGIC `superficie.decidir(n, "aceptada"|"rechazada", revisor, justificacion)`.

# COMMAND ----------

if MODO == "evaluacion":
    superficie.revisar_automatico(
        revisor=REVISOR,
        justificacion="Protocolo de evaluacion: se acepta lo que el censo avala, sin modificar ni agregar.",
        modo=MODO,
    )
else:
    print("Modo operacion: decide cada propuesta con superficie.decidir(...) y vuelve a ejecutar la celda siguiente.")

print(superficie.conteo())

# COMMAND ----------

# MAGIC %md
# MAGIC ## Contrato publicado y acta de la corrida
# MAGIC
# MAGIC El contrato lleva solo lo aceptado. El acta lleva todo, incluido lo que el
# MAGIC proceso descarto y por que: sin ella, el contrato muestra las reglas que
# MAGIC sobrevivieron pero no el trabajo del filtro.

# COMMAND ----------

from dcgov.contrato import validar

contrato = superficie.publicar(
    tabla="eevv_2023",
    identificador="urn-dcgov-eevv-nacimientos-2023",
    nombre="EEVV Nacimientos 2023 · contrato de dcgov",
    version="1.0.0",
)
defectos = validar(contrato, DDI)
print("contrato valido" if not defectos else "DEFECTOS:")
for d in defectos:
    print(" ", d)

escribir(contrato, f"{SALIDA}/contrato_l4.yaml")
escribir(contrato, f"{VOL}/contrato_l4.yaml")  # lo lee el notebook de lineas base

# El contrato SIN la pasada de reescritura, para reportar L4 con y sin ella
# (Enmienda 4): las mismas propuestas aceptadas, menos las que nacieron
# reescritas. Se mide aparte con `make lineas-base LINEAS=L4 CONTRATO_L4=contrato_l4_sin_reescritura.yaml`.
from dcgov.autoria import revision as _revision

sin_reescritura = [p for p in superficie.propuestas if p.paso != "reescrita"]
contrato_sin = _revision.publicar(
    sin_reescritura, contexto, superficie.corrida.modelo,
    tabla="eevv_2023", identificador="urn-dcgov-eevv-nacimientos-2023-sin-reescritura",
    nombre="EEVV Nacimientos 2023 · contrato de dcgov, sin la pasada de reescritura", version="1.0.0",
)
escribir(contrato_sin, f"{SALIDA}/contrato_l4_sin_reescritura.yaml")
escribir(contrato_sin, f"{VOL}/contrato_l4_sin_reescritura.yaml")
print(f"reglas sin la reescritura: {sum(1 for p in sin_reescritura if (p.decision or {}).get('decision') == 'aceptada')}")

with open(f"{SALIDA}/acta.json", "w") as f:
    json.dump(superficie.acta(), f, ensure_ascii=False, indent=1)
with open(f"{SALIDA}/entrada_L4.txt", "w") as f:
    f.write(contexto.prompt())
with open(f"{SALIDA}/entrada_L4_pares.txt", "w") as f:
    f.write(contexto.prompt_de_pares())
guardar_respuestas()
cola.to_csv(f"{SALIDA}/cola_revision.csv", index=False)

print(f"\nreglas en el contrato: {len(superficie.aceptadas)}")
print(f"salidas en {SALIDA}")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Que se llevo el experimento
# MAGIC
# MAGIC Las reglas del contrato, con la procedencia que llegara a cada fila marcada.

# COMMAND ----------

from dcgov.contrato import enriquecer, reglas_dqx

for r in enriquecer(reglas_dqx(contrato), contrato):
    meta = r["user_metadata"]
    print(f"{r['name']:<14} {r['check']['function']:<16} {meta['dcgov_localizadores']}")
