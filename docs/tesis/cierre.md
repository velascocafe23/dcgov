# Cierre del informe

Los capítulos finales: logro de los objetivos, limitaciones, conclusiones y
trabajos futuros. Se escriben con los resultados medidos a la vista y declaran con
la misma claridad lo que todavía no se ha medido.

---

## 7.4 Logro de los objetivos

Los objetivos que se juzgan aquí son los registrados en el anteproyecto, con su redacción literal y sin enmienda. Para cada uno se declara el estado, la evidencia que lo sostiene y, cuando no está cumplido, qué parte falta exactamente.

**Objetivo específico 1 · Caracterizar el estado del arte en contratos de datos, observabilidad de datos y gobernanza shift-left sobre arquitecturas Lakehouse.** Cumplido. El apartado 4.2 recorre siete líneas de trabajo con cincuenta referencias, construidas por búsqueda sistemática y bola de nieve, y el 4.2.7 sitúa este trabajo frente a cada una declarando qué hace distinto y qué no. La caracterización no se quedó en inventario: de ella sale la insuficiencia de la clasificación por dimensiones de calidad que el 4.1.9 argumenta, y esa insuficiencia es la que motiva la taxonomía facetada del artefacto.

**Objetivo específico 2 · Diseñar la arquitectura del framework y el lenguaje de especificación de contratos en YAML, integrados a Databricks Unity Catalog para la transición Bronze→Silver.** Cumplido. La arquitectura está en 6.3 con sus vistas de contexto y de contenedores, y el lenguaje en 6.4.1: un perfil del estándar abierto ODCS v3.1.0 en YAML, que no agrega campos al estándar y exige que cada regla ejecutable declare de dónde sale y cómo se verificó. Un contrato de dcgov es un contrato ODCS válido y lo comprueba el esquema oficial. La integración con Unity Catalog está en 6.4.6: el contrato se refleja en las propiedades y las etiquetas del catálogo, y el linaje queda asociado a la versión del contrato con que se validó cada carga.

**Objetivo específico 3 · Implementar el framework en PySpark sobre Databricks, con validación de esquema, validación semántica, cuarentena, observabilidad y orquestación en Apache Airflow.** Cumplido en sus cinco componentes, con una salvedad que conviene declarar. La validación de esquema y la semántica se compilan del contrato y las aplica DQX sobre Spark; el enrutamiento envía cada fila a Silver o a la cuarentena de su fuente según la criticidad de la regla que falló; las métricas de cada ejecución y su detalle por regla alimentan el tablero de observabilidad con sus siete vistas; y la orquestación es un grafo de Airflow con las cuatro tareas que describe el apartado 6.4.7. Los cuatro primeros componentes se ejecutan de extremo a extremo en la demostración y están cubiertos por pruebas. El grafo de orquestación no lo está: existe y encadena lo que el apartado dice, pero su ejecución no se verifica en integración continua, de modo que es el único componente del artefacto cuyo funcionamiento se afirma sin una prueba que lo sostenga.

**Objetivo específico 4 · Evaluar el impacto del framework mediante un experimento controlado con inyección de fallas sobre dos casos de estudio, comparando el comportamiento con y sin el artefacto.** Parcialmente cumplido, y hay que decir con precisión qué parte. El instrumento de medida está completo y es la parte más sólida del trabajo: corpus congelado con huella, inyección determinista con semillas derivadas, oráculo versionado, bloque de control de casos legítimos y función de evaluación común a todas las líneas, con el diseño y las predicciones fijados antes de medir. Lo que falta es de dos clases distintas. La primera es de alcance: el experimento corrió sobre un caso de estudio y el objetivo compromete dos, de modo que el segundo queda pendiente y con él la evidencia de que el resultado no es propio de una sola fuente. La segunda es de contenido: de las cinco líneas base, tres están medidas y las dos que ponen a prueba la contribución propia, L4 y L5, no lo están, de modo que la comparación con y sin el artefacto que el objetivo pide todavía no tiene las dos mitades. La razón de que L4 y L5 no estén medidas no es de capacidad de cómputo: el contrato de la cuarta línea todavía no se ha producido, y antes de generarlo deben entrar las enmiendas del preregistro que la revisión interna identificó como condición para que la comparación signifique algo, a saber la aceptación mecánica de lo que el censo avala y el oráculo independiente de la Enmienda 3. Cada una de ellas, introducida después de medir, obligaría a repetir la medición. La tercera línea, además, hay que volver a medirla: la Enmienda 1 del preregistro la rehízo por compilar cero reglas.

