# Acta de la ronda 4

**Fecha:** 2026-10-02 · **Versión sometida:** informe V1.0 · repositorio en `45acd4e`
**Revisores:** los tres de la ronda 3, con el encargo de **verificar** lo corregido y
no de volver a revisar el trabajo.

## Veredicto

El jurado pasa de **3,0 a 3,8 sobre 5**, y lo dice con una frase que conviene
retener: *«el bloqueo que queda no necesita medir L4 ni L5»*. El estado del arte sale
del bloqueo —de 2 a 3 en los dos revisores que lo califican— y la comunicación sube de
2 a 3. Queda un solo criterio en 2, la evaluación, y no depende del texto.

| Criterio | R3 | R4 (jurado) | R4 (Databricks) |
|---|---|---|---|
| 1 · Problema y pertinencia | 4 | **5** | 4 |
| 2 · Estado del arte | 2 | **3** | **3** |
| 3 · Rigor metodológico | 3 | **4** | 3 |
| 4 · Artefacto | 3 | 3 | 3 |
| 5 · Evaluación | 2 | **2 · bloqueo** | **2 · bloqueo** |
| 6 · Reproducibilidad | 4 | 4 | 4 |
| 7 · Comunicación | 2 | **3** | 4 → **3** |

La comunicación baja para el revisor de Databricks por una razón justa: una
contradicción entre capítulos, una frase que no cierra y una sección sin referencias
no son erratas de estilo.

## Los ocho defectos que introdujeron las correcciones

Es la parte útil de una ronda de verificación, y se repite el mecanismo de la ronda 2:
se corrige en un sitio y se rompe en otro.

| id | Defecto | Corrección |
|---|---|---|
| **R4-03 · N-01 · A-13** | **Los tres revisores lo encontraron por separado.** La sección nueva del estado del arte nombraba cuatro competidores y la tradición de edición estadística **sin citar ninguno**. Antes era una omisión; ahora eran afirmaciones impugnables una por una, justo en el párrafo donde el trabajo concede prioridad intelectual a otro cuerpo de literatura | Nueve referencias nuevas, con autor, año y URL, y cada afirmación atada a la suya |
| **R4-01** | La causa del planteamiento que decía que las métricas «viven en herramientas separadas, sin integración con el catálogo» quedaba refutada por el propio estado del arte treinta páginas después | Reformulada: la plataforma integró la vigilancia no supervisada, no el acuerdo que declara qué debe cumplirse ni de dónde sale |
| **R4-02** | La inserción de la versión de ODCS dejó al sujeto separado de su verbo por dos oraciones: la frase no cerraba | El párrafo rehecho entero |
| **N-02** | Una limitación declaraba no reportado algo que el capítulo anterior ya reportaba | Sustituida por lo que de verdad queda: que A3 no discrimina y que A4 no es instrumentable en esta fuente |
| **A-02** | Las reescrituras de la ronda 3 se insertaron **detrás** del párrafo original en vez de sustituirlo, de modo que dos apartados decían lo mismo dos veces en dos voces | El apartado de principios empieza ahora por la reescritura |
| **A-07** | Lo mismo en la justificación: el párrafo nuevo convivía con el tríptico intacto, que ocho líneas después seguía prometiendo «la optimización del tiempo de los equipos técnicos» | Retirada la promesa y suprimido el párrafo que repetía el hallazgo |
| **A-06** | «Conviene» pasó de 10 a 18 apariciones, ocho de ellas en los párrafos nuevos. Mi tic, no el del documento | Diez relevos |
| **A-10** | §6.6 afirmaba «tres rondas de revisión» y la declaración afirmaba que «sus actas forman parte del repositorio»: solo existían dos. Una pieza afirmada correcta cuyo registro no existe, que es exactamente el mecanismo que el revisor técnico nombró en la ronda 2 | Escritas las actas de la ronda 3 y de la ronda 4 |

## Lo demás que se corrigió

- **J-03** · la razón declarada de que falten L4 y L5 era falsa: L2 ya había usado ese
  punto de servicio. Dice ahora la verdadera —el contrato no está producido, y antes
  deben entrar las enmiendas del preregistro—.
