# Cierre del informe

Los capítulos finales: logro de los objetivos, limitaciones, conclusiones y
trabajos futuros. Se escriben con los resultados medidos a la vista y declaran con
la misma claridad lo que todavía no se ha medido.

---

## 7.4 Logro de los objetivos

**Objetivo 1 · Caracterizar las formas de fallo que la documentación permite
detectar.** Cumplido. La taxonomía facetada registra quince formas y treinta y seis
instancias sobre las treinta y nueve variables revisadas del instrumento, cruzadas
por dos facetas: de qué artefacto debe salir la regla y cuántos campos mira. El
plano de las dos facetas está cerrado —ninguna celda queda sin declarar, y las
vacías lo están con una justificación escrita, no por omisión—, lo que convierte a
la taxonomía en algo más que un inventario: en un instrumento que **predice** dónde
se va a quedar corta cada herramienta antes de medirla. Cuatro instancias tienen
procedencia distribucional declarada, y el perfilador alcanzó once. La diferencia no
contradice la faceta: la descomposición de esas once es dos instancias de control, ocho
de dominio declarado —aquellas en que el dominio observado coincide con el declarado,
ocho de las catorce de esa forma— y una de catálogo externo. La faceta predice de qué
artefacto tiene que salir la regla, no cuántas acertará por coincidencia quien no lea
ninguno, y esa distinción conviene conservarla porque es la que hace falsable a la
taxonomía.

**Objetivo 2 · Diseñar el lenguaje de contratos con procedencia documental.**
Cumplido. El perfil de procedencia 1.0 es un perfil del estándar abierto ODCS
v3.1.0 y no un formato propio: no agrega campos al estándar, sino que exige que cada
regla ejecutable declare, con campos que ODCS ya tiene, de dónde sale y cómo se
verificó. Un contrato de dcgov es un contrato ODCS válido, y lo comprueba el esquema
oficial del estándar. La validación tiene dos capas: la estructural, contra los dos
esquemas, y la semántica, que verifica lo que un esquema no puede —que los
localizadores existan en el documento citado, que la tasa del censo cuadre con sus
conteos y que ninguna regla aceptada tenga un censo que la devuelva a revisión—. La
compilación del contrato a reglas ejecutables se delega a DQX, y una prueba
automática la regenera contra la biblioteca ejecutada para que la equivalencia no se
suponga.

**Objetivo 3 · Construir el artefacto que produce y opera esos contratos.**
Cumplido. La superficie de autoría recorre propuesta, compuerta de forma, censo
contra datos reales, revisión humana y publicación; la capa de operación aplica el
contrato con DQX sobre Spark y enruta cada fila por uno de dos caminos. Las dos
están ejecutadas, no descritas: el paso de Bronze a Silver se corre sobre un corpus
sintético de cincuenta mil filas con Spark y DQX reales —no sobre la muestra de
EEVV, que requiere el entorno de Databricks—, y su enrutamiento se verifica contra
el ledger de corrupciones en vez de darse por bueno: quinientos cincuenta y cinco
incumplimientos anotados y quinientos cincuenta y cinco en la cuarentena. Conviene
leer esa coincidencia por lo que es: una comprobación de que el **motor** enruta lo
que debe, y no una medida de la calidad de las reglas, que es lo que el capítulo 7
mide aparte. La compuerta de forma se enfrenta a un banco de diecisiete
propuestas, quince de ellas inadmisibles, y rechaza las quince con el motivo exacto
que cada una debía producir.

**Objetivo 4 · Evaluar el artefacto frente a las alternativas.** Parcialmente
cumplido, y conviene decir con precisión qué parte. El instrumento de medida está
completo: corpus congelado con huella, inyección determinista, oráculo versionado,
bloque de control de casos legítimos y función de evaluación común a todas las
líneas. Tres de las cinco líneas base están medidas. **Las dos que ponen a prueba la
contribución propia —el contrato producido por el proceso y su ablación sin el
proceso— no lo están**, porque requieren el punto de servicio del modelo en
Databricks, y sus predicciones están preregistradas antes de medir precisamente para
que el resultado no pueda ajustarse después. Hasta que esa medición exista, el
trabajo no puede afirmar que su proceso aporte.

---

## 8 LIMITACIONES

Se enuncian en orden de gravedad, y no en el orden en que resultan cómodas.

**La contribución propia no está medida.** Es la limitación principal y de ella
dependen las demás. Lo que hoy está demostrado es que ninguna línea sin
documentación alcanza una instancia que relacione dos o más campos: cero de doce.
Ese resultado es sólido, está preregistrado y coincide con lo que la taxonomía
predijo, pero es, en rigor, **un resultado sobre el límite de las alternativas y no
sobre el valor del artefacto**. La afirmación de que el proceso aporta por encima de
la mera disponibilidad del documento se decidirá con la comparación entre L4 y L5, y
el preregistro compromete a reportar su resultado sea cual sea.

