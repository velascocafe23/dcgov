# Preregistro del experimento

**Estado:** fijado, con cinco enmiendas fechadas y el veredicto definitivo del 2026-10-08 · **Fecha:** 2026-10-02 · **Versión:** 1.0

Este documento fija, **antes de medir L4 y L5**, qué se compara, cómo se mide y qué resultado confirmaría o refutaría la hipótesis. Se escribe ahora porque las tres primeras líneas base ya están medidas y las dos restantes no: comprometerse después de ver los resultados invalidaría la comparación.

Lo que aquí se fije solo cambia con una enmienda fechada al final del documento, que diga qué cambió y por qué.

## 1. Hipótesis

**H1.** Un contrato producido por el proceso de dcgov (documentación de la fuente, citas obligatorias, censo contra datos reales y revisión humana) cubre instancias de fallo que las alternativas no cubren, y en particular las que relacionan dos o más variables.

**H2 (la que pone a prueba la contribución).** Ese contrato cubre más instancias que el mismo modelo de lenguaje con el mismo documento **sin** el proceso. Si H2 no se sostiene, la contribución del trabajo no es el proceso sino la documentación, y así debe reportarse.

## 2. Unidades y tratamientos

**Unidad experimental:** la instancia de la taxonomía (31 evaluables en EEVV 2023; B1 queda fuera mientras falte el catálogo DIVIPOLA).

**Unidad de detección:** el par formado por el registro y la instancia vulnerada. Una detección acierta cuando señala el registro corrompido por alguna de las columnas que la instancia declara (apartado 5.1.2 del informe).

| Línea | Origen de las reglas | Medida |
|---|---|---|
| L1 | Perfilador de DQX | ya medida |
| L2 | IA de DQX con estadísticas del perfil | ya medida |
| L3 | Contrato ODCS con los metadatos estructurales del DDI | **pendiente de volver a medir** (enmienda 1) |
| L4 | Contrato de dcgov: LLM + DDI + citas + censo + revisión | **pendiente** |
| L5 | Mismo LLM y mismo DDI, sin el proceso | **pendiente** |

Todas ejecutan en DQX sobre el mismo corpus corrompido y se evalúan con la misma función. L4 y L5 usan el mismo modelo y comparten el enunciado del problema palabra por palabra, verificado por una prueba automática.

## 3. Variables dependientes

1. **Cobertura por instancia.** Proporción de registros corrompidos de una instancia que la línea detecta. Una instancia se considera cubierta cuando esa proporción alcanza al menos la mitad.
2. **Precisión.** Proporción de detecciones válidas.
3. **Tasa de falsos positivos.** Proporción de registros limpios con al menos una detección inválida, excluidos los que tienen violaciones nativas.
4. **Tasa sobre el bloque de control.** Proporción de los 900 casos legítimos que la línea señala.
5. **Esfuerzo de especificación.** Para L4 y L5: tiempo de la corrida, tokens de entrada y de salida, y número de propuestas descartadas.

## 4. Predicciones

Se registran antes de medir. Cada una lleva la condición que la refutaría, porque una predicción sin ella no es falsable y no pertenece a un preregistro; las de P1 y P2 se escribieron después de medir esas dos, y la Enmienda 2 lo declara.

Las dos primeras ya tienen evidencia de L1–L3 y se vuelven a medir con la L3 enmendada: P1 quedó confirmada con la L3 anterior (0 de 11 instancias multicampo cubiertas por las tres líneas) y P2 también (L1 cubre 8 de 14 instancias de F12 y ninguna de las de once o más categorías). Las demás son las que el experimento pone a prueba.

| # | Predicción | Qué la refutaría |
|---|---|---|
| P1 | Ninguna línea que no lea las definiciones en prosa (L1, L2, L3) cubre una instancia que relacione dos o más variables | Que alguna de las tres cubra una instancia multicampo: la afirmación central del trabajo quedaría refutada, y habría que explicar con qué evidencia la cubrió sin leer el documento |
| P2 | L1 cubre instancias de dominio declarado solo cuando el dominio observado coincide con el declarado, y no las de alta cardinalidad | Que cubra una instancia cuyo dominio declarado no aparezca entero en la muestra, o una de alta cardinalidad: el perfilador estaría leyendo el dominio de algún sitio que no son los datos |
| P3 | **L4 cubre al menos una instancia de relación entre campos** | Que L4 no cubra ninguna: la contribución no alcanzaría su objetivo |
| P4 | **L4 cubre más instancias que L5** | Que L5 iguale o supere a L4: el aporte sería la documentación, no el proceso |
| P5 | La precisión de L4 no es menor que la de L1 | Que L4 marque más registros válidos que el perfilador |
| P6 | L4 no señala más del 1 % del bloque de control | Que lo supere: el contrato acusaría casos legítimos raros |
| P7 | El censo devuelve a revisión al menos una propuesta de L4 | Que ninguna se devuelva: la compuerta no estaría ejerciendo función en este caso |
| P8 | La L3 enmendada cubre instancias de dominio y de obligatoriedad de un solo campo, y **ninguna** de las que relacionan dos o más | Que cubra alguna multicampo: la predicción de la faceta de alcance quedaría refutada y habría que explicar con qué metadato estructural lo logró |
| P9 | El fichero publicado de 2023 contiene registros con `n_hijosv` ≥ 20, que el sistema de captura declara que no admite | Que no contenga ninguno: la lista de categorías del DDI sería declarada y no observada, el conflicto entre los dos documentos no alcanzaría al dato, y la instancia correspondiente no se registra |

