# ADR-007 · Adjudicación manual de las detecciones inválidas y precisión ajustada

- **Estado:** aceptada
- **Fecha:** 2026-10-02
- **Decisor:** Sebastián Velasco Ardila
- **Implementación:** `src/dcgov/evaluation/adjudicacion.py` · **Protocolo:** [docs/adjudicacion.md](../adjudicacion.md)
- **Antecedentes:** [ADR-000](ADR-000-stack-y-reproducibilidad.md) (régimen de aleatoriedad y verdad-terreno firmada), [ADR-002](ADR-002-estrategia-e-instancia.md) (estrategia frente a instancia)

## Contexto

La función de evaluación es binaria. Una detección es un par (registro, columna); se cuenta como acierto si ese registro estaba corrompido en esa instancia, y como inválida en cualquier otro caso. Esa dicotomía es lo que el jurado señaló como bloqueante del criterio de evaluación, y tiene razón: una detección contada como inválida puede ser tres cosas que no se parecen entre sí.

1. **Un falso positivo de verdad.** La herramienta marcó un registro legítimo. Es un error suyo y debe contarse como tal.
2. **Un acierto mal atribuido.** El registro sí estaba corrompido, pero la herramienta lo señaló por otra columna de la misma fila o lo atribuyó a otra instancia. La herramienta vio el fallo; lo que falló fue la atribución.
3. **Una detección correcta no anotada.** El registro trae un fallo real que los datos oficiales ya traían y que el ledger no anota, porque no lo inyectó nadie. El censo de nativas protege las filas que violaban una instancia *de la taxonomía*, no cualquier anomalía que una herramienta pueda ver.

Mientras las tres se cuenten igual, **la precisión que reporta el trabajo está sesgada a la baja y no se sabe cuánto**. El sesgo no es simétrico ni acotable por argumento: depende de cuántas detecciones caen en cada caso, que es un hecho empírico de la corrida.

El criterio de acierto por celda ya se relajó en la sesión 4 —una instancia multicampo se cuenta acertada si la herramienta marca la fila por cualquiera de las columnas que la instancia declara—, y eso absorbió parte del caso 2. No lo absorbió todo: queda la atribución a una instancia distinta de la que se inyectó, y queda entero el caso 3, que ninguna relajación del criterio automático puede resolver porque exige mirar el dato.

Lo que el jurado pide es adjudicar a mano una muestra y reportar la precisión ajustada. Esta decisión fija **cómo**, de modo que la cifra resultante sea defendible y no una corrección al gusto del autor.

## Decisión

**La adjudicación la hace una persona; el instrumento no la hace por ella.** Ningún criterio automático puede distinguir el caso 1 del caso 3 sin una regla que ya sepa qué es un fallo real, y esa regla es precisamente lo que el trabajo está evaluando. Automatizar la adjudicación convertiría la corrección en una petición de principio. El módulo construye la muestra, la ficha y el estimador; el juicio es del autor y queda escrito con su nota.

**La población es la que `evaluate` declara inválida, no otra.** La muestra se extrae de `metrics.clasificar`, la misma pieza en que `evaluate` se apoya, con el mismo filtro de nativas y el mismo mapa de campos. Si la adjudicación partiera de una clasificación propia, corregiría una cifra distinta de la publicada y el jurado no tendría manera de notarlo. Una prueba lo fija: `len(validas) / len(detecciones)` tiene que ser igual a `Result.precision`.

**Vocabulario de cuatro veredictos, cerrado.** `falso_positivo`, `atribucion`, `nativa`, `indecidible`. Son cuatro porque son tres los casos que el jurado nombró, más el reconocimiento de que algunos no se pueden juzgar. Cada uno tiene un efecto distinto y declarado sobre el numerador: `falso_positivo` cuenta como error, `atribucion` y `nativa` rescatan la detección, `indecidible` sale del estimador puntual. Un vocabulario más fino —distinguir, por ejemplo, el fallo nativo que el censo ya conocía del que no— produciría categorías que el adjudicador no puede separar de forma fiable, y una categoría aplicada de forma inconsistente es peor que no tenerla. Un veredicto fuera del vocabulario hace fallar el cálculo; no se admite una categoría nueva escrita en la ficha.

**El tamaño de muestra se deriva del margen, no se postula.** El objetivo se declara sobre la cifra que el informe reporta —la precisión— y no sobre la proporción intermedia que se adjudica: **±4 puntos porcentuales al 95 %**. La precisión ajustada es afín en la proporción `θ` de inválidas que no son error, y vale `cruda + (1 − cruda) · θ`; un margen de *m* sobre la precisión equivale entonces a uno de `m / (1 − cruda)` sobre `θ`, y el tamaño sale de la fórmula de la proporción en el peor caso `θ = 0,5`. Con la precisión cruda de L1 publicada en la sesión 4 (0,564 sobre 1 954 detecciones, es decir 852 inválidas), **la muestra es de 115 casos**, el 13,5 % de la población.

