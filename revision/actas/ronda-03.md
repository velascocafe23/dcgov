# Acta de la ronda 3

**Fecha:** 2026-10-02 · **Versión sometida:** informe V0.9 · repositorio en `6f843b5`
**Revisores:** un jurado académico de maestría en Ciencia de Datos, un profesional de
calidad de datos en Databricks con el estado de la plataforma al día, y un revisor de
autoría y voz del texto. Los briefs están en [`../comite/`](../comite/).

Es el primer panel que lee el documento como lo leerá el jurado: entero, de principio
a fin, y desde fuera. Las dos rondas anteriores miraban hacia dentro —si el código
corre, si las pruebas existen, si el texto afirma más de lo que midió—. Esta mira
hacia fuera: si la pieza debía escribirse, si el documento promete lo que entrega, y
si el texto muestra a quien lo pensó.

## Veredicto

**No aprueba.** Nota del jurado: **3,0 / 5**, con tres criterios en 2. Cuarenta y
seis hallazgos, quince bloqueantes.

| Criterio | Jurado | Databricks |
|---|---|---|
| 1 · Problema y pertinencia | 4 | 4 |
| 2 · Estado del arte | **2** | **2** |
| 3 · Rigor metodológico | 3 | 3 |
| 4 · Artefacto | 3 | 3 |
| 5 · Evaluación | **2** | **2** |
| 6 · Reproducibilidad | 4 | 4 |
| 7 · Comunicación | **2** | 4 |

La divergencia en comunicación es la que más enseña: el revisor de plataforma leyó el
texto y lo encontró claro; el jurado recibió el PDF y encontró cuarenta figuras sin
una sola llamada en el cuerpo, las entradas de la lista volcadas en medio del capítulo
6, un párrafo entero entre corchetes y una portada sin director. Son defectos del
documento como objeto, y solo los ve quien lo hojea.

## Lo que cada uno vio y nadie más

**El jurado** encontró que el documento no promete lo que entrega. Tres juegos
distintos de objetivos específicos conviviendo en el mismo texto. Un objetivo general
que compromete reducir tiempos de detección y remediación que el diseño experimental
descartó como variables. Un título que promete observabilidad activa sobre un
artefacto que entrega un tablero de cuarentena, con cuatro páginas de métodos de
deriva que ninguna parte del trabajo usa. Y la razón declarada de que falten L4 y L5
—que requieren el punto de servicio del modelo— contradicha por el propio registro de
la corrida, donde consta que L2 ya usó ese punto de servicio.

**El profesional de Databricks** miró el artefacto contra el estado de la plataforma
y no contra sí mismo, que es lo que ninguna ronda anterior había hecho. Los pipelines
declarativos, que son la alternativa de facto para esto, no aparecen una sola vez en
el informe ni en los seis ADR. El monitoreo de calidad del catálogo —que es GA, con
una versión agéntica en vista previa desde febrero de 2026— refuta una de las seis
causas del planteamiento del problema. Las dos superficies de autoría ya publicadas
sobre DQX implementan el recorrido propuesta → contraste → revisión que el trabajo
presentaba como propio. Y la versión vigente de ODCS es la 3.2.0, no la 3.1.0.

**El revisor de autoría** encontró lo que yo esperaba y no por las razones que
esperaba. El documento tiene dos voces: los textos escritos en esta sesión muestran a
alguien que decidió y se equivocó; los capítulos 2 a 6 están escritos sin agente, con
decisiones que aparecen ya formadas. Y el rastro del proceso real existe —catorce
alternativas descartadas en los ADR, cinco enmiendas fechadas, dos actas de revisión,
el episodio de los 615 registros— y **casi nada de eso está en el documento**. Su
hallazgo principal no es que el texto suene uniforme: es que el trabajo real existe y
el informe no lo cuenta.

## Lo corregido