**El estímulo y el criterio comparten origen.** El corpus se corrompe inyectando
combinaciones que los predicados de la taxonomía prohíben, y el oráculo que decide
si una detección acierta usa esos mismos predicados. El trabajo declara dos defensas
—el acierto del contrato no es el hallazgo, y quien redacta el contrato no es quien
escribió la taxonomía— pero ninguna separa del todo el estímulo del criterio. La
corrección prevista, registrada antes de medir L4, es reservar testigos: declarar
varias combinaciones por instancia, inyectar unas y guardar otras fuera del texto
que recibe el modelo, y reportar la cobertura sobre las vistas y sobre las
reservadas por separado.

**Una sola fuente documental y un solo dominio.** La taxonomía, el contrato y los
resultados provienen de los microdatos de Estadísticas Vitales de nacimientos de
Colombia de 2023 y de su DDI. El trabajo no afirma que el procedimiento generalice a
fuentes sin documentación formal, ni a dominios cuya documentación no enumere
categorías. Lo que sí afirma es que la clase de fuente a la que se aplica —registros
administrativos con instrumento publicado— es amplia y está mal servida por las
herramientas disponibles.

**Las corrupciones son en su mayoría sintéticas.** Un episodio del desarrollo fue
naturalista —los seiscientos quince registros que refutaron la regla y los treinta y
siete que la sostuvieron— pero cubre dos de treinta y una instancias; el resto se
inyecta según un plan. La literatura advierte que los detectores rinden mejor sobre
errores sintéticos que sobre errores reales, de modo que las cifras de cobertura
deben leerse como una comparación entre herramientas sobre el mismo estímulo, y no
como una estimación de su desempeño en producción.

**El bloque de control es pequeño y desigual.** Seis configuraciones legítimas
cubren parte de las instancias centrales y dejan otras sin exposición a falsos
positivos. Como la mitad del valor de un detector semántico está en no destruir
información válida, esa desigualdad limita lo que se puede concluir sobre el riesgo
de marcar de más justo donde el artefacto propone su aporte.

**La capa de autorización no está construida.** El artefacto gobierna qué reglas
entran a un contrato y qué filas pasan a Silver, pero no quién puede publicar un
contrato ni quién puede marcar una fila como remediada. Para un trabajo que se
titula de gobernanza, es una ausencia que conviene nombrar en vez de dejarla
implícita.

**El informe no reporta que la primera línea base falló dos de los cuatro
controles del instrumento.** El diseño experimental fija que las instancias A1 a A4
verifican que la herramienta opera, y que una herramienta que no detecte siquiera
esos fallos no permite atribuir su desempeño posterior a la procedencia. El
perfilador no cubrió A3 ni A4. Por la regla que este mismo trabajo escribió, ese
control no pasó, y el capítulo de resultados debe decirlo antes de interpretar las
cifras que siguen.

**Las líneas base no son todas las que un profesional usaría, y una es débil por
construcción.** La tercera línea es un contrato de solo esquema con las cuarenta
columnas declaradas como texto: no puede detectar nada, y el estándar admite tipos
lógicos y enumeraciones que habrían cubierto buena parte de las instancias de
dominio. No hay tampoco una línea base humana, ni herramientas de uso extendido como
Great Expectations, Soda o las pruebas de dbt. En rigor, lo medido es que ningún
**inductor automático de reglas** alcanza las relaciones entre campos, y no que
ninguna **herramienta** pueda expresarlas.

**La precisión y los falsos positivos se miden contra el catálogo del propio
autor.** Una detección que cae fuera de las columnas que las instancias declaran
cuenta como error aunque sea correcta. Como el contrato propio se redacta del mismo
documento del que salió la taxonomía, sus reglas coinciden con el catálogo por
construcción y tiene menos superficie de falso positivo que las alternativas.

**Las doce instancias que relacionan campos no son doce evidencias
independientes.** Cuatro de ellas son el mismo par de columnas con la misma
estrategia, y otras dos la misma columna: hay del orden de seis relaciones
distintas. El resultado se sostiene, pero su peso es el de seis y no el de doce, y
así debe leerse y reportarse.

**El esfuerzo de especificación no se midió.** El objetivo general menciona la
reducción del tiempo de detección y remediación, y el diseño experimental no lo
instrumenta. Lo que el trabajo mide es cobertura, precisión y falsos positivos; el
costo humano de especificar un contrato queda fuera, y así debe leerse.

---

## 9 CONCLUSIONES

**Las reglas que relacionan campos no están al alcance de la inducción desde los
datos, y la prueba es negativa.** De las treinta y una instancias de fallo evaluadas sobre registros
oficiales, doce relacionan dos o más campos. Ninguna de las tres líneas base sin
documentación —el perfilador de la biblioteca, la generación asistida por un modelo
a partir de estadísticas de perfil, y el contrato de solo esquema— cubre una sola de
las doce. No es cuestión de grado: es el límite de inducir
reglas de la distribución observada, y la taxonomía lo predijo antes de que se
midiera. Queda por descartar que sea cuestión de configuración, porque la tercera
línea se declaró con todas sus columnas como texto y ni la primera ni la segunda
recibieron el documento; esa comprobación está en el plan, y hasta hacerla la
afirmación se limita a los inductores tal como vienen configurados por defecto. Lo que el perfilador alcanza —once de las treinta y una instancias, todas
de valor ausente o fuera del dominio observado— es exactamente lo que la faceta de
procedencia anticipaba que alcanzaría.

