# ADR-003 · Compilación delegada a DQX y líneas base por origen de la especificación

- **Estado:** aceptada
- **Fecha:** 2026-09-18
- **Decisor:** Sebastián Velasco Ardila
- **Modifica:** el alcance de las sesiones 5 y 6 del ROADMAP

## Contexto

El plan original incluía, como componente central del artefacto, un compilador que traduce contratos ODCS a verificaciones ejecutables de DQX (sesión 6). Al preparar la sesión 4 se verificó que esa capacidad ya existe en dos herramientas mantenidas. DQX genera reglas de calidad desde contratos ODCS v3.x desde su versión 0.11 (diciembre de 2025), con tres modos: reglas derivadas de las propiedades del esquema, reglas DQX explícitas embebidas en el contrato y reglas en lenguaje natural interpretadas por un modelo de lenguaje, con metadata que traza cada regla al contrato. `datacontract-cli` exporta las reglas de calidad de un contrato a verificaciones de DQX. DQX incorpora además, desde la versión 0.12, generación de reglas asistida por IA a partir de las estadísticas del perfilador.

Presentar la compilación como contribución original habría sido refutable de inmediato. La evidencia acumulada del proyecto apuntaba, además, a otro lugar: el perfilador no alcanzó ningún fallo semántico en el spike, y en la sesión 3 dos reglas con fuente documental resultaron falsas frente a los datos (B8 y la candidata K15). El problema no es ejecutar reglas, sino especificarlas correctamente.

## Decisión

**La compilación se delega al generador nativo de DQX** (`DQGenerator.generate_rules_from_contract`). El proyecto no construye un compilador propio. La contribución se concentra en lo que ninguna herramienta resuelve: la especificación con procedencia documental, la compuerta de censo contra datos reales, la taxonomía que predice qué alcanza cada mecanismo y el instrumento de medición.

**Las líneas base se definen por el origen de la especificación, no por la herramienta.** Todas ejecutan sus reglas en DQX, salvo L5, de modo que el motor de ejecución es constante y la única variable es de dónde sale la regla:

| Línea | Origen de las reglas | Qué representa |
|---|---|---|
| L1 | Perfilador de DQX | Reglas inducidas de los datos |
| L2 | Generación asistida por IA de DQX, solo con estadísticas del perfil | Un modelo de lenguaje que ve los datos pero no la documentación |
| L3 | Contrato ODCS con el esquema de la tabla, compilado por DQX | Un contrato sin procedencia |
| L4 | Contrato de dcgov, compilado por DQX | Especificación con procedencia documental |
| L5 | Great Expectations con reglas manuales | Un experto con tiempo acotado |

**Controles de equidad.** L1 y L2 perfilan el corpus limpio y se aplican al corrompido, como en producción; perfilar el corrompido metería los valores inyectados en el dominio observado. El perfilador se ejecuta sin muestreo, anulando sus valores por defecto. L2 y la superficie de autoría de L4 usan el mismo modelo de lenguaje, de modo que la diferencia entre ambas no pueda atribuirse al modelo. Todas las líneas se evalúan con la misma función, con acierto por fila dentro de las columnas de la instancia y excluyendo las filas con violaciones nativas.

## Consecuencias

**Positivas.** La comparación aísla la variable de la tesis. El artefacto se apoya en una herramienta mantenida en lugar de competir con ella, lo que reduce la sesión 6 y libera tiempo para la superficie de autoría. La tesis responde de antemano a la objeción de que la compilación ya existe.

**Negativas.** La contribución depende de que L4 supere a L1–L3 por la procedencia de sus reglas y no por su motor; si no lo hace, el resultado es negativo y se reporta como tal. El proyecto queda expuesto a cambios en la API de DQX, mitigado aislando la traducción de sus resultados en `dcgov.lineas_base.extraccion`, con pruebas.

**Pendiente.** El protocolo de L5 (quién escribe las reglas manuales, con qué fuentes y con qué límite de tiempo) y la reformulación del objetivo específico que hoy menciona el compilador en el informe.

## Enmienda · 2026-09-18 · L5 redefinida como ablación de L4

L5 ya no representa reglas manuales en Great Expectations. Por decisión del autor, L5 usa el mismo modelo de lenguaje y el mismo documento que L4, pero sin el proceso de dcgov: sin localizador obligatorio por regla, sin censo contra datos reales y sin revisión humana. Se ejecuta con la generación asistida por IA de DQX, que recibe una instrucción fija, la presentación canónica del DDI (`dcgov.fuentes.ddi_como_texto`) y el esquema de la tabla limpia. Nada más.

La comparación L5 frente a L4 aísla así la contribución de la tesis: lo que aporta el proceso con procedencia sobre entregarle la documentación a un modelo de lenguaje. La independencia no depende de una instrucción al modelo sino de lo que se le entrega, que queda registrado con su huella SHA-256 en cada corrida; una prueba verifica que la instrucción no menciona la taxonomía ni el experimento.

La instrucción declara un hecho de formato que es decisión del proyecto y no del productor: los códigos se almacenan sin ceros a la izquierda. Sin esa frase, una regla escrita con el código del DDI (`05`) marcaría todos los registros de ese código por un artefacto del preprocesamiento. L4 recibirá la misma instrucción.

Se descarta la línea de reglas manuales humanas porque el autor, única persona disponible para escribirlas, conoce la taxonomía. Si más adelante se dispone de un ingeniero sin conocimiento del proyecto, puede incorporarse como L6; la función `aplicar_gx` se conserva para ese caso.