| id | Hallazgo | Qué se hizo |
|---|---|---|
| **J-01** | El objetivo general promete reducir MTTD y MTTR que el diseño descartó | Reescrito en términos de lo que el diseño instrumenta, con un párrafo que fecha la reformulación y explica que esos tiempos se quedan en el planteamiento como evidencia del fenómeno |
| **J-02** | Tres juegos distintos de objetivos específicos | Uno solo, el que el capítulo 7 califica |
| **J-04 · A-03** | El fallo de L1 en dos de los cuatro controles no se reportaba | Párrafo nuevo en el capítulo 7, antes de las cifras: reporta A1–A4 por línea, añade que L2 tampoco cubrió A2, A3 ni A4, y explica la causa de A4 y el defecto de construcción de A3 |
| **J-05** | La suma «cuatro más siete» del logro del objetivo 1 era falsa | Corregida a dos controles, ocho de dominio declarado y una de catálogo externo |
| **J-06 · D-01 · D-03 · D-05** | El estado del arte no sitúa al trabajo frente a lo que compite con él | Seis párrafos nuevos: pipelines declarativos, monitoreo del catálogo, las dos superficies de autoría sobre DQX, la generación de reglas con modelos de lenguaje, y la edición estadística de datos desde Fellegi y Holt. Más la contribución reenunciada por resta |
| **J-07** | «Observabilidad activa» en el título sin sustento en el artefacto | Párrafo que acota qué significa aquí, y que declara fuera de alcance las derivas, la frescura y el volumen. **El título sigue abierto y es decisión del autor** |
| **J-08** | Cuarenta figuras sin una llamada en el texto, y duplicadas | Defecto del guion de construcción: las entradas de la lista se insertaban donde apareciera un pie que empezara igual, y acababan en medio del capítulo 6. Corregido; cada figura aparece ahora exactamente dos veces y los párrafos que introducen cada bloque las citan por número |
| **J-09 · A-05** | Siete marcas de pendiente en el capítulo de metodología | Cerradas con los valores del preregistro y su justificación. Queda la de L4 y L5, que sí lo está |
| **J-10** | El preregistro se invoca ocho veces como garantía y no está anexado | Va íntegro como ANEXO A |
| **D-02** | «Lo que ninguna sabe hacer es proponerla», en el resumen y en el abstract | Corregido: existen trabajos que las generan y rinden mal en contradicciones entre columnas |
| **D-06** | ODCS vigente es la 3.2.0 | Corregido, con la decisión de fijar la 3.1.0 por compatibilidad declarada como tal |
| **A-01** | No existía declaración de uso de asistencia de IA | Redactada e insertada tras los agradecimientos, con el alcance real |
| **A-02 · P-01 · P-02 · P-12 · P-13** | El capítulo 6 describe la arquitectura sin agente, sin fechas y sin alternativas | El principio que salió de un error propio; las tres alternativas del lenguaje y por qué se cerraron dos; el ciclo de vida presentado como diseño y no como resultado; y lo que dejaron las rondas de revisión |
| **A-04 · P-03** | Los objetivos seguían escritos para un alcance retirado | El compilador retirado del alcance, contado con su razón |
| **A-07 · P-05** | La justificación prometía beneficios que el diseño no mide | «Elegí este problema porque lo encontré midiéndolo», con las 91 reglas monocolumna |
| **A-08 · P-06** | Veintiuna decisiones variable por variable reducidas a aritmética | El recorrido contado, con el descarte de K15, los dos pendientes de DIVIPOLA y la decisión de no reglar la pertenencia étnica |
| **A-09 · P-07** | El arnés aparecía ya separado en dos capas | El acoplamiento que el autor introdujo y retiró, y el control de valor ausente que era inalcanzable |

## Lo pendiente

Del jurado: **J-03** (la razón declarada de la ausencia de L4 y L5), J-11, J-12 a
J-20. Del profesional de Databricks: **D-04** (reimplementar el *split* y las métricas
nativas), **D-08** (sin enmienda de contrato ni reproceso desde la cuarentena), D-09,
D-10, D-11. Del revisor de autoría: P-04, P-08, **P-09** (la enmienda de L5), P-10,
A-06, A-13, A-14, A-15.

## La observación que vale más

> «Nada de lo que bloquea hoy exige medir L4 y L5. Son trabajo de escritura y de
> aparato formal, de dos o tres días. Medir L4 antes de reparar esto sería invertir el
> orden del riesgo.» — jurado académico

> «Las dos rondas anteriores miraron hacia dentro: si el código corre, si las pruebas
> existen. Lo que no miraron es hacia fuera: nadie preguntó si la pieza debía
> escribirse.» — revisor de Databricks

> «El trabajo real existe y el informe no lo cuenta.» — revisor de autoría