**P4 es la predicción central.** Si se refuta, el trabajo reporta un resultado negativo y discute qué parte del proceso no aportó.

**P9 es de otra clase que las ocho anteriores.** No predice lo que hará una línea base, sino lo que contiene la fuente, y la decide una consulta sobre el corpus sin ejecutar ninguna línea. Está aquí porque de ella depende si el conflicto que la Enmienda 3 encontró entre dos documentos del productor alcanza al dato o se queda en los documentos, y porque esa decisión tenía que quedar escrita antes de mirar.

## 5. Procedimiento

1. El corpus y el ledger están fijados desde la primera corrida de líneas base (ledger `09c89895`, 50.001 registros, 3.100 corrompidos en 31 instancias, 900 casos de control).
2. **L4:** se ejecuta `make autoria` con `modo=evaluacion`. La revisión se limita a aceptar lo que el censo avala. Se guardan la entrada del modelo con su huella, su respuesta cruda, la cola de revisión y el acta.
3. **L5:** se ejecuta la línea en `notebooks/lineas_base.py`, con el mismo modelo y el mismo documento, sin el proceso.
4. Ambas se aplican al corpus corrompido con DQX y se evalúan con `evaluate(campos=...)`.
5. Los resultados se versionan en `docs/resultados/` junto con las reglas generadas.

**Orden de ejecución:** L5 antes que L4, para que la configuración de L4 no pueda ajustarse a la vista del resultado de su comparador.

## 6. Parámetros fijados antes de medir

| Parámetro | Valor | Justificación |
|---|---|---|
| Modelo | `databricks-claude-sonnet-4-5` | El mismo para L2, L4 y L5 |
| Temperatura | 0 | Reduce la varianza entre réplicas |
| Umbral de revisión del censo | 1 % | Con él, B8 original (1,23 %) dispara y la reformulada (0,18 %) no |
| Umbral de cobertura | 50 % de los registros de la instancia | Evita atribuir cobertura a aciertos incidentales |
| Réplicas | 3 por línea, con semillas distintas | Se reporta la mediana y el rango |
| Muestra | 50.001 registros, estratificada por departamento | Fijada antes de la primera medición |

## 7. Qué no se decide aquí

- **El catálogo DIVIPOLA.** Mientras falte, B1, K16 y K18 quedan fuera y así se reporta.
- **El segundo caso de estudio (USAFacts).** Tendrá su propio preregistro cuando se defina su taxonomía.
- **El protocolo de esfuerzo de especificación con un ingeniero humano.** Si se consigue a alguien sin conocimiento del proyecto, entra como L6 con su propio preregistro.

## 8. Amenazas reconocidas

- **Circularidad.** El oráculo usa los predicados de las instancias, y el contrato evaluado lo escribe un modelo sin acceso a ellos (defensa A + B del apartado 5.1.6).
- **Una sola fuente documental.** La generalización a fuentes sin documentación formal no se afirma.
- **Variabilidad del modelo.** Se mitiga con temperatura cero y tres réplicas; el rango se reporta.
- **El proceso puede perder propuestas bien intencionadas.** Una respuesta mal formada se descarta en vez de recuperarse, y eso cuenta en contra de L4. Es deliberado y se reporta.

---

## Enmiendas

### Enmienda 1 · 2026-10-02 · L3 se rehace desde los metadatos del DDI, antes de volver a medir

**Qué cambia.** La línea base L3 dejaba cada columna declarada como texto, opcional y sin
restricción. Compilada con el generador nativo de DQX produce **cero reglas**, comprobado
con el generador instalado. Su resultado de 0 sobre 31 instancias no medía, por tanto, lo
que el experimento quería medir: medía un contrato vacío.

L3 pasa a construirse con los metadatos estructurales que el DDI declara y que cualquier
programa parsea (tipo, ancho, rango válido y lista de códigos), de donde el generador
compila 94 reglas. Lo que L3 **no** recibe, y es lo que el experimento aísla, son las
definiciones en prosa: las que hay que leer y cruzar entre sí para enunciar que un parto
por cesárea atendido por una partera en un domicilio es imposible.

**Por qué, y por qué ahora.** Lo pidió el jurado académico en la ronda 6 de revisión
interna, y la razón es de validez y no de forma: una línea base artificialmente débil
convierte el resultado en un hombre de paja, y la afirmación del trabajo solo pesa si se
contrasta contra la versión más fuerte de la alternativa.

**Qué obliga.**

1. **Volver a medir L1, L2 y L3** sobre el mismo corpus congelado y con la misma función
 de evaluación. Las cifras de L1 y L2 no cambian (no se tocó nada suyo), pero se
 reportan de la misma corrida para que la comparación sea una sola.
2. **P1 deja de estar confirmada** y vuelve a ser una predicción abierta. Su confirmación
 anterior vale para la L3 anterior y se reporta como tal.
3. **Se registra P8**, que es la predicción nueva que esta enmienda hace falsable.