- **J-11** · el apartado de amenazas seguía respondiendo «con el segundo caso de
  estudio», que el objetivo 4 ya había retirado.
- **P-09** · por qué L5 dejó de ser una línea humana. Es el argumento metodológico más
  fuerte del capítulo y seguía sin contarse: una línea humana escrita por el autor del
  oráculo no es una línea base, es el oráculo con otro nombre.
- **P-10** · los cuatro defectos del instrumento, con nombre. El de mayor efecto
  comparaba el identificador de fila como texto contra su versión numérica y dejó 40
  de los 900 casos de control sin protección.
- **P-04** · la frase de síntesis del marco que seguía reivindicando la integración que
  ADR-003 había retirado.
- **La declaración de uso de IA**, corregida en lo que el revisor encontró: decía
  «commit por commit» y uno no lleva la línea de coautoría; faltaban la familia del
  modelo y el período; y «no produjo datos» admitía una lectura contradictoria con el
  hecho de que el modelo produce las reglas de tres líneas base.

## Las tres imprecisiones del texto nuevo

El revisor de Databricks las leyó con literalidad y tenía razón en las tres:

1. «Resuelven la ejecución y la cuarentena simple» le regalaba al competidor algo que
   no tiene: los pipelines declarativos **no enrutan**, retienen, descartan o detienen.
2. Faltaba el operador por omisión, que es el más usado en producción: deja pasar la
   fila y registra la métrica.
3. «El mejor resultado publicado» invitaba a una comparación que pierde. El soporte
   real es el único trabajo que **desagrega su desempeño por clase de regla**.

Y una cuarta, del mismo revisor y del de autoría a la vez: el párrafo de Fellegi y
Holt concedía que la faceta de alcance es convergente con esa tradición, y nueve
líneas después el párrafo de contribución la reclamaba como inexistente. La
contribución se enuncia ahora en la **faceta de procedencia cruzada con la de
alcance**, que es lo que sobrevive.

## La pregunta del título

El jurado respondió sin ambigüedad: **cámbielo**.

> «La acotación vive en la página sesenta; el título lo leen el jurado al recibir el
> documento, el acta de sustentación, el catálogo de la biblioteca y quien encuentre
> la tesis después, y ninguno de ellos llega a esa página. Un título que promete una
> capacidad que el cuerpo declara ajena no se arregla explicándolo, se arregla
> retirándolo. Y el título tampoco concuerda ya con el objetivo general reescrito.»

Su propuesta: *«Contratos de datos con procedencia documental para la frontera
Bronze–Silver en Databricks: derivación de reglas multicampo desde la documentación de
la fuente y evaluación frente a la inducción desde los datos»*. Añade una advertencia
práctica: si el título del anteproyecto aprobado es el actual, cambiarlo tiene un
trámite con su propio plazo, de modo que la decisión no conviene aplazarla.

**Queda abierta**: es decisión del autor y de su director.

## Qué entra en la ronda 5

Por el orden que los tres revisores convergieron en recomendar:

1. **D-04** · usar el *split* nativo de la biblioteca y quedarse con el delta propio.
   El revisor de Databricks la eligió como la única corrección de código que, hecha,
   *«convierte un hallazgo de reimplementación en una demostración del delta»*.
2. **El mínimo de D-08**: un recenso del contrato vigente contra la carga nueva, que
   reusa `censar_todas`, y un comando que mueva `dcgov_estado`. Con esas dos piezas el
   revisor cambia su «no lo adoptaría para una cartera» por un sí con la capa de
   permisos declarada como pendiente.
3. **El criterio 5**, que es el único bloqueo y no necesita L4 ni L5: rehacer L3 como
   contrato con tipos y enumeraciones, y adjudicar a mano una muestra de las
   detecciones contadas como inválidas para reportar la precisión ajustada.
4. El acabado formal que el jurado lista: portada sin director, el párrafo entre
   corchetes de 7.1.2, la ilustración huérfana, las referencias no citadas, el marco
   conceptual inflado y «demuestra» por «muestra».