El peor caso `θ = 0,5` se usa a propósito: `θ` es justamente lo que no se sabe antes de adjudicar, y suponerlo favorable para abaratar la muestra sería circular. El resultado es conservador por dos vías más —ignora que el muestreo es sin reemplazo sobre población finita e ignora que la estratificación reduce la varianza— y 115 casos son además una carga que una persona puede sostener de verdad en una sesión de trabajo, lo que importa porque una muestra que no se adjudica no sirve. Cuando el tamaño así calculado alcanza a la población, se adjudica la población entera: por debajo de ese punto el censo cuesta menos que el argumento de por qué la muestra basta.

**Muestreo estratificado por línea base y por instancia, con semilla derivada.** Cada línea base se muestrea por separado, con su propio tamaño calculado a partir de su propia precisión cruda, porque la precisión se reporta por herramienta. Dentro de una línea, el estrato de una detección es: `control` si la fila pertenece al bloque de trampas, las unidades que el ledger anota para esa fila si las anota, y `sin_anotacion` si no dice nada de ella. El estrato predice el veredicto casi por completo —una detección sobre una fila anotada en B6 es candidata a acierto mal atribuido; una sobre una fila que el ledger no menciona no lo es—, de modo que estratificar evita que la muestra caiga por azar en el estrato equivocado y reduce la varianza. El bloque de control es su propio estrato porque ahí el veredicto esperado se conoce de antemano, lo que lo convierte en la calibración del adjudicador.

La semilla se deriva de `dcgov.seeds` con la etiqueta `adjudicacion:<línea>`, conforme a ADR-000: nada de `random.seed()` global ni de `hash()` de Python. Cada línea tiene su generador, de modo que añadir una línea no cambia la muestra ya adjudicada de otra. La semilla derivada queda escrita en el sidecar de la ficha.

**Reparto proporcional con resto mayor, sin piso por estrato.** Cada estrato recibe la parte entera de su cuota y las unidades sobrantes van a los restos más grandes, con el nombre del estrato como desempate para que el reparto no dependa del orden de iteración de un diccionario. Se descarta un piso de un caso por estrato: daría voz a los estratos diminutos, pero rompe la autoponderación y obliga a pesos muy desiguales, que es exactamente lo que infla la varianza que la estratificación venía a reducir. El precio del reparto proporcional es que los estratos más pequeños pueden quedar sin ningún caso; su población hereda el `θ` global por imputación, y el resultado declara cuánta población quedó bajo esa imputación (`n_invalidas_representadas`) en vez de esconderlo.

**Estimador estratificado e intervalo de Wilson sobre tamaño efectivo.** `θ` es el promedio de las proporciones de cada estrato, ponderado por el tamaño del estrato en la población de inválidas. Se usa el ponderado y no la proporción simple porque el reparto proporcional solo es exacto salvo redondeo, y un estrato pequeño que recibió una unidad de resto pesaría de más en el promedio simple.

El intervalo es el de **Wilson** calculado sobre un **tamaño efectivo**: se estima la varianza del estimador estratificado —con corrección por población finita en cada estrato— y se convierte en el tamaño de muestra que produciría esa varianza bajo muestreo simple (Kish, 1965; Dean y Pagano, 2015). Así el intervalo hereda el buen comportamiento de Wilson en los extremos sin ignorar el diseño. El tamaño efectivo se acota por arriba al número de casos realmente adjudicados: la estratificación reduce la varianza, y de ahí saldría un tamaño mayor que la muestra, lo que estrecharía el intervalo por debajo de lo que la evidencia sostiene.

Wilson y no **Wald** porque el estimador aquí vive cerca de los extremos: si casi toda detección inválida resulta ser un acierto mal atribuido, Wald devuelve un límite superior mayor que 1, y un intervalo de ancho cero cuando la proporción es exactamente 0 o 1 (Brown, Cai y DasGupta, 2001). Wilson no sale de [0, 1] y conserva cobertura con muestras de cien casos, que es el tamaño del que se dispone. Las tres confianzas admitidas (90 %, 95 %, 99 %) se tabulan en lugar de calcularse: una aproximación racional de la normal inversa añadiría a la tesis un número que nadie puede verificar a mano, para resolver un problema que no existe.