**Lo que ya se sabe y no es una medición.** Antes de medir está comprobado, sobre el
generador y no sobre los datos, que de las 94 reglas que L3 compila **ninguna mira más
de una columna**, y que quedan gobernadas las 32 columnas que el documento declara
obligatorias; las siete que declara opcionales quedan sin regla, por lo que la enmienda
de ADR-003 explica. Es un hecho sobre
lo que el mecanismo puede expresar, anterior a lo que detecte; se registra aquí para que
no se lea después como si fuera un resultado del experimento. Una prueba automática lo
verifica en cada ejecución de la suite.

**Lo que esta enmienda no toca.** El corpus, el ledger, la función de evaluación, el
umbral de cobertura, el bloque de control ni ninguna de las demás líneas base.

**Decisión del corte de dominio.** Una lista de más de 60 categorías se trata como
catálogo abierto y no como dominio cerrado: `cod_munic` trae 536 códigos de municipio y
`otro_sit`, 540 cadenas de texto libre recogidas en campo, y convertirlas en regla
produciría un rechazo por cada valor que el documento no alcanzó a listar. El DDI no
distingue un dominio de un catálogo, de modo que el corte es una decisión del
experimento y queda declarada aquí. Afecta a tres variables de treinta y nueve (`cod_munic`, `codmunre` y `otro_sit`) y a
ninguna instancia que L3 pudiera alcanzar: las tres de catálogo externo (B1, K16, K18)
ya están fuera por faltar DIVIPOLA.

### Enmienda 2 · 2026-10-03 · P1 y P2 reciben la condición de refutación que les faltaba

**Qué cambia.** La columna «Qué la refutaría» de P1 y P2 no traía una condición de
refutación: traía el estado de la predicción, «Confirmada con la L3 anterior (0 de 11)»,
«Ya confirmada: cubre 8 de 14 de F12».  Pasa a traer, como las otras seis, el resultado
concreto que las dejaría refutadas. El estado se conserva, movido al párrafo que encabeza
el apartado.

**Por qué, y por qué esto no es mover la portería.** Una predicción sin condición de
refutación no es falsable, y un preregistro que admita una deja de servir para lo que
existe: no se puede comprobar después si el resultado la contradijo. El reproche vino de
una evaluación adversaria del documento construido, que lo encontró en la página en que el
jurado lo lee.

Las dos predicciones **ya estaban medidas** cuando se enmienda esto, y por eso conviene ser
explícito sobre qué se hizo y qué no. No se relajó ningún criterio ni se cambió el
enunciado de ninguna de las dos: el enunciado es el mismo carácter por carácter, y lo que
se escribió en la columna vacía es la negación de ese enunciado, que es la única condición
de refutación que admite. Lo que sí hay que declarar es que se escribió **después** de
medir, de modo que no cumple la función que cumpliría escrita antes: para P1 y P2, la
condición documenta el criterio y no lo preinscribe. Para las seis restantes (entre ellas
P4, la central, y P8, que mide la L3 enmendada)  sigue escrita antes de medir.

**Qué no toca.** El enunciado de las ocho predicciones, el corpus, el ledger, la función de
evaluación, los umbrales, el bloque de control y las líneas base.

### Enmienda 3 · 2026-10-03 · Oráculo independiente, antes de medir L4 y L5

**Qué cambia.** Se incorporan dos documentos de terceros como fuente de
procedencia, junto al DDI que ya se usaba: el manual de usuarios del módulo de
nacimientos y defunciones del RUAF-ND (Ministerio de Salud y Protección Social,
V3.0, junio de 2026) y la metodología de Estadísticas Vitales (DANE, DCD). El contraste de los
tres, variable por variable, está en
[`docs/fuentes/oraculo_independiente.md`](fuentes/oraculo_independiente.md).

Y se añade una estratificación que antes no existía. Cada instancia queda marcada
según **de quién** es el documento que la funda:

- *procedencia del productor*: el predicado sale de un documento que el autor no
 escribió, y el autor no eligió el umbral. Hoy: `B4` por el cruce peso/talla ×
 gestación de la metodología, `B30` corroborada por el RUAF-ND, y los dominios
 de `n_emb` y `edad_padre`, que el DDI no declaraba;
- *procedencia del autor*: el predicado lo formuló el autor leyendo el DDI, que es
 el estado de las demás.

La cobertura de L4 se reporta **por separado sobre el primer estrato**, y esa
cifra es la que responde a la objeción de circularidad, porque sobre ese estrato el
oráculo y el instrumento juzgado no tienen el mismo autor.

**Por qué, y por qué ahora.** La objeción la trae el propio trabajo en 5.1.9 y en
las conclusiones: como el contrato de dcgov se redacta del mismo documento del que
salió la taxonomía, sus reglas coinciden con el catálogo por construcción. Medir
L4 sin atender eso produciría un resultado que habría que defender contra la
declaración de circularidad del propio informe, y el estrato de procedencia del
productor es la parte de la objeción que se puede cerrar con los documentos
disponibles.

**Esta enmienda se escribe antes de medir L4 y L5, y eso es lo que la distingue de
la Enmienda 2.** La estratificación y la cifra que se reportará sobre ella quedan
preinscritas: no se elige el estrato después de ver cuál favorece el resultado.

**Qué obliga.**

