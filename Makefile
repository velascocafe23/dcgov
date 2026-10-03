# Todos los resultados del proyecto se regeneran desde aqui.
# Si un numero del documento no sale de un target de este archivo, no es reproducible.

PYTHON ?= python3
VENV   := .venv
BIN    := $(VENV)/bin

.PHONY: help install test lint fmt demo demo-autoria demo-pipeline compuerta catalogo paleta referencias encaje recoger bloque-control adjudicar-muestrear adjudicar-calcular diagramas validar-contratos autoria pipeline prepare-eevv candidatas-eevv inject-eevv crear-volumen subir-eevv desplegar lineas-base reproduce-eevv reproduce-all clean

help:
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | \
		awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-20s\033[0m %s\n", $$1, $$2}'

$(VENV): pyproject.toml
	$(PYTHON) -m venv $(VENV)
	$(BIN)/pip install -q --upgrade pip
	$(BIN)/pip install -q -e ".[dev]"
	@touch $(VENV)

install: $(VENV) ## Crear entorno y instalar el paquete en modo editable

install-dane: install ## Anadir el lector de microdatos DANE (.sav)
	$(BIN)/pip install -q -e ".[dane]"

install-databricks: install ## Anadir SDK de Databricks y DQX
	$(BIN)/pip install -q -e ".[databricks]"

test: install ## Correr la suite de pruebas con cobertura
	$(BIN)/pytest

lint: install ## Verificar estilo
	$(BIN)/ruff check src tests experiments
	$(BIN)/ruff format --check src tests experiments

fmt: install ## Formatear
	$(BIN)/ruff format src tests experiments
	$(BIN)/ruff check --fix src tests experiments

demo: install ## Demo del arnes en 20 segundos, sin descargar datos
	$(BIN)/python experiments/demo/run_demo.py

demo-autoria: install ## La superficie de autoria en 20 segundos: el caso B8 en miniatura
	$(BIN)/python experiments/demo/run_autoria.py

demo-pipeline: install ## El paso Bronze-Silver ejecutado de verdad, con Spark y DQX en local
	$(BIN)/pip install -q "pyspark==4.0.*" "databricks-labs-dqx==0.16.0"
	$(BIN)/python experiments/demo/run_pipeline.py

compuerta: install ## La compuerta de forma frente al banco adversario, con veredicto
	$(BIN)/python experiments/demo/run_compuerta.py

paleta: install ## Verificar la paleta de las figuras contra las siete comprobaciones
	$(BIN)/python -m dcgov.resultados.paleta

referencias: ## La compuerta sobre la bibliografia del informe construido
	$(BIN)/python docs/tesis/verificar_referencias.py docs/tesis/informe_v14.md

encaje: install ## Que cada figura quepa en la caja de la pagina vertical
	$(BIN)/python -m dcgov.resultados.encaje docs/resultados/catalogo/informe

catalogo: install compuerta ## Regenerar el catalogo completo de figuras del informe
	$(BIN)/pip install -q cairosvg
	$(BIN)/python experiments/eevv_2023/catalogo.py

diagramas: ## Regenerar las figuras de arquitectura (SVG y PNG) en docs/arquitectura
	$(BIN)/pip install -q cairosvg
	$(BIN)/python docs/arquitectura/generar.py

validar-contratos: install ## Validar todos los contratos contra ODCS v3.1.0 y el perfil de procedencia
	for c in contratos/*/*.odcs.yaml; do $(BIN)/dcgov validar-contrato $$c --ddi docs/fuentes/COL-DANE-EEVV-2023.xml || exit 1; done

prepare-eevv: install-dane ## Verificar, censar y seleccionar trampas sobre EEVV 2023
	@test -f data/raw/BD-EEVV-Nacimientos-2023.sav || \
		( echo "Falta data/raw/BD-EEVV-Nacimientos-2023.sav"; \
		  echo "Descargar de microdatos.dane.gov.co (catalogo 843) y ver data/README.md"; \
		  exit 1 )
	$(BIN)/python experiments/eevv_2023/prepare.py

candidatas-eevv: install ## Censar las reglas candidatas antes de registrarlas
	$(BIN)/pip install -q pycountry
	$(BIN)/python experiments/eevv_2023/candidatas.py

inject-eevv: install ## Inyectar segun el plan de EEVV 2023
	$(BIN)/dcgov inject --config experiments/eevv_2023/config.yaml

reproduce-eevv: prepare-eevv inject-eevv ## Preparar e inyectar EEVV 2023

# --- Databricks (sesion 4). Requiere la CLI de Databricks autenticada.
CATALOGO ?= az_dbk_sva
ESQUEMA  ?= dcgov
VOLUMEN  ?= eevv
VOL      := dbfs:/Volumes/$(CATALOGO)/$(ESQUEMA)/$(VOLUMEN)
LINEAS   ?= L1+L2+L3+L4+L5
DESTINO  ?= docs/resultados/sesion8
CORRIDA  ?= docs/resultados/sesion4
ADJUDICACION ?= docs/resultados/adjudicacion

crear-volumen: ## Crear esquema y volumen en Unity Catalog (una sola vez)
	-databricks schemas create $(ESQUEMA) $(CATALOGO)
	-databricks volumes create $(CATALOGO) $(ESQUEMA) $(VOLUMEN) MANAGED

subir-eevv: ## Subir corpus limpio y corrompido, ledger y nativas
	databricks fs cp --overwrite data/interim/eevv_2023.parquet $(VOL)/limpio.parquet
	databricks fs cp --overwrite data/processed/eevv_2023_corrupto.parquet $(VOL)/corrupto.parquet
	databricks fs cp --overwrite data/processed/eevv_2023_ledger.csv $(VOL)/ledger.csv
	databricks fs cp --overwrite data/processed/eevv_2023_ledger.csv.meta.json $(VOL)/ledger.csv.meta.json
	databricks fs cp --overwrite data/processed/eevv_2023_nativas.csv $(VOL)/nativas.csv

desplegar: ## Desplegar el bundle (job de lineas base)
	databricks bundle deploy -t dev --var="catalog=$(CATALOGO)" --var="schema=$(ESQUEMA)"

autoria: desplegar ## Ejecutar la superficie de autoria en Databricks: produce el contrato L4
	databricks bundle run autoria -t dev --var="catalog=$(CATALOGO)" --var="schema=$(ESQUEMA)"

pipeline: desplegar ## Ejecutar el pipeline Bronze-Silver con validacion por contrato
	databricks bundle run pipeline -t dev --var="catalog=$(CATALOGO)" --var="schema=$(ESQUEMA)"

lineas-base: desplegar ## Ejecutar las lineas base en Databricks (LINEAS=L1+L2+L3 para solo esas)
	databricks bundle run lineas_base -t dev --var="catalog=$(CATALOGO)" --var="schema=$(ESQUEMA)" \
		--notebook-params lineas="$(LINEAS)"

bloque-control: install ## El bloque de control y su auditoria, sobre corpus sintetico del DDI
	$(BIN)/python experiments/control/run_bloque_control.py

adjudicar-muestrear: install ## Muestra reproducible de las detecciones invalidas de una corrida
	$(BIN)/python experiments/eevv_2023/adjudicacion.py muestrear \
		--corrida $(CORRIDA) --salida $(ADJUDICACION)

adjudicar-calcular: install ## Precision ajustada a partir de las fichas ya adjudicadas
	$(BIN)/python experiments/eevv_2023/adjudicacion.py calcular --salida $(ADJUDICACION)

recoger: ## Traer del volumen los resultados de la ultima corrida (SALIDA=<marca de tiempo>)
	@test -n "$(SALIDA)" || ( echo "uso: make recoger SALIDA=20261003T0130Z DESTINO=docs/resultados/sesion8"; exit 1 )
	mkdir -p $(DESTINO)
	databricks fs cp -r $(VOL)/resultados/$(SALIDA) $(DESTINO) --overwrite

reproduce-all: test demo bloque-control reproduce-eevv ## Regenerar todos los resultados publicados

clean: ## Borrar artefactos derivados (nunca data/raw)
	rm -rf $(VENV) .pytest_cache .coverage build dist src/*.egg-info
	find . -name __pycache__ -type d -exec rm -rf {} + 2>/dev/null || true
	rm -rf data/interim/* data/processed/*
