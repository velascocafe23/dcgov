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

## Enmienda · 2026-10-02 · L3 redefinida como el contrato que se extrae sin leer

**Contexto.** La ronda 6 del comité dejó un solo criterio bloqueante, la evaluación, y
el jurado señaló a L3 como su parte más débil: *«rehacer L3 como contrato con tipos y
enumeraciones declaradas, y no solo con el esquema de la tabla»*.

Tenía razón, y el defecto era peor de lo que parecía desde el informe. La L3 original
declaraba cada columna como `string`, opcional y sin restricción alguna. Compilada con
el generador nativo de DQX produce **cero reglas**, comprobado. De modo que su resultado
—0 de 31 instancias— no era un hallazgo sobre los contratos sin procedencia: era un
hallazgo sobre un contrato vacío. Y dejaba una asimetría que un jurado desmonta en una
pregunta: el perfilador de L1 cubre 11 de 31 y un *contrato* cubre 0.

**Decisión.** L3 pasa a construirse desde los **metadatos estructurales del documento
instrumental**, y se redefine su papel:

| Línea | Origen de las reglas | Qué representa |
|---|---|---|
| L3 (antes) | Contrato ODCS con el esquema de la tabla | Un contrato sin procedencia |
| **L3 (ahora)** | **Contrato ODCS con los metadatos estructurales del DDI** | **El contrato con la procedencia que se extrae sin leer** |

La distinción es la que el experimento necesita y la que la taxonomía ya suponía. Un
documento instrumental trae dos clases de contenido:

- **metadatos estructurales** —el tipo de cada variable, su ancho, su rango válido, su
  lista de códigos—, que cualquier programa parsea del XML del DDI;
- **definiciones en prosa**, que hay que leer, interpretar y cruzar entre sí.

L3 recibe los primeros y nada más. L4 recibe el documento entero y lo recorre con el
proceso. Lo que queda aislado entre las dos es exactamente la contribución: no «tener
documentación» frente a «no tenerla», sino **lo que exige leerla**.

**Qué produce.** `contrato_desde_ddi` toma de cada variable `required` (cuando el
documento declara cero registros inválidos), `maxLength` (del ancho del campo) y
`pattern` (del rango válido si es numérica, de la lista de códigos si es de carácter y
la lista es un dominio cerrado). Sobre EEVV Nacimientos 2023 el generador nativo de DQX
compila de ahí **94 reglas** —32 de obligatoriedad, 1 de unicidad, 29 de dominio o
rango y 32 de longitud— frente a las 0 de la versión anterior, y gobierna las 32
columnas que el documento declara obligatorias.

**Cinco detalles que obligó la plataforma**, todos verificados ejecutando contra el
generador instalado y no leyendo su documentación. Los dos últimos los encontró la
verificación de extremo a extremo con Spark, después de escribir los dos primeros, y
cada uno por separado habría bastado para que la medición dijera algo falso:

1. **El dominio declarado viaja como patrón y no como lista.** DQX deriva de un contrato
   ODCS `is_not_null`, `is_unique`, `regex_match`, rango, longitud y formato de fecha;
   no deriva pertenencia a lista, porque el esquema de ODCS no tiene campo de
   enumeración del que hacerlo.
2. **El rango válido también.** El corpus se almacena como texto y comparar una columna
   de cadenas contra un número aborta la carga en Spark con modo estricto, que es el
   defecto que la ronda 1 encontró. El rango se escribe como expresión regular exacta,
   con una prueba que la contrasta valor por valor contra el rango que describe.
3. **El dominio se escribe en el formato en que el corpus guarda los códigos.** El DDI
   los escribe con ceros a la izquierda —`05` para Antioquia, `01` para enero— y el
   preprocesamiento los guarda sin ellos. Construido con el código del documento, el
   patrón marcaba **1742 detecciones sobre 400 filas limpias, las 400 señaladas**, en
   nueve columnas. Es el mismo hecho de formato que la instrucción de L5 ya le declara
   al modelo, y aquí se aplica con la misma función que escribió el corpus.
4. **La validación de esquema se apaga.** `generate_schema_validation` viene en `True`
   por defecto: el camino de producción compilaba 115 reglas y la extra, `has_valid_schema`,
   es la única que mira la tabla entera. Cuando falla, DQX atribuye el fallo a **todas**
   las columnas de la fila, de modo que una sola discrepancia de esquema —el `row_id`
   leído como entero, que es lo que el preparador escribe— habría dado a L3 cobertura
   perfecta sin haber visto un solo fallo. Apagarla es lo que sostiene el hecho
   registrado en el preregistro: ninguna regla que mire más de una columna.
5. **Una columna opcional no recibe dominio.** `regex_match`, que es la única forma en
   que el generador sabe expresar un dominio, **marca el nulo como fallo** —verificado
   ejecutando—, de modo que el dominio y la opcionalidad se contradicen en la misma
   columna. Manda la opcionalidad, porque es la que el documento declara. El dominio de
   esas siete columnas queda fuera del alcance de L3, y eso es un hecho sobre lo que un
   contrato estructural alcanza, no un defecto de este.

**Y una corrección de fondo, encontrada por la auditoría y no por la construcción.** La
obligatoriedad salía de `invd == 0`, el recuento de registros inválidos, que el DDI
declara en cero para **treinta y ocho de las treinta y nueve** variables: no extraía
nada, constante-izaba. El documento sí declara la opcionalidad, pero en otro sitio —en
la lista de categorías, con una cuyo código es la comilla—, y siete variables la traen.
El contrato exigía no-nulo justo donde el documento admite la celda vacía, y marcaba
**1.863 detecciones falsas sobre 2.000 filas limpias, el 79 % de las filas**. Peor que
perder cobertura: la habría **inventado**, acreditando a L3 una instancia de fila
completa que ningún metadato estructural puede alcanzar. Corregido, L3 compila **94
reglas**, y esa es la cifra que el preregistro cita.

**Alternativa descartada: tomar los tipos y los dominios de los datos observados.** Deja
a L3 sin procedencia, como estaba, pero la vuelve casi un calco del perfilador de L1 y
no añade una línea base distinta. La diferencia entre las dos sería el mecanismo y no el
origen de la especificación, que es justo lo que ADR-003 decidió que las líneas base
midieran.

**Consecuencia sobre el preregistro.** La predicción P1 estaba registrada como ya
confirmada con la L3 anterior. Esa confirmación vale para aquella L3 y no para esta, de
modo que **hay que volver a medir L1–L3** y reportar el resultado sea cual sea. La
enmienda correspondiente queda fechada en `docs/preregistro.md`, antes de medir.
