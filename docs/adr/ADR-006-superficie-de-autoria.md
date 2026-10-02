# ADR-006 · Superficie de autoría: el proceso que produce el contrato

- **Estado:** aceptada
- **Fecha:** 2026-10-02
- **Decisor:** Sebastián Velasco Ardila
- **Implementación:** `src/dcgov/autoria/` · **Operación:** `src/dcgov/operacion/`
- **Antecedentes:** [ADR-003](ADR-003-compilacion-nativa-y-lineas-base.md) (la compilación se delega a DQX), [ADR-004](ADR-004-lenguaje-de-contratos.md) (el lenguaje del contrato), [ADR-005](ADR-005-arquitectura-de-operacion.md) (la arquitectura de operación)

## Contexto

ADR-004 fijó cómo se escribe un contrato con procedencia, pero no quién lo escribe. Esa es la contribución central del trabajo: el estado del arte resuelve la ejecución y la compilación de reglas, y deja sin resolver de dónde salen las que relacionan variables y cómo se establece que son correctas antes de ejecutarlas (apartado 4.2 del informe).

La exploración empírica dejó dos hechos que condicionan el diseño. El primero: una regla puede tener localizador en el documento y aun así ser falsa. La versión original de B8 citaba el DDI y fallaba en 615 registros oficiales porque ignoraba los partos múltiples; la candidata K15 lo leía literalmente y la muestra la contradecía en el 96 %. El segundo: ninguna de las líneas base medidas en la sesión 4 cubrió una sola relación entre campos, de modo que el aporte, si existe, está exactamente ahí.

## Decisión

**La superficie de autoría es un recorrido de cuatro pasos, y ninguno es opcional.**

```
contexto base ──> el proponente escribe ──> censo contra datos ──> revisión ──> contrato
```

**1. El contexto base es lo único que recibe el proponente.** La documentación instrumental de la fuente y el esquema de la tabla. Ni la taxonomía, ni el ledger, ni el corpus corrompido. La independencia del contrato evaluado no descansa en una instrucción al modelo sino en lo que la clase `ContextoBase` entrega, y queda registrada con su huella SHA-256 en cada corrida.

**2. El filtro de forma descarta, no enmienda.** Una propuesta sin cita del documento, con localizadores que no existen, con columnas inventadas, con una dimensión fuera del estándar o con una expresión que no es una condición sobre la fila se descarta con su motivo. Corregir aquí la salida del modelo trasladaría al contrato el criterio de quien escribe el código del framework, que es justo lo que el experimento no puede permitirse.

**3. El censo es la compuerta.** Cada propuesta se ejecuta sobre el corpus **limpio** y se mide qué proporción de los registros evaluables ya la viola antes de inyectar nada. Una tasa por encima del umbral devuelve la propuesta a revisión. El censo usa la misma semántica de tres valores que DQX aplica en Spark —una fila pasa si la expresión es `TRUE`, falla si es `FALSE` y no es evaluable si es `NULL`—, verificada contra la implementación de `sql_expression`, que documenta *fail if expression evaluates to False*.

**4. La revisión decide y queda escrita en el contrato.** Ninguna regla entra sin una decisión con revisor, fecha y justificación, y el validador rechaza una regla aceptada cuyo censo la devuelve a revisión (ADR-004), de modo que el límite se verifica en dos lugares independientes.

**Modo operativo y protocolo de evaluación son el mismo código con distinta restricción.** En operación, quien gobierna los datos acepta, rechaza, agrega y retira. En la evaluación, `modo="evaluacion"` restringe la revisión a aceptar lo que el censo avala, porque el revisor es también el autor de la taxonomía contra la que se mide el contrato. La restricción vive en el código y no en la disciplina del revisor.

**La diferencia entre L4 y L5 es el proceso, no el enunciado.** Las dos líneas comparten `INSTRUCCION_BASE` palabra por palabra —una prueba lo verifica— y el mismo documento. Lo único que L4 agrega es `EXIGENCIA_PROCEDENCIA`: citas obligatorias, expresión ejecutable y el compromiso de pasar por el censo. Si la comparación favorece a L4, el aporte es atribuible a eso y no a un enunciado más afortunado del problema.

## Alternativas descartadas

**Que el LLM proponga y el autor redacte el contrato.** Es lo que hace cualquiera en la práctica, y es exactamente lo que invalida el experimento: el autor conoce la taxonomía.

**Censar contra el corpus corrompido.** Mediría la detección, no la corrección de la regla, y acoplaría la autoría a la verdad-terreno.

**Dejar que el modelo corrija sus propias propuestas en una segunda vuelta.** Mejoraría el resultado de L4 a costa de hacerlo incomparable con L5, que no tiene esa vuelta. La reformulación de una regla refutada es una decisión humana del ciclo de vida, no un paso automático de la autoría.

**Un umbral de cero violaciones nativas.** Habría rechazado reglas correctas: los datos oficiales contienen errores reales, y las 37 violaciones de la B8 reformulada son registros que contradicen al propio instrumento. El umbral del 1 % distingue una regla mal formulada de datos con fallos.

## Consecuencias

**Positivas.** El contrato de L4 es reproducible y auditable: la entrada del modelo, su respuesta cruda, la cola de revisión con la evidencia del censo y el acta con lo rechazado y su motivo quedan guardados en cada corrida. El censo corre en SQL real tanto en CI (DuckDB sobre el corpus de prueba) como en Databricks (Spark sobre el corpus completo), con la misma lógica de tres valores. La demo `make demo-autoria` reproduce el caso B8 en veinte segundos sin red: dos reglas que citan el documento, y solo los datos las distinguen.

**Negativas.** El proceso depende de que el modelo devuelva YAML bien formado; cuando no lo hace, la propuesta se pierde en vez de recuperarse, y eso cuenta en contra de L4 en la medición. Es el precio de no enmendar. El censo multiplica el costo de la autoría por el número de propuestas, porque cada una recorre el corpus una vez.

**Abierta.** El umbral del 1 % sigue siendo provisional hasta el preregistro, y con él la decisión de cuántas propuestas pedirle al modelo en una corrida.
