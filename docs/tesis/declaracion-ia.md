# Declaración de uso de herramientas de inteligencia artificial

Se inserta en el documento después de los agradecimientos (`texto.py` lo hace).
Si la UPB exige una forma distinta (formato institucional o anexo firmado), se
confirma con el director antes del depósito; el contenido es el que sigue.

---

## DECLARACIÓN DE USO DE HERRAMIENTAS DE INTELIGENCIA ARTIFICIAL

Este trabajo se escribió y se construyó con asistencia de modelos de lenguaje, y
declaro aquí el alcance exacto de esa asistencia.

**Lo que decidí yo.** La elección del problema, la del caso de estudio y la de la
fuente documental. Los objetivos general y específicos, y su reformulación del 18 de
septiembre de 2026. La arquitectura del artefacto y cada una de las decisiones
registradas en los seis documentos de decisión de arquitectura del repositorio, que
me nombran como decisor, junto con las alternativas que descarté y los motivos del
descarte. La estructura de la taxonomía y la decisión sobre cada una de las treinta y
nueve variables del instrumento, incluida la de no construir reglas sobre la variable
de pertenencia étnica. La reformulación de la instancia B8 tras su refutación
empírica y el descarte de la candidata K15. El umbral de retorno a revisión y los
demás parámetros fijados en el preregistro. Y la decisión de retirar del alcance el
compilador de contratos al comprobar que esa capacidad ya existía en una biblioteca
mantenida.

**Asistencia en la redacción.** Los capítulos de este documento se redactaron con
asistencia de un modelo de lenguaje a partir de mis propias explicaciones, decisiones
y resultados: yo aportaba el contenido y el criterio, y el modelo la redacción en
prosa académica. Revisé y aprobé cada párrafo. Las afirmaciones de hecho, las cifras
y las citas son de mi responsabilidad. La asistencia se prestó con modelos de la
familia Claude, de Anthropic, entre septiembre y octubre de 2026.

**Asistencia en la construcción del software.** El código del paquete dcgov, sus
pruebas y los guiones de experimentación se escribieron con asistencia de un modelo
de lenguaje en sesiones de trabajo dirigidas por mí. La coautoría consta en las
líneas de coautoría de cada confirmación del historial de versiones del repositorio
público.

**Modelos de lenguaje como componente del artefacto y como objeto de estudio.** Este
uso no es asistencia a la escritura, y conviene no confundirlo con ella. El artefacto
evaluado emplea un modelo de lenguaje como proponente de reglas dentro de su
superficie de autoría, y tres de las cinco líneas base comparadas, L2, L4 y L5, usan
el mismo modelo y la misma temperatura, identificados con su versión exacta en el
ANEXO A y fijados allí antes de medir, precisamente para que ninguna diferencia entre ellas
pueda atribuirse al modelo. Es el objeto que el experimento mide, y está
descrito en los apartados 5.1.6, 5.1.7 y 6.4.2.

**Revisión interna asistida.** Antes de someter este documento, el informe y el
repositorio se sometieron a doce rondas de revisión crítica ejecutadas por agentes
de modelo de lenguaje con encargos independientes: plataforma, metodología, lectura
de jurado, estado de la práctica en la industria, autoría del texto y, en las cuatro
últimas, un panel de validez que calificó contra la rúbrica del comité. Sus actas, con
los hallazgos, lo aceptado, lo discutido y lo corregido, forman parte del
repositorio. Esa revisión no sustituye a la del director ni a la del jurado: su
función fue encontrar defectos antes de la entrega, y encontró más de cien, muchos
de ellos en correcciones introducidas por rondas anteriores. Dos merecen quedar
dichos aquí, porque son del tipo que esta declaración existe para no esconder: dos
referencias bibliográficas estaban mal formadas, con autores que no eran los de la
obra citada. Las verifiqué una por una contra la fuente, las corregí, y el
repositorio ejecuta hoy sobre el informe construido una verificación automática de
la bibliografía que esos dos defectos habrían hecho fallar.

**Adjudicación asistida de las detecciones inválidas.** La precisión ajustada que
el capítulo 7 reporta sale de adjudicar, caso por caso, 297 detecciones muestreadas
de la última corrida contra la documentación de la fuente, con el protocolo que el
apartado 7.1.3 describe. Esa adjudicación no la hicieron personas: la hicieron dos
agentes de modelo de lenguaje (modelos de la familia Claude, de Anthropic, en
octubre de 2026), cada uno con el DDI, el manual del instrumento, las reglas de cada
corrida y un evaluador que ejecuta las reglas sobre cada fila; el segundo recibió un
encargo independiente y no vio los veredictos del primero. Son de la misma familia
que el modelo proponente de las líneas base L2, L4 y L5, y esa dependencia se
declara como amenaza en el apartado 7.3. Coincidieron en 283 de 297 casos; los 14
desacuerdos, todos sobre reglas de la quinta línea base y todos del mismo tipo, los
resolví yo a favor de la lectura más estricta del manual, es decir, en contra de la
línea comparadora, y el capítulo 7 reporta la cifra que resultaría con la lectura
contraria. Cada veredicto lleva en la ficha la nota que lo sostiene; las fichas, los
veredictos del segundo adjudicador, el encargo de cada uno y la medida de acuerdo
están versionados en el repositorio para que cualquiera pueda rehacer el juicio. La
adjudicación humana externa, por un lector ajeno al trabajo, sigue pendiente y así
lo dice el capítulo 7.

**Lo que la asistencia no hizo.** No produjo datos, no ejecutó mediciones y no
decidió qué se mide ni cómo. La única salida de un modelo que entra como objeto de
medición son las reglas de las líneas base segunda, cuarta y quinta, bajo el
protocolo del apartado 5.1.7. Todas las cifras del documento
provienen de corridas reproducibles del repositorio, y cualquier tercero puede
regenerarlas conforme a la guía de reproducción del repositorio.
