# ADR-004 · Lenguaje de contratos: ODCS v3.1.0 con perfil de procedencia

- **Estado:** aceptada
- **Fecha:** 2026-09-18
- **Decisor:** Sebastián Velasco Ardila
- **Especificación:** `docs/contratos/perfil-procedencia.md`

## Contexto

El objetivo 2 exige un lenguaje de especificación de contratos en YAML. ADR-003 delegó la compilación al generador nativo de DQX, que lee ODCS v3.x, y ubicó la contribución en la especificación con procedencia documental. Faltaba decidir cómo se representa esa procedencia en el contrato.

ODCS v3.1.0 valida con JSON Schema estricto y rechaza campos desconocidos. Sus reglas de calidad admiten, entre otros, un `id` estable, `authoritativeDefinitions` (referencias a fuentes, con tipo, URL y descripción) y `customProperties` (pares propiedad y valor de cualquier tipo, incluidos objetos).

## Decisión

**El lenguaje de dcgov es ODCS v3.1.0 más un perfil**, no un dialecto propio ni un fork. El perfil exige que cada regla ejecutable (`type: custom`, `engine: dqx`) declare su procedencia con campos que el estándar ya tiene:

- la cita textual de la fuente, en `authoritativeDefinitions` de tipo `sourceDocumentation`;
- los localizadores, el censo contra datos reales, la revisión humana y la autoría, en `customProperties` con el prefijo `dcgov`;
- la versión exacta del documento citado, en la raíz, mediante su huella SHA-256.

**La validación tiene dos capas.** La estructural usa el JSON Schema oficial de ODCS v3.1.0, incluido en el paquete, y un JSON Schema del perfil. La semántica verifica lo que un esquema no puede: localizadores contra el documento, coherencia aritmética del censo y la compuerta según la cual ninguna regla se acepta con un censo que la devuelve a revisión.

**La procedencia viaja hasta los resultados por enriquecimiento.** Se verificó con DQX 0.16 que su generador conserva el nombre, la criticidad y los datos del contrato, pero no las `customProperties`. dcgov copia a `user_metadata` el id de la regla y sus localizadores después de compilar y antes de aplicar, y rechaza toda regla compilada sin contraparte con procedencia.

## Alternativas consideradas

**Un DSL propio en YAML.** Daba libertad total de diseño, pero obligaba a escribir el compilador que ADR-003 descartó y dejaba el contrato fuera del ecosistema ODCS.

**Procedencia en campos nuevos de primer nivel** (por ejemplo, `fuente:` dentro de la regla). ODCS v3.1.0 los rechaza; habría sido un fork de hecho.

**Procedencia en un archivo aparte, enlazado al contrato.** Separaba la regla de su justificación, que es justo lo que el proyecto sostiene que no debe ocurrir.

## Consecuencias

**Positivas.** Un contrato de dcgov es legible por cualquier herramienta ODCS, pasa `datacontract lint` y lo compila DQX sin conversión. La procedencia es verificable en CI (`make validar-contratos`) y llega a cada fila marcada. La compuerta del censo deja de ser una convención de trabajo y pasa a ser una propiedad del artefacto.

**Negativas.** El perfil depende de que DQX siga ignorando las `customProperties` sin error y propagando `user_metadata`; una prueba compara la compilación local con la salida real de DQX 0.16 guardada en `tests/fixtures/`, y avisará si cambia. El enriquecimiento es un paso más en el pipeline.

**Decisiones de arquitectura registradas para la sesión 6**, tomadas por el autor en esta sesión: la orquestación con Apache Airflow entra en el alcance; la integración con Unity Catalog incluye linaje, además de propiedades y etiquetas; la cuarentena usa una tabla por fuente.