1. Descargar y versionar los dos documentos en `docs/fuentes/`, y verificar cada
 cita contra el fichero con la compuerta de procedencia que ya existe. Mientras
 falten, ninguna de estas fuentes se registra en la taxonomía: el contraste
 declara su estado y las pruebas de `tests/test_oraculo.py` fijan el lado del
 DDI, que es el único de los tres que hoy está versionado.
2. Registrar por el camino normal (propuesta, censo, revisión) las fuentes nuevas
 y las dos instancias que habilitan: el dominio de `edad_padre` y el cruce
 talla × gestación.
3. Someter P9 a la consulta que la decide antes de registrar cualquier instancia
 sobre `n_hijosv` ≥ 20.
4. Reportar la cobertura de L4 y de L5 sobre los dos estratos por separado.

**Resultado de P9 (7 de octubre de 2026, `make p9` sobre el fichero con suma
`e6db2a92…da39`).** Refutada. De 515.549 filas del archivo completo, ninguna tiene
`n_hijosv` ≥ 20 (0,0000 %); 4.485 llevan el código 99 de sin información y quedan
fuera del conteo. Sobre la muestra del experimento, 50.001 filas, tampoco hay
ninguna (466 con el 99). La lista de categorías 1 a 22 del DDI es por tanto
declarada y no observada: más ancha que el dato. El conflicto entre el DDI y el
manual del RUAF-ND se queda entre los documentos y no alcanza al fichero, y la
instancia sobre `n_hijosv` ≥ 20 no se registra, como esta enmienda dejó escrito
antes de mirar.

**Qué no toca.** El corpus, el ledger, la función de evaluación, los umbrales, el
bloque de control, las líneas base y el enunciado de las ocho predicciones
anteriores. Ninguna instancia ya registrada cambia de predicado: lo que cambia es
que algunas ganan una fuente que no tenían, o una segunda.

**Lo que esta enmienda no resuelve, y conviene no leer de más.** La verdad-terreno
del experimento sigue siendo el plan de inyección, derivado de los predicados de
la taxonomía. Mientras una instancia la formule el autor, la corrupción que la
prueba también. El estrato de procedencia del productor reduce la superficie de la
objeción; no la elimina. Eliminarla exige una malla de validación escrita por el
productor, y ninguno de los tres documentos publica una: la metodología del DANE
declara en §2.4.5 que diseña instrumentos de edición y validación, y los describe
en §2.3.8.1, sin publicarlos. Conseguir ese documento queda como la vía abierta.

### Enmienda 4 · 2026-10-08 · Segunda iteración de L4 y L5, escrita después de la iteración 1 y antes de correrla

**Qué la motiva.** La iteración 1 dejó la medición preinscrita, y ésta se publica tal
cual: L4 15/31, 1/12 entre campos (B29); L5 14/31, 0/12; P3, P4, P5, P6 corroboradas,
P4 por una instancia; P7 refutada. Tres revisiones independientes del acta de la
autoría coinciden en que lo que limitó a L4 ocurre **antes** del censo: (a) nueve de
las 44 propuestas murieron en la compuerta de forma por el dialecto, siete con
`CAST` desnudo y dos con el operador `~` de PostgreSQL, porque la instrucción dice
«expresión SQL» sin fijar motor, y entre ellas estaban las que cubrían B23 y B24 y
dos de las cinco entre campos; (b) el modelo gastó el esfuerzo en 33 reglas de
dominio de un solo campo y cuatro vacías (una tautología, dos duplicadas), que un
censo sobre corpus limpio no distingue de reglas correctas; (c) seis de las doce
instancias entre campos (B2, B6, B9, B26, B27, B28) exigen conocimiento que el DDI
no declara, y cinco (B3, B29, B30, B31, B32) tienen pista en el DDI que el proceso
no explotó.

**Qué cambia, en este orden, y qué no.**

1. *Encabezado compartido de dialecto* (`INSTRUCCION_BASE`, que reciben L4 y L5):
   Spark SQL de Databricks con modo ANSI; `TRY_CAST` y `TRY_TO_DATE` en lugar de
   `CAST` y `::`; `RLIKE` en lugar de `~`; la convención de ausente (NULL o cadena
   vacía) y de fecha como texto. Es preprocesamiento del proyecto, del mismo rango
   que «los códigos sin ceros a la izquierda». No nombra tipos de fallo, instancias
   ni columnas concretas.
2. *Pasada de pares* en la superficie de autoría: una segunda llamada, con el mismo
   documento y la lista de columnas, que pide únicamente reglas que relacionen dos o
   más variables cuyas definiciones se restrinjan mutuamente, sin nombrar ninguna.
   Es parte del proceso (hipótesis H1) y coherente con la preferencia que
   `EXIGENCIA_PROCEDENCIA` ya declaraba; L5 no la recibe, porque L5 es el mismo
   modelo sin el proceso, y la diferencia se declara aquí.
3. *Autocrítica de los descartes de forma*: las propuestas que la compuerta rechaza
   vuelven al modelo con el motivo sintáctico, y nada más (ni datos, ni censo), y
   la compuerta vuelve a decidir sobre lo reescrito. L4 se reporta **con y sin**
   esta pasada, porque reescribir sintaxis es ingeniería y no contribución.
