# Acta de la ronda 6

**Fecha:** 2026-10-02 · **Versión sometida:** informe V1.2 · repositorio en `3a54403`
**Revisores:** los tres de la ronda 3. Cuarta iteración del ciclo, y la primera en que los
tres aprueban el documento.

## Veredicto

| Criterio | R3 | R4 | R5 | **R6** |
|---|---|---|---|---|
| 1 · Problema y pertinencia | 4 | 5 | 5 | **5** |
| 2 · Estado del arte | 2 | 3 | 4 | **4** |
| 3 · Rigor metodológico | 3 | 4 | 4 | **4** |
| 4 · Artefacto | 3 | 3 | 4 | **4** |
| 5 · Evaluación | 2 | 2 | 2 | **2 · bloqueo** |
| 6 · Reproducibilidad | 4 | 4 | 4 | **5** |
| 7 · Comunicación | 2 | 3 | 3 | **4** |

**Jurado: 4,0 / 5. No aprueba todavía**, y el único criterio en 2 es el 5, la evaluación.
Con la frase que conviene retener para la planeación de los próximos quince días:

> «El bloqueo que queda no necesita medir L4 ni L5.»

**Revisor de Databricks: sí, sin condiciones.** Adoptaría el artefacto para una cartera
de fuentes, lo que en la ronda 3 era un no rotundo.

**Revisor de autoría: sí.** El documento muestra a su autor:

> «En la ronda 3 este documento se leía como un informe sin dueño sobre un trabajo que sí
> lo tenía. Hoy el documento y el trabajo son la misma cosa.»

## Lo que esta ronda encontró, y lo que se hizo

| id | Defecto | Corrección |
|---|---|---|
| **N-10 · D-1 · D-2** | **La bibliografía.** La lista tenía dos secuencias alfabéticas, porque las nueve entradas de la ronda 4 se pegaron detrás del título en vez de ir en su lugar; `(Databricks, 2026e)` citaba una entrada que no existía, porque las dos entradas que ya estaban en la lista no llevaban letra; y `(Zio et al., 2015)` no concordaba con su entrada, alfabetizada —bien— bajo *Di Zio* | Una sola secuencia; las letras asignadas por grupo de autor (cuatro de «Databricks», dos de «Databricks Labs»); las citas del cuerpo al día |
| **N-08** | La frase de contribución de 4.2.7: la corrección de la ronda 5 se injertó sobre la frase vieja y dejó «materializarla, materializarlo» —verbo duplicado, género discordante—, una cadena de infinitivos que volvía a hacer del proceso la contribución, y «observabilidad activa» reaparecida donde el capítulo 6 la acota | Rehecha entera, en forma declarativa: la exigencia de procedencia es lo que se convierte en artefacto y lo que el diseño pone a prueba |
| **N-09 · J-14** | J-14 se reportó cerrado y no lo estaba: quedaban cinco «demuestra» | Resueltos uno por uno, y **no los cinco eran lo mismo**: dos son negaciones —«no demuestra todavía»— y son el matiz exacto que el jurado pedía, así que se quedan; dos eran refutaciones por contraejemplo y se reescribieron igual; una, la del resumen y su equivalente en el *abstract*, era sobreafirmación de verdad |
| **D-3** | El apartado de principios seguía desordenado: el lector se enteraba del origen del segundo principio antes de saber cuáles son los cinco, y el párrafo de la enumeración resumía como «lección que dejaron las reglas» lo que el otro cuenta con 615 registros y una fecha | La enumeración primero; el origen después, con su primera y su última frase rehechas para que enlace y no se repita |
| **D-4** | ADR-002 se nombraba en el cuerpo sin anexo que le diera referente, y la declaración de uso de IA invoca los seis documentos de decisión | **ANEXO B · Registro de decisiones de arquitectura**, con las seis, su fecha, lo que decidieron y lo que descartaron |
| **J-18** | Tres entradas de la lista que ninguna cita del cuerpo invocaba | Citadas donde la afirmación ya estaba, que es lo contrario de rellenar: las tres afirmaciones existían sin fuente |
| **A-10** | §6.6 afirmaba «tres rondas de revisión» y ya van seis. El mismo defecto que la ronda 4 cerró una vez | Seis, con lo que las tres nuevas encontraron, incluidas las dos citas mal formadas |
| **(h)** | **El cuaderno validaba cada carga dos veces.** Aplicaba el contrato y después llamaba a `separar` con el motor, que lo aplicaba otra vez: las métricas salían de una pasada distinta de la que produjo las dos salidas | `separar` devuelve un `Reparto` con la carga marcada de una sola pasada, que se cachea. Se reparte con `get_valid` y `get_invalid` —las mismas funciones con que la biblioteca implementa su propio *split*— en vez de con el *split*, que entrega la salida conforme ya sin columnas de resultado y obligaba a la segunda aplicación |
| **(i)** | El denominador de la **cobertura** del recenso se encogía con los fallos de otras reglas, de modo que un lote sucio hacía caer la cobertura aparente de reglas intactas y podía devolverlas a revisión por un motivo falso | La cobertura sobre la carga entera, la tasa sobre las filas aisladas, y las seis cifras de una sola pasada por regla |
| **(j)** | El recenso se escribía como una columna con el JSON del informe, de modo que ninguna vista del tablero podía agruparlo por regla: quedaba escrito e invisible | Una fila por regla desviada, con una fila centinela cuando no hay ninguna —«corrió y no encontró nada» y «no corrió» no pueden verse iguales—, y dos vistas nuevas en el tablero |
| **(l)** | Un `__import__("json")` en línea en el camino de escritura | Importado donde corresponde |

