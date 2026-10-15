# Todos los resultados del proyecto se regeneran desde aqui.
# Si un numero del documento no sale de un target de este archivo, no es reproducible.

PYTHON ?= python3
VENV   := .venv
BIN    := $(VENV)/bin

.PHONY: recoger-autoria prepare-defunciones inject-defunciones reproduce-defunciones subir-defunciones spark-local adopcion-preparar adopcion adopcion-resumen help install test lint fmt demo demo-autoria demo-pipeline compuerta anexo-pruebas catalogo paleta referencias encaje recoger bloque-control adjudicar-muestrear adjudicar-calcular cobertura-adjudicacion diagramas validar-contratos autoria pipeline prepare-eevv candidatas-eevv inject-eevv crear-volumen subir-eevv desplegar lineas-base publicar-resultados tablero-resultados tablero-estatico tablero-publicar verificar-catalogo entrega reproducir verificar-reproduccion manifiesto recalcular exportar-recalculo recalcular-defunciones exportar-recalculo-defunciones sensibilidad aridad adoptar reproduce-eevv reproduce-all clean

help:
	@grep -E '^[a-zA-Z0-9_-]+:.*?## .*$$' $(MAKEFILE_LIST) | \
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

spark-local: install ## Dejar el entorno con pyspark de verdad (databricks-connect lo sustituye por uno que solo abre sesiones remotas)
	-$(BIN)/pip uninstall -y -q databricks-connect
	$(BIN)/pip install -q --force-reinstall --no-deps "pyspark==4.0.*"

demo-pipeline: install ## El paso Bronze-Silver ejecutado de verdad, con Spark y DQX en local
	$(BIN)/pip install -q "pyspark==4.0.*" "databricks-labs-dqx==0.16.0"
	$(BIN)/python experiments/demo/run_pipeline.py

compuerta: install ## La compuerta de forma frente al banco adversario, con veredicto
	$(BIN)/python experiments/demo/run_compuerta.py

paleta: install ## Verificar la paleta de las figuras contra las siete comprobaciones
	$(BIN)/python -m dcgov.resultados.paleta

referencias: ## La compuerta sobre la bibliografia del informe construido
	$(BIN)/python docs/tesis/verificar_referencias.py docs/tesis/informe.md

encaje: install ## Que cada figura quepa en la caja de la pagina vertical
	$(BIN)/python -m dcgov.resultados.encaje docs/resultados/catalogo/informe

anexo-pruebas: install ## Correr la suite y dejar docs/resultados/pruebas/ (resumen, csv, junit) para el anexo del informe
	$(BIN)/python experiments/eevv_2023/pruebas.py

catalogo: install compuerta ## Regenerar el catalogo completo de figuras del informe
	$(BIN)/pip install -q cairosvg
	$(BIN)/python experiments/eevv_2023/catalogo.py

diagramas: ## Regenerar las figuras de arquitectura (SVG y PNG) en docs/arquitectura
	$(BIN)/pip install -q cairosvg
	$(BIN)/python docs/arquitectura/generar.py