4. *Vacuidad y duplicado* en el filtro de forma: una expresión que se reduce a
   `X OR NOT X`, o idéntica tras normalizar a otra ya admitida, se descarta con su
   motivo. No toca los umbrales del censo (1 % de violaciones nativas, 50 % de
   cobertura evaluable), que quedan como están.
5. Lo que **no** cambia: el modelo (`databricks-claude-sonnet-4-5`, temperatura 0),
   el documento, la aceptación mecánica en modo evaluación, el ledger, las 31
   instancias, el bloque de control y la función de evaluación. El segundo documento
   del productor (manual del RUAF-ND como fuente con localizadores propios) queda
   como fase 2 de esta enmienda, condicionada a versionar el PDF y cotejar las citas
   (bloque A de la campaña), y se preinscribirá aparte cuando eso esté hecho.

**Predicciones nuevas, con su condición de refutación.**

| | Enunciado | Qué la refutaría |
|---|---|---|
| P10 | Con el dialecto declarado, la compuerta de forma descarta menos de cinco propuestas de L4 por conversión o sintaxis, y L4 cubre B23 y B24 | Cinco o más descartes de ese tipo, o que B23 o B24 sigan sin cubrirse: el dialecto no era la causa |
| P11 | La pasada de pares añade al menos una instancia entre campos a L4, además de B29 | Que L4 siga en 1/12: pedir relaciones no basta sobre este documento |
| P12 | L5 con el mismo dialecto sigue sin cubrir ninguna instancia entre campos | Que L5 cubra alguna: el dialecto, y no el proceso, sería lo que abre las relaciones |
| P4 bis | L4 cubre más instancias que L5 por más de una | Diferencia de una o ninguna: la ventaja de la iteración 1 era el margen de una regla |
| P13 | B8 sigue sin cubrirse: la versión `n_emb >= n_hijosv` pasa la compuerta y el censo la devuelve por los partos múltiples de primer embarazo | Que el censo la acepte (los datos no la refutan) o que el modelo proponga la versión con `mul_parto` |

Lo que esta enmienda no espera recuperar, y lo dice para que no parezca sorpresa:
A1 (las reglas de dominio son ciegas al nulo por construcción, y el texto del DDI no
declara obligatoriedad), A4 (un duplicado no es un predicado de fila), B25 (sin
catálogo ISO 3166 en el documento) y B6 (tres campos sin sustento en el DDI).

**Cómo se reporta.** La primera corrida queda como iteración 1 (preinscrita, huella
`1cc9e724…8304`). La corrida de esta enmienda es la medición 2, con huella propia por
llamada y del conjunto, L5 primero y L4 después, y la tabla final del informe lleva
las dos columnas. Las predicciones P1 a P9 no se reescriben.

### Enmienda 5 · 2026-10-08 · Tercera iteración: umbral del censo por celda y el manual como segundo documento

**Qué la motiva.** La iteración 2 dejó a L4 en 20/31 y 4/12 con precisión 0,559 y 6,9 %
sobre el bloque de control, y la causa está en el acta: dos familias de reglas con
violaciones nativas del 0,72 % y del 0,93 % pasaron el censo por debajo del 1 % y,
como tocan dos columnas, marcan dos celdas por fila sobre el corpus corrompido. El
presupuesto de falsos positivos del experimento es por celda y el umbral del censo
era por fila; con reglas de una columna coinciden, con reglas de dos no. Y la
iteración 2 confirmó que cinco de las doce instancias entre campos tienen pista en el
DDI y que el manual del RUAF-ND, ya versionado y cotejado, declara literalmente al
menos una (var. 30) que el DDI solo insinúa.

**Qué cambia, y qué no.**

1. *Umbral del censo por celda.* El 1 % preinscrito se conserva como presupuesto
   por celda; el umbral efectivo de una regla pasa a ser 1 % dividido por el número
   de columnas que la regla declara. Una regla de una columna sigue con el 1 %; una
   de dos, con el 0,5 %. El contrato lleva el umbral efectivo en `dcgovCenso.umbral`
   y el validador lo recalcula igual que antes. La cobertura evaluable mínima (50 %)
   no cambia.
2. *El manual del RUAF-ND como segundo documento.* El modelo recibe, tras el DDI, la
   tabla de variables del certificado de nacido vivo del manual (variables 1 a 41,
   texto extraído del PDF versionado, en orden de lectura), con localizadores `R1` a
   `R41`. Cada cita se coteja contra el documento de su localizador. Lo reciben L4
   **y L5** por igual: es documento, no proceso. El contrato declara los dos
   documentos con su huella.
3. *Se retira la pasada de reescritura* de la Enmienda 4: en la iteración 2 no aportó
   ninguna regla y el contrato con y sin ella midió idéntico.
4. Lo que **no** cambia: modelo, temperatura, pasada de pares, encabezado de
   dialecto, aceptación mecánica, ledger, instancias, bloque de control y función de
   evaluación.

**Predicciones, con su condición de refutación.**

