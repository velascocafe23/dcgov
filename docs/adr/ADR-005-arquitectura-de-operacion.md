# ADR-005 · Arquitectura de operación: cuarentena por fuente, Unity Catalog con linaje y Airflow

- **Estado:** aceptada
- **Fecha:** 2026-09-18
- **Decisor:** Sebastián Velasco Ardila
- **Diagramas:** `docs/arquitectura/` (generados por `generar.py`) · **Capítulo:** 6 del informe (V0.6)

## Contexto

ADR-003 delegó la compilación y la ejecución de las reglas a DQX, y ADR-004 fijó el lenguaje del contrato. Faltaba decidir cómo opera el artefacto en producción: dónde van las filas que no cumplen, cómo se refleja el contrato en el catálogo, quién dispara cada validación y cómo evoluciona el contrato.

## Decisiones

**1. Cuarentena con una tabla por fuente** (`<fuente>_cuarentena`). Conserva las columnas originales de la fila más, por cada incumplimiento, la regla, sus columnas, el id de la regla, sus localizadores, la versión del contrato y el id de la ejecución. Preserva el esquema de cada fuente y permite gobernar el acceso con los permisos de la tabla de origen. No hay eliminación ni corrección automática: la remediación es humana y el reingreso a Silver ocurre por reproceso.

**2. Enrutamiento por criticidad.** Una fila que incumple una regla `error` va a cuarentena; una que solo incumple reglas `warn` sigue a Silver con el incumplimiento registrado en las métricas.

**3. Unity Catalog con linaje.** Las tablas Silver y de cuarentena llevan como propiedades el id, la versión y la huella del contrato; el responsable de gobierno figura como propietario; las columnas que intervienen en reglas reciben etiquetas que remiten a ellas. El linaje se toma del que Unity Catalog captura en tiempo de ejecución hasta el nivel de columna.

**4. Tablas por nombre, nunca por ruta.** Unity Catalog no captura el linaje de columnas cuando la fuente o el destino se referencian por ruta. Toda lectura y escritura de Bronze, Silver y cuarentena usa el nombre registrado en el catálogo. El experimento de la sesión 4, que lee Parquet desde un volumen, no cumple esta regla y no la necesita; la implementación del OE3 sí.

**5. Orquestación con Apache Airflow.** Un DAG por fuente con cuatro tareas: detectar la carga en Bronze; validar el contrato, que detiene el DAG si no es válido; ejecutar en Databricks el trabajo que compila, enriquece, aplica y escribe; y publicar las métricas, con alerta cuando la tasa de cuarentena supera el umbral de la fuente. La versión del contrato se fija al inicio de cada ejecución.

**6. Ciclo de vida con versionado semántico.** La versión menor sube al agregar una regla; la mayor, al retirar una regla o cambiar su significado; la de parche, al corregir metadatos sin efecto en la ejecución. Cada versión pasa `make validar-contratos` en CI. Las reglas agregadas a mano pasan el mismo censo que las propuestas por el LLM y quedan con autoría `manual`.

**7. Modo operativo frente a protocolo de evaluación.** En operación, el responsable de gobierno acepta, rechaza, agrega, retira y ajusta reglas. En la evaluación (sección 5.1.6 del informe), la revisión se limita a aceptar o rechazar, porque el revisor conoce la taxonomía.

## Alternativas descartadas

**Una cuarentena común para todas las fuentes**, con las filas serializadas. Simplifica el tablero, pero pierde el esquema de cada fuente y obliga a permisos de acceso más amplios.

**Orquestar con Databricks Workflows en lugar de Airflow.** Reduce piezas, pero el entorno de referencia del autor y de los casos de estudio ya orquesta con Airflow; el DAG invoca trabajos de Databricks, que siguen siendo la unidad de ejecución.

**Linaje propio registrado por dcgov.** Duplicaría lo que Unity Catalog ya captura; basta con respetar la regla de las tablas por nombre.
