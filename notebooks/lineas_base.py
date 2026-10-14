# Databricks notebook source
# MAGIC %md
# MAGIC # Lineas base comparativas (sesion 4)
# MAGIC
# MAGIC Ejecuta L1-L5 sobre el corpus corrompido y las evalua contra el ledger con la
# MAGIC misma funcion. Entradas en el volumen (ver `make subir-eevv`):
# MAGIC `limpio.parquet`, `corrupto.parquet`, `ledger.csv` (+ `.meta.json`), `nativas.csv`.
# MAGIC Contratos: `contrato_l3.yaml` se regenera siempre desde el DDI; `contrato_l4.yaml`
# MAGIC lo produce el cuaderno de autoria y este solo lo lee.
# MAGIC L5 lee el DDI versionado en `docs/fuentes/` y guarda en la salida el texto exacto que recibio.

# COMMAND ----------

# MAGIC %pip install -q "databricks-labs-dqx[llm,datacontract]>=0.16" "great_expectations>=1.5,<2" pyyaml
# MAGIC %restart_python

# COMMAND ----------

import json
import re
import os
import sys
from datetime import datetime, timezone

import yaml

sys.path.insert(0, os.path.abspath("../src"))

from databricks.sdk import WorkspaceClient

from dcgov.cli import campos_por_instancia, cargar_registro
from dcgov.evaluation import comparison_table, evaluate
from dcgov.injection.ledger import Ledger
from dcgov.lineas_base import spark as lb
from dcgov.lineas_base.extraccion import contrato_desde_ddi

dbutils.widgets.text("volumen", "/Volumes/az_dbk_sva/dcgov/eevv")
dbutils.widgets.text("modelo_llm", "databricks/databricks-claude-sonnet-4-5")
dbutils.widgets.text("lineas", "L1,L2,L3,L4,L5")
dbutils.widgets.text("contrato_l4", "contrato_l4.yaml")  # o contrato_l4_sin_reescritura.yaml (Enmienda 4)
dbutils.widgets.text("manual", "../docs/fuentes/MINSALUD-RUAF-ND.nacimientos.txt")  # Enmienda 5; vacio: solo el DDI
# Segundo caso de estudio: fichero F38, registro de defunciones, tabla "defunciones" y volumen eevv_defunciones.
dbutils.widgets.text("fichero", "F35")
dbutils.widgets.text("registro", "dcgov.taxonomies.eevv_nacimientos_2023")
dbutils.widgets.text("tabla", "nacimientos")
dbutils.widgets.text("tope_tokens", "16000")  # L2 y L5; segundo caso: 32000
VOL = dbutils.widgets.get("volumen")
MODELO = dbutils.widgets.get("modelo_llm")
FICHERO = dbutils.widgets.get("fichero")
TABLA = dbutils.widgets.get("tabla")
TOPE_TOKENS = int(dbutils.widgets.get("tope_tokens"))
DDI = os.path.abspath("../docs/fuentes/COL-DANE-EEVV-2023.xml")
# Se admite coma, punto y coma o signo mas como separador. La coma es la natural
# y es la que el cuaderno trae por defecto, pero `databricks bundle run
# --notebook-params` separa sus propios pares por coma: pasar "L1,L2,L3" desde la
# linea de ordenes se parte en tres parametros y el tercero no existe. Con el
# signo mas la seleccion viaja entera.
LINEAS = [x.strip() for x in re.split(r"[,;+]", dbutils.widgets.get("lineas")) if x.strip()]
SALIDA = f"{VOL}/resultados/{datetime.now(timezone.utc):%Y%m%dT%H%M%SZ}"
os.makedirs(SALIDA, exist_ok=True)
ws = WorkspaceClient()

limpio = spark.read.parquet(f"{VOL}/limpio.parquet")
corrupto = spark.read.parquet(f"{VOL}/corrupto.parquet")
ledger = Ledger.load(f"{VOL}/ledger.csv")
nativas = [r.strip() for r in open(f"{VOL}/nativas.csv").read().splitlines()[1:] if r.strip()]
nativas = [r.split(",")[0] for r in nativas]
registro = cargar_registro(dbutils.widgets.get("registro"))
N = corrupto.count()
print(f"corrupto: {N:,} filas | ledger: {len(ledger.corruptions)} corrupciones, {len(ledger.traps)} trampas")

# COMMAND ----------

reglas, extracciones, notas = {}, {}, {}


def intentar(linea, funcion, *args, **kwargs):
    """Una linea base que falla no detiene a las demas: el error queda en notas."""
    try:
        return funcion(*args, **kwargs)
    except Exception as exc:  # noqa: BLE001
        notas[f"{linea}_error"] = f"{type(exc).__name__}: {str(exc)[:500]}"
        print(f"{linea} FALLO: {notas[linea + '_error']}")
        return None


if {"L1", "L2"} & set(LINEAS):
    stats, perfiles, opciones = lb.perfilar(ws, spark, limpio)
    notas["perfilador"] = opciones
if "L1" in LINEAS:
    reglas["L1"] = intentar("L1", lb.reglas_l1, ws, spark, perfiles)
if "L2" in LINEAS:
    reglas["L2"] = intentar("L2", lb.reglas_l2, ws, spark, stats, MODELO, tope_tokens=TOPE_TOKENS)
    notas["modelo_l2"] = MODELO