Y uno que ningún revisor pidió, encontrado al abrir el tablero: la vista de remediación
tenía fijada `row_id`, la clave del caso de estudio. Es exactamente el defecto que la
propiedad `dcgovClaveFila` vino a cerrar y que la cabecera de ese mismo archivo advierte.

## El segundo defecto de la especie de la ronda 5

Al abrir la lista de referencias para unificarla apareció una segunda cita mal copiada, y
es la del único trabajo arbitrado sobre contratos de datos que el informe invoca:

| Lo que decía el informe | Lo que dice el editor |
|---|---|
| Wassenaar, T., Kumara, I. y Di Nucci, D. (2025) | **Wasser, J.**, Kumara, I., **Monsieur, G., Van Den Heuvel, W.-J. y Tamburri, D. A. (2026)** |
| *Data contracts: A systematic literature review* | *Data Contracts in Data Mesh: A Systematic **Gray** Literature Review* |
| In Lecture Notes in **Computer Science** | Lecture Notes in **Business Information Processing**, vol. 559, pp. 21–38 |
| `[DOI por confirmar]` | `10.1007/978-3-031-98033-6_2` |

Lo que la dejó pasar fue el marcador de pendiente: un `[DOI por confirmar]` hace que la
entrada parezca en trámite y no mal copiada. De ahí la corrección que cierra el ciclo:

**`make referencias`** ejecuta sobre el informe construido la misma clase de compuerta que
el artefacto aplica a las reglas del contrato. Verifica que toda cita tenga entrada, que
toda entrada se cite, que la lista esté en una sola secuencia alfabética, que las letras de
un mismo autor y año sean consecutivas desde la «a» —que es lo que hace detectable un
`2026e` sin entrada— y que ninguna entrada arrastre un marcador de pendiente. La versión
V1.2 no pasaba ninguna de las cinco comprobaciones; la V1.3 pasa las cinco.

No verifica que la fuente diga lo que la cita le atribuye. Eso lo hace una persona leyendo
la fuente, y es lo que hubo que hacer con las cinco referencias de literatura añadidas en
las rondas 4 y 6.

## La recomendación única del revisor de autoría

> «Arreglar la lista de referencias: D-1 y D-2. Diez minutos. Es el único que queda de la
> misma especie que el que casi llegó a la imprenta, y no es casual que sea el mismo:
> usted construyó una compuerta que verifica localizadores y su propia bibliografía no la
> pasa. Ciérrelo antes de imprimir.»

Cerrado, y con la compuerta puesta.

## Lo que el jurado pone en los próximos quince días

En este orden, y **sin medir L4 ni L5**, porque el único criterio que bloquea no lo
necesita:

1. **Rehacer L3** como contrato con tipos y enumeraciones declaradas, y no solo con el
   esquema de la tabla. Es la línea base que hoy cubre cero y que así construida es
   demasiado fácil de superar.
2. **Adjudicar a mano** una muestra de las detecciones contadas como inválidas y reportar
   la precisión ajustada. Es la mitad del criterio 5.
3. **Ampliar el bloque de control**, que hoy tiene 900 casos con 40 que quedaron sin
   protección por un defecto del instrumento ya corregido.
4. **Una lectura en voz alta de principio a fin.** Es lo que encuentra las frases que no
   cierran, y en seis rondas han aparecido tres.
5. **Portada con director y la decisión del título**, que tiene trámite con su propio
   plazo si el del anteproyecto aprobado es el actual.
6. **Ensayo de sustentación.**

## La frase para la sustentación

El jurado la ofreció como el modo de presentar el criterio 5 sin disimularlo:

> «Este trabajo no demostró que su proceso funcione; construyó el instrumento con el que
> esa pregunta se puede responder con evidencia, y lo construyó tan en serio que lo primero
> que el instrumento refutó fue una regla mía.»