**Lo indecidible sale del punto y vuelve como cota.** Un caso que el adjudicador no puede juzgar no recibe un veredicto inventado: sale del estimador puntual, y la incertidumbre que introduce se reporta como dos cotas calculadas con el mismo estimador ponderado, imputando a los indecidibles primero `falso_positivo` y después `atribucion`. Las cotas acotan el punto por construcción. Si la fracción indecidible pasa del **10 %** de la muestra, el resultado lo advierte y el valor defendible son las cotas, no el punto. Si toda la muestra queda indecidible, el cálculo falla en lugar de devolver una cifra: lo que falta entonces es contexto en la ficha, no un estimador distinto.

**La ficha se firma, pero solo en la parte que nadie debe tocar.** La ficha es un CSV con trece columnas fijas y dos que la persona llena. El checksum SHA-256 cubre las trece fijas; `veredicto` y `nota` quedan fuera por construcción. Es la misma idea del ledger —un artefacto alterado falla en vez de producir una métrica silenciosamente errónea— adaptada a un archivo cuyo propósito es que alguien escriba en él. Un segundo checksum cubre el conjunto de identificadores de caso, y se verifica primero: borrar las filas que no se supieron juzgar es el accidente probable, y así el mensaje nombra el accidente en vez de hablar de una firma que no cuadra. El identificador de cada caso se deriva de su contenido con BLAKE2b y no de su posición, porque una hoja de cálculo reordena filas y los veredictos tienen que seguir pegados a su caso.

**La precisión ajustada se reporta al lado de la cruda, siempre.** `tabla_ajustada` pone las dos en la misma fila, con el intervalo, el número de inválidas, el número de adjudicadas, los indecidibles y las cotas. Reportar solo la ajustada ocultaría la magnitud de la corrección, que es parte del hallazgo.

**El recall no se toca.** La adjudicación reclasifica el numerador de la precisión y nada más. El recall se mide contra las unidades del ledger, que son hechos de la inyección y no están en discusión: una detección rescatada como `nativa` no añade una unidad de verdad-terreno, y una rescatada como `atribucion` ya cuenta o no cuenta como acierto según el criterio de la sesión 4, que no cambia aquí.

## Alternativas descartadas

**Adjudicar todas las detecciones inválidas.** Son 852 solo en L1. Elimina el intervalo de confianza, que es atractivo, pero al costo de una carga que en la práctica se traduce en adjudicaciones apresuradas al final de la lista. Un censo mal adjudicado es peor que una muestra bien adjudicada con su intervalo declarado. Se conserva como comportamiento automático cuando la población es pequeña, donde el argumento se invierte.

**Relajar más el criterio automático de acierto en lugar de adjudicar.** Era la salida barata: ampliar las columnas admitidas por instancia hasta que la mayoría de los casos 2 contara como acierto. Se descarta porque no alcanza al caso 3 —ningún criterio sobre el ledger ve un fallo que el ledger no anota— y porque cada relajación del criterio automático debilita la medición de todas las líneas base a la vez, incluida la propia. El criterio se relaja con argumento, como en la sesión 4, no para mejorar un número.

**Ampliar el ledger con los fallos nativos que aparezcan.** Anotar en el ledger los fallos reales que la adjudicación descubra convertiría los casos 3 en aciertos ordinarios y haría innecesaria la corrección. Se descarta porque el ledger es la verdad-terreno *inyectada*, con checksum y plan declarado: ampliarlo con hallazgos posteriores a la medición rompe su propiedad esencial, que es haber sido escrito antes de ver los resultados. La adjudicación corrige la métrica; no reescribe la verdad-terreno.

**Un intervalo bootstrap sobre la muestra adjudicada.** Habría evitado la discusión sobre el método analítico y maneja el diseño estratificado con naturalidad. Se descarta por una razón de verificabilidad: un intervalo bootstrap depende de una semilla y de un número de remuestreos, y aunque ambos se declararían, el lector no puede reproducirlo a mano. Wilson sobre tamaño efectivo se verifica con una calculadora a partir de las cifras que la ficha publica.

**Dejar la precisión cruda y declarar el sesgo cualitativamente.** Es lo que el informe V1.4 hace, y es lo que el jurado rechazó. Se registra aquí porque la alternativa existía y fue evaluada: decir «la precisión está subestimada» sin cuantificarlo deja al lector sin nada que hacer con la afirmación.

## Consecuencias

**Positivas.** La precisión del trabajo pasa de ser una cifra con un sesgo reconocido y sin medir a una con corrección puntual, intervalo y cotas. La corrección es auditable de principio a fin: la muestra se reproduce desde la semilla, la ficha lleva la firma de su contenido y los veredictos quedan con la nota de quien los escribió. El instrumento es independiente del caso de estudio y sirve igual para el segundo (USAFacts) sin cambios.