| | Enunciado | Qué la refutaría |
|---|---|---|
| P14 | Con el umbral por celda, el censo devuelve las dos familias que costaron la precisión, y la precisión de L4 vuelve a no ser menor que la de L1 (P5) y los falsos positivos sobre el control bajan del 1 % (P6) | Que P5 o P6 sigan refutadas: la pérdida de precisión tendría otra causa |
| P15 | El umbral por celda no reduce la cobertura entre campos de L4: B29, B30 y B31 siguen cubiertas con regla entre campos | Que alguna de las tres se pierda: el umbral estaría devolviendo reglas ciertas |
| P16 | Con el manual, al menos una regla aceptada de L4 cita un localizador `R` del manual, y B30 queda sostenida por una cita del productor (estrato de procedencia del productor) | Que ninguna regla aceptada cite el manual: el documento no añadiría nada que el proceso use |
| P17 | L5 con el manual sigue sin cubrir ninguna instancia entre campos **con precisión no degenerada** (mayor que 0,5); una L5 que marque más del 10 % de las filas limpias se reporta como degenerada y su cobertura no cuenta | Que L5 cubra una instancia entre campos con precisión mayor que 0,5 |
| P18 | Las seis instancias que ningún documento declara (B2, B6, B9, B26, B27, B28) siguen sin cubrirse con regla entre campos | Que alguna se cubra con regla entre campos citada: el manual la declararía donde el cotejo no la encontró |

**Cómo se reporta.** Tres iteraciones en la misma tabla (iteraciones 1, 2 y 3), con
sus huellas; la medición preinscrita sigue siendo la iteración 1 y las otras dos son
iteraciones declaradas. Esta es la última iteración del experimento sobre esta
fuente: lo que quede abierto después pasa a trabajo futuro.

---

## Veredicto definitivo · 2026-10-08 · P1 a P18 con las tres iteraciones

Se escribe después de cerrar la iteración 3, que la Enmienda 5 declara última sobre
esta fuente. Las tres iteraciones son las corridas archivadas en `docs/resultados/`
como `sesion8`, `sesion9` y `sesion10`, y así se las nombra en la campaña de medición;
aquí se numeran 1, 2 y 3. Las predicciones no se reescriben; lo que sigue es su contraste. La
medición preinscrita es la iteración 1 (huella de entrada `1cc9e724…8304`); las
iteraciones 2 (huella del conjunto `d7eb1fc4…d22f`) y 3 (huella del conjunto
`96b04e4d…0489`) son iteraciones declaradas en las Enmiendas 4 y 5, corridas sobre
el mismo ledger (`4ee089ab…565a`, 50.001 registros, 31 instancias, 2.739 casos de
control de doce familias, como registra la desviación 6). L1, L2 y L3 no dependen de las enmiendas y se midieron una vez.

### Las tres iteraciones en una tabla

| Línea | Iteración | Recall | Precisión | FP limpias | FP control | Instancias | Entre campos (con regla entre campos) |
|---|---|---|---|---|---|---|---|
| L1 perfilador | única | 0,355 | 0,564 | 0,92 % | 0 % | 11/31 | 0/12 |
| L2 DQX asistido | única, tope 16.000 | 0,129 | 0,990 | 0,01 % | 0,15 % | 4/31 | 0/12 |
| L3 DDI estructural | única, enmendada | 0,516 | 1,0 | 0 % | 0 % | 16/31 | 0/12 |
| L4 dcgov | 1 (preinscrita) | 0,484 | 1,0 | 0 % | 0 % | 15/31 | 1/12 (1) |
| L4 dcgov | 2 (Enmienda 4) | 0,660 | 0,559 | 1,67 % | 6,9 % | 20/31 | 4/12 (3) |
| **L4 dcgov** | **3 (Enmienda 5)** | **0,763** | **0,776** | **0,04 %** | **0,0 %** | **24/31** | **6/12 (5)** |
| L4 dcgov | 3, corrida corregida (tope 16.000) | 0,694 | 0,759 | 0,07 % | 0,18 % | 21/31 | 4/12 (4) |
| L5 modelo sin proceso | 1 | 0,452 | 1,0 | 0 % | 0 % | 14/31 | 0/12 |
| L5 modelo sin proceso | 2 | 0,573 | 0,0065 | 100 % | 100 % | 18/31 (degenerada) | 3/12 (degenerada) |
| L5 modelo sin proceso | 3 (mismos documentos) | 0,549 | 0,501 | 1,38 % | 7,7 % | 17/31 | 1/12 (1) |

Entre paréntesis, las instancias entre campos cubiertas por una regla que relaciona
sus propias columnas; la diferencia con la cifra entera son instancias acreditadas
por atribución, que la aridad marca como cota superior (B8 en la iteración 2, B9 en la
iteración 3). La L5 de la iteración 2 marcó el 100 % de las filas limpias y su cobertura
no cuenta (criterio de P17). Las cifras de precisión de la tabla son cotas inferiores y
las de falsos positivos cotas superiores; la adjudicación de las fichas de la iteración 3
(dos adjudicadores independientes, acuerdo en 283 de 297, desacuerdos resueltos por
el autor) las corrige a 1,000 para L4 (IC 95 % 0,975 a 1,000) y 0,556 para L5
(0,536 a 0,586); L1 y L2 no cambian (`docs/resultados/sesion10/adjudicacion/`).