validar-contratos: install ## Validar todos los contratos contra ODCS v3.1.0 y el perfil de procedencia
	@# Solo `contratos/`. Los armazones que `make adoptar` deja en `borradores/`
	@# no validan a proposito, y el DDI de EEVV no sustenta sus localizadores.
	for c in contratos/eevv_2023/*.odcs.yaml; do $(BIN)/dcgov validar-contrato $$c --ddi docs/fuentes/COL-DANE-EEVV-2023.xml || exit 1; done

prepare-eevv: install-dane ## Verificar, censar y seleccionar trampas sobre EEVV 2023
	@test -f data/raw/BD-EEVV-Nacimientos-2023.sav || \
		( echo "Falta data/raw/BD-EEVV-Nacimientos-2023.sav"; \
		  echo "Descargar de microdatos.dane.gov.co (catalogo 843) y ver data/README.md"; \
		  exit 1 )
	$(BIN)/python experiments/eevv_2023/prepare.py

p9: install-dane ## Decidir P9: si el fichero publicado contradice al sistema que lo captura
	$(BIN)/python experiments/eevv_2023/p9.py

candidatas-eevv: install ## Censar las reglas candidatas antes de registrarlas
	$(BIN)/pip install -q pycountry
	$(BIN)/python experiments/eevv_2023/candidatas.py

inject-eevv: install ## Inyectar segun el plan de EEVV 2023
	$(BIN)/dcgov inject --config experiments/eevv_2023/config.yaml

reproduce-eevv: prepare-eevv inject-eevv ## Preparar e inyectar EEVV 2023

# --- Segundo caso de estudio: EEVV Defunciones no fetales 2023. Mismo codigo,
# otra configuracion (experiments/eevv_defunciones_2023/config.yaml) y otro
# registro. Para las lineas base en Databricks: make lineas-base CASO=defunciones.
prepare-defunciones: install-dane ## Verificar, censar y seleccionar trampas sobre EEVV Defunciones 2023
	@test -f data/raw/BD-EEVV-Defuncionesnofetales-2023.sav || \
		( echo "Falta data/raw/BD-EEVV-Defuncionesnofetales-2023.sav"; \
		  echo "Descargar BD-EEVV-Defunciones-2023 de microdatos.dane.gov.co (catalogo 843) y ver data/README.md"; \
		  exit 1 )
	$(BIN)/python experiments/eevv_2023/prepare.py --config experiments/eevv_defunciones_2023/config.yaml

inject-defunciones: install ## Inyectar segun el plan de EEVV Defunciones 2023
	$(BIN)/dcgov inject --config experiments/eevv_defunciones_2023/config.yaml

reproduce-defunciones: prepare-defunciones inject-defunciones ## Preparar e inyectar EEVV Defunciones 2023

subir-defunciones: ## Subir el corpus del segundo caso a su propio volumen (eevv_defunciones)
	-databricks volumes create $(CATALOGO) $(ESQUEMA) eevv_defunciones MANAGED
	databricks fs cp --overwrite data/interim/eevv_defunciones_2023.parquet $(VOL_DEF)/limpio.parquet
	databricks fs cp --overwrite data/processed/eevv_defunciones_2023_corrupto.parquet $(VOL_DEF)/corrupto.parquet
	databricks fs cp --overwrite data/processed/eevv_defunciones_2023_ledger.csv $(VOL_DEF)/ledger.csv
	databricks fs cp --overwrite data/processed/eevv_defunciones_2023_ledger.csv.meta.json $(VOL_DEF)/ledger.csv.meta.json
	databricks fs cp --overwrite data/processed/eevv_defunciones_2023_nativas.csv $(VOL_DEF)/nativas.csv

# --- Reproducibilidad por terceros. Ver REPRODUCIR.md.
manifiesto: install ## Escribir el manifiesto de reproduccion desde el arbol actual
	$(BIN)/python -m dcgov.reproducibilidad manifiesto --corrida $(CORRIDA)

verificar-reproduccion: install ## Comparar este arbol con el manifiesto publicado
	$(BIN)/python -m dcgov.reproducibilidad verificar

# El manifiesto comprueba que lo publicado siga siendo lo publicado; esto
# comprueba que lo publicado salga de donde dice. Son dos preguntas y la segunda
# es la que un jurado hace primero. No necesita el .sav ni Databricks: el ledger
# exportado y las detecciones archivadas bastan.
recalcular: install ## Recalcular la tabla publicada desde el ledger exportado, sin la fuente
	$(BIN)/python -m dcgov.recalculo verificar --corrida $(CORRIDA) --paquete $(RECALCULO)

exportar-recalculo: install ## (una vez, con los microdatos presentes) producir el paquete que hace posible `make recalcular`
	$(BIN)/python -m dcgov.recalculo exportar \
		--ledger data/processed/eevv_2023_ledger.csv \
		--excluidas data/processed/eevv_2023_nativas.csv \
		--destino $(RECALCULO)

recalcular-defunciones: install ## Recalcular la tabla publicada del segundo caso desde su ledger exportado, sin la fuente
	$(BIN)/python -m dcgov.recalculo verificar --corrida docs/resultados/defunciones \
		--paquete $(RECALCULO)/defunciones --registro dcgov.taxonomies.eevv_defunciones_2023

exportar-recalculo-defunciones: install ## (una vez, con los microdatos presentes) el paquete de recalculo del segundo caso
	$(BIN)/python -m dcgov.recalculo exportar \
		--ledger data/processed/eevv_defunciones_2023_ledger.csv \
		--excluidas data/processed/eevv_defunciones_2023_nativas.csv \
		--destino $(RECALCULO)/defunciones
	cp data/processed/eevv_defunciones_2023_trampas_conteo.csv docs/resultados/defunciones/bloque_de_control.csv
	cp data/processed/eevv_defunciones_2023_censo.csv docs/resultados/defunciones/censo.csv

entrega: ## El paquete de la entrega desde el commit actual (dist/dcgov-<version>-entrega.zip); arbol limpio
	$(BIN)/python scripts/empaquetar_entrega.py

reproducir: install ## Lo que un tercero corre sin descargar nada: pruebas, demos, recalculo y verificacion
	$(BIN)/pytest -q
	$(BIN)/python experiments/demo/run_demo.py
	$(BIN)/python experiments/demo/run_autoria.py
	$(BIN)/python experiments/demo/run_compuerta.py
	$(BIN)/python experiments/control/run_bloque_control.py
	$(BIN)/dcgov validar-contrato contratos/eevv_2023/ejemplo_lenguaje.odcs.yaml --ddi docs/fuentes/COL-DANE-EEVV-2023.xml
	$(BIN)/python -m dcgov.reproducibilidad verificar
	$(BIN)/python experiments/eevv_2023/sensibilidad.py --corrida $(CORRIDA) --registro $(REGISTRO)
	@echo
	@echo "Entorno de esta reproduccion:"
	@$(BIN)/python -m dcgov.reproducibilidad entorno
	@echo
	@# El recalculo va al final a proposito. Falla mientras el paquete no se haya
	@# producido, y esa es la verdad; pero ponerlo antes dejaba inalcanzable la
	@# verificacion del manifiesto, que si se puede hacer hoy. Un tercero merece
	@# los dos veredictos, no solo el primero que falle.
	$(MAKE) recalcular
	$(MAKE) recalcular-defunciones

adoptar: install ## Arrancar dcgov sobre una fuente propia (FUENTE=plantilla/mi_fuente.yaml)
	@test -n "$(FUENTE)" || ( echo "uso: make adoptar FUENTE=plantilla/mi_fuente.yaml"; \
		echo "parta de plantilla/fuente.ejemplo.yaml"; exit 1 )
	$(BIN)/python plantilla/adoptar.py $(FUENTE)

# --- Databricks (sesion 4). Requiere la CLI de Databricks autenticada.
CATALOGO ?= az_dbk_sva
ESQUEMA  ?= dcgov
VOLUMEN  ?= eevv
VOL      := dbfs:/Volumes/$(CATALOGO)/$(ESQUEMA)/$(VOLUMEN)
VOL_DEF  := dbfs:/Volumes/$(CATALOGO)/$(ESQUEMA)/eevv_defunciones
# CASO=nacimientos (primer caso, por omision) o CASO=defunciones (segundo caso):
# fija fichero del DDI, registro, manual y volumen de los jobs de autoria y lineas base.
CASO     ?= nacimientos
ifeq ($(CASO),defunciones)
TOPE_TOKENS ?= 32000
FICHERO  := F38
REGISTRO_NB := dcgov.taxonomies.eevv_defunciones_2023
MANUAL_CASO := ../docs/fuentes/MINSALUD-RUAF-ND.defunciones.txt
VOLUMEN_NB := /Volumes/$(CATALOGO)/$(ESQUEMA)/eevv_defunciones
else
TOPE_TOKENS ?= 16000
FICHERO  := F35
REGISTRO_NB := dcgov.taxonomies.eevv_nacimientos_2023
MANUAL_CASO := ../docs/fuentes/MINSALUD-RUAF-ND.nacimientos.txt
VOLUMEN_NB := /Volumes/$(CATALOGO)/$(ESQUEMA)/$(VOLUMEN)
endif
LINEAS   ?= L1+L2+L3+L4+L5
DESTINO  ?= docs/resultados/sesion8
CORRIDA  ?= docs/resultados/sesion10
ADJUDICACION ?= docs/resultados/adjudicacion
RECALCULO ?= docs/resultados/recalculo
ARIDAD   ?= docs/resultados/aridad
SENSIBILIDAD ?= docs/resultados/sensibilidad
DDI      ?= docs/fuentes/COL-DANE-EEVV-2023.xml
REGISTRO ?= dcgov.taxonomies.eevv_nacimientos_2023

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

autoria: desplegar ## Ejecutar la superficie de autoria en Databricks: produce el contrato L4 (MANUAL= sin manual; CASO=defunciones)
	databricks bundle run autoria -t dev --var="catalog=$(CATALOGO)" --var="schema=$(ESQUEMA)" \
		--notebook-params manual="$(MANUAL)",fichero="$(FICHERO)",tabla="$(CASO)",volumen="$(VOLUMEN_NB)",tope_tokens="$(TOPE_TOKENS)"

pipeline: desplegar ## Ejecutar el pipeline Bronze-Silver con validacion por contrato
	databricks bundle run pipeline -t dev --var="catalog=$(CATALOGO)" --var="schema=$(ESQUEMA)"

CONTRATO_L4 ?= contrato_l4.yaml
MANUAL   ?= $(MANUAL_CASO)
# MANUAL= (vacio) mide sin el segundo documento, como en las sesiones 8 y 9.

lineas-base: desplegar ## Ejecutar las lineas base en Databricks (LINEAS=L1+L2+L3 para solo esas; CONTRATO_L4=... para L4; MANUAL= sin manual; CASO=defunciones)
	databricks bundle run lineas_base -t dev --var="catalog=$(CATALOGO)" --var="schema=$(ESQUEMA)" \
		--notebook-params lineas="$(LINEAS)",contrato_l4="$(CONTRATO_L4)",manual="$(MANUAL)",fichero="$(FICHERO)",registro="$(REGISTRO_NB)",tabla="$(CASO)",volumen="$(VOLUMEN_NB)",tope_tokens="$(TOPE_TOKENS)"

bloque-control: install ## El bloque de control y su auditoria, sobre corpus sintetico del DDI
	$(BIN)/python experiments/control/run_bloque_control.py

adjudicar-muestrear: install ## Muestra reproducible de las detecciones invalidas de una corrida
	$(BIN)/python experiments/eevv_2023/adjudicacion.py muestrear \
		--corrida $(CORRIDA) --salida $(ADJUDICACION)

# Sensibilidad del criterio de acierto. Reevalua las detecciones ya guardadas de
# una corrida con los dos criterios -celda estricta y campos declarados- y no
# vuelve a correr ninguna linea base. Exige el ledger, que no se versiona: sin
# el, el guion sale con codigo distinto de cero y nombra la orden que lo produce.
# La salida va a $(SENSIBILIDAD) y no dentro de $(CORRIDA), por lo mismo que la
# aridad: el manifiesto firma la evidencia de una corrida publicada fichero a
# fichero, y anadirle uno derivado la deja sin reproducir.
#
# Sin ledger el guion escribe `cota.csv` y no `sensibilidad.csv`: son dos
# tablas con esquemas distintos, y compartir nombre convertia el manifiesto en
# una trampa -firmada la cota, correr la medicion dejaba el arbol en NO
# REPRODUCIDO-.
sensibilidad: install ## Comparar el criterio de acierto relajado contra el estricto sobre CORRIDA
	$(BIN)/python experiments/eevv_2023/sensibilidad.py --corrida $(CORRIDA) \
		--registro $(REGISTRO) --salida $(SENSIBILIDAD)/sensibilidad.csv

# El --ddi no es opcional por comodidad: sin el esquema real de la tabla, toda
# regla que decide con una expresion SQL sale con aridad desconocida en vez de
# con una aridad adivinada, y la cifra del cruce deja de significar algo.
#
# Las tablas van a $(ARIDAD) y no dentro de $(CORRIDA): la evidencia de una
# corrida publicada esta firmada en el manifiesto fichero a fichero, y anadirle
# uno derivado la deja sin reproducir hasta que alguien decida volver a firmarla.
aridad: install ## Aridad de las reglas de cada linea, cruzada con la de la instancia que cubren
	$(BIN)/python -m dcgov.evaluation.aridad --corrida $(CORRIDA) \
		--ddi $(DDI) --registro $(REGISTRO) --salida $(ARIDAD)

cobertura-adjudicacion: install ## Medir por simulacion si el intervalo cubre lo que dice cubrir
	$(BIN)/python experiments/adjudicacion/cobertura_del_intervalo.py --reps 2000

adjudicar-calcular: install ## Precision ajustada a partir de las fichas ya adjudicadas (CORRIDA=docs/resultados/sesion10 usa su carpeta adjudicacion/)
	$(BIN)/python experiments/eevv_2023/adjudicacion.py calcular --salida $(if $(CORRIDA),$(CORRIDA)/adjudicacion,$(ADJUDICACION))

verificar-catalogo: desplegar ## Leer de Unity Catalog las propiedades, etiquetas y linaje que dejo la ultima carga
	-databricks bundle run verificar_catalogo -t dev --var="catalog=$(CATALOGO)" --var="schema=$(ESQUEMA)"
	mkdir -p docs/resultados/catalogo_uc
	databricks fs cp dbfs:/Volumes/$(CATALOGO)/$(ESQUEMA)/eevv/verificacion_catalogo.json docs/resultados/catalogo_uc/verificacion.json --overwrite

publicar-resultados: desplegar ## Escribir los resultados de las corridas en tablas y vistas
	databricks bundle run publicar_resultados -t dev --var="catalog=$(CATALOGO)" --var="schema=$(ESQUEMA)"

tablero-resultados: ## Generar el .lvdash.json del tablero para CATALOGO.ESQUEMA
	$(BIN)/python observabilidad/generar_tablero.py --catalogo $(CATALOGO) --esquema $(ESQUEMA)

tablero-estatico: install ## El tablero como una pagina autocontenida desde docs/resultados (docs/tablero/index.html)
	$(BIN)/python observabilidad/tablero_estatico.py

tablero-publicar: tablero-resultados ## Crear o actualizar el tablero en el espacio de trabajo (WAREHOUSE=<id>)
	@test -n "$(WAREHOUSE)" || ( echo "uso: make tablero-publicar WAREHOUSE=<id del almacen SQL>"; \
		echo "listarlos: databricks warehouses list"; exit 1 )
	$(BIN)/python observabilidad/publicar_tablero.py --warehouse $(WAREHOUSE) --publicar

recoger: ## Traer del volumen los resultados de la ultima corrida (SALIDA=<marca de tiempo>; CASO=defunciones para el segundo caso)
	@test -n "$(SALIDA)" || ( echo "uso: make recoger SALIDA=20261003T0130Z DESTINO=docs/resultados/sesion8"; exit 1 )
	mkdir -p $(DESTINO)
	databricks fs cp -r dbfs:$(VOLUMEN_NB)/resultados/$(SALIDA) $(DESTINO) --overwrite

recoger-autoria: ## Traer del volumen la autoria (contrato L4, acta, cola) del caso (CASO=defunciones)
	mkdir -p $(DESTINO)/autoria
	databricks fs cp -r dbfs:$(VOLUMEN_NB)/autoria $(DESTINO)/autoria --overwrite

reproduce-all: test demo bloque-control reproduce-eevv ## Regenerar todos los resultados publicados

clean: ## Borrar artefactos derivados (nunca data/raw)
	rm -rf $(VENV) .pytest_cache .coverage build dist src/*.egg-info
	find . -name __pycache__ -type d -exec rm -rf {} + 2>/dev/null || true
	rm -rf data/interim/* data/processed/*

# --- Estudio de adopcion: el proceso sobre fuentes ajenas, de principio a fin y en local.
adopcion-preparar: install ## Descargar una fuente ajena y armar su documento con localizadores (FUENTE=experiments/adopcion/fuentes/x.yaml)
	@test -n "$(FUENTE)" || ( echo "uso: make adopcion-preparar FUENTE=experiments/adopcion/fuentes/secop_ii.yaml"; exit 1 )
	$(BIN)/pip install -q requests pdfplumber
	$(BIN)/python experiments/adopcion/preparar.py $(FUENTE)

adopcion: install ## Correr la superficie de autoria sobre una fuente preparada (FUENTE=...); modelo en Databricks, censo en Spark local
	@test -n "$(FUENTE)" || ( echo "uso: make adopcion FUENTE=experiments/adopcion/fuentes/secop_ii.yaml"; exit 1 )
	$(BIN)/pip install -q -e ".[spark]"
	$(BIN)/python experiments/adopcion/correr.py $(FUENTE)

adopcion-resumen: install ## La tabla del estudio de adopcion desde docs/resultados/adopcion/*/resumen.json
	$(BIN)/python experiments/adopcion/resumen.py
