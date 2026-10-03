# Entorno de reproduccion de dcgov.
#
#   docker build -t dcgov .
#   docker run --rm dcgov                      # la reproduccion completa sin datos
#   docker run --rm -v "$PWD/data:/trabajo/data" dcgov make reproduce-eevv
#
# Por que una imagen y no solo `make install`: el `make install` reproduce las
# **versiones de los paquetes**, que es casi todo, y no reproduce el interprete
# ni la biblioteca de C. El modo ANSI de Spark 4 y la lectura del `.sav` son las
# dos piezas donde eso ha importado de verdad en este proyecto.
#
# Se fija la version menor del interprete y no la de parche: fijar el parche
# obliga a reconstruir la imagen con cada actualizacion de seguridad de la base,
# y ninguna cifra de este trabajo depende de un parche de CPython.
FROM python:3.12-slim-bookworm

# `openjdk-17-jre-headless` lo pide PySpark, que `make demo-pipeline` levanta en
# local; `git`, el manifiesto de reproduccion, que registra el commit.
RUN apt-get update \
 && apt-get install -y --no-install-recommends git make openjdk-17-jre-headless \
 && rm -rf /var/lib/apt/lists/*

ENV PIP_DISABLE_PIP_VERSION_CHECK=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    JAVA_HOME=/usr/lib/jvm/java-17-openjdk-amd64

WORKDIR /trabajo

# Se instala en una sola capa, despues de copiar el arbol. Separar las
# dependencias en una capa previa es la receta habitual y aqui no aplica: la
# instalacion es editable y necesita `src/` presente, de modo que la capa
# «solo dependencias» tendria que fallar y repetirse. Una capa honesta vale mas
# que dos aparentes.
COPY . .
RUN python -m venv .venv \
 && .venv/bin/pip install -q --upgrade pip \
 && .venv/bin/pip install -q -e ".[dev]"

# `data/raw/` queda vacio a proposito: los microdatos del DANE no se
# redistribuyen. Se montan desde el anfitrion.
CMD ["make", "reproducir"]