Lo que cambió entre iteraciones y por qué: de la 1 a la 2, el dialecto declarado y
la pasada de pares (Enmienda 4) devolvieron a L4 las propuestas que la compuerta de
forma había descartado y le abrieron tres relaciones entre campos, a costa de dos
familias de reglas que el censo por fila dejó pasar bajo el 1 %; de la 2 a la 3, el
umbral por celda devolvió esas dos familias y la precisión, y el manual del RUAF-ND
sostuvo con cita del productor dos relaciones más (B26 por `R32`, B30 por `R30`).
Lo que no cambió en ninguna: modelo, temperatura, aceptación mecánica, ledger,
instancias, bloque de control y función de evaluación.

### P1 a P18, una por una

El veredicto definitivo de cada predicción es el de la iteración que le
corresponde: P1, P2, P8 y P9 se deciden con L1–L3 o con el corpus; P3 a P7 se
preinscribieron para la iteración 1 y se vuelven a contrastar en cada iteración, y la
columna «definitivo» lleva lo que queda en pie tras la tercera; P10 a P13 se
deciden en la iteración 2 y P14 a P18 en la 3.

| # | Predicción (resumen) | Iteración 1 | Iteración 2 | Iteración 3 | Definitivo |
|---|---|---|---|---|---|
| P1 | L1, L2, L3 no cubren ninguna instancia multicampo | 0/12, 0/12, 0/12 | sin cambio | sin cambio | **corroborada** |
| P2 | L1 cubre dominios solo donde el observado coincide, no alta cardinalidad | por instancia, idéntica a la primera corrida | sin cambio | sin cambio | **corroborada** |
| P3 | L4 cubre al menos una instancia entre campos | 1/12 (B29) | 4/12 | 6/12 (4/12 en la corrida corregida) | **corroborada** |
| P4 | L4 cubre más instancias que L5 (central) | 15 > 14, por una | 20 > 18 (L5 degenerada; 20 > 14 frente a la L5 sana) | 24 > 17 (21 > 17 corregida) | **corroborada** en las tres corridas, con márgenes de una, dos y de cuatro a siete instancias no comparables entre sí |
| P5 | precisión de L4 no menor que la de L1 | 1,0 ≥ 0,564 | **refutada** 0,559 < 0,564 | 0,776 ≥ 0,564 | **corroborada**; refutada solo en la iteración 2, por el umbral por fila |
| P6 | L4 no señala más del 1 % del control | 0,0 % | **refutada** 6,9 % | 0,0 % | **corroborada**; refutada solo en la iteración 2, misma causa que P5 |
| P7 | el censo devuelve al menos una propuesta | **refutada** 0 de 35 | 4 devueltas | 7 devueltas | **corroborada** desde la iteración 2; en la 1 la compuerta que ejerció función fue la de forma |
| P8 | L3 enmendada cubre un campo y ninguna multicampo | 16/31, 0/12 | sin cambio | sin cambio | **corroborada** |
| P9 | el fichero contiene `n_hijosv` ≥ 20 | 0 de 515.549 | no aplica | no aplica | **refutada**: el conflicto entre los dos documentos no alcanza al dato |
| P10 | con dialecto, menos de cinco descartes y L4 cubre B23 y B24 | no aplica | 4 descartes; B23 y B24 cubiertas | sin cambio | **corroborada** |
| P11 | la pasada de pares añade al menos una entre campos además de B29 | no aplica | 4/12 (3 con regla entre campos) | 6/12 | **corroborada** |
| P12 | L5 con dialecto sigue sin cubrir entre campos | no aplica | 3/12 por reglas que marcan el 100 % de las filas | no aplica | **refutada en la letra**, no en la sustancia: la cobertura es un artefacto de marcarlo todo, y P17 recoge la lección |
| P4 bis | L4 cubre más que L5 por más de una | no aplica | 20 frente a 18 (y frente a 14) | 24 frente a 17 | **corroborada** |
| P13 | B8 sigue sin cubrirse; el censo devuelve `n_emb >= n_hijosv` | no aplica | devuelta al 1,23 %; B8 acreditada por atribución | devuelta al 1,23 %; B8 fuera | **corroborada en sustancia** |
| P14 | con umbral por celda, P5 y P6 vuelven a cumplirse | no aplica | no aplica | 0,776 y 0,0 %; de las dos familias, devuelta la que se propuso | **corroborada** |
| P15 | el umbral por celda no pierde B29, B30 ni B31 | no aplica | no aplica | B30 y B31 siguen; B29 propuesta solo en la dirección inversa | **refutada en B29**, y no por el umbral: el modelo a temperatura 0 propuso el par en la dirección que no detecta la instancia |
| P16 | al menos una regla aceptada cita el manual, y B30 con cita del productor | no aplica | no aplica | 20 reglas citan `R`; B30 con `R30` | **corroborada** |
| P17 | L5 con el manual no cubre entre campos con precisión mayor que 0,5 | no aplica | no aplica | B8 con precisión 0,5006, a costa del 7,7 % del control | **refutada en la letra** por seis diezmilésimas; en la sustancia, la regla que L5 conserva es la que el censo devuelve |
| P18 | las seis instancias sin documento siguen sin cubrirse | no aplica | no aplica | B26 cubierta citando `R32`; B9 por atribución | **refutada en B26 y B9**: la var. 32 define «no asegurado» y de ahí se sigue la regla, donde el cotejo previo no miró; B9 es cota superior |