**Citar no basta.** El episodio que dio forma al artefacto es también su conclusión
más incómoda. Dos reglas pueden citar el mismo documento, ser las dos plausibles y
ser una de ellas falsa; y la falsa fallaba en seiscientos quince registros oficiales,
ninguno de ellos erróneo. De ahí que el censo contra datos reales no sea un informe
sino una compuerta: una regla que ya viola demasiados registros del corpus limpio
describe mal el dominio y vuelve a revisión humana antes de gobernar nada. La
procedencia documental hace la regla **auditable**; solo el contraste con los datos
la hace **cierta**.

**La procedencia puede sobrevivir el recorrido completo.** El trabajo muestra que el
localizador de una variable puede ir desde el párrafo del documento hasta la regla
del contrato, de ahí a la verificación que el motor ejecuta, y de ahí a la fila que
se desvía a cuarentena, sin perderse en ninguna de las transformaciones intermedias.
Esa continuidad es lo que convierte una cuarentena en una cola de trabajo revisable:
quien recibe una fila rechazada puede ir al párrafo que explica por qué, sin salir
de la tabla. Es, de los tres pilares del aporte, el que menos aparece en la
literatura consultada y el que el trabajo puede sostener hoy con evidencia.

**Un instrumento de medida vale lo que vale su oráculo.** Buena parte del esfuerzo
de este trabajo se fue en construir cómo medir, no en qué medir: corpus con huella
criptográfica, inyección determinista reproducible en tres intérpretes, ledger que
anota qué registro se corrompió y según qué instancia, bloque de control de casos
legítimos, y una función de evaluación idéntica para todas las líneas. Ese
instrumento es reproducible y está versionado, y eso es lo que permite que la
pregunta central se responda con evidencia en vez de con argumento, incluso si la
respuesta resulta desfavorable. Lo que todavía **no** es, y conviene no confundirlo,
es independiente del artefacto que evalúa: su oráculo son los predicados de la
taxonomía, que es también de donde salen las corrupciones. Conseguir esa
independencia —con testigos reservados, o con el instructivo de validación del
propio productor del dato— es la primera tarea de lo que viene.

**Lo que este trabajo todavía no concluye.** No concluye que el proceso de dcgov
aporte por encima de la mera disponibilidad de la documentación: esa es la
comparación entre L4 y L5, está preregistrada y no está hecha. No concluye que un
modelo de lenguaje escriba mejores reglas que una persona. Y no concluye que el
procedimiento generalice a fuentes sin documentación formal. Decirlo aquí no es una
cautela de formulario: un trabajo que declara con precisión lo que no puede afirmar
vale más que uno que generaliza de más, y el preregistro existe justamente para que
esa frontera no se mueva después de ver los resultados.

---

## 10 TRABAJOS FUTUROS

**Cerrar la medición pendiente.** Ejecutar L5 antes que L4 —el orden está fijado
para que la configuración de L4 no pueda ajustarse a la vista del resultado de su
comparador—, con los testigos reservados y con la aceptación de propuestas vuelta
mecánica y preespecificada, de modo que la diferencia entre las dos líneas no pueda
atribuirse a la intervención de quien escribió el oráculo.

**Un oráculo que no escriba el autor.** La metodología del productor del dato
remite a un instructivo de validación y depuración con reglas de edición propias. Si
se consigue, deja de hacer falta que el trabajo defina qué es un fallo: lo define el
instituto que produce el dato, y la amenaza de circularidad se cierra de raíz. Es la
línea de trabajo con mejor relación entre esfuerzo y valor de todas las aquí
listadas.

**Un segundo caso de estudio.** Una fuente de dominio distinto, con documentación
formal y con una comunidad que la use, permitiría decir algo sobre generalización
que un solo caso no autoriza a decir.

**La capa de gobierno.** Propietarios, permisos diferenciados sobre Silver y sobre
la cuarentena, y una ruta de publicación del contrato que exija revisión. Es lo que
convierte el artefacto de demostración en algo que un equipo puede operar.

**El ciclo de vida del contrato.** Hoy el artefacto produce un contrato y lo aplica.
Lo que no resuelve todavía es qué pasa cuando la fuente cambia: cómo se detecta que
una regla quedó obsoleta, cómo se propone su enmienda y cómo se mide si la versión
nueva detectó más o solo molestó más. Las vistas del tablero están diseñadas para
responder esa pregunta y la respuesta aún no se ha dado.

**El costo humano.** Medir cuánto cuesta especificar un contrato con el artefacto
frente a hacerlo a mano, con un protocolo cronometrado y personas ajenas al
proyecto. Es la variable que el objetivo general insinúa y que este trabajo dejó
fuera, y la que más le importa a quien tenga que decidir si adopta esto o no.
