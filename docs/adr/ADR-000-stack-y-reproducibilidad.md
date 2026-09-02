# ADR-000 · Stack tecnológico y régimen de reproducibilidad

- **Estado:** aceptada
- **Fecha:** 2026-09-02
- **Decisor:** Sebastián Velasco Ardila

## Contexto

El proyecto produce un artefacto de ingeniería cuya evaluación empírica debe ser verificable por terceros. La tesis aspira a distinción y a publicación indexada, lo que impone que cualquier cifra del documento sea regenerable desde el repositorio. Además, la evaluación compara el artefacto contra líneas base implementadas en herramientas de terceros (DQX, Great Expectations, `datacontract-cli`), lo que exige que todas se ejecuten sobre el mismo corpus y se midan con la misma función.

Existe una restricción de entorno heredada: el equipo de desarrollo local opera Python 3.9, mientras que Databricks serverless corre versiones más recientes. El lector de microdatos DANE `pyreadstat` rompió compatibilidad con 3.9 a partir de la versión 1.3.

## Decisión

**Lenguaje y empaquetado.** Python empaquetado como distribución instalable (`pyproject.toml`, layout `src/`), con `requires-python >= 3.9` y dependencias pesadas aisladas en extras opcionales (`dane`, `databricks`). El núcleo de inyección y evaluación no depende de Spark ni de Databricks, y por tanto corre en la máquina de cualquier evaluador.

**Aleatoriedad.** Semilla maestra única (`GLOBAL_SEED`) y derivación determinista por etiqueta mediante BLAKE2b. Se prohíbe el uso de `random.seed()` o `np.random.seed()` globales: cada etapa recibe un generador aislado. La derivación no usa `hash()` de Python, que está aleatorizado por proceso.

**Verdad-terreno.** Toda corrupción queda anotada en un ledger con checksum SHA-256 que se verifica al cargar. Un ledger alterado falla en lugar de producir métricas silenciosamente incorrectas.

**Evaluación.** Una única función de evaluación para todas las líneas base, con acierto contado a nivel de celda `(fila, columna)` y normalización de identificadores entre formatos. Cualquier ventaja medida debe provenir de la herramienta, no del camino que tomaron sus resultados hasta la comparación.

**Orquestación de la reproducción.** `Makefile` como punto de entrada único. Regla: si una cifra del documento no sale de un target, no es reproducible y no entra al documento.

**Despliegue en Databricks.** Databricks Asset Bundles, no notebooks copiados manualmente. El entorno de ejecución queda versionado junto al código.

**Integración continua.** Verificación de estilo y pruebas en Python 3.9, 3.11 y 3.12, con umbral mínimo de cobertura, más un job dedicado que ejecuta el experimento dos veces en máquinas limpias y compara checksums.

**Licencia y cita.** Apache-2.0, `CITATION.cff` y depósito en Zenodo con DOI al momento del sometimiento del artículo.

## Alternativas consideradas

**Notebooks como artefacto principal.** Es la práctica dominante en el entorno Databricks y habría acelerado las primeras semanas. Se descarta porque el estado oculto entre celdas hace que la reproducción dependa del orden de ejecución, lo que es incompatible con el compromiso de verificabilidad. Los notebooks se conservan como capa delgada que invoca al paquete.

**Contenedor Docker como unidad de reproducción.** Ofrece mayor aislamiento que un entorno virtual. Se pospone: el núcleo no tiene dependencias del sistema operativo, y añadir Docker ahora impone fricción a un evaluador que solo quiere correr `make demo`. Se reconsiderará si aparecen dependencias nativas.

**Fijar una única versión de Python.** Simplificaría el mantenimiento, pero la matriz 3.9–3.12 documenta explícitamente la restricción de `pyreadstat` en lugar de esconderla, y protege contra suposiciones acopladas a una versión.

## Consecuencias

**Positivas.** Cualquier tercero reproduce el resultado principal con dos comandos. Las líneas base son comparables por construcción. La alteración accidental de la verdad-terreno se detecta en lugar de propagarse.

**Negativas.** El régimen impone disciplina permanente: cada experimento nuevo debe entrar como target y como prueba, lo que es más lento que explorar en un notebook. La matriz de tres versiones de Python encarece el CI.

**Riesgo abierto.** La reproducción completa depende de que el microdato EEVV 2023 siga disponible en el portal ANDA. Mitigación: depositar en Zenodo el corpus derivado —la muestra estratificada y el ledger, no el crudo— junto con su checksum, verificando previamente las condiciones de uso de la fuente.