**Negativas.** Introduce un paso manual en una cadena que hasta aquí era enteramente reproducible desde el `Makefile`: la ficha llena es un insumo humano, y `reproduce-all` no puede regenerarla. Se mitiga versionando las fichas adjudicadas junto a los resultados, de modo que la cifra sí se regenere desde ellas. Además, la precisión ajustada deja de ser comparable con las que publican los trabajos que no adjudican, y el informe tendrá que reportar las dos por eso.

**Riesgo abierto.** El adjudicador es el autor, que conoce el plan de inyección y tiene interés en el resultado. El bloque de control, incluido como estrato propio, es la única mitigación interna: son filas legítimas cuyo veredicto esperado se conoce, y una tasa alta de `atribucion` o `nativa` sobre ellas indica un adjudicador que está rescatando de más. Una mitigación más fuerte —un segundo adjudicador independiente y un coeficiente de acuerdo— queda fuera del alcance de la entrega y se declara como tal.

---

## Enmienda del 2 de octubre de 2026 · Los estratos se colapsan antes de repartir

**Motivo.** Un revisor de la ronda 7 midió por simulación la cobertura del intervalo y encontró que no cubre lo que dice cubrir. La causa está en el estimador tal como se describió arriba: con reparto proporcional, un estrato cuya cuota es menor que uno no recibe ningún caso, y el estimador no puede hacer otra cosa que renormalizar los pesos sobre los estratos representados. Eso equivale a imputar a los demás el `theta` global **con varianza cero**: su población entra en el punto estimado y no entra en el intervalo.

**La medición.** `experiments/adjudicacion/cobertura_del_intervalo.py` reproduce la cifra. Perfil: unos pocos estratos grandes y una cola de instancias raras con un `theta` muy distinto, que es como reparte un ledger real. 2.000 réplicas por celda.

| Estratos en la cola | Muestra | Población sin representar | Cobertura sin colapso | Cobertura con colapso |
|---|---|---|---|---|
| 10 | 120 | 1,4 % | 99,5 % | 99,5 % |
| 25 | 100 | 5,4 % | 98,4 % | 99,4 % |
| 45 | 70 | 12,6 % | **91,8 %** | 99,7 % |
| 60 | 60 | 18,9 % | **74,5 %** | 99,8 % |
| 80 | 50 | 25,6 % | **53,9 %** | 99,5 % |

Un intervalo nominal del 95 % que cubre el 54 % de las veces no es conservador ni optimista: es falso.

**La decisión.** `colapsar_estratos` funde en uno (`resto_colapsado`) los estratos a los que el reparto no llegaría, **antes** de repartir. La regla de parada es que ningún estrato del diseño quede por debajo de `MINIMO_POR_ESTRATO = 2`: se absorbe el más pequeño primero y se sigue absorbiendo mientras el montón acumulado tampoco llegue, de modo que el resultado no depende del orden de iteración.

Dos y no uno porque con un solo caso el estrato da su `theta_h` y no da varianza, y el estimador tendría que colapsarlo *al estimar* —el intervalo se calcularía entonces sobre un diseño distinto del que se muestreó—.

**Por qué en el diseño y no en el estimador.** Es donde se puede corregir. Si cada estrato del diseño recibe casos, no hay nada que imputar. Aguas abajo solo se puede declarar la imputación, que es lo que la versión anterior hacía.

**Lo que cuesta.** Los estratos fundidos pierden la reducción de varianza que la estratificación les daba: el intervalo se ensancha entre un 1 % y un 5 % según el escenario. Queda además **conservador** —cubre por encima del nominal— y el informe debe decirlo en vez de presentarlo como exacto. Un intervalo más estrecho que no cubre no es más informativo: es falso.

**Lo que se conserva.** La ficha lleva ahora las dos columnas: `estrato`, el del diseño, que es el que el estimador pondera, y `estrato_declarado`, la instancia que el ledger anota, que es por lo que el adjudicador juzga el caso. El sidecar declara `colapso_de_estratos`, `poblacion_por_estrato_declarado` y `minimo_por_estrato`: el colapso es una decisión del diseño y tiene que quedar a la vista, no deducirse de que un nombre no aparezca.

La advertencia «heredan el theta global» se mantiene como red para el caso degenerado, y `_tabla_estratos` emite ahora una fila con `n_h = 0` por cada estrato declarado que no recibió casos. Antes esa fila no existía y la única señal era que dos totales no cuadraban.

**Verificación.** `tests/test_adjudicacion.py` carga el guion de simulación publicado —no reimplementa su bucle: una prueba que reescribe lo que verifica comparte con ello los supuestos equivocados, que es el modo de fallo que la ronda 7 encontró tres veces— y comprueba que sin colapso la cobertura cae por debajo del 85 % y con colapso se sostiene sobre el 95 %.