if "L3" in LINEAS:
    # L3 recibe los metadatos ESTRUCTURALES del DDI -tipo, ancho, rango valido y
    # lista de codigos-, que cualquier programa parsea, y ninguna definicion en
    # prosa. Es lo que separa lo que del documento se extrae sin leerlo de lo que
    # exige leerlo, que es la variable que el experimento aisla (ADR-003,
    # enmienda del 2 de octubre de 2026).
    from dcgov.fuentes import variables_ddi

    # Se vuelve a escribir SIEMPRE, no solo si falta. El contrato de L3 se deriva
    # por completo de dos entradas versionadas -el DDI y las columnas de la tabla
    # limpia-, de modo que regenerarlo es gratis y es determinista. Conservar el
    # del volumen "porque ya existe" significaba medir el de la corrida anterior
    # sin que nada lo dijera: justo despues de rehacer L3, esa condicion habria
    # hecho que la medicion nueva repitiera la vieja.
    ruta = f"{VOL}/contrato_l3.yaml"
    variables = variables_ddi(DDI, FICHERO)
    with open(ruta, "w") as f:
        yaml.safe_dump(
            contrato_desde_ddi(f"eevv_{TABLA}_2023" if TABLA != "nacimientos" else "eevv_2023", variables, limpio.columns),
            f,
            sort_keys=False,
            allow_unicode=True,
        )
    notas["contrato_l3"] = {"origen": "metadatos estructurales del DDI (ADR-003, enmienda 2026-10-02)"}
    reglas["L3"] = intentar("L3", lb.reglas_contrato, ws, spark, ruta)
if "L4" in LINEAS:
    CONTRATO_L4 = dbutils.widgets.get("contrato_l4")
    ruta = f"{VOL}/{CONTRATO_L4}"
    if os.path.exists(ruta):
        reglas["L4"] = intentar("L4", lb.reglas_contrato, ws, spark, ruta)
        notas["L4"] = {"contrato": CONTRATO_L4}
    else:
        notas["L4"] = f"sin {CONTRATO_L4}: se construye con el job de autoria"

for linea, checks in [(k, v) for k, v in reglas.items() if v is not None]:
    with open(f"{SALIDA}/reglas_{linea}.yaml", "w") as f:
        yaml.safe_dump(checks, f, sort_keys=False, allow_unicode=True)
    extracciones[linea] = lb.aplicar_dqx(ws, corrupto, checks)
    print(f"{linea}: {len(checks)} reglas, {len(extracciones[linea].detecciones):,} detecciones")

if "L5" in LINEAS:
    import time

    from dcgov.fuentes import huella_texto

    # Enmienda 5: L5 recibe los mismos documentos que L4 (DDI y manual), por el
    # mismo constructor de contexto, de modo que el texto es identico salvo el proceso.
    from dcgov.autoria.contexto import contexto_desde_ddi, instruccion_eevv, manual_ruaf

    MANUAL = dbutils.widgets.get("manual").strip()
    _adicionales = [manual_ruaf(os.path.abspath(MANUAL))] if MANUAL else []
    INSTRUCCION = instruccion_eevv(TABLA)  # identica a lb.INSTRUCCION_L5 para nacimientos
    texto_ddi = contexto_desde_ddi(DDI, FICHERO, limpio.columns, adicionales=_adicionales).texto_documentos()
    notas["documentos_L5"] = ["COL-DANE-EEVV-2023.xml"] + [d.nombre for d in _adicionales]
    with open(f"{SALIDA}/entrada_L5.txt", "w") as f:
        f.write(INSTRUCCION + texto_ddi)
    inicio = time.perf_counter()
    reglas["L5"] = intentar(
        "L5",
        lb.reglas_l5,
        ws,
        spark,
        texto_ddi,
        f"{VOL}/limpio.parquet",
        MODELO,
        instruccion=INSTRUCCION,
        tope_tokens=TOPE_TOKENS,
    )
    notas["L5"] = {
        "modelo": MODELO,
        "huella_entrada": huella_texto(INSTRUCCION + texto_ddi),
        "caracteres_entrada": len(INSTRUCCION + texto_ddi),
        "segundos_generacion": round(time.perf_counter() - inicio, 1),
        "max_tokens_salida": TOPE_TOKENS,
    }
    if reglas["L5"] is not None:
        with open(f"{SALIDA}/reglas_L5.yaml", "w") as f:
            yaml.safe_dump(reglas["L5"], f, sort_keys=False, allow_unicode=True)
        extracciones["L5"] = lb.aplicar_dqx(ws, corrupto, reglas["L5"])
        print(f"L5: {len(reglas['L5'])} reglas, {len(extracciones['L5'].detecciones):,} detecciones")

# COMMAND ----------

campos = campos_por_instancia(registro)
resultados = []
for linea, ext in extracciones.items():
    r = evaluate(ledger, ext.detecciones, tool=linea, n_rows=N, excluidas=nativas, campos=campos)
    resultados.append(r)
    r.per_type.to_csv(f"{SALIDA}/por_instancia_{linea}.csv", index=False)
    with open(f"{SALIDA}/detecciones_{linea}.csv", "w") as f:
        f.write("row_id,column\n" + "".join(f"{a},{b}\n" for a, b in ext.detecciones))
    notas[f"{linea}_extraccion"] = {
        "sin_columnas": ext.sin_columnas,
        "omitidas": ext.omitidas,
        "inaplicables": ext.inaplicables,
    }
    if ext.inaplicables:
        print(f"{linea}: {len(ext.inaplicables)} reglas que el motor no compila, retiradas y anotadas")

tabla = comparison_table(resultados)
tabla.to_csv(f"{SALIDA}/comparativa.csv", index=False)
json.dump({"ledger_checksum": ledger.checksum(), "n_filas": N, **notas},
          open(f"{SALIDA}/notas.json", "w"), indent=2, default=str)
if len(tabla):
    display(tabla)
else:
    print("ninguna linea produjo reglas; el motivo esta en notas.json")
print(f"resultados en {SALIDA}")