**Recuento.** De las dieciocho predicciones y la P4 bis, catorce quedan corroboradas
en su iteración definitiva (P1, P2, P3, P4, P4 bis, P5, P6, P7, P8, P10, P11, P13,
P14, P16) y cinco refutadas (P9, P12, P15, P17, P18). P5 y P6 se refutaron en la
iteración 2 y se recuperaron en la 3 por la causa prevista en la Enmienda 5; P7 se
refutó en la iteración 1 y se corroboró en las dos siguientes. Las cinco refutadas
se reportan en el informe con su explicación, y ninguna de ellas toca la hipótesis
central: P4 se sostuvo en las tres corridas y en la corregida, con márgenes de una, dos, siete y cuatro instancias que no son comparables entre sí.

**Lo que las refutadas enseñan, en una línea cada una.** P9: el conflicto DDI
frente a manual se queda en los documentos. P12 y P17: la cobertura sin precisión
al lado no es una medida, y la tabla las lleva juntas desde entonces. P15: la
variabilidad del modelo con entrada distinta alcanza a una instancia por iteración,
y por eso la cifra de L4 es la de un contrato y no la de un proceso convergente.
P18: el cotejo humano del manual se quedó corto en una variable (var. 32), y el
modelo la encontró; la predicción estaba mal escrita, no la fuente.

**Desviaciones del diseño, declaradas aquí.** Seis cosas que este preregistro fijó
no se hicieron como estaban escritas, y se dicen antes del recuento de lo abierto.
(1) *Réplicas.* El §6 fijó tres réplicas por línea con mediana y rango, y el
apartado 5.1.8 del informe prometía intervalos bootstrap y pruebas pareadas; cada
línea se midió una sola vez por iteración, y las tres iteraciones de L4 y L5 no son
réplicas porque cambian la entrada y el umbral. Las cifras son puntuales y sin
intervalo. (2) *Ledger.* El §5 fijó el ledger `09c89895`; las tres iteraciones
corrieron sobre `4ee089ab…565a`, porque entre la primera corrida y la iteración 1
cambiaron la preparación del corpus y la taxonomía. El perfilador (L1) reprodujo sobre el
nuevo ledger, instancia por instancia, sus cifras de la corrida anterior; la
generación asistida (L2) coincidió solo en la configuración con tope de 1.000
tokens que después se descartó, de modo que la evidencia de equivalencia entre
ledgers es L1, determinista, y el plan de inyección versionado. (3)
*Criterio estricto.* La medición completa bajo el criterio estricto de acierto
(5.1.2 del informe) no se ejecutó para L4 y L5 al cerrar la iteración 3; se
ejecutó el 8 de octubre de 2026 con la forma publicable del ledger, sobre las dos
corridas, y no mueve la cobertura de ninguna línea (5.1.7). B9 se reporta por
atribución. (4) *Tope de salida del proponente.* L4 corrió con 8.000 tokens de salida frente a
los 16.000 de L5, y en las iteraciones 2 y 3 la respuesta de la llamada individual
terminó cortada a media propuesta sin que nada lo comprobara: L4 se midió con
menos propuestas de las que el modelo escribió, y sus cifras en esas iteraciones
son cota inferior. El tope se igualó al de L5, el proponente rechaza ahora una
respuesta que el modelo no terminó, y la iteración 3 se volvió a correr con la misma
entrada (`docs/resultados/sesion10c`, 8 de octubre de 2026, 07:57): 101 propuestas en
vez de 66, de las que 31 se descartaron (24 por citas que no están en el documento,
de una sola familia), y L4 midió 21/31, 4/12 entre campos (B3, B29, B30, B31), recall
0,694, precisión 0,759 y 0,18 % del control. Las dos respuestas coinciden solo en sus
primeros 68 caracteres: la diferencia entre las dos corridas es varianza del modelo,
no efecto del tope, y la iteración 3 se reporta como rango de las dos (21 a 24
instancias, 4 a 6 entre campos). (5) *Orden de ejecución.* El §5 fijó L5 antes que L4; en la iteración 3 la autoría de
L4 corrió antes que L5. La aceptación mecánica hace que el orden no pueda ajustar
nada, y se declara igual. (6) *Bloque de control.* El §3 y el §5 dicen 900 casos
en seis familias, que era el bloque de la primera corrida; las tres iteraciones
corrieron con el bloque de doce familias y cupo de 300 de ADR-008, fechado antes
de la iteración 1: 2.739 casos, siete familias por debajo del cupo
(`docs/resultados/sesion8/bloque_de_control.csv`). Las cinco que siguen abiertas quedan como trabajo futuro con su propia enmienda si
se retoman. Las enmiendas 4 y 5 se escribieron la misma noche que sus
corridas, minutos después de leer la iteración anterior: lo que el historial del
repositorio prueba es que precedieron a la corrida, no que fueran deliberación
larga, y la lectura de las iteraciones como evidencia acumulada no se sostiene,
porque entre ellas cambió el instrumento.

**Lo que queda abierto** pasa a trabajo futuro, como la Enmienda 5 deja dicho: B8
(partos múltiples, sin `mul_parto` en ninguna propuesta), B2, B6, B27 y B28 (sin
sustento en ningún documento del productor), A1, A4 y B25 (fuera por construcción),
y, hecha ya la adjudicación de las fichas, su repetición por un adjudicador humano externo.
