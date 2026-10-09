# Databricks notebook source
# MAGIC %md
# MAGIC # Publicar los resultados de las corridas en tablas
# MAGIC
# MAGIC Toma la salida de una o varias corridas de `lineas_base.py` -que son ficheros en
# MAGIC el volumen- y la escribe en tres tablas Delta que alimentan el tablero de
# MAGIC resultados (`observabilidad/resultados.sql`).
# MAGIC
# MAGIC Por defecto publica **todas** las corridas que haya en `<volumen>/resultados/`,
# MAGIC de modo que el tablero muestra la serie y no la ultima foto. Cada fila lleva la
# MAGIC suma del ledger contra el que se midio: dos corridas con ledgers distintos no
# MAGIC son la misma medicion repetida, y el tablero las separa.

# COMMAND ----------

# MAGIC %pip install -q pyyaml
# MAGIC %restart_python

# COMMAND ----------

import os
import sys

sys.path.insert(0, os.path.abspath("../src"))

from dcgov.cli import campos_por_instancia, cargar_registro
from dcgov.resultados.publicacion import escribir_delta, publicar_varias

dbutils.widgets.text("catalogo", "az_dbk_sva")
dbutils.widgets.text("esquema", "dcgov")
dbutils.widgets.text("volumen", "/Volumes/az_dbk_sva/dcgov/eevv")
dbutils.widgets.text("corridas", "", "Marcas de tiempo separadas por + (vacio = todas)")
dbutils.widgets.text("registro", "dcgov.taxonomies.eevv_nacimientos_2023")
dbutils.widgets.text("fuente", "eevv_2023", "Fuente de la frontera en operacion (sus vistas por fuente)")
dbutils.widgets.text("clave", "row_id", "Clave de fila de esa fuente")

CATALOGO = dbutils.widgets.get("catalogo")
ESQUEMA = dbutils.widgets.get("esquema")
RAIZ = f"{dbutils.widgets.get('volumen')}/resultados"
SELECCION = [x.strip() for x in dbutils.widgets.get("corridas").replace(",", "+").split("+") if x.strip()]

# COMMAND ----------

disponibles = sorted(d for d in os.listdir(RAIZ) if os.path.isdir(f"{RAIZ}/{d}"))
elegidas = [d for d in disponibles if not SELECCION or d in SELECCION]
if not elegidas:
    raise SystemExit(f"sin corridas en {RAIZ}; disponibles: {disponibles}")

# Una corrida a medias -sin `comparativa.csv`- se salta con nota en vez de
# detener la publicacion de las demas: un job que fallo deja el directorio
# creado y vacio, y eso no debe impedir ver la serie.
completas = [d for d in elegidas if os.path.exists(f"{RAIZ}/{d}/comparativa.csv")]
for d in sorted(set(elegidas) - set(completas)):
    print(f"se salta {d}: no tiene comparativa.csv")
# Las corridas anteriores a la sesion 8 dejaron una comparativa con menos
# columnas (sin las tasas de falsos positivos); publicarlas junto a las nuevas
# detenia el job entero. Se saltan con nota, y se puede elegir con `corridas`.
def _esquema_actual(d):
    with open(f"{RAIZ}/{d}/comparativa.csv", encoding="utf8") as f:
        cabecera = f.readline().strip().split(",")
    return "FP (filas limpias)" in cabecera and "FP sobre trampas" in cabecera
antiguas = [d for d in completas if not _esquema_actual(d)]
for d in antiguas:
    print(f"se salta {d}: comparativa.csv con el esquema anterior a la sesion 8")
completas = [d for d in completas if d not in antiguas]
if not completas:
    raise SystemExit("ninguna corrida con el esquema actual; suba docs/resultados/sesion10 al volumen")
print(f"publicando {len(completas)} corridas: {', '.join(completas)}")

campos = campos_por_instancia(cargar_registro(dbutils.widgets.get("registro")))
publicacion = publicar_varias([f"{RAIZ}/{d}" for d in completas], campos_por_instancia=campos)
escritas = escribir_delta(publicacion, spark, CATALOGO, ESQUEMA)
for tabla, filas in escritas.items():
    print(f"{CATALOGO}.{ESQUEMA}.{tabla}: {filas} filas de esta publicacion")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Las vistas del tablero
# MAGIC
# MAGIC Se crean aqui y no en un editor SQL a mano, para que el tablero se pueda
# MAGIC desplegar entero desde el bundle.

# COMMAND ----------

sql = open(os.path.abspath("../observabilidad/resultados.sql")).read()
sql = sql.replace("${catalogo}", CATALOGO).replace("${esquema}", ESQUEMA)
# Los comentarios salen antes de partir por «;»: dos de ellos llevan punto y coma
# en la prosa, y el trozo que quedaba despues («esta vista es la que lo
# muestra…») llegaba a spark.sql como sentencia. Lo encontro la corrida del 8 de
# octubre de 2026 en el espacio de trabajo.
sql = "\n".join(linea for linea in sql.splitlines() if not linea.strip().startswith("--"))


def tiene_sentencia(trozo: str) -> bool:
    """Si al quitar los comentarios no queda nada, el trozo era solo cabecera.

    Se comprueba asi y no con `startswith('--')`: cada sentencia del fichero
    viene **precedida** de su comentario, de modo que mirar el primer caracter
    del trozo descartaria todas las vistas menos la primera.
    """
    return any(linea.strip() and not linea.strip().startswith("--") for linea in trozo.splitlines())


creadas = 0
for trozo in sql.split(";"):
    if tiene_sentencia(trozo):
        spark.sql(trozo)
        creadas += 1
print(f"{creadas} vistas del experimento creadas")

# Y las vistas de la frontera en operacion (tablero.sql), que el tablero AI/BI
# lee en su segunda pagina. Antes habia que crearlas a mano con la CLI de SQL y
# nadie lo hacia: la primera publicacion del tablero (9 de octubre de 2026) se
# encontro v_reglas_mas_incumplidas sin crear. Las vistas por fuente llevan la
# fuente y su clave de fila como parametros.
operacion = open(os.path.abspath("../observabilidad/tablero.sql")).read()
operacion = (
    operacion.replace("${catalogo}", CATALOGO)
    .replace("${esquema}", ESQUEMA)
    .replace("${fuente}", dbutils.widgets.get("fuente"))
    .replace("${clave}", dbutils.widgets.get("clave"))
)
operacion = "\n".join(linea for linea in operacion.splitlines() if not linea.strip().startswith("--"))
creadas = 0
for trozo in operacion.split(";"):
    if tiene_sentencia(trozo):
        try:
            spark.sql(trozo)
            creadas += 1
        except Exception as exc:  # una vista sobre una tabla que esta carga no dejo
            nombre = trozo.strip().split(" AS")[0].replace("CREATE OR REPLACE VIEW ", "")
            print(f"no se creo {nombre}: {str(exc).splitlines()[0][:160]}")
print(f"{creadas} vistas de la frontera en operacion creadas")
display(spark.table(f"{CATALOGO}.{ESQUEMA}.v_comparativa"))
