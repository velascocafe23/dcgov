# Todos los resultados del proyecto se regeneran desde aqui.
# Si un numero del documento no sale de un target de este archivo, no es reproducible.

PYTHON ?= python3
VENV   := .venv
BIN    := $(VENV)/bin

.PHONY: help install test lint fmt demo reproduce-spike reproduce-all clean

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

reproduce-spike: install-dane ## Reproducir el experimento sobre EEVV Nacimientos 2023
	@test -f data/raw/eevv_nacimientos_2023.sav || \
		( echo "Falta data/raw/eevv_nacimientos_2023.sav"; \
		  echo "Descargar de microdatos.dane.gov.co (catalogo 843) y ver docs/reproducibilidad.md"; \
		  exit 1 )
	$(BIN)/python experiments/spike_dane/prepare.py
	$(BIN)/dcgov inject --config experiments/spike_dane/config.yaml

reproduce-all: test demo reproduce-spike ## Regenerar todos los resultados publicados

clean: ## Borrar artefactos derivados (nunca data/raw)
	rm -rf $(VENV) .pytest_cache .coverage build dist src/*.egg-info
	find . -name __pycache__ -type d -exec rm -rf {} + 2>/dev/null || true
	rm -rf data/interim/* data/processed/*