**Objetivo general · Desarrollar un framework de contratos de datos con observabilidad activa, integrado a la arquitectura Lakehouse de Databricks Unity Catalog, que materialice una gobernanza shift-left en pipelines Bronze–Silver, para la reducción del tiempo de detección y remediación de fallos de calidad de datos en entornos empresariales.** El framework está desarrollado, integrado y operando sobre la frontera Bronze–Silver, y la gobernanza shift-left está materializada en el sentido preciso que el trabajo le da: la expectativa de calidad se declara y se verifica en la ingesta, antes de que el dato llegue a quien lo consume. Sobre la cláusula de finalidad hay que ser explícito y no cómodo. La reducción del tiempo de detección y de remediación es el para qué del objetivo y no una variable que este trabajo mida: el apartado 5.1 descarta el tiempo medio de detección y el de remediación como variables dependientes, porque medirlos exige un entorno operativo con incidentes reales y un periodo de observación que este trabajo no tiene, y porque hacerlo sobre un corpus inyectado habría producido una cifra sin significado. Lo que sí se mide es el eslabón anterior y necesario: qué clase de fallo alcanza a detectarse en la ingesta y qué clase no. Un fallo que ninguna herramienta detecta en la frontera no tiene tiempo de detección que reducir, y el resultado disponible muestra que existe una clase entera de fallos en esa situación. De modo que el objetivo general queda cumplido en su construcción y su integración, y su efecto sobre los tiempos queda como la medición que el trabajo habilita y no realiza.

---

## 8 LIMITACIONES

Se enuncian en orden de gravedad, y no en el orden en que resultan cómodas.

**El compilador propio quedó fuera del alcance.** El plan de trabajo original reservaba una fase a un compilador propio de contratos a verificaciones ejecutables y lo presentaba como componente central del artefacto. Al preparar la medición de las líneas base comprobé que el generador nativo del motor de validación ya compila el contrato, y que escribir un compilador propio habría añadido una pieza que hay que mantener sin añadir capacidad: la misma regla, compilada por código propio en vez de por el del motor, no detecta nada que el motor no detecte, y sí introduce una fuente de divergencia entre lo que el contrato declara y lo que se ejecuta. La decisión fue no escribirlo y delegar la compilación, y queda registrada como decisión de arquitectura. Ninguno de los objetivos registrados compromete ese compilador, de modo que la desviación es del plan de trabajo y no de los objetivos; se declara aquí porque un lector que venga del anteproyecto lo echaría de menos.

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
si una detección acierta usa esos mismos predicados. El trabajo declara dos defensas (el acierto del contrato no es el hallazgo, y quien redacta el contrato no es quien
escribió la taxonomía) pero ninguna separa del todo el estímulo del criterio. La
corrección prevista, registrada antes de medir L4, es reservar testigos: declarar
varias combinaciones por instancia, inyectar unas y guardar otras fuera del texto
que recibe el modelo, y reportar la cobertura sobre las vistas y sobre las
reservadas por separado.

**Una sola fuente documental y un solo dominio.** La taxonomía, el contrato y los
resultados provienen de los microdatos de Estadísticas Vitales de nacimientos de
Colombia de 2023 y de su DDI. El trabajo no afirma que el procedimiento generalice a
fuentes sin documentación formal, ni a dominios cuya documentación no enumere
categorías. Lo que sí afirma es que la clase de fuente a la que se aplica (registros
administrativos con instrumento publicado) es amplia y está mal servida por las
herramientas disponibles.

**Las corrupciones son en su mayoría sintéticas.** Un episodio del desarrollo fue
naturalista (los seiscientos quince registros que refutaron la regla y los treinta y
siete que la sostuvieron) pero cubre dos de treinta y una instancias; el resto se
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
documentación (el perfilador de la biblioteca, la generación asistida por un modelo
a partir de estadísticas de perfil, y el contrato de solo esquema) cubre una sola de
las doce. No es cuestión de grado: es el límite de inducir
reglas de la distribución observada, y la taxonomía lo predijo antes de que se
midiera. Queda por descartar que sea cuestión de configuración, porque la tercera
línea se declaró con todas sus columnas como texto y ni la primera ni la segunda
recibieron el documento; esa comprobación está en el plan, y hasta hacerla la
afirmación se limita a los inductores tal como vienen configurados por defecto. Lo que el perfilador alcanza (once de las treinta y una instancias, todas
de valor ausente o fuera del dominio observado) es exactamente lo que la faceta de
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
independencia (con testigos reservados, o con el instructivo de validación del
propio productor del dato) es la primera tarea de lo que viene.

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

**Cerrar la medición pendiente.** Ejecutar L5 antes que L4 (el orden está fijado
para que la configuración de L4 no pueda ajustarse a la vista del resultado de su
comparador), con los testigos reservados y con la aceptación de propuestas vuelta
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
