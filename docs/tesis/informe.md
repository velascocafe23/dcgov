Maestría en Ciencia de Datos





DISEÑO Y EVALUACIÓN DE UN FRAMEWORK DE CONTRATOS DE DATOS CON OBSERVABILIDAD ACTIVA PARA LA GOBERNANZA SHIFT-LEFT DE PIPELINES BRONZE–SILVER EN DATABRICKS



Participantes



Datos del Estudiante

Nombre

Sebastián Velasco Ardila

Correo electrónico

sebastian.velasco@upb.edu.co

Cédula

1094926216

ID UPB

420967



Datos del Director

Nombre

John Fernando Vargas

Correo electrónico

johnfdo.vargas@upb.edu.co

Formación máxima del director

Doctor en Ingeniería

Cédula

77458520

ID UPB

13286

Facultad/Institución/Empresa

Universidad Pontificia Bolivariana









Escuela de Ingenierías

Facultad de Ingeniería en TIC

Medellín, 2026.10.08







“Declaro que esta tesis (o trabajo de grado) no ha sido presentada para optar a un título, ya sea en igual forma o con variaciones, en esta o cualquier otra universidad”. Art. 82 Régimen Discente de Formación Avanzada, Universidad Pontificia Bolivariana.













FIRMA AUTOR (ES) _________________________________









Ciudad y fecha





AGRADECIMIENTOS



A mi esposo, que es quien me motiva a ser mejor cada día. Este trabajo se escribió en los huecos de muchos meses, y en todos ellos estuvo él sosteniendo lo que yo dejaba a un lado. Lo que aquí haya de bueno tiene su parte, y la tiene también lo que no se ve: la paciencia con los fines de semana ocupados, la confianza cuando yo no la tenía, y la costumbre suya de creer que esto iba a terminar bien antes de que hubiera razones para creerlo.

A mis compañeros de SIS Analytics, con quienes sé que voy a construir un gran proyecto. Buena parte de las preguntas que este trabajo intenta responder no se me ocurrieron solo: salieron de conversaciones con ellos sobre datos que no cuadraban, reglas que nadie recordaba haber escrito y decisiones que había que tomar sin la información completa. Un trabajo de grado se firma con un nombre, pero se piensa entre varios.

A Andrés García, que hace mucho tiempo me mostró el maravilloso mundo de los datos. Hay personas que enseñan una herramienta y personas que enseñan a mirar; él fue de las segundas. De esa primera curiosidad (la de ver que detrás de una tabla hay un mundo que se puede preguntar) sale, por un camino largo, todo lo que viene después de esta página.

A la Universidad Pontificia Bolivariana y a los docentes de la Maestría en Ciencia de Datos, por el rigor; y al Departamento Administrativo Nacional de Estadística, cuyos microdatos y documentación pública hicieron posible que este trabajo se midiera contra registros reales y no contra un ejemplo inventado.





DECLARACIÓN DE USO DE HERRAMIENTAS DE INTELIGENCIA ARTIFICIAL



Este trabajo se escribió y se construyó con asistencia de modelos de lenguaje, y declaro aquí el alcance exacto de esa asistencia.

Lo que decidí yo. La elección del problema, la del caso de estudio y la de la fuente documental. Los objetivos general y específicos, y su reformulación del 18 de septiembre de 2026. La arquitectura del artefacto y cada una de las decisiones registradas en los seis documentos de decisión de arquitectura del repositorio, que me nombran como decisor, junto con las alternativas que descarté y los motivos del descarte. La estructura de la taxonomía y la decisión sobre cada una de las treinta y nueve variables del instrumento, incluida la de no construir reglas sobre la variable de pertenencia étnica. La reformulación de la instancia B8 tras su refutación empírica y el descarte de la candidata K15. El umbral de retorno a revisión y los demás parámetros fijados en el preregistro. Y la decisión de retirar del alcance el compilador de contratos al comprobar que esa capacidad ya existía en una biblioteca mantenida.

Asistencia en la redacción. Los capítulos de este documento se redactaron con asistencia de un modelo de lenguaje a partir de mis propias explicaciones, decisiones y resultados: yo aportaba el contenido y el criterio, y el modelo la redacción en prosa académica. Revisé y aprobé cada párrafo. Las afirmaciones de hecho, las cifras y las citas son de mi responsabilidad. La asistencia se prestó con modelos de la familia Claude, de Anthropic, entre septiembre y octubre de 2026.

Asistencia en la construcción del software. El código del paquete dcgov, sus pruebas y los guiones de experimentación se escribieron con asistencia de un modelo de lenguaje en sesiones de trabajo dirigidas por mí. La coautoría consta en las líneas de coautoría de cada confirmación del historial de versiones del repositorio público.

Modelos de lenguaje como componente del artefacto y como objeto de estudio. Este uso no es asistencia a la escritura, y no hay que confundirlo con ella. El artefacto evaluado emplea un modelo de lenguaje como proponente de reglas dentro de su superficie de autoría, y tres de las cinco líneas base comparadas, L2, L4 y L5, usan el mismo modelo y la misma temperatura, identificados con su versión exacta en el ANEXO A y fijados allí antes de medir, precisamente para que ninguna diferencia entre ellas pueda atribuirse al modelo. Es el objeto que el experimento mide, y está descrito en los apartados 5.1.6, 5.1.7 y 6.4.2.

Revisión interna asistida. Antes de someter este documento, el informe y el repositorio se sometieron a doce rondas de revisión crítica ejecutadas por agentes de modelo de lenguaje con encargos independientes: plataforma, metodología, lectura de jurado, estado de la práctica en la industria, autoría del texto y, en las cuatro últimas, un panel de validez que calificó contra la rúbrica del comité. Sus actas, con los hallazgos, lo aceptado, lo discutido y lo corregido, forman parte del repositorio. Esa revisión no sustituye a la del director ni a la del jurado: su función fue encontrar defectos antes de la entrega, y encontró más de cien, muchos de ellos en correcciones introducidas por rondas anteriores. Dos merecen quedar dichos aquí, porque son del tipo que esta declaración existe para no esconder: dos referencias bibliográficas estaban mal formadas, con autores que no eran los de la obra citada. Las verifiqué una por una contra la fuente, las corregí, y el repositorio ejecuta hoy sobre el informe construido una verificación automática de la bibliografía que esos dos defectos habrían hecho fallar.

Adjudicación asistida de las detecciones inválidas. La precisión ajustada que el capítulo 7 reporta sale de adjudicar, caso por caso, 297 detecciones muestreadas de la última corrida contra la documentación de la fuente, con el protocolo que el apartado 7.1.3 describe. Esa adjudicación no la hicieron personas: la hicieron dos agentes de modelo de lenguaje (modelos de la familia Claude, de Anthropic, en octubre de 2026), cada uno con el DDI, el manual del instrumento, las reglas de cada corrida y un evaluador que ejecuta las reglas sobre cada fila; el segundo recibió un encargo independiente y no vio los veredictos del primero. Son de la misma familia que el modelo proponente de las líneas base L2, L4 y L5, y esa dependencia se declara como amenaza en el apartado 7.3. Coincidieron en 283 de 297 casos; los 14 desacuerdos, todos sobre reglas de la quinta línea base y todos del mismo tipo, los resolví yo a favor de la lectura más estricta del manual, es decir, en contra de la línea comparadora, y el capítulo 7 reporta la cifra que resultaría con la lectura contraria. Cada veredicto lleva en la ficha la nota que lo sostiene; las fichas, los veredictos del segundo adjudicador, el encargo de cada uno y la medida de acuerdo están versionados en el repositorio para que cualquiera pueda rehacer el juicio. La adjudicación humana externa, por un lector ajeno al trabajo, sigue pendiente y así lo dice el capítulo 7.

Lo que la asistencia no hizo. No produjo datos, no ejecutó mediciones y no decidió qué se mide ni cómo. La única salida de un modelo que entra como objeto de medición son las reglas de las líneas base segunda, cuarta y quinta, bajo el protocolo del apartado 5.1.7. Todas las cifras del documento provienen de corridas reproducibles del repositorio, y cualquier tercero puede regenerarlas conforme a la guía de reproducción del repositorio.



TABLA DE CONTENIDO



1INTRODUCCIÓN2

2PLANTEAMIENTO DEL PROBLEMA3

2.1PROBLEMA3

2.1.1Planteamiento3

2.1.2Causas3

2.1.3Evidencias4

2.2JUSTIFICACIÓN5

3OBJETIVOS8

3.1OBJETIVO GENERAL8

3.2OBJETIVOS ESPECÍFICOS8

4MARCO REFERENCIAL9

4.1MARCO CONCEPTUAL9

4.1.1Ciencia de Datos como campo de conocimiento9

4.1.2Ingeniería de Datos12

4.1.3Arquitecturas de datos analíticas15

4.1.4Calidad de datos19

4.1.5El paradigma shift-left23

4.1.6Observabilidad de datos25

4.1.7Fundamentos matemáticos de la detección de derivas26

4.1.8Contratos de datos29

4.1.9Taxonomía de fallos de calidad en la frontera Bronze–Silver32

4.2ESTADO DEL ARTE36

4.2.1Validación de datos a gran escala y deuda técnica37

4.2.2Arquitecturas Lakehouse y formatos transaccionales38

4.2.3Observabilidad de datos y detección de derivas39

4.2.4Gobernanza de datos y arquitecturas descentralizadas40

4.2.5Contratos de datos: el frente emergente40

4.2.6Detección de errores y generación automática de reglas41

4.2.7Descubrimiento de dependencias y restricciones a partir de los datos42

4.2.8Validación dirigida por metadatos estadísticos42

4.2.9Discusión42

5METODOLOGÍA44

5.1DISEÑO EXPERIMENTAL DE LA FASE DE EVALUACIÓN45

5.1.1Enfoque de la evaluación45

5.1.2Corpus y unidad de análisis45

5.1.3Generación de la verdad-terreno46

5.1.4Instancias incluidas47

5.1.5Violaciones nativas y bloque de control48

5.1.6Separación entre la verdad-terreno y el detector evaluado50

5.1.7Tratamientos y métricas52

5.1.8Réplicas y análisis53

5.1.9Amenazas a la validez53

6DISEÑO DE LA SOLUCIÓN55

6.1VISIÓN GENERAL55

6.2PRINCIPIOS DE DISEÑO55

6.3ARQUITECTURA56

6.3.1Contexto56

6.3.2Contenedores y recorrido de una carga56

6.4COMPONENTES58

6.4.1El contrato de datos58

6.4.2La superficie de autoría59

6.4.3Validación y enrutamiento59

6.4.4Cuarentena por fuente59

6.4.5Observabilidad60

6.4.6Integración con Unity Catalog60

6.4.7Orquestación con Apache Airflow60

6.5CICLO DE VIDA DEL CONTRATO61

6.6MODO OPERATIVO Y PROTOCOLO DE EVALUACIÓN61

7RESULTADOS63

7.1DESARROLLO DE LA METODOLOGÍA63

7.1.1Fases 1–2. Identificación del problema y definición de objetivos63

7.1.2Fase 3. Diseño y desarrollo63

7.1.3Fases 4–5. Demostración y evaluación64

7.2LOGRO DE OBJETIVOS64

7.3LIMITACIONES DEL PROYECTO64

8CONCLUSIONES65

9TRABAJOS FUTUROS66

10REFERENCIAS67

11ANEXOS72





LISTA DE FIGURAS





Figura 1. Formas de fallo del dominio y número de instancias de cada una.

Figura 2. Instancias según el artefacto del que debe salir su regla.

Figura 3. Instancias según cuántos campos relaciona la regla.

Figura 4. Plano de las dos facetas, con el estado declarado de cada celda.

Figura 5. Distribución de las instancias por número de campos.

Figura 6. Campos que intervienen en mayor número de instancias.

Figura 7. Bloque de control: configuraciones poco frecuentes y legítimas.

Figura 8. Instancias alcanzables por inducción frente a las que exigen documentación.

Figura 9. Contexto del sistema (nivel 1 del modelo C4).

Figura 10. Contenedores del sistema y recorrido de una carga (nivel 2 del modelo C4). Los números indican el orden de los pasos.

Figura 11. Ciclo de vida del contrato de datos.

Figura 12. Embudo del proceso de autoría, etapa por etapa.

Figura 13. Censo: violaciones nativas de cada propuesta frente al umbral.

Figura 14. El caso que dio forma al artefacto: regla original y reformulada.

Figura 15. Familias de propuesta inadmisible que rechaza la compuerta de forma.

Figura 16. Banco adversario de la compuerta, caso por caso.

Figura 17. Cola de revisión que recibe el responsable de gobierno de datos.

Figura 18. Métricas de una ejecución del paso de Bronze a Silver.

Figura 19. Reparto de la carga entre la capa Silver y la cuarentena.

Figura 20. Incumplimientos por regla, con el localizador de su documento.

Figura 21. Verificación del enrutamiento contra el registro de corrupciones.

Figura 22. Lo que una fila desviada a cuarentena lleva consigo.

Figura 23. Columnas del esquema de la fuente que gobierna el contrato.

Figura 24. El experimento en cuatro cifras.

Figura 25. Cobertura por instancia y línea base, agrupada por las dos facetas.

Figura 26. Cobertura según el artefacto del que debe salir la regla.

Figura 27. Cobertura según cuántos campos mira la regla.

Figura 28. Cobertura de detección y precisión de cada línea base.

Figura 29. Resultados de las líneas base sobre el mismo corpus, con las tres iteraciones de L4 y L5 y la corrida corregida.

Figura 30. Detección de la primera línea base en cada instancia.

Figura 31. Número de detecciones emitidas por cada línea base.

Figura 32. Instancias que relacionan dos o más campos, una por una.

Figura 33. La brecha entre instancias de un solo campo y de varios.

Figura 34. Proporción de cada procedencia que queda cubierta.

Figura 35. Precisión y falsos positivos de cada línea base.

Figura 36. Precisión ajustada por adjudicación, con su intervalo y el acuerdo entre adjudicadores.

Figura 37. Predicciones del preregistro y su veredicto.

Figura 38. Estado de los cuatro objetivos específicos.

Figura 39. Pruebas automáticas que sostienen el artefacto, por familia de módulos.

Figura 40. Verificación de accesibilidad de la paleta de las figuras.

Figura 41. Artefactos congelados y su huella.

Figura 42. Estudio de adopción: el proceso sobre tres fuentes ajenas.

Figura 43. El taller del portal, paso 1: los datos cargados y su perfil.

Figura 44. El taller del portal, paso 2: el documento con sus localizadores.

Figura 45. El taller del portal, paso 3: reglas admitidas y reglas devueltas por el censo.

Figura 46. La compuerta de citas rechaza una regla con un localizador que el documento no tiene.

Figura 47. El taller del portal, paso 4: el contrato ODCS que sale del proceso.

Figura 48. La mesa de gobierno sobre la cuarentena exportada de una carga.

Figura 49. El tablero en el espacio de trabajo de Databricks: los resultados del experimento.

Figura 50. El tablero en el espacio de trabajo de Databricks: la frontera en operación.

Figura 51. El tablero en el espacio de trabajo de Databricks: las reglas más incumplidas con el localizador de su documento.

Figura 52. Cobertura por instancia y línea base en el segundo caso de estudio, agrupada por las dos facetas.

Figura 53. Cobertura según cuántos campos mira la regla, en el segundo caso de estudio.







LISTA DE TABLAS

Tabla 1. Correspondencia entre las fases de DSR, los objetivos específicos y sus productos.





RESUMEN



Las herramientas que derivan sus reglas de calidad de los datos las formulan columna por columna y ninguna las deriva del documento del instrumento. Eso deja fuera, por construcción, los fallos que solo existen en la relación entre variables, cuya definición está en la documentación y no en los datos.

Este trabajo diseña y evalúa dcgov, un marco de contratos de datos con procedencia documental para la frontera entre las capas Bronze y Silver de una arquitectura de medallón en Databricks. Su tesis es que la documentación de la fuente es un artefacto ejecutable: de ella se derivan reglas que relacionan variables, cada una con su cita, y la cita llega hasta la fila desviada a cuarentena. Sigue Design Science Research sobre los microdatos de Estadísticas Vitales de Colombia de 2023, nacimientos y defunciones no fetales. Sus piezas son una taxonomía facetada de fallos, un perfil de ODCS v3.1.0, una superficie de autoría en la que un modelo propone reglas, una compuerta verifica la procedencia y un censo contra el corpus limpio refuta las falsas, y una capa de operación sobre DQX y Spark.

La evaluación compara cinco líneas sobre el mismo corpus corrompido, en un experimento preinscrito. Ninguna de las tres líneas que no leen la documentación alcanza una sola de las doce instancias que relacionan dos o más campos. En la tercera de tres iteraciones declaradas, corrida dos veces con la misma entrada, el contrato del proceso cubre de veintiuna a veinticuatro de treinta y una, de cuatro a seis entre campos, con precisión de 0,76 a 0,78 y señalando como mucho el 0,18 % de los casos legítimos de control; el mismo modelo con los mismos documentos y sin el proceso cubre diecisiete, una entre campos, conservando una regla que acusa el 7,7 % de los casos legítimos. La medición preinscrita dio quince frente a catorce. Sobre la segunda fuente, con el protocolo ya fijado, una sola corrida y su propio preregistro, el contrato del proceso cubre treinta de cuarenta y tres instancias y el mismo modelo sin el proceso quince; once relaciones entre campos frente a ninguna, ocho de ellas con una regla sobre sus propias columnas; con una precisión de 0,71 sin adjudicar y el 5,66 % del bloque de control por una regla que el modelo escribió sobre una lista que el artefacto le entregó cortada, las dos reportadas como predicciones refutadas. Son cifras de una corrida por línea, sin más réplica que la segunda corrida de la tercera iteración del primer caso y sin intervalo salvo en la precisión ajustada por dos adjudicadores automáticos, pendiente de una adjudicación humana. Cinco de las diecinueve predicciones del primer caso y tres de las doce del segundo se refutaron, y todas se reportan con su explicación.

Palabras clave: contratos de datos, calidad de datos, gobierno de datos, procedencia, arquitectura de medallón, Databricks, Design Science Research, Estadísticas Vitales.





ABSTRACT



Tools that derive their quality rules from the data state them one column at a time, and none derives them from the instrument's documentation. That leaves out, by construction, the failures that exist only in the relationship between variables, whose definition is in the documentation and not in the data.

This work designs and evaluates dcgov, a data contract framework with documentary provenance for the boundary between the Bronze and Silver layers of a medallion architecture on Databricks. Its thesis is that source documentation is an executable artifact: rules relating variables are derived from it, each with its citation, and the citation reaches the row diverted to quarantine. It follows Design Science Research on the 2023 Colombian Vital Statistics microdata, live births and non-fetal deaths. Its parts are a faceted taxonomy of failures, a profile of ODCS v3.1.0, an authoring surface in which a model proposes rules, a gate verifies provenance and a census against the clean corpus refutes the false ones, and an operations layer on DQX and Spark.

The evaluation compares five baselines over the same corrupted corpus, in a preregistered experiment. None of the three baselines that do not read the documentation reaches a single one of the twelve instances relating two or more fields. In the third of three declared iterations, run twice on the same input, the process's contract covers twenty-one to twenty-four of thirty-one, four to six cross-field, with a precision of 0.76 to 0.78 and flagging at most 0.18 % of the legitimate control cases; the same model with the same documents and without the process covers seventeen, one cross-field, by keeping a rule that flags 7.7 % of the legitimate cases. The preregistered measurement gave fifteen against fourteen. On the second source, with the protocol already fixed, a single run and its own preregistration, the process's contract covers thirty of forty-three instances and the same model without the process fifteen; eleven cross-field relations against none, eight of them with a rule over their own columns; with an unadjudicated precision of 0.71 and 5.66 % of the control block flagged by one rule the model wrote over a list the artifact itself handed it truncated, both reported as refuted predictions. They are single-run figures, with no replicate other than the second run of the first case's third iteration and no interval except for the precision adjusted by two automated adjudicators, pending human adjudication. Five of the first case's nineteen predictions and three of the second case's twelve were refuted, and all are reported with their explanation.

Keywords: data contracts, data quality, data governance, provenance, medallion architecture, Databricks, Design Science Research, Vital Statistics.



INTRODUCCIÓN



Un dato puede estar mal sin que ninguno de sus valores lo esté.

Esa frase, que parece un juego, describe el problema que este trabajo aborda y explica por qué las herramientas disponibles no lo resuelven. Un registro de nacimiento puede declarar un parto por cesárea, atendido por una partera, ocurrido en un domicilio. Ninguno de los tres códigos está fuera de su catálogo. Ninguno está vacío. Ninguno tiene el tipo equivocado. Cualquier verificación aplicada a cada columna por separado lo deja pasar, y sin embargo el registro es imposible: el instrumento que lo produjo define esas tres variables de modo que esa combinación no puede ocurrir. El fallo no está en un valor; está en la relación entre tres, y la información que lo convierte en un fallo no está en la tabla sino en el documento que define las variables.

El problema importa porque esos registros no se quedan quietos. En una arquitectura de medallón, los datos entran por una capa Bronze que los recibe tal como llegan y avanzan hacia una capa Silver donde se los considera aptos para el consumo. Lo que atraviesa esa frontera sin ser visto se convierte en el insumo de un tablero, de un indicador o de un modelo, y para entonces el error ya no es un error de datos sino una decisión mal tomada. Detectarlo allí cuesta mucho más que detectarlo al entrar, y esa diferencia de costo es la que da nombre al principio de gobernanza shift-left: mover la verificación hacia la izquierda del flujo, hacia el momento en que todavía es barata.

Las plataformas actuales han hecho bien la mitad del camino. Databricks ofrece con DQX una biblioteca que perfila una tabla, propone reglas y las ejecuta sobre Spark; el estándar abierto ODCS da un lenguaje para declarar lo que una tabla promete; los catálogos registran el linaje de columna a columna. Lo que falta no es dónde escribir la regla ni cómo ejecutarla: falta de dónde sacarla. Un perfilador aprende de la distribución que observa, de modo que solo puede proponer reglas que esa distribución ya contiene; y una regla que relaciona tres variables no está en la distribución marginal de ninguna de las tres, y los perfiladores evaluados solo examinan marginales. Una exploración propia sobre los microdatos de Estadísticas Vitales de Colombia lo mostró sin ambigüedad: el perfilador produjo noventa y una reglas en esa exploración, todas sobre una sola columna, y ninguna detectó las inconsistencias entre campos que el instrumento del productor excluye explícitamente.

La hipótesis de este trabajo es que esa información existe, está escrita y no se está usando. Los institutos de estadística publican la documentación de sus instrumentos: el DDI de Estadísticas Vitales define cada variable, enumera sus categorías y explica qué significa cada código. De ahí salen las reglas que el perfilado no puede inducir. Pero sacarlas de ahí plantea de inmediato dos dificultades que el trabajo toma como problema central y no como detalle de implementación.

La primera es la procedencia. Si un modelo de lenguaje lee el documento y propone reglas, hace falta poder comprobar que cada regla dice lo que el documento dice, y no lo que el modelo supuso. Una cita bien formada pero inventada entraría al contrato presentándose como fundamento, y eso dejaría sin sentido a todo el proceso. De ahí que en el lenguaje de contratos de este trabajo cada regla esté obligada a declarar el localizador de la variable que la sustenta, que ese localizador se verifique contra el documento, y que acompañe a la regla hasta la fila que desvía a cuarentena: un revisor tiene que poder ir de una fila rechazada al párrafo que explica por qué, sin salir de la tabla.

La segunda es que el documento también se equivoca, o más bien, la lectura del documento se equivoca. Durante el desarrollo apareció el caso que terminó dando forma al artefacto. La definición de dos variables (número de hijos nacidos vivos y número de embarazos) sugiere de inmediato una regla: los hijos no pueden superar a los embarazos. La regla cita el documento, es plausible y es falsa: una madre de gemelos primerizos tiene dos hijos y un solo embarazo. Sobre los registros oficiales la regla fallaba en seiscientos quince casos, ninguno de ellos erróneo. La corrección no vino de los datos ni del modelo, sino de una tercera definición del mismo documento, la multiplicidad del embarazo. De ese episodio sale la regla de trabajo que gobierna el artefacto entero: el documento propone y los datos refutan. Ninguna regla entra a un contrato sin haber sido contrastada contra el corpus limpio, y una que ya viola demasiados registros oficiales vuelve a revisión humana antes de gobernar nada.

El trabajo persigue los cuatro objetivos específicos que el capítulo 3 enuncia con la redacción del anteproyecto: caracterizar el estado del arte en contratos de datos, observabilidad de datos y gobernanza shift-left sobre arquitecturas Lakehouse; diseñar la arquitectura del framework y el lenguaje de especificación de contratos en YAML, integrados a Unity Catalog para la transición Bronze→Silver; implementar el framework en PySpark sobre Databricks, con validación, cuarentena, observabilidad y orquestación; y evaluar su impacto con un experimento controlado de inyección de fallas sobre dos casos de estudio, comparando el comportamiento con y sin el artefacto. La taxonomía facetada que predice antes de medir dónde se queda corta cada herramienta, el lenguaje como perfil de un estándar abierto y el instrumento de medida que un tercero puede repetir son los medios con que este trabajo cumple los cuatro, el último sobre los dos casos de estudio que compromete: los nacimientos y las defunciones no fetales de 2023 del mismo productor.

Ese cuarto objetivo impuso la decisión metodológica más costosa del trabajo. Medir si una herramienta detecta fallos exige saber cuáles hay, y en datos reales no se sabe. El trabajo construye entonces un arnés de inyección: toma una muestra estratificada de registros oficiales, anota en un registro de verdad-terreno (el ledger) con huella criptográfica qué registro se corrompió y según qué instancia, y mide a todas las herramientas contra ese mismo registro. Añade además un bloque de control de configuraciones raras pero legítimas (una madre primeriza de edad avanzada, un parto atendido por partera en zona rural dispersa) porque la mitad del valor de un detector semántico está en no destruir información válida, y una herramienta que marca mucho no es necesariamente una herramienta que detecta bien.

El documento está organizado de la manera que esa cadena sugiere. El capítulo 2 plantea el problema y lo sitúa con evidencia propia y ajena. El capítulo 3 fija los objetivos. El capítulo 4 recorre el estado del arte y delimita qué parte del problema sigue abierta. El capítulo 5 expone la metodología y el diseño experimental, con las amenazas reconocidas; los dos preregistros, uno por caso de estudio, con sus enmiendas y su veredicto, van en el Anexo A; el registro de decisiones de arquitectura, en el Anexo B; y las pruebas automáticas con sus bancos de verificación, en el Anexo C. El capítulo 6 describe el artefacto, pieza por pieza y con las decisiones de diseño que lo explican. El capítulo 7 presenta los resultados de las cinco líneas en sus tres iteraciones sobre el primer caso y en la corrida única del segundo, con las predicciones que se cumplieron y las que no, y dice con la misma claridad qué queda sin medir. El apartado 7.3 discute los límites, el capítulo 8 concluye y el 9 fija los trabajos futuros.

Cada parte de este documento tiene su contraparte en el repositorio del trabajo, https://github.com/velascocafe23/dcgov, y en esta versión toda ruta que el texto nombra es un enlace directo al fichero o a la carpeta correspondiente en la rama principal. El mapa, parte por parte, para que el lector vaya del documento al repositorio sin buscar:

**Capítulo 2, el problema y la evidencia propia.** La corrida de referencia con sus detecciones, reglas y desgloses: docs/resultados/sesion10; la cifra de los seiscientos quince registros y las candidatas que la produjeron: experiments/eevv_2023/candidatas.py; el estado del problema en la industria y el plan: docs/ROADMAP.md.

**Capítulo 3, los objetivos y su estado.** El estado de cada objetivo con su evidencia: README.md; el índice de la entrega, pieza por pieza: docs/entrega.md.

**Capítulo 4, el estado del arte y la taxonomía (4.1.9).** El modelo de la taxonomía: src/dcgov/taxonomy.py; los dos registros, nacimientos y defunciones: src/dcgov/taxonomies/eevv_nacimientos_2023.py y src/dcgov/taxonomies/eevv_defunciones_2023.py; el inventario de las variables del segundo caso: docs/fuentes/saturacion_F38.md; las pruebas de la taxonomía: tests/test_taxonomy.py y tests/test_taxonomia_defunciones.py; la fuente del texto de este documento y la compuerta de su bibliografía: docs/tesis/informe.md y docs/tesis/verificar_referencias.py.

**Capítulo 5, la metodología y el diseño experimental.** Los dos preregistros: docs/preregistro.md y docs/preregistro_defunciones.md; la campaña de medición: docs/campana_de_medicion.md; los planes de inyección: experiments/eevv_2023/config.yaml y experiments/eevv_defunciones_2023/config.yaml; la preparación del corpus y el censo: experiments/eevv_2023/prepare.py; el arnés de inyección, el ledger y el bloque de control: src/dcgov/injection; la función de evaluación común a las cinco líneas: src/dcgov/evaluation; la documentación de la fuente que recibió el modelo (DDI y manuales con sus localizadores) y el guion que la extrae: docs/fuentes; lo que se dice de los microdatos y cómo obtenerlos: data/README.md.

**Capítulo 6, el artefacto.** El lenguaje de contratos y el perfil de procedencia: src/dcgov/contrato y contratos/eevv_2023; la superficie de autoría (proponente, compuerta, censo, revisión): src/dcgov/autoria; las cinco líneas base: src/dcgov/lineas_base; la operación en la frontera Bronze–Silver, la cuarentena y la mesa de gobierno: src/dcgov/operacion y docs/gobierno.md; los cuadernos de Databricks: notebooks; la orquestación en Airflow: orquestacion/dags; el tablero de observabilidad: observabilidad; el portal con el taller y la mesa de gobierno: docs/portal; los diagramas de arquitectura: docs/arquitectura; las decisiones de arquitectura: docs/adr; el reflejo en Unity Catalog verificado: docs/resultados/catalogo_uc; la plantilla para adoptar una fuente propia: plantilla y docs/adopcion.md; el despliegue: databricks.yml y Dockerfile.

**Capítulo 7, los resultados.** Las tres iteraciones del primer caso: docs/resultados/sesion8, docs/resultados/sesion9 y docs/resultados/sesion10, con la corrida corregida en docs/resultados/sesion10c; el segundo caso entero: docs/resultados/defunciones; la adjudicación de las fichas: docs/resultados/sesion10/adjudicacion, experiments/eevv_2023/adjudicacion.py y docs/adjudicacion.md; la aridad de las reglas: docs/resultados/aridad; la sensibilidad al criterio estricto: docs/resultados/sensibilidad; el estudio de adopción: docs/resultados/adopcion y experiments/adopcion; el catálogo de figuras: docs/resultados/catalogo y experiments/eevv_2023/catalogo.py; el tablero publicado: docs/tablero; el manifiesto y los paquetes de recálculo: docs/resultados/manifiesto.json, docs/resultados/recalculo, src/dcgov/reproducibilidad.py y src/dcgov/recalculo.py; cómo reproduce un tercero: REPRODUCIR.md y docs/reproducibilidad.md.

**Capítulos 8 y 9, conclusiones y trabajo futuro.** El plan vigente, en orden: docs/ROADMAP.md.

**Anexos.** El Anexo A reproduce docs/preregistro.md y docs/preregistro_defunciones.md; el Anexo B, las decisiones de docs/adr; el Anexo C sale de tests, de docs/resultados/pruebas y de docs/resultados/compuerta, y la integración continua que las corre está en .github/workflows/ci.yml, con las órdenes en Makefile y el paquete en pyproject.toml.

**La declaración de uso de IA y la revisión.** La declaración: docs/tesis/declaracion-ia.md; las actas de las doce rondas de revisión: revision/actas; la presentación de la sustentación: docs/presentacion; la cita del software y su licencia: CITATION.cff y LICENSE.

Conviene decir desde aquí lo que este trabajo no afirma. No afirma que un modelo de lenguaje escriba mejores reglas que una persona. No afirma que la documentación baste: el caso de los seiscientos quince registros lo refuta. Y afirma que su proceso aporta por encima de la mera disponibilidad del documento solo en la medida en que lo midió: sobre dos fuentes del mismo productor, con el resultado de las tres iteraciones del primer caso reportado entero, favorable en la predicción central y desfavorable en cinco de las diecinueve predicciones, y con la corrida única del segundo caso favorable en la central y desfavorable en tres de las doce, porque eso es lo que cada preregistro compromete a reportar.

PLANTEAMIENTO DEL PROBLEMA



PROBLEMA

Planteamiento

El problema que este trabajo ataca es de especificación y no de ejecución. Una plataforma Lakehouse sobre Databricks ejecuta hoy a escala cualquier regla de calidad que alguien escriba, en la ingesta y antes de que el dato pase de Bronze a Silver; lo que la plataforma no resuelve, ni ninguna de las bibliotecas que corren sobre ella, es de dónde salen esas reglas y cómo se establece que son correctas antes de aplicarlas. En la práctica las reglas se infieren de los datos observados, columna por columna: un perfilador mira una tabla y propone que un valor esté entre el mínimo y el máximo que vio, o que una categoría pertenezca a las que hubo. Esa inferencia describe el lote del que salió y no el proceso que produjo el dato, y alcanza solo los fallos que se manifiestan en un campo: un valor ausente, un código que no existe, una cifra fuera de rango.

Lo que no alcanza es la clase de fallo que un instrumento de recolección define en su documentación y que ningún campo delata por sí solo: un parto por cesárea atendido por una partera en un domicilio se compone de tres valores válidos uno a uno cuya conjunción el instrumento excluye en tres definiciones distintas; una madre de primer embarazo con parto simple que declara dos hijos nacidos vivos contradice las definiciones de las dos variables y pasa cualquier verificación de rango. El contexto que hace imposible esa combinación no está en el dato registrado sino en el documento del productor, y ese documento no participa hoy en la validación: se consulta a mano, cuando alguien aguas abajo nota la contradicción. Y cuando una regla sí existe, nada en la plataforma registra de dónde salió, de modo que la fila que esa regla desvía a cuarentena llega sin la definición que la condena y quien remedia tiene que reconstruirla.

El hecho problemático observable es, entonces, que en los pipelines Bronze→Silver las reglas de validación se inducen de los datos o se escriben sin registro de su fundamento, con dos consecuencias: los fallos que relacionan campos pasan a Silver sin detectarse, y los que se detectan no se pueden atribuir a una definición del productor. El síntoma que la industria documenta es la detección tardía y reactiva: el incidente se descubre cuando un tablero muestra cifras anómalas, cuando un modelo degrada su desempeño o cuando un usuario de negocio reporta inconsistencias. Los ingenieros de datos dedican alrededor del 40 % de su tiempo a evaluar o verificar la calidad de los datos, y la detección de un incidente toma cuatro horas o más en el 75 % de los casos, con una resolución promedio de nueve horas (Monte Carlo Data, 2022); un estudio posterior muestra que el problema se agrava con el tiempo: el porcentaje de equipos que tarda cuatro horas o más en detectar un incidente subió del 62 % al 68 %, y el tiempo promedio de resolución pasó de nueve a quince horas de un año a otro (Monte Carlo Data, 2023). Este trabajo no mide esos tiempos; mide la causa que está antes de ellos, que es qué fallos puede detectar una validación en la ingesta según de dónde salgan sus reglas.

Causas

El problema central no obedece a una sola causa, sino a un conjunto de factores que se refuerzan en la operación de los pipelines Lakehouse:

Inducción de las reglas a partir de lo observado: las herramientas disponibles infieren sus expectativas de las estadísticas de los datos, columna por columna, de modo que una regla dice lo que hubo en el lote perfilado y no lo que el proceso admite. Una categoría legítima pero infrecuente que el lote no trajo se marca como error, y un valor erróneo presente en el lote se incorpora como admisible.

Documentación del productor fuera del pipeline: la definición de cada variable, su universo y las combinaciones que el instrumento excluye están escritas en un diccionario de datos, un manual o una norma, en un formato que la plataforma no consume. Las relaciones entre campos viven en esa prosa y no en el esquema, y por eso ningún mecanismo que lea solo la tabla puede alcanzarlas.

Reglas sin procedencia: una expectativa se expresa como una condición booleana sin metadatos, y nada obliga a declarar de qué definición salió ni permite comprobar que esa definición exista y diga lo que la regla le atribuye. La fila desviada a cuarentena no lleva consigo el motivo documental, y la revisión de una regla equivocada no tiene contra qué contrastarla.

Especificación y vigilancia en planos separados: la plataforma integró en el catálogo la vigilancia no supervisada de frescura, volumen y deriva, pero no el acuerdo que declara qué debe cumplirse ni de dónde sale esa exigencia, de modo que las métricas operativas siguen viviendo aparte, sin integración con el catálogo de datos ni con el gobierno.

Origen aguas arriba de los fallos y respuesta reactiva: dos tercios de los ingenieros consideran que los datos de mala calidad en la fuente son la causa raíz de los incidentes (Soda, 2023), y sin validación en el punto de ingesta el fallo recorre el pipeline entero antes de que alguien lo vea. A eso se suman el cambio de esquema y de distribución sin notificación formal, que la plataforma ya vigila en parte, y la propiedad difusa de los conjuntos de datos, que deja sin responsable la decisión de qué regla entra y qué fila se desvía.

Evidencias

La evidencia directa es una exploración empírica efectuada por el autor sobre los microdatos de Estadísticas Vitales del Departamento Administrativo Nacional de Estadística correspondientes al año 2023 (Departamento Administrativo Nacional de Estadística, 2025). Sobre una muestra estratificada por departamento de 50.001 registros de nacidos vivos se contrastaron relaciones entre campos derivadas de las definiciones del propio instrumento. Entre los registros que corresponden a un primer embarazo con parto simple, 37 declaran dos hijos nacidos vivos, situación que las definiciones de ambas variables excluyen y que ninguna verificación aplicada sobre una columna individual permite advertir. La misma exploración mostró que la formulación inmediata de la regla, según la cual el número de hijos nacidos vivos no puede exceder el de embarazos, resulta falsa en 615 registros, explicados en su mayoría por partos múltiples, lo que anticipa que la dificultad no reside únicamente en ejecutar verificaciones sino en especificarlas correctamente. El ejercicio evidencia que el fallo está en la especificación de la regla y no en su ejecución, y que no es una problemática circunscrita a los entornos empresariales privados: alcanza igualmente a los registros administrativos oficiales que sustentan la estadística pública nacional.

El impacto económico del síntoma está documentado de forma consistente. Gartner, en su Magic Quadrant for Data Quality Solutions, estima un costo promedio de USD 12,9 millones anuales por mala calidad de datos a partir de una encuesta a 154 clientes de referencia de 16 proveedores (Chien & Jain, 2020). En el mismo sentido, una investigación de MIT Sloan estima que las compañías pierden entre el 15 % y el 25 % de sus ingresos anuales por mala calidad de datos (Redman, 2017). A escala de empresa, las encuestas de la industria reportan que más de la mitad de los encuestados indica que el 25 % o más de los ingresos está expuesto a problemas de calidad de datos (con un promedio de ingresos afectados del 31 %) y que el 74 % afirma que son los usuarios de negocio quienes detectan primero los problemas la mayor parte del tiempo (Monte Carlo Data, 2025).

La carga operativa es igualmente severa: una encuesta a cerca de 100 ingenieros de datos encontró que el 61 % dedica la mitad o más de su tiempo a atender problemas de datos, y los propios ingenieros describen los procesos actuales de detección y corrección como lentos e ineficientes, basados en cadenas de correos y recreación manual de datos desde la fuente (Soda, 2023). En conjunto, la evidencia sostiene que el problema no es la talla del equipo, sino la naturaleza reactiva de la tarea y la ausencia de validación en el punto de ingesta.

En el plano colombiano, la Ley 1581 de 2012 sobre protección de datos personales exige trazabilidad sobre el tratamiento del dato (Congreso de la República de Colombia, 2012), y una regla de validación que no declara de dónde salió es un tratamiento sin traza: la procedencia documental de cada regla, que es lo que este trabajo aporta, es también lo que permite responder por ella ante esa exigencia.




JUSTIFICACIÓN

Elegí este problema porque lo encontré midiéndolo. Ejecuté el perfilador automático de DQX sobre una muestra de 50.001 registros de los microdatos de Estadísticas Vitales de 2023 y produjo noventa y una reglas, todas sobre una sola columna, ninguna capaz de expresar una relación entre campos; además incorporó como admisibles varios de los valores erróneos presentes en los datos perfilados, porque induce la restricción de lo observado y no de lo declarado. Ese resultado negativo, obtenido sobre registros oficiales y no sobre un ejemplo construido, es la justificación de este trabajo, y delimita su aporte en la especificación y no en la ejecución. Lo que el trabajo no puede prometer, y por tanto no promete aquí, es una reducción del tiempo de los equipos técnicos: el diseño experimental no instrumenta el esfuerzo humano de especificación ni el tiempo de remediación, y así se declara en el capítulo de limitaciones.

Por qué ahora. Las bibliotecas de calidad sobre Spark resolvieron en los dos últimos años las dos piezas que faltaban: la ejecución a escala y la compilación de un contrato a verificaciones, que el generador nativo de DQX hace desde diciembre de 2025 conservando la traza hasta el contrato de origen. Con eso resuelto queda a la vista la única pieza que nadie resuelve, que es de dónde salen las reglas, y el frente de investigación más próximo publica su peor desempeño justo ahí: Glock et al. (2026) derivan reglas con un modelo de lenguaje a partir de perfiles de columna y de una descripción del dominio, y en su propia evaluación las contradicciones entre columnas son su debilidad declarada, con una medida F1 cercana a 0,4. La pregunta está abierta y las herramientas para ponerla a prueba ya existen, coincidencia que no dura. La indagación en los repositorios de las universidades colombianas no encontró un trabajo de grado que aborde este objeto con evaluación empírica, y el apartado 4.2 reporta cómo se buscó.

Por qué este autor, con lo que se puede comprobar y no con lo que se puede afirmar. Antes de construir el artefacto construí el instrumento con que se mide: un corpus con huella criptográfica, un motor de inyección determinista que produce el mismo resultado en tres versiones del intérprete, un registro que anota qué fila se corrompió y según qué instancia, un bloque de casos legítimos para medir el daño de marcar de más, y una función de evaluación idéntica para todas las líneas. Está versionado y la integración continua lo comprueba en cada cambio. Esa es la credencial que este trabajo puede mostrar, y en el mismo párrafo conviene decir la que no: las condiciones de uso de la fuente no admiten redistribuir el microdato, de modo que el paquete que permite a un tercero recalcular las cifras del capítulo de resultados lleva la verdad-terreno sin las dos columnas que transcriben celdas del archivo. Ese paquete existe desde el 8 de octubre de 2026 y recompone las 806 cifras de la tabla publicada del primer caso sin el microdato; el del segundo caso, desde el 15 de octubre, recompone las 1.106 de la suya. Decirlo de otro modo sería la misma clase de afirmación que este trabajo denuncia.

OBJETIVOS

OBJETIVO GENERAL



Desarrollar un framework de contratos de datos con observabilidad activa, integrado a la arquitectura Lakehouse de Databricks Unity Catalog, que materialice una gobernanza shift-left en pipelines Bronze–Silver, para la reducción del tiempo de detección y remediación de fallos de calidad de datos en entornos empresariales.

OBJETIVOS ESPECÍFICOS



Caracterizar el estado del arte en contratos de datos, observabilidad de datos y gobernanza shift-left sobre arquitecturas Lakehouse.

Diseñar la arquitectura del framework y el lenguaje de especificación de contratos en YAML, integrados a Databricks Unity Catalog para la transición Bronze→Silver.

Implementar el framework en PySpark sobre Databricks, con validación de esquema, validación semántica, cuarentena, observabilidad y orquestación en Apache Airflow.

Evaluar el impacto del framework mediante un experimento controlado con inyección de fallas sobre dos casos de estudio, comparando el comportamiento con y sin el artefacto.

MARCO REFERENCIAL



MARCO CONCEPTUAL

Ciencia de Datos como campo de conocimiento

Para situar el trabajo basta una distinción. Donoho (2017) describe la Ciencia de Datos como un campo que contiene a la estadística y le añade el escalamiento computacional, y su tipología excluye de manera explícita la construcción de los sistemas que mueven y distribuyen los datos. Esa componente excluida es la Ingeniería de Datos. Ahí se inscribe este trabajo: no en el método que aprende de los datos, sino en la capa que decide cuáles le llegan.

Que la frontera de ingesta sea el objeto y no un preliminar es una conclusión de la propia literatura del campo. Sculley et al. (2015) mostraron que en un sistema de aprendizaje automático en producción el código del modelo es una fracción pequeña del total, y que la deuda técnica se concentra en las dependencias de datos, que a diferencia de las dependencias de código no las declara ningún compilador y por tanto nadie verifica. Polyzotis et al. (2017) sitúan en la gestión de datos (y no en el algoritmo) el conjunto dominante de problemas abiertos de la analítica en producción. Y Breck et al. (2019) extraen de ahí la consecuencia operativa: la validación tiene que ocurrir cuando el dato entra, porque después el error ya se propagó a todo lo que de él depende.

De esa consecuencia se sigue qué tipo de conocimiento produce este trabajo. Reis y Housley (2022) describen el ciclo de vida de la ingeniería de datos como la cadena que convierte el dato crudo en dato utilizable, y ubican en ella los controles de calidad; este trabajo examina un solo eslabón de esa cadena, el paso de Bronze a Silver, y en él una sola pregunta: con qué evidencia se justifica cada regla que decide si un registro pasa. Lo que se aporta no es un método estadístico nuevo ni un modelo, sino un artefacto y la medición de su comportamiento; el capítulo 5 fija el diseño con que esa medición se hace y el 4.2 lo sitúa frente a lo ya publicado.

Ingeniería de Datos

Definición y alcance

Reis y Housley (2022) definen la Ingeniería de Datos como el desarrollo y el mantenimiento de los sistemas y procesos que convierten datos crudos en información consistente y apta para el uso analítico. El recorrido que gobierna va de la generación en los sistemas fuente a la ingesta, el almacenamiento, la transformación y el servicio al consumidor. Lo que la distingue del análisis es su producto: no conocimiento extraído del dato, sino el dato puesto en condiciones de que alguien extraiga conocimiento de él. La calidad se establece en esta capa o no se establece en ninguna.

Pipelines y orquestación

El pipeline es la pieza que materializa ese recorrido: la combinación de arquitectura, sistemas y procesos que traslada los datos por las etapas de su ciclo de vida. La orquestación coordina sus tareas conforme a las dependencias que hay entre ellas, y Reis y Housley (2022) la tratan como una corriente transversal del ciclo de vida y no como una etapa suya: fija qué se ejecuta, en qué orden y bajo qué condiciones, y define el comportamiento del flujo ante un fallo o un reintento.

Esa coordinación se representa con grafos acíclicos dirigidos (DAG), donde cada nodo es una tarea y cada arista una dependencia orientada; lo acíclico impide los bucles y garantiza que el flujo tenga principio y fin. Apache Airflow implementa el modelo describiendo los grafos en código Python, lo que permite versionarlos y probarlos con la disciplina del software, y se integra de manera nativa con Databricks. Modelar el pipeline como un grafo deja la validación disponible como primera tarea del flujo, de modo que un contrato inválido detiene la carga antes de gastar cómputo en ella.

Arquitecturas de datos analíticas

Del warehouse al Lakehouse

El data warehouse, surgido entre las décadas de 1980 y 1990, centralizó datos estructurados para la reportería corporativa: aplicaba el esquema en el momento de la escritura y organizaba la información en tablas de hechos y dimensiones (Kimball y Ross, 2013). Resolvió bien el dato estructurado y mal todo lo demás, y escalarlo era caro. El data lake invirtió el planteamiento en la década de 2010: almacenamiento de objetos a bajo costo, cualquier tipología, esquema aplicado en el momento de la lectura. Ganó flexibilidad y perdió gobierno, porque sin control de calidad ni gestión de metadatos la información se acumula sin orden y deja de ser localizable. La arquitectura Lakehouse (Armbrust et al., 2021) implementa sobre el almacenamiento de objetos del lago las capacidades de gestión del warehouse (transacciones confiables, control de esquema, indexación y versionado), y con ello suprime la duplicación de sostener los dos sistemas enlazados por procesos que se copiaban datos. Es la plataforma sobre la que opera este trabajo.

Formatos de tabla transaccionales abiertos

La capa que hace posible el Lakehouse son los formatos de tabla transaccionales abiertos: especificaciones no propietarias que organizan los archivos de datos junto a un registro de transacciones que les confiere garantías de base de datos. El formato que adopto es Delta Lake (Armbrust et al., 2020). De su registro de transacciones se derivan las propiedades ACID, que el almacenamiento de objetos no ofrece por sí mismo; el viaje en el tiempo, que permite consultar el estado de una tabla en una versión anterior; y el cumplimiento de esquema (schema enforcement), que rechaza las escrituras cuya estructura no corresponde a la de la tabla. Ese cumplimiento de esquema importa sobre todo por lo que deja fuera: comprueba la forma del dato y no dice nada de su contenido.

La arquitectura de medallón

Sobre el Lakehouse, la arquitectura de medallón (medallion) organiza el flujo en tres capas de refinamiento sucesivo. Bronze recibe el dato como lo entrega la fuente, sin transformación, y conserva así una copia fiel del origen con la que se puede reconstruir cualquier proceso. Silver contiene el dato ya depurado, validado y confiable. Gold expone los agregados y los productos de datos que consume el analista.

La frontera entre Bronze y Silver es el punto donde este trabajo interviene, y conviene precisar por qué. Es el primer lugar del flujo donde el dato puede juzgarse: en Bronze no se ha transformado nada todavía, y en Silver ya se dio por bueno. Las verificaciones que caben ahí son reglas de admisión y no reglas de negocio, porque deciden si el dato entra y no qué significa una vez dentro. Un dato no conforme que cruce esa frontera sin control se propaga a todo lo que se construya encima.

Calidad de datos

Calidad y validación

La calidad de datos es la aptitud del dato para el uso que se pretende darle. Wang y Strong (1996) desplazaron el criterio desde la exactitud hacia el consumidor: un dato es de calidad en la medida en que sirve a la tarea de quien lo usa. El vocabulario dimensional que de ahí proviene (exactitud, completitud, consistencia, validez, unicidad y oportunidad) se emplea en este informe con carácter descriptivo, y el apartado 4.1.9 expone por qué no sirve como criterio para clasificar fallos.

La validación verifica que el dato cumple un conjunto de reglas declaradas antes de aceptarlo. Se divide en dos, y la división ordena el trabajo entero. La validación de esquema comprueba la forma: que estén las columnas esperadas, con sus tipos y sus nombres. La validación semántica comprueba el contenido: que los valores caigan en los rangos permitidos, que satisfagan reglas lógicas y que no se contradigan entre campos. La primera responde si el dato tiene la estructura correcta; la segunda, si el dato tiene sentido. La plataforma resuelve la primera con el cumplimiento de esquema de Delta Lake. La segunda es la que queda abierta.

Validación automatizada y contención

A escala, la validación no se ejecuta a mano. Schelter et al. (2018), en el trabajo que originó la biblioteca Deequ, establecieron el principio de concebir la validación de datos como pruebas unitarias para datos: el ingeniero declara las restricciones que los datos deben satisfacer (ausencia de nulos, unicidad, pertenencia a un rango) y el sistema las comprueba en cada carga, de modo que la verificación deja de ser un control ocasional. Ese carácter declarativo es lo que emparenta la tradición con la noción de contrato, que no es otra cosa que una especificación declarativa de expectativas. Deequ, Great Expectations y Soda materializan el paradigma. Todas admiten expresar una condición entre varias columnas, y ninguna sabe proponerla a partir del documento que define las variables.

Detectado el dato no conforme, queda decidir qué hacer con él. Rechazar la carga completa es seguro y rígido. Descartar los registros defectuosos y seguir el flujo es flexible y pierde información en silencio. Aislarlos, dejando avanzar los válidos, es el punto intermedio, y es el que adopto: el patrón de cuarentena desvía el dato no conforme a una ubicación separada junto con la metadata de su incumplimiento (la regla vulnerada, el momento de la detección y la fuente), de manera que nada se descarta sin registro, el flujo no se detiene y la remediación sigue siendo posible y humana.

El paradigma shift-left

Del testing temprano a la gobernanza temprana

El shift-left viene de la ingeniería de software, donde las pruebas solían situarse al final de la secuencia de desarrollo, cerca de la entrega, de modo que los defectos aparecían tarde y costaban más cuanto más tarde aparecían. Desplazarlas hacia la izquierda, hacia las etapas iniciales del ciclo, convirtió la calidad en una condición del proceso y no en un control terminal.

Este trabajo traslada el principio del testing a la gobernanza. No se trata solo de probar antes, sino de gobernar antes: aplicar en el punto de ingesta las reglas de calidad, la propiedad del dato y las políticas de cambio que de otro modo se ejercen tarde o no se ejercen. La gobernanza reactiva interviene cuando el fallo ya se observó y el daño ya está hecho; la preventiva dispone el control en la entrada. El giro de la primera a la segunda es lo que significa shift-left aplicado a los datos.

Validación en el punto de ingesta

En la arquitectura adoptada, ese punto es la frontera Bronze–Silver. El contrato opera ahí como guardián: ningún dato accede a Silver sin haberse verificado contra las expectativas declaradas. La disposición tiene un costo, porque añade una etapa de verificación a cada carga, y ese costo es el que hay que poner frente a lo que evita, que es el reproceso de un pipeline completo sobre datos que iban a fallar más adelante.

Observabilidad de datos

Definición y distinción respecto de la validación

La observabilidad viene de la teoría de control: un sistema es observable cuando su estado interno puede inferirse de sus salidas externas. Trasladada al software, se concretó en el monitoreo de sistemas distribuidos con métricas, registros y trazas, cuyo propósito no es constatar que algo falló, sino explicar por qué. En el dominio de los datos, el equivalente de esos registros es la metadata, que es la huella con la que se reconstruye el comportamiento del flujo.

La observabilidad de datos diagnostica de manera continua la salud del dato y de los procesos que lo gestionan, para advertir los problemas antes de que alcancen al consumidor. Se distingue de la validación en el momento y en la duración: la validación comprueba reglas puntuales en la puerta de entrada, y la observabilidad vigila a lo largo del tiempo. Admitir datos conformes y advertir desviaciones posteriores son dos tareas distintas, y ninguna sustituye a la otra.

Los pilares de la observabilidad de datos

Por analogía con los pilares de la observabilidad de software, tal como los sistematiza la práctica de la ingeniería de fiabilidad de sitio (Beyer et al., 2016), la observabilidad de datos se sostiene en cuatro. La frescura (freshness) evalúa si el dato está suficientemente actualizado y si las cargas se producen en plazo. El volumen verifica si la cantidad de registros recibida corresponde a la prevista, porque tanto una caída como un alza anómala señalan incidencia. La deriva de esquema (schema drift) detecta las alteraciones estructurales no anunciadas: una columna renombrada, un tipo cambiado, un campo que desaparece. La deriva de distribución (data drift) detecta el cambio en el comportamiento estadístico del dato, que conserva la estructura correcta y modifica los valores. Los cuatro miden propiedades agregadas de la carga, y ninguno de ellos puede ver si una combinación de campos es imposible.

Fundamentos matemáticos de la detección de derivas

Qué hace aquí este apartado

Este es el único apartado del marco conceptual que expone aparato estadístico, y conviene decir al entrar para qué está, porque no está para lo que el lector esperaría: ninguno de los métodos que nombra se implementa ni se mide en este trabajo. Están porque el título promete observabilidad activa, el término admite una lectura más amplia que la que el trabajo sostiene, y la manera de acotarlo es nombrar lo que el artefacto no hace. Lo que sí hace se describe en el apartado 6.5, que da por sentada la frontera que aquí se traza.

La frontera

La deriva es el cambio de las propiedades estadísticas de los datos con el tiempo, y se presenta de dos formas que conviene no confundir (Gama et al., 2014): la deriva de datos, que es el cambio en la distribución de las variables de entrada, y la deriva de concepto, que es el cambio en la relación entre esas variables y aquello que se quiere predecir. En la frontera Bronze–Silver no hay todavía variable objetivo alguna, de modo que solo la primera sería pertinente. Detectarla exige una muestra de referencia, una muestra actual y una medida de distancia entre ambas, y es esa tercera exigencia la que deja la detección de derivas fuera de este trabajo.

Los métodos disponibles (la prueba de Kolmogorov–Smirnov y la distancia de Wasserstein para variables numéricas, la prueba Chi-cuadrado para las categóricas, el Population Stability Index como índice de monitoreo continuo) comparten una propiedad que ninguno puede eludir: miden el cambio respecto de lo observado antes. Ninguno dice que un valor esté mal; dice que es distinto. Un archivo puede ser estadísticamente idéntico al del año anterior y vulnerar cualquiera de los tres niveles de expectativa que el apartado 4.1.9 sitúa fuera de la distribución observada, porque lo que incumple no es una distribución sino una definición que vive fuera de los datos; y al revés, una población que envejece mueve todas esas pruebas sin que ningún dato esté mal. Lo que ve la observabilidad estadística y lo que ve un contrato con procedencia documental no se solapan. De ahí la decisión de alcance: la plataforma objetivo ofrece lo primero de forma nativa, y duplicarlo no habría aportado nada. Lo que sí sigue sin resolverse en ese ecosistema (plataformas comerciales especializadas y capacidades integradas en los entornos de procesamiento) es que las métricas de observabilidad viven separadas del catálogo y de los procesos de gobierno, de modo que la organización sostiene varias vistas parciales del estado de sus datos y ninguna completa; el apartado 4.2.3 examina esa línea y su límite.

El tiempo medio de detección y el de remediación

El tiempo medio de detección (MTTD), que es el lapso entre el momento en que un incidente ocurre y el momento en que se advierte, y el tiempo medio de remediación (MTTR), que va de la detección a la resolución, son las métricas con que la industria dimensiona el costo del fenómeno, y así las usa el planteamiento del problema. No son variables de la evaluación. Medirlas exige un entorno operativo con incidentes reales y un periodo de observación del que este trabajo no dispone, y calcularlas sobre un corpus inyectado habría dado una cifra sin significado; el objetivo general las nombra como finalidad, y el apartado 7.2 declara cómo se lee esa cláusula frente a lo que se midió. Las variables dependientes son las que fija el apartado 5.1: la cobertura de detección, la tasa de falsos positivos y el esfuerzo de especificación.

Contratos de datos

El contrato como acuerdo entre quien produce y quien consume

Un contrato de datos es un acuerdo formal y explícito entre quien produce los datos y quien los consume, y fija la estructura, la semántica, la calidad, la propiedad y los términos de uso de lo que se intercambia. Su función es que las expectativas sobre el dato queden escritas y se puedan verificar, y que quede identificado quién responde por cada una, incluidos los intermediarios. La analogía más extendida lo asimila a una interfaz de programación de aplicaciones (API) aplicada a los datos: como una API precisa qué puede esperar quien consume un servicio (su formato, sus campos, sus garantías), el contrato precisa qué puede esperar quien recibe los datos. Lo que cambia al formalizarlo no es el contenido del acuerdo, sino su exigibilidad: un intercambio tácito pasa a ser un compromiso que se puede incumplir y demostrar incumplido.

Origen y evolución del concepto

El concepto es reciente, y ahí está parte de su interés: lo sitúa en la frontera del conocimiento de la Ingeniería de Datos. Surgió en los círculos profesionales de la disciplina hacia 2021, impulsado entre otros por Andrew Jones (autor, en 2023, de la primera obra publicada sobre la materia) y por Chad Sanderson, que señalaron la ausencia de acuerdos explícitos entre productor y consumidor como causa raíz de una clase amplia de fallos de confiabilidad. Su paso más significativo ocurrió en noviembre de 2023, cuando el proyecto Bitol, de la Linux Foundation, liberó el Open Data Contract Standard (ODCS) a partir de una plantilla interna de PayPal. El examen de la especificación, de su versión vigente y de lo que deja fuera corresponde a 4.2.5. Que la estandarización esté ocurriendo entre 2023 y 2025 significa que el objeto de estudio se consolida mientras se lo estudia y que la literatura arbitrada todavía no lo ha recogido, lo que es a la vez el riesgo y la razón de aportar evidencia formal y empírica sobre él.

Arquitecturas de datos descentralizadas como contexto

Los contratos nacen ligados a las arquitecturas de datos descentralizadas, y en particular a la propuesta de Data Mesh de Dehghani (2022), que traslada la responsabilidad sobre los datos a cada dominio de negocio y los expone como producto al resto de la organización. Esa autonomía abre un problema: si cada dominio produce sus datos por su cuenta, hace falta algo que permita a los demás confiar en ellos. El contrato es ese algo. Es la interfaz formal entre dominios, y es lo que permite que la autonomía no se pague con incoherencia, porque deja dicho de quién es cada responsabilidad. Sin contrato, el dato como producto es una consigna.

Anatomía de un contrato de datos

Un contrato se compone de cinco elementos. El esquema define la forma estructural de lo que se recibirá: las entidades, los atributos, los tipos y los formatos. Las reglas semánticas y de negocio establecen qué contenido es admisible, mediante restricciones sobre rangos, valores permitidos y condiciones lógicas. La propiedad y las responsabilidades dicen quién controla el dato, quién lo produce y quién lo consume, que es lo que hace que haya alguien a quien responsabilizar. Los acuerdos de nivel de servicio (SLA) precisan las garantías de frecuencia de actualización, disponibilidad y frescura. Las políticas de gestión de cambios, ligadas a los procesos de integración y despliegue continuos (CI/CD), determinan cómo se versiona el contrato, cómo se comunican las modificaciones y qué distingue un cambio compatible de uno que rompe.

Representación de contratos

Un contrato tiene que ser legible por una persona y por una máquina a la vez, y de ahí la elección del formato. Se especifica en YAML, lenguaje de serialización declarativo que el Open Data Contract Standard adopta y que se ha vuelto estándar de facto en la materia. Su validez se comprueba con JSON Schema, que verifica que el documento esté bien formado y traiga los campos requeridos. Quedan así dos verificaciones encajadas, y conviene no confundirlas: JSON Schema valida el contrato, y el contrato valida los datos.

Una especificación abierta admite extenderse de dos maneras que no son equivalentes. Un perfil impone restricciones adicionales usando los campos que la especificación ya define, de modo que un documento conforme al perfil sigue siendo conforme a la especificación y cualquier herramienta que la implemente lo sigue leyendo. Una bifurcación cambia la especificación misma, y lo que produce ya no es conforme: gana libertad y pierde el ecosistema. Lo que este trabajo aporta sobre ODCS es un perfil en ese sentido estricto (el perfil de procedencia, que el apartado 6.4.1 especifica), y no un dialecto propio; la distinción importa porque de ella depende que el contrato siga compilando con el generador nativo del motor de validación. Conviene no confundir este sentido de «perfil» con el del perfilador de datos, que es el programa que induce reglas observando una muestra.

Síntesis conceptual: convergencia de contratos, observabilidad y gobernanza shift-left

Los tres conceptos que este marco recorre hacen tres cosas distintas. El contrato escribe las expectativas. La observabilidad vigila su cumplimiento a lo largo de la operación. La gobernanza shift-left los coloca en el punto de ingesta, antes de que el dato entre y no después de que haya hecho daño. La literatura y las herramientas los tratan por separado, y esa separación es el problema: cada uno resuelve una parte y ninguno la junta. Lo que este trabajo propone es un solo artefacto que haga las tres, dispuesto sobre una arquitectura Lakehouse y operando en la frontera entre las capas Bronze y Silver.

Taxonomía de fallos de calidad en la frontera Bronze–Silver

El marco recorrido hasta aquí describe cómo se verifican los datos, y no qué hay que verificar ni con qué criterio se decide que un conjunto de verificaciones ya basta. Esa segunda pregunta, que la literatura de herramientas suele dejar de lado, es determinante aquí: si el artefacto se va a evaluar comparando su capacidad de detección contra una línea base, la unidad de medida no puede ser la regla que un ingeniero decidió escribir, porque ese conjunto depende del proceso que lo produjo y no del dominio. Hace falta una clasificación de los fallos que anteceda a las reglas y que permita decir, con criterio explícito, por qué el conjunto considerado es ese y no otro.

Insuficiencia de la clasificación por dimensiones de calidad

La literatura responde a medias. Wang y Strong (1996) consolidaron un conjunto de dimensiones de calidad (exactitud, completitud, consistencia, validez, unicidad y oportunidad, entre otras) que el cuerpo de conocimiento DAMA-DMBOK (DAMA International, 2017) recoge como referencia de la disciplina. Son un vocabulario indispensable y este trabajo las usa con carácter descriptivo. Como criterio de clasificación no sirven, por dos razones. La primera es que no particionan el espacio: un mismo fallo vulnera varias dimensiones a la vez, de modo que adscribirlo a una es una decisión del autor y no una propiedad del fallo. La segunda importa más aquí: las dimensiones clasifican lo que se vulnera, no la evidencia que hace falta para advertirlo. Una clasificación construida sobre ellas no permite anticipar qué fallos quedan al alcance de un mecanismo que induce reglas de los datos observados y cuáles no, y esa es precisamente la distinción sobre la que descansa este trabajo.

Procedencia de la expectativa

Se propone entonces ordenar los fallos por la procedencia de la expectativa que vulneran, entendida como el artefacto del que hay que sacar la regla para que la regla pueda siquiera enunciarse. Son cuatro niveles.

El primero son las expectativas inducibles de la distribución observada, las que un mecanismo puede formular mirando solo los datos, sin recurrir a nada que resida fuera de ellos. Que un valor esté presente, que sea de un tipo, que pertenezca al conjunto de categorías efectivamente observadas y que un registro no se repita pertenecen a este nivel.

El segundo son las que exigen la definición instrumental de la variable, esto es, el documento en que el productor dice qué significa cada código. Ninguna propiedad estadística de una columna revela que el código de un nivel educativo de posgrado sea incompatible con un grupo etario determinado; eso solo se sigue de leer las dos definiciones.

El tercero son las que requieren un catálogo de autoridad externa, mantenido por una entidad distinta del productor de los datos y capaz de cambiar de vigencia sin avisarle. Que un par de códigos territoriales corresponda a una entidad existente no se resuelve dentro del conjunto de datos ni dentro de su documentación.

El cuarto son las que exigen confrontar dos definiciones del mismo hecho. Cuando un instrumento codifica un fenómeno con dos esquemas distintos, la correspondencia admisible entre ambos no tiene por qué ser la identidad, y averiguarla obliga a leer las dos definiciones y a advertir que nombran lo mismo.

De esta ordenación se sigue una predicción falsable, anterior a toda medición: un mecanismo que induce reglas de los datos observados solo alcanza el primer nivel, por sofisticado que sea su aparato estadístico, porque los otros tres exigen información que en los datos no está. La limitación no es de implementación sino de principio.

Alcance del predicado

Sobre la procedencia se superpone una segunda faceta, el alcance del predicado, que dice sobre qué se evalúa la regla y, por tanto, qué le exige al motor que haya de ejecutarla: un solo campo de una fila, varios campos de la misma fila, la relación entre filas de una tabla, el contraste contra un artefacto externo o la comparación entre la carga actual y las anteriores. Esta faceta se mide con dos magnitudes, y la razón para no fundirlas es que una regla puede referenciar muchas columnas sin relacionar ninguna. La primera es la aridad de la regla: el número de columnas que su expresión referencia. La segunda es el alcance, y toma tres valores: una columna, cuando el predicado mira un solo campo; entre columnas, cuando relaciona varios en una misma expresión; y por columna, cuando aplica la misma comprobación a cada columna por separado.

El caso que obliga a separarlas es la verificación de esquema con que se definió en un principio la línea base L3, que referencia las treinta y nueve variables del fichero y por tanto tiene aridad treinta y nueve, y sin embargo no relaciona ninguna con ninguna: su alcance es por columna. Leer esa aridad como evidencia de relación la convertiría en la regla más multicampo del experimento, que es justo lo contrario de lo que hace, y de ahí que la afirmación central del trabajo se contraste con el alcance y no con la aridad. A los tres valores se añade un cuarto estado, desconocido, para la regla cuya expresión no se puede contrastar contra el esquema de la tabla: no equivale a una columna, y confundir «no pude leerla» con «mira una columna» inflaría la evidencia a favor de la tesis. La faceta sirve para dos cosas: traza la correspondencia entre la taxonomía y lo que los motores de validación disponibles pueden ejecutar, y junto con la procedencia define el plano sobre el que se afirma el cierre de la clasificación.

Forma e instancia

Un conjunto de reglas escrito por un ingeniero refleja el orden en que ese ingeniero concibió los problemas, no la estructura del dominio. Dos reglas pueden aparecer como verificaciones separadas por haberse escrito en momentos distintos, aunque expresen relaciones del mismo tipo; y una sola regla puede encubrir dos relaciones heterogéneas. Esa contingencia es, en sí misma, el fenómeno que este trabajo aborda: cuando la especificación se hace a mano, su granularidad es un rastro del proceso de autoría y no una propiedad de lo especificado.

Para sacar la clasificación de ahí se distinguen dos niveles. La forma es la relación que el fallo vulnera, con independencia de los campos concretos que intervengan, y lleva asociado un criterio explícito de pertenencia que dice qué hace que una regla sea de esa forma y no de otra. La instancia es la regla concreta sobre columnas concretas, y es la unidad ejecutable y medible. Una forma admite varias instancias. El registro de verdad-terreno del experimento refiere instancias, porque es lo que un motor puede ejecutar y aquello de lo que cabe calcular cobertura; la afirmación de exhaustividad, en cambio, se formula sobre formas.

La distinción se gana aplicándola. Tres verificaciones que en su formulación original parecían independientes (el número de consultas prenatales frente a la duración de la gestación, el número de hijos frente al grupo etario de la madre y el nivel educativo frente a ese mismo grupo etario) son instancias de una sola forma: un conteo de eventos acotado por la ventana de tiempo que otro campo declara. El criterio de esa forma explica además por qué su fundamentación no se agota en la documentación del instrumento: la cota depende de una tasa máxima de ocurrencia que ningún diccionario de datos establece, y dos de esas tres instancias siguen sin fuente documental por esa razón. La distinción no solo agrupa; señala dónde la documentación no alcanza y qué clase de fuente adicional haría falta.

La afirmación de exhaustividad

No se afirma cobertura del espacio de fallos posibles, pretensión que sería indefendible. Se hacen dos afirmaciones que un tercero puede verificar. La primera es un cierre facetado: el plano que definen la procedencia y el alcance se declara celda por celda (poblada, vacía con justificación o imposible por definición), de modo que una celda vacía documentada es un hallazgo y no un olvido. La segunda es la saturación documental: cada instancia se rastrea a un localizador concreto de la documentación del productor, y el registro declara qué variables se recorrieron, con lo cual la exhaustividad queda afirmada relativa a una fuente declarada y por un procedimiento replicable.

La versión vigente de la taxonomía tiene quince formas y treinta y seis instancias, y declara las veinte celdas del plano que forman las cuatro procedencias por los cinco alcances, sobre el recorrido completo de las treinta y nueve variables del fichero. Treinta y dos de las treinta y seis instancias tienen procedencia documental rastreable. Las cuatro restantes son la razón por la cual la taxonomía sigue abierta como clasificación del dominio; la versión con la que se midió el experimento sí está congelada, con su huella en la Figura 41, y es la que las cifras del capítulo 7 contrastan.

La verificación de ambas afirmaciones es una compuerta ejecutable que corre en integración continua. Una versión de la taxonomía solo puede declararse congelada si toda instancia tiene procedencia documental, si toda forma declara su criterio, si toda celda del plano está declarada y si cada instancia satisface su propio ejemplo sin marcar como defectuoso ninguno de los casos legítimos registrados. La exhaustividad deja así de ser una afirmación en prosa y pasa a ser un estado verificable del artefacto.

Evidencia en la fuente examinada

Los microdatos de estadísticas vitales de nacimientos de 2023 (Departamento Administrativo Nacional de Estadística, 2025) dan sustento empírico a la distinción. El archivo distribuido trae 515.549 registros descritos por 39 variables categóricas y no incorpora etiqueta alguna de valor: los códigos que lo componen no significan nada dentro del propio archivo. La semántica vive en un documento de metadatos aparte, en formato DDI, que las herramientas de validación de calidad de datos no consultan (Ehrlinger y Wöß, 2022). Un mecanismo que observe solo el artefacto de datos tiene, por tanto, toda la distribución y nada del significado.

Dos observaciones sobre esa documentación muestran lo que eso cuesta. La primera es el tiempo de gestación, codificado a la vez con dos esquemas cuyos puntos de corte no coinciden: la semana treinta y siete cae en una categoría según el primero y en la siguiente según el segundo, de modo que la correspondencia admisible entre ambas codificaciones no es la identidad. Ninguna propiedad estadística de las dos columnas revela esa asimetría, y una regla que presuponga identidad marca como defectuosos registros legítimos. La segunda es el nivel educativo de la madre, cuyos códigos no son ordinales: después de los valores que representan maestría y doctorado viene un código superior que representa la ausencia de estudios. Un tratamiento numérico de esa columna produce estadísticos formalmente correctos y sin sentido alguno, y el resultado no exhibe ninguna señal de anomalía.

Los dos casos tienen la misma estructura: la información que hace falta para verificar el dato existe, es pública y está documentada, y vive fuera del artefacto sobre el que operan las herramientas de validación. Esa disociación entre el dato y su significado es el fundamento empírico de la propuesta que desarrollan los capítulos siguientes.

ESTADO DEL ARTE

La revisión de los trabajos previos que aquí se presenta se orientó por un objeto de estudio doblemente delimitado: de una parte, los contratos de datos como artefacto formal de ingeniería; de otra, su articulación con la observabilidad activa y la gobernanza shift-left sobre arquitecturas Lakehouse. Dado el carácter emergente de esta materia y la consiguiente dispersión de la literatura arbitrada, se adoptó como estrategia de búsqueda el método de bola de nieve (snowballing) propuesto por Wohlin (2014), por resultar más eficiente que una revisión sistemática exhaustiva ante un cronograma acotado y un corpus académico todavía en formación. Partiendo de un núcleo de obras seminales en validación de datos a gran escala, arquitecturas Lakehouse y contratos de datos, se rastrearon de manera iterativa sus referencias hacia atrás y las citas que las recogen hacia adelante, hasta alcanzar la saturación temática. La consulta se apoyó en las bases Scopus, IEEE Xplore, ACM Digital Library y Web of Science, complementadas con repositorios de actas de conferencias de bases de datos y sistemas.

A esta estrategia se sumó un recorrido en espiral por ámbitos geográficos, de lo local a lo global, con el propósito de fundamentar la afirmación de originalidad en el contexto nacional. La indagación en los repositorios institucionales de las principales universidades colombianas no evidenció trabajos de grado de maestría o doctorado que aborden los contratos de datos como artefacto de ingeniería evaluado empíricamente sobre arquitecturas Lakehouse, lo que sitúa la presente propuesta en un vacío verificable de la producción local. Los hallazgos se organizan a continuación en ocho agrupaciones temáticas que avanzan de los fundamentos de la validación de datos hacia el frente emergente de los contratos, y se cierran con una discusión que recoge lo que cada línea deja resuelto y lo que deja abierto frente a la contribución propuesta. La relación de este trabajo con cada una de las ocho es distinta, y conviene anticiparla: hay una que lo funda, otra que lo sostiene sin discutirlo, otra que mira en otra dirección, otra que le hace la objeción más seria desde el gobierno, otra que es su propio objeto, otra que le quitó una parte del alcance, otra que puede expresar lo que este trabajo persigue sin decir de dónde sale, y otra que lleva medio siglo derivando reglas de los metadatos del instrumento y con la que este trabajo converge más de lo que la literatura de contratos reconoce.

Validación de datos a gran escala y deuda técnica

Una primera línea de trabajo sienta las bases del problema al reconocer que la calidad de los datos constituye una fuente estructural de costos en los sistemas que los procesan. Sculley et al. (2015) introdujeron el marco de la deuda técnica al dominio del aprendizaje automático y argumentaron que las dependencias de datos resultan más costosas que las dependencias de código, en la medida en que se acumulan de forma silenciosa y comprometen el mantenimiento a largo plazo. Su noción de consumidores no declarados (aquellos que utilizan un dato sin que medie un acuerdo explícito con quien lo produce) anticipa con precisión el problema que el presente trabajo aborda, pues describe la ausencia de un compromiso formal entre productor y consumidor como causa raíz de una amplia categoría de fallos. No obstante, el trabajo se limita a diagnosticar el fenómeno y a proponer patrones de diseño que evitar, sin ofrecer un mecanismo que formalice dicho acuerdo ni que lo gobierne en el punto de ingesta.

Sobre ese diagnóstico se erige una tradición de validación automatizada y declarativa. Polyzotis et al. (2017) sistematizaron los desafíos de la gestión de datos en sistemas de aprendizaje automático en producción, y subrayaron la necesidad de validar y monitorear los datos de manera continua antes que puntual. En esa dirección, Schelter et al. (2018) propusieron, con la biblioteca Deequ, concebir la verificación de la calidad como pruebas unitarias para los datos: el ingeniero declara las restricciones que la información debe satisfacer y el sistema las comprueba automáticamente en cada carga, a escala de grandes volúmenes. Breck et al. (2019) extendieron este enfoque al diseñar un sistema de validación de datos para canalizaciones de aprendizaje automático capaz de detectar anomalías y desviaciones de esquema antes que degraden el desempeño de los modelos. De esta línea proviene la forma del artefacto que aquí se propone: la verificación como declaración, que es exactamente lo que un contrato de datos es. Lo que ninguno de los tres trabajos se pregunta, porque no es su pregunta, es de dónde sale la restricción que el ingeniero declara. Deequ la recibe ya escrita; el validador de canalizaciones la induce del esquema de un lote anterior. En los dos casos la expectativa entra al sistema sin procedencia, y una vez dentro nada distingue la que se derivó del documento del productor del dato de la que alguien recordó en una reunión. Por ahí entra este trabajo.

Al preparar esta versión verifiqué qué parte de lo que había construido existía ya, y la respuesta reduce el aporte y lo precisa. La expongo aquí porque es lo primero que un lector del oficio va a preguntar, y porque la contribución solo se sostiene enunciada en lo que queda fuera de estos cinco frentes.

Los pipelines declarativos de Databricks ofrecen expectativas sobre los datos que, al incumplirse, descartan el registro o detienen la actualización, y cuyo comportamiento por omisión es dejar pasar la fila y registrar la métrica; desde comienzos de 2026 esas expectativas pueden además gobernarse en tablas del propio catálogo (Databricks, 2026a). Resuelven la ejecución, y no enrutan: desviar la fila conservando el esquema de su fuente es un patrón que el ingeniero escribe aparte. Tampoco resuelven la especificación, porque la expectativa se expresa como una condición booleana sin metadatos y no puede declarar de dónde sale ni llevar esa procedencia a la fila que desvía. Este trabajo complementa ese mecanismo y no compite con él.

El monitoreo de calidad del catálogo detecta anomalías de frescura y de completitud a nivel de esquema y perfila las tablas sin que nadie escriba una regla, y una versión agéntica en vista previa amplía esa detección con patrones históricos y estacionalidad (Databricks, 2026b). Es la respuesta de la plataforma a la dispersión de las métricas operativas, y obliga a precisar la motivación de este trabajo: lo que ese monitoreo no puede ver, por construcción, es que un parto por cesárea atendido por una partera en un domicilio sea imposible, porque no es una anomalía estadística sino una combinación que el instrumento excluye.

Sobre la propia biblioteca de calidad existen ya dos superficies de autoría. Una es una aplicación de espacio de trabajo, marcada como experimental, con generación de reglas asistida, revisión con separación entre quien redacta y quien aprueba, y roles diferenciados (Databricks Labs, 2026a). La otra es una implementación de referencia que va de una descripción en lenguaje natural a una regla, la prueba contra datos en vivo antes de desplegarla y la somete a revisión humana (Databricks, 2026c). Esa prueba previa es, en lo esencial, el censo de este trabajo. El recorrido propuesta, contraste y revisión no es, por tanto, la contribución: es convergencia, y así se reporta.

La generación de reglas de calidad con modelos de lenguaje sobre datos tabulares es un frente activo, y el trabajo más próximo mide exactamente la frontera en que este se sitúa. Glock et al. (2026) derivan reglas de perfiles de columna y de una descripción del dominio, y las filtran contra los datos antes de aceptarlas; su desempeño es bueno en restricciones de una sola columna y, en su propia evaluación desagregada por clase de regla, las contradicciones entre columnas son su debilidad declarada, con una medida F1 cercana a 0,4. Akella et al. (2025), arbitrado, recorre un camino emparentado desde requisitos en lenguaje natural y recuperación sobre fuentes externas. Ninguno de los dos deriva la regla del documento del instrumento que produjo el dato, ni verifica que la cita que la sustenta exista en ese documento. Ese número merece leerse con cuidado, porque dice algo más fino que una coincidencia. Un F1 cercano a 0,4 no es cobertura cero: significa que un modelo al que se le entrega una descripción del dominio sí alcanza parcialmente las reglas entre columnas, mientras que las tres líneas base sin documentación de este trabajo no alcanzan ninguna. La diferencia entre ambos resultados no está en el mecanismo sino en lo que cada uno recibe como entrada, que es exactamente lo que la faceta de procedencia aísla; y el frente más próximo reporta su peor desempeño justo en la clase de regla que esa faceta señala como la más dependiente del documento.

Fuera de la plataforma, la edición estadística de datos lleva medio siglo resolviendo un problema emparentado. El método de Fellegi y Holt (1976) y los manuales de validación de la estadística pública europea (Van der Loo y De Jonge, 2021; Di Zio et al., 2015) organizan las reglas de edición por su alcance de una manera notablemente cercana a la faceta de alcance de esta taxonomía, y disponen de herramientas que detectan reglas infactibles, redundantes o contradictorias. Ese cuerpo de trabajo, que el apartado 4.2.8 recorre, antecede a este en la idea de derivar reglas multicampo de la documentación de un instrumento, y lo reconozco sin matices: la faceta de alcance de esta taxonomía es convergente con esa tradición y no original frente a ella.

Enunciada en los términos que sobreviven a lo anterior, la contribución de este trabajo es un perfil de un estándar abierto de contratos de datos que obliga a cada regla a declarar el localizador del documento del productor que la sustenta, junto con un proceso que verifica ese localizador contra el documento, somete la regla al contraste con el corpus limpio antes de admitirla y propaga la cita, sin pérdida, hasta la fila desviada a cuarentena. Lo nuevo no es la faceta de alcance, que la edición estadística ya organizaba, ni el recorrido de propuesta y contraste, que las superficies de autoría ya implementan: es la faceta de procedencia cruzada con la de alcance, que convierte a la taxonomía en un instrumento falsable sobre de dónde tiene que salir cada regla, y es la procedencia verificable y trazable de extremo a extremo como requisito del contrato.

Arquitecturas Lakehouse y formatos transaccionales

Una segunda línea define el sustrato tecnológico sobre el cual opera el artefacto propuesto. Armbrust et al. (2021) formalizaron la arquitectura Lakehouse como un paradigma que implementa, directamente sobre el almacenamiento de objetos de bajo costo propio del data lake, las estructuras y garantías de gestión características del data warehouse, superando así la duplicación y las inconsistencias del modelo de dos sistemas separados. Esta convergencia se sostiene en los formatos de tabla transaccionales abiertos, entre los cuales Delta Lake (Armbrust et al., 2020) aporta, mediante un registro de transacciones, propiedades ACID, viaje en el tiempo y cumplimiento de esquema sobre un sustrato originalmente carente de tales garantías.

Esta línea no es un antecedente que haya que superar, sino el suelo sobre el que el artefacto se apoya, y la decisión de construir sobre un formato de tabla transaccional no se discute en este trabajo. Conviene, en cambio, medir cuánto cubre ese suelo. El cumplimiento de esquema es la única validación que la plataforma concede sin que nadie escriba una regla, y es validación de la forma: comprueba que la columna exista y que el valor sea del tipo declarado. Un registro de la fuente que este trabajo examina puede pasar esa comprobación en sus treinta y nueve columnas, sin una sola excepción, y describir aun así un hecho que el instrumento de recolección no admite. Todo lo que este trabajo mide ocurre por encima de esa línea de flotación.

Observabilidad de datos y detección de derivas

Una tercera línea aborda la vigilancia continua del estado de los datos en operación. Ehrlinger y Wöß (2022) ofrecieron una revisión del panorama de herramientas de medición y monitoreo de la calidad de datos, y constataron tanto la madurez creciente de la disciplina como la heterogeneidad de las soluciones disponibles. En el plano de los fundamentos estadísticos, Gama et al. (2014) sistematizaron el problema de la adaptación a la deriva de concepto, estableciendo el vocabulario formal con que se distinguen los cambios en la distribución de los datos de los cambios en la relación entre las variables de entrada y la variable objetivo, distinción que resulta determinante para delimitar el tipo de deriva que un mecanismo de observabilidad en la ingesta debe vigilar.

Esta línea mira en otra dirección que la de este trabajo, y conviene decirlo aquí antes que forzar una continuidad que no existe. La deriva se define entre dos momentos: hay deriva cuando la distribución de hoy no es la de ayer. El fallo que ocupa el centro de esta investigación no necesita dos momentos, está presente desde la primera carga y no mueve ninguna distribución; treinta y siete registros contradictorios entre cincuenta mil son invisibles a cualquier prueba de dos muestras, y no dejarían de serlo si fueran diez veces más. De esta literatura el trabajo toma el vocabulario con que se separa un cambio de la fuente de un lote que vino sucio, distinción que el ciclo de vida del contrato necesita, y no toma la pretensión de resolver por medios estadísticos lo que ningún método estadístico puede ver. Lo que el artefacto entrega bajo el nombre de observabilidad es, por tanto, más estrecho que lo que esta literatura designa con esa palabra, y el apartado 6.5 lo acota sin eufemismos: la vigilancia distribucional queda fuera del alcance y la plataforma objetivo ya la ofrece de forma nativa.

Gobernanza de datos y arquitecturas descentralizadas

Una cuarta línea aporta el marco organizacional en el que los contratos adquieren sentido. Khatri y Brown (2010) propusieron un modelo clásico de gobernanza de datos a partir de cinco dominios de decisión, estableciendo que el gobierno consiste en definir quién decide qué sobre los activos de datos. Dehghani (2022), por su parte, formuló el paradigma de Data Mesh, que descentraliza la responsabilidad sobre los datos hacia los dominios de negocio y propone tratar el dato como un producto expuesto al resto de la organización. Revisiones recientes del campo, como la de Goedegebuure et al. (2024), confirman la consolidación de estos enfoques y la creciente atención a los mecanismos que hacen viable la confianza entre dominios autónomos.

De esta línea sale la razón de ser del contrato: si cada dominio produce sus datos con autonomía, hace falta una interfaz formal para que los demás confíen en ellos sin pedir permiso. Pero la definición que Khatri y Brown dan del gobierno (quién decide qué sobre los activos de datos) es también la vara con que esta línea mide a este trabajo, y conviene aplicarla aquí y no dejarla para el capítulo de limitaciones. El artefacto decide qué reglas entran a un contrato y qué filas pasan a Silver: gobierna objetos. No dice quién puede publicar un contrato, quién puede aceptar una regla que el contraste con los datos devolvió a revisión, ni quién puede declarar remediada una fila en cuarentena: no gobierna personas. De los cinco dominios de decisión que esa literatura enumera, el artefacto trabaja a fondo el de la calidad, roza el de los metadatos y el del ciclo de vida, y deja intacto el del acceso. Para un trabajo que se anuncia como de gobernanza, esa ausencia es la objeción más seria que esta línea le puede hacer, y el apartado 7.3 la repite con el mismo nombre.

Contratos de datos: el frente emergente

La quinta y más próxima línea de trabajo aborda directamente los contratos de datos, objeto que se sitúa en la frontera del conocimiento de la disciplina. Jones (2023) publicó la primera obra de referencia sobre la materia, en la que articula los contratos como mecanismo para conducir la calidad de los datos y describe sus elementos constitutivos a partir de la experiencia profesional. En el plano de la estandarización, el Open Data Contract Standard, liberado por el proyecto Bitol de la Linux Foundation, constituye el esfuerzo más significativo por normalizar la especificación de los contratos en formato legible por máquina (Open Data Contract Standard, 2025). Su versión vigente a la fecha de este informe es la 3.2.0, que añade un bloque de contexto orientado a su consumo por modelos de lenguaje; este trabajo fija la 3.1.0 por compatibilidad con el generador nativo que compila el contrato, y la elección queda registrada como tal. Aportes académicos incipientes, como el de Wasser et al. (2026), comienzan a examinar los contratos de datos desde una perspectiva arbitrada, lo que evidencia el tránsito del concepto desde la literatura divulgativa hacia la investigación formal.

Esta línea no rodea el objeto de este trabajo: lo es. De ella sale el estándar que el artefacto adopta sin bifurcarlo, y de ella sale también la decisión de escribir la procedencia con campos que el estándar ya tiene (las referencias a fuentes autorizadas y las propiedades de extensión) en vez de inventar un dialecto propio. Queda una asimetría que conviene nombrar: la literatura que define el contrato es sobre todo profesional y divulgativa, la normalización ocurre apenas entre 2023 y 2025, y la evidencia arbitrada sobre si un contrato mejora alguna métrica operativa es casi inexistente. Este trabajo no la aporta tampoco. Lo que mide no es la utilidad del contrato, sino de dónde pueden salir sus reglas; la pregunta de si escribirlo compensa el trabajo de escribirlo sigue tan abierta al cerrar este informe como al abrirlo.

Detección de errores y generación automática de reglas

Una sexta línea, de desarrollo reciente en su vertiente industrial, se ocupa de cómo detectar errores en los datos y de cómo generar las reglas que los detectan. En el plano académico, Abedjan et al. (2016) evaluaron herramientas de detección de errores sobre conjuntos de datos reales con verdad-terreno conocida y encontraron que las herramientas de transformación rindieron deficientemente cuando los errores eran semánticos, esto es, valores sintácticamente válidos y pertenecientes al dominio correcto pero erróneos; las reglas de las herramientas basadas en restricciones, por su parte, debieron obtenerse del propietario de los datos o del código de limpieza de la organización, es decir, de fuentes externas a los datos. El mismo estudio introdujo la noción de recall de cota superior para estimar lo que alcanzaría una herramienta configurada por un oráculo. Arocena et al. (2015) propusieron con BART un generador de errores controlado por restricciones, que produce errores detectables en proporciones definidas y verifica que cada uno viola la restricción de la que se deriva, práctica que la comunidad de bases de datos ha adoptado para evaluar herramientas de limpieza.

En el plano industrial, las bibliotecas de calidad sobre Spark han incorporado en los últimos dos años tres mecanismos de generación de reglas. El primero es el perfilado: DQX, la biblioteca de Databricks Labs, perfila un conjunto de datos y propone reglas candidatas a partir de sus estadísticas de resumen, columna por columna. El segundo es la generación asistida por modelos de lenguaje, que la misma biblioteca ofrece a partir de las estadísticas del perfil o de una descripción en lenguaje natural de los requisitos. El tercero es la compilación de contratos: DQX genera verificaciones ejecutables directamente desde contratos conforme al Open Data Contract Standard, con reglas derivadas de las propiedades del esquema, reglas explícitas embebidas en el contrato y reglas redactadas en lenguaje natural que un modelo de lenguaje traduce, conservando metadatos que trazan cada verificación hasta el contrato de origen (Databricks Labs, 2026b). La herramienta de línea de comandos del proyecto Data Contract exporta, asimismo, las reglas de calidad de un contrato a verificaciones de DQX (Data Contract CLI, 2026).

Esta es la línea que le quitó trabajo a esta tesis, y así conviene reportarla. El plan original reservaba una fase entera a un compilador propio de contratos a verificaciones ejecutables y lo presentaba como componente central del artefacto; el generador nativo de DQX hace eso desde diciembre de 2025, conservando los metadatos que trazan cada verificación hasta el contrato del que salió, de modo que el componente salió del alcance. De la vertiente académica viene además el instrumento de medida: la práctica de inyectar errores que violan una restricción declarada y de verificar que cada uno la viola, y la noción de cota superior de recall con que se estima lo que alcanzaría una herramienta bien configurada. Ninguna de las dos las inventa este trabajo; las aplica. Lo que queda después de esa resta es una sola pregunta, y es la que ninguno de los tres mecanismos industriales responde: de dónde sale una regla que relaciona dos columnas. El perfilado no puede llegar a ella, porque mira una columna a la vez y toma por norma lo que los datos ya contienen. La generación asistida la alcanza a veces, pero solo si alguien le entregó antes una descripción del dominio, y entonces la pregunta se desplaza a quién la escribió y de dónde la sacó. Y la compilación la traduce con fidelidad, sin pronunciarse sobre si es cierta.

Descubrimiento de dependencias y restricciones a partir de los datos

Una séptima línea, la más antigua de todas en la comunidad de bases de datos, se ocupa de descubrir en los propios datos las restricciones que los gobiernan, en vez de pedírselas a alguien. Las dependencias funcionales, que afirman que el valor de un conjunto de columnas determina el de otra, se descubren con algoritmos como TANE (Huhtala et al., 1999), y la evaluación experimental de Papenbrock et al. (2015) sobre siete de ellos fijó lo que esa familia alcanza y lo que le cuesta en memoria y tiempo. Las *denial constraints* (restricciones de negación) son un lenguaje más expresivo: declaran qué combinaciones de valores no pueden coexistir en una o dos tuplas, con predicados de comparación entre columnas, de modo que pueden escribir exactamente la clase de regla que este trabajo persigue, que tres valores válidos uno a uno sean imposibles juntos. Chu et al. (2013) formularon el problema de descubrirlas y el algoritmo FASTDC; Bleifuß et al. (2017) lo hicieron escalable con Hydra, y Pena et al. (2019) extendieron el descubrimiento a restricciones aproximadas, que admiten una fracción de violaciones, con lo que el enfoque deja de exigir datos perfectos. Abedjan et al. (2015) sitúan esta familia dentro del perfilado de datos, del que el perfilador de la línea base L1 es la forma más elemental: estadísticas de una columna.

Esta línea hace la objeción más incómoda al diseño del experimento, y hay que decirla con precisión. Las tres líneas que no leen la documentación y no alcanzan ninguna relación entre campos son inductores de una sola columna; un descubridor de *denial constraints* ejecutado sobre el corpus limpio podría recuperar algunas de las doce relaciones que la taxonomía declara, y el experimento no lo midió. Lo que esa familia resuelve es el lenguaje y la búsqueda; lo que no resuelve es lo mismo que el perfilador, a mayor escala: descubre lo que se cumple en los datos observados, que no es lo que el proceso admite. Una restricción que la cosecha satisface por azar entra, y una que el instrumento declara pero los datos oficiales violan (la regla sobre hijos y embarazos, falsa en 615 registros) no se descubre nunca, porque el descubrimiento parte de que los datos tienen razón. A eso se suma lo que sus propios autores reportan: el número de restricciones descubiertas crece hasta los miles, la mayoría espurias, y separar las que significan algo de las que no exige una persona que conozca el dominio (Chu et al., 2013; Pena et al., 2019). Y ninguna de ellas trae procedencia: una *denial constraint* descubierta no cita nada, porque no salió de un documento. De modo que el aporte de este trabajo frente a esta familia no es la aridad de la regla, que esa familia expresa desde 2013, sino de dónde sale y qué la respalda; y la línea base que la representaría, un descubridor de restricciones sobre el corpus congelado, es la que el capítulo 8 declara como el trabajo futuro más inmediato, porque es la única comparación que diría si la ventaja de leer el documento sobrevive a un inductor que sí alcanza las relaciones entre campos.

Validación dirigida por metadatos estadísticos

Una octava línea viene de la estadística pública, y es la que más se parece a lo que este trabajo hace, aunque la literatura de contratos de datos no la cite. La validación de datos en las oficinas de estadística no induce sus reglas: las deriva de los metadatos que describen el instrumento y el conjunto de datos. El método de Fellegi y Holt (1976) organizó la edición automática alrededor de un conjunto de reglas explícitas y de la localización del mínimo número de campos que hay que cambiar para satisfacerlas, y la metodología de validación del Sistema Estadístico Europeo (Di Zio et al., 2015) clasifica las reglas por niveles según su alcance, desde las que miran una celda hasta las que cruzan ficheros, fuentes y periodos. Van der Loo y De Jonge (2021) llevaron esa tradición a una infraestructura de software en la que las reglas son datos: se escriben aparte del código que las ejecuta, llevan nombre, etiqueta, descripción y origen, se ejecutan sobre cualquier conjunto con esas columnas y se someten a comprobaciones propias, de modo que una regla infactible, redundante o contradictoria con las demás se detecta antes de validar nada. En el plano de los estándares, el lenguaje de validación y transformación de SDMX, en su versión 2.1 (SDMX Technical Working Group, 2024), permite escribir las reglas contra la definición estructural del conjunto, con sus listas de códigos y sus dimensiones, y no contra una tabla concreta; y la especificación DDI Codebook (DDI Alliance, 2014), con la que el DANE documenta la fuente de este trabajo, describe cada variable con su pregunta, su universo, su rango y sus categorías, que es exactamente el material del que aquí se derivan las reglas.

Esta línea converge con este trabajo en lo esencial, y conviene reconocerlo antes de decir en qué no. La faceta de alcance de la taxonomía del capítulo 4 es la misma idea que los niveles de validación de Di Zio et al. (2015); la decisión de que las reglas sean datos con metadatos, y no código, es la de Van der Loo y De Jonge (2021); y derivar la regla de la descripción del instrumento es lo que un estadístico oficial hace con un DDI delante. Lo que esta familia no hace, y es donde este trabajo se sitúa, son dos cosas. La primera es la procedencia verificable por regla: el origen de una regla en esa infraestructura es un campo de texto libre que nadie coteja, y las reglas de VTL se escriben contra los metadatos estructurales (el dominio de una variable, su lista de códigos) y no contra la prosa que define qué significa la variable y qué combinaciones admite, que es donde viven las relaciones entre campos; aquí cada regla cita el párrafo que la sustenta y una compuerta comprueba que el párrafo exista y diga lo citado. La segunda es el contraste con los datos como compuerta de admisión: la tradición de edición comprueba las reglas entre sí (que no se contradigan, que no sean redundantes) y después aplica las reglas a los datos para corregirlos; no contempla que los datos refuten la regla, porque la regla viene de quien diseñó el instrumento. El caso de los 615 registros muestra que esa confianza no siempre está justificada, y el censo de este trabajo existe para ese caso. Queda dicho, por último, lo que este trabajo no hizo y esa familia haría mejor: las reglas del contrato no se expresan en VTL, y para un productor de estadística oficial esa traducción, que es mecánica, sería el camino natural de adopción.

Discusión

El examen conjunto de las ocho líneas revela un patrón consistente: cada una resuelve una pieza del problema, pero ninguna resuelve la especificación con procedencia. La tradición de validación a gran escala aporta el carácter declarativo de la verificación; las arquitecturas Lakehouse, el sustrato tecnológico y el cumplimiento de esquema; la observabilidad, la vigilancia continua; los paradigmas de gobierno, la necesidad del contrato como interfaz de confianza; la literatura sobre contratos, el objeto y su estándar; las bibliotecas de calidad, la ejecución y la compilación de las reglas; el descubrimiento de dependencias y restricciones, un lenguaje capaz de expresar las relaciones entre campos y una búsqueda que las encuentra en los datos, sin decir si el proceso las admite ni de dónde salen; y la validación de la estadística pública, las reglas como datos derivados de los metadatos del instrumento, sin un vínculo verificable con la prosa que las sustenta ni una compuerta en la que los datos puedan refutarlas. Lo que ninguna aborda es de dónde deben salir las reglas, con qué respaldo, y cómo se establece que son correctas antes de ejecutarlas.

Las herramientas disponibles infieren sus expectativas de los datos observados y las formulan columna por columna. Esa estrategia alcanza los fallos que se manifiestan en un solo campo, como un valor ausente o una categoría nunca vista, pero no los que surgen de la combinación de variables: un parto por cesárea atendido por una partera en un domicilio se compone de tres valores individualmente válidos cuya conjunción el instrumento de recolección excluye. En esos casos el contexto que da sentido al dato no se encuentra en el dato registrado, sino en la documentación de la fuente, que define qué significa cada variable y qué combinaciones admite. Inducir las reglas de los datos introduce, además, un sesgo estructural: la regla aprendida convierte en norma lo que los datos ya contienen, incluidos sus errores.

Las consecuencias de una especificación inadecuada son de dos tipos. Una regla formulada sin contexto puede declarar erróneos registros legítimos, desviándolos a cuarentena y descartando información válida, o bien aceptar como correctos registros que el instrumento excluye. La exploración empírica de este trabajo aporta evidencia de ambos efectos: el perfilador de DQX generó reglas de obligatoriedad sobre variables con vacíos legítimos, y ninguna de las tres líneas que no leen la documentación detectó una sola de las contradicciones entre variables inyectadas en el corpus, frente a cuatro a seis de doce del contrato que sí la lee, según la corrida (véase el apartado 7.1.3).

Los modelos de lenguaje abren una vía para incorporar ese contexto, pues pueden leer la documentación de la fuente y proponer reglas que relacionen variables. La misma exploración muestra, sin embargo, que leer la documentación no basta: una regla derivada con cuidado de las definiciones del instrumento, con referencia explícita a ellas, resultó falsa en 615 registros oficiales porque omitía la multiplicidad del parto. De ahí se desprende la brecha que orienta la investigación: no existe un proceso que derive de la documentación de la fuente reglas de calidad que relacionen variables, con procedencia rastreable a esa documentación, y que las someta a contraste con los datos reales antes de aceptarlas. En ese proceso la documentación propone y los datos refutan; los datos no son la fuente de la regla, pero sí su prueba.

La contribución de este trabajo no es ese proceso, que converge con lo que ya se ha publicado, sino la exigencia de procedencia verificable que lo atraviesa. Esa exigencia es lo que aquí se convierte en artefacto: cada regla ejecutable queda obligada a citar el párrafo del documento que la sustenta, una compuerta de forma verifica que el localizador exista antes de admitirla, y la cita viaja con la regla hasta la fila que se desvía a cuarentena, sobre la ejecución nativa de DQX en la frontera entre las capas Bronze y Silver. Y es lo que el diseño experimental pone a prueba: si derivar la regla del documento aporta por encima de las alternativas disponibles, incluida la de entregar esa misma documentación a un modelo de lenguaje sin el proceso que la gobierna. El resultado de esa prueba, favorable o no, es lo que el preregistro compromete a reportar.

Figuras de la caracterización del problema

Las figuras que siguen describen la taxonomía facetada construida en este capítulo: qué formas de fallo tiene el dominio, de qué artefacto debe salir la regla de cada una, cuántos campos mira y qué parte del plano de las dos facetas queda poblada. La Figura 1 inventaria las formas y la Figura 4 muestra el plano de las dos facetas cerrado, sin celdas sin declarar; la Figura 8 registra lo que un perfilador puede alcanzar por construcción, que es la predicción que el capítulo 7 contrasta.

Figura 1. Formas de fallo del dominio y número de instancias de cada una.



Fuente: elaboración propia a partir del registro de la taxonomía.

Las quince formas van ordenadas por número de instancias. Una sola, el valor fuera del dominio declarado por el instrumento, reúne catorce de las treinta y seis; once formas tienen una instancia cada una, y entre ellas están casi todas las que relacionan campos.

Figura 2. Instancias según el artefacto del que debe salir su regla.



Fuente: elaboración propia a partir del registro de la taxonomía.

Veintinueve de las treinta y seis instancias necesitan la definición de la variable en prosa, y solo cuatro salen de la distribución observada. Esa proporción es la que fija qué puede alcanzar un perfilador y qué no, antes de medir nada.

Figura 3. Instancias según cuántos campos relaciona la regla.



Fuente: elaboración propia a partir del registro de la taxonomía.

Dieciséis instancias relacionan campos de la misma fila, una relaciona filas y una se contrasta con un catálogo, frente a dieciocho de un solo campo. La mitad de lo que la taxonomía declara no se puede expresar columna por columna.

Figura 4. Plano de las dos facetas, con el estado declarado de cada celda.



Fuente: elaboración propia a partir del registro de la taxonomía.

Cada celda del plano cruza una procedencia con un alcance, y cada una lleva su estado: poblada, declarada vacía con justificación o imposible por construcción. No hay celdas sin declarar, que es lo que hace a la taxonomía cerrada y no una lista.

Figura 5. Distribución de las instancias por número de campos.



Fuente: elaboración propia a partir del registro de la taxonomía.

Catorce instancias relacionan exactamente dos campos y tres relacionan tres. Las reglas que las cubren tienen que tener esa aridad, y la aridad es la cota que el capítulo 7 usa para no acreditar de más.

Figura 6. Campos que intervienen en mayor número de instancias.



Fuente: elaboración propia a partir del registro de la taxonomía.

El régimen de seguridad social, el tipo de administradora y el número de hijos nacidos vivos aparecen en cuatro instancias cada uno; treinta de las treinta y nueve variables aparecen en al menos una. Un campo que aparece en varias es un campo que una regla aislada no basta para gobernar.

Figura 7. Bloque de control: configuraciones poco frecuentes y legítimas.



Fuente: elaboración propia a partir del registro de la taxonomía.

Las doce configuraciones legítimas pero poco frecuentes que forman el bloque de control, con la razón por la que cada una es válida. Una regla que las acuse falla en lo que más cuesta: no destruir información válida.

Figura 8. Instancias alcanzables por inducción frente a las que exigen documentación.



Fuente: elaboración propia a partir del registro de la taxonomía.

Lo que un perfilador puede alcanzar por construcción frente a lo que exige leer la documentación. Es la predicción que el capítulo 7 contrasta, y se escribió antes de correr ninguna línea.

METODOLOGÍA



Metodología: Design Science Research (DSR), en la formulación de seis fases de Peffers et al. (2007), construida sobre Hevner et al. (2004).

Justificación de la elección frente a CRISP-DM: el entregable principal de este proyecto es un artefacto técnico evaluable (un framework), no un modelo predictivo o descriptivo. CRISP-DM está optimizada para proyectos cuyo producto es un modelo analítico, mientras que DSR está diseñada específicamente para investigaciones cuyo producto es un artefacto cuya utilidad debe demostrarse empíricamente. DSR es un marco internacional reconocido en foros de ingeniería de software, sistemas de información y bases de datos. Por ello se adopta DSR como marco metodológico, con evaluación cuantitativa rigurosa en su fase de evaluación.

La articulación entre las fases de la metodología y los objetivos específicos del proyecto se sintetiza en la siguiente tabla, que asocia cada fase de DSR con el objetivo que la materializa y con su producto entregable. La tabla distingue lo entregado de lo pendiente, porque una fase cuyo producto todavía no existe no se declara cumplida, y los objetivos que recoge son los registrados en el anteproyecto, con su redacción literal, que el capítulo 3 enuncia y el apartado 7.2 juzga.

Tabla 1. Correspondencia entre las fases de DSR, los objetivos específicos y sus productos entregables.

Fase DSR

Objetivo específico asociado

Producto entregable

1–2. Identificación del problema y definición de objetivos

OE1. Caracterizar el estado del arte en contratos de datos, observabilidad de datos y gobernanza shift-left sobre arquitecturas Lakehouse

Marco conceptual y estado del arte; taxonomía facetada por procedencia de la expectativa y alcance de la regla, con quince formas y treinta y seis instancias, cerrada sobre el plano de las dos facetas y comprobada en integración continua

3. Diseño y desarrollo (parte de diseño)

OE2. Diseñar la arquitectura del framework y el lenguaje de especificación de contratos en YAML, integrados a Databricks Unity Catalog para la transición Bronze→Silver

Perfil de procedencia sobre ODCS v3.1.0, con su especificación en prosa y su JSON Schema, sin dialecto propio ni bifurcación del estándar; diagramas de arquitectura y registros de decisión arquitectónica

3. Diseño y desarrollo (parte de construcción)

OE3. Implementar el framework en PySpark sobre Databricks, con validación de esquema, validación semántica, cuarentena, observabilidad y orquestación en Apache Airflow

Artefacto en repositorio público bajo licencia Apache-2.0: superficie de autoría, enrutamiento por criticidad y cuarentena por fuente probados con Spark y DQX reales, propiedades y linaje en Unity Catalog, orquestación por fuente y tablero de observabilidad; suite de pruebas con cobertura mínima del 70 % exigida en integración continua sobre tres versiones del intérprete

4–5. Demostración y evaluación

OE4. Evaluar el impacto del framework mediante un experimento controlado con inyección de fallas sobre dos casos de estudio, comparando el comportamiento con y sin el artefacto

Diseño experimental; arnés de inyección con registro de verdad-terreno firmado; dos preregistros, uno por caso de estudio, con sus enmiendas fechadas y su veredicto; capítulo de resultados con las cinco líneas base medidas en los dos casos, L4 y L5 en tres iteraciones en el primero y en una corrida en el segundo; paquetes de recálculo que hacen verificables las cifras de los dos casos sin los microdatos; adjudicación de las fichas por dos adjudicadores automáticos, que convierte las cotas de precisión en estimaciones · pendiente: la adjudicación humana externa de las mismas fichas

6. Comunicación

Transversal a todos los objetivos

Este informe; repositorio público con su guía de reproducción; portal del artefacto; presentación de sustentación · pendientes: el depósito citable con identificador persistente y el artículo

Fuente: elaboración propia.



DISEÑO EXPERIMENTAL DE LA FASE DE EVALUACIÓN

Enfoque de la evaluación

La evaluación del artefacto responde a una pregunta acotada: si un mecanismo de validación cuyas expectativas provienen de la documentación instrumental de la fuente detecta una clase de fallos que las herramientas que infieren sus expectativas de los datos observados no alcanzan, y a qué costo de especificación. En correspondencia con esa pregunta, las variables dependientes son la cobertura de detección, la tasa de falsos positivos y el esfuerzo de especificación. El tiempo medio de detección y el tiempo medio de remediación, presentes en el planteamiento del problema como evidencia de la magnitud del fenómeno, no se adoptan como variables del experimento, puesto que su medición exige un entorno operativo con incidentes reales y equipos de respuesta que el diseño no controla.

Siguiendo el marco de evaluación para la investigación en ciencia del diseño propuesto por Venable et al. (2016), que caracteriza cada episodio de evaluación según su propósito, formativo o sumativo, y según su paradigma, artificial o naturalista, el diseño combina dos episodios complementarios. El primero es artificial: se corrompe de manera controlada un corpus real y se mide la capacidad de cada herramienta para recuperar las corrupciones. El segundo es naturalista: se examinan los fallos que los datos oficiales ya contienen sin intervención alguna. La combinación responde a una advertencia explícita de la literatura, según la cual los errores sintéticos son adecuados para verificar la corrección de un algoritmo pero no bastan para juzgar su efectividad frente a errores reales, al punto que la mayoría de las herramientas estudiadas resultaron más efectivas sobre datos sintéticos que sobre datos reales (Abedjan et al., 2016).

Corpus y unidad de análisis

El caso de estudio principal emplea los microdatos de nacimientos de las Estadísticas Vitales 2023 del Departamento Administrativo Nacional de Estadística, fichero F35, con 515.549 registros y 39 variables. La integridad del archivo se verifica mediante su resumen SHA-256 antes de cualquier procesamiento, y la preparación del corpus rechaza el archivo si el resumen no coincide con el publicado en el repositorio. Cada registro recibe un identificador asignado sobre el archivo completo y antes de cualquier muestreo, de modo que toda fila del corpus experimental remite a una posición verificable del archivo oficial.

El experimento opera sobre una muestra estratificada por departamento de nacimiento, que arroja 50.001 registros; la diferencia de un registro respecto del tamaño nominal obedece al redondeo por estrato. *La muestra se confirmó contra el archivo completo durante la preparación, y su huella criptográfica queda registrada junto al corpus.* El corpus corrompido tiene 50.101 filas, cien más que la muestra, porque la instancia de repetición indebida de una entidad se inyecta duplicando registros y no alterando celdas; las cifras de registros del capítulo 7 se refieren a la muestra y las de filas del corpus, como la Figura 41, a ese total. Antes de la inyección, la preparación normaliza la representación de los valores, de manera que todas las herramientas evaluadas reciben un único formato por celda y ninguna diferencia de desempeño pueda atribuirse a la forma en que los datos llegan a cada una.

El segundo caso de estudio emplea, del mismo productor y el mismo DDI, los microdatos de defunciones no fetales de 2023, fichero F38, con 268.411 registros y 59 variables, verificados por su resumen SHA-256 de la misma manera y muestreados por departamento con la misma fracción, que arroja 50.002 registros; su corpus corrompido tiene 50.102 filas por la misma razón que el primero. Su registro de la taxonomía tiene 43 instancias, su plan de inyección 4.300 corrupciones y su bloque de control 2.386 casos en doce familias, y cuenta además con el catálogo DIVIPOLA, de modo que la instancia del par departamento y municipio inexistente, que en nacimientos quedó fuera por falta del catálogo, entra al experimento. Todo lo demás del diseño (unidad de análisis, criterio de acierto, métricas, umbral del censo, bloque de control y procedimiento) es el del primer caso en su protocolo final, fijado en el preregistro del segundo caso antes de correr ninguna línea y reproducido en el Anexo A; lo que ese caso añade al diseño es una tercera hipótesis, que la taxonomía sea instanciable sobre otra fuente sin reabrir sus facetas, y cuatro predicciones propias.

La unidad de análisis es el par formado por el registro y la instancia vulnerada. Una detección se considera acertada cuando señala el registro corrompido por alguna de las columnas que la instancia declara: una herramienta que reporta la contradicción entre el tipo de parto, el atendiente y el sitio por una columna distinta de la que se corrompió ha visto el fallo, mientras que señalar el registro por una columna ajena a la instancia no constituye una detección. Sin el registro de la taxonomía, el criterio se reduce al de la celda corrompida. Se exceptúan las anotaciones que refieren al registro completo, a saber, los duplicados inyectados y los casos del bloque de control descrito en 5.1.5, que se evalúan por registro.

Generación de la verdad-terreno

La verdad-terreno se construye mediante un arnés de inyección que distingue dos capas conceptualmente independientes. La primera es la estrategia de corrupción, un mecanismo definido sin referencia a dominio alguno: sustituir un valor por otro del mismo catálogo, fijar varios campos a una combinación, romper una relación de orden entre dos cantidades o anular un valor, entre once estrategias. La segunda es la instancia de la taxonomía descrita en el apartado 4.1.9, que expresa una expectativa del dominio con procedencia documental. El plan del experimento une ambas capas bloque a bloque, y cada anotación del registro de verdad-terreno consigna por separado la estrategia aplicada y la instancia vulnerada. La cobertura se mide contra instancias; la validez interna de la manipulación se argumenta con estrategias.

El arnés no nació con esta separación. En su primera versión tenía una sola noción, el tipo de error, que mezclaba el mecanismo con que se corrompe un dato y la expectativa que la corrupción viola. Al formalizar la taxonomía detecté que el inyector validaba sus identificadores de estrategia contra el registro de este caso de estudio, lo que ataba un mecanismo agnóstico a un único dominio; corté el acoplamiento y dejé un puente que seguía resolviendo nombres contra un registro global por defecto, es decir, que contradecía el diseño que venía a proteger. ADR-002, del 18 de septiembre de 2026, lo retira (ANEXO B), y una prueba impide que el registro global reaparezca. De la separación resultante se siguió además un hallazgo que no estaba previsto: ninguna de las diez estrategias de corrupción anulaba un valor, de modo que la instancia de control de valor ausente era inalcanzable y el control no controlaba nada. Añadí la estrategia de anulación y al implementarla descubrí que la línea de órdenes escribía el corpus convirtiendo todo a texto, lo que transformaba el nulo inyectado en la cadena «None»; sin esa corrección, la única estrategia que el control necesitaba habría quedado inoperante en silencio.

Cuando un bloque declara la instancia que pretende vulnerar, el arnés la emplea como oráculo en dos momentos. Antes de corromper un registro exige que este sea evaluable y conforme con la instancia, con lo cual ninguna violación presente en los datos oficiales ingresa al registro de verdad-terreno como si hubiese sido inyectada. Después de corromperlo exige que el registro resultante viole efectivamente la instancia, y descarta toda propuesta que no lo haga. El caso que motiva este segundo control es la doble codificación del tiempo de gestación: un desplazamiento aleatorio de la codificación agrupada produce en ocasiones el par correspondiente a la semana 37, que es legítimo porque los puntos de corte de ambas codificaciones difieren, y que sin el oráculo habría ingresado a la verdad-terreno como fallo.

Este procedimiento tiene precedente directo en la literatura de limpieza de datos, que desde sus primeras sistematizaciones distingue la detección de la corrección de un dato sucio (Rahm y Do, 2000). El generador de errores BART produce, para cada restricción declarada, una proporción controlada de errores detectables, y tras aplicar los cambios ejecuta la consulta de detección de cada restricción para verificar las violaciones generadas (Arocena et al., 2015). La analogía más amplia proviene de la ingeniería de software, donde la calidad de una batería de pruebas se estima sembrando en el programa fallas artificiales, denominadas mutantes, generadas por operadores sistemáticos. Just et al. (2014), sobre 357 fallas reales en cinco aplicaciones, encontraron una correlación estadísticamente significativa entre la capacidad de una batería para detectar mutantes y su capacidad para detectar fallas reales. En la correspondencia con el presente diseño, las estrategias cumplen el papel de los operadores de mutación, las herramientas evaluadas el de la batería de pruebas y las violaciones nativas el de las fallas reales.

Toda aleatoriedad del arnés se deriva de una semilla maestra mediante una función de resumen criptográfico aplicada a la etiqueta de cada etapa, y el registro de verdad-terreno se firma con un resumen SHA-256 que se verifica al cargarlo, de manera que una alteración posterior impide la evaluación en lugar de producir métricas silenciosamente erróneas.

Instancias incluidas

Ingresan al experimento las instancias con procedencia documental. Las instancias B4, B5, B7 y B10 se excluyen, puesto que su formulación depende de una tasa clínica que la documentación del instrumento no establece, y el arnés no puede inyectar la violación de un umbral que ninguna fuente declara sin que la verdad-terreno pase a depender de una elección del autor. La instancia B1, que exige contrastar el par departamento-municipio contra la División Político-Administrativa, permanece fuera del experimento mientras no se incorpore el catálogo oficial. Las instancias de control A1 a A4, cuyas violaciones cualquier perfilador debe detectar, se incluyen como verificación de que las herramientas operan correctamente: si una herramienta no detecta siquiera estos fallos, su desempeño en los restantes no puede atribuirse a la procedencia de la expectativa. El capítulo 7 reporta que ese control no pasó completo en ninguna línea, y por qué: *A4 no es instrumentable en esta fuente* y A3 se inyecta sobre un corpus normalizado a texto.

La taxonomía se amplió durante la preparación del experimento. A partir del recorrido de las veintiuna variables del fichero que la primera versión no examinaba, se formularon veinticinco reglas candidatas que, antes de su registro, se sometieron al censo descrito en 5.1.5. Veintidós lo superaron sin violaciones nativas y se registraron como instancias, lo que eleva el registro a treinta y seis instancias agrupadas en quince formas y completa el recorrido de las treinta y nueve variables del fichero. Las nuevas instancias pueblan dos celdas del plano de clasificación que la primera versión declaraba vacías: la del valor fuera del dominio que el instrumento declara, distinta del dominio observado en los datos, y la del código aislado contrastado contra un catálogo externo, en este caso el estándar ISO 3166-1 para el país de residencia.

Esas veinticinco candidatas no salieron de una lectura general: dejé escrita una decisión por cada una de las veintiuna variables. Tres no entraron, y los motivos son distintos: una la descarté porque la muestra la contradecía en el 96,4 %, y dos esperan el catálogo oficial de la División Político-Administrativa. Hubo además una decisión que no es técnica y que conviene declarar: la variable de pertenencia étnica del nacido vivo admite formalmente reglas de dominio, y resolví no construir ninguna sobre ella, porque no identifiqué una expectativa de calidad que justifique someter ese campo a una regla de aceptación. Cuatro variables más están documentadas solo por su código de ausencia: el instrumento no declara su rango válido, y de esa omisión del documento salió la lección de que interpretar las categorías enumeradas como el dominio completo produce reglas falsas.

Violaciones nativas y bloque de control

A esa evaluación previa la llamo el censo. Antes de la inyección, cada instancia se evalúa sobre el corpus sin intervenir, con el fin de establecer cuántos registros son evaluables y cuántos ya la violan. Los registros que ya violan alguna instancia se excluyen de la inyección, de la selección de casos de control y del cómputo de falsos positivos: una detección sobre ellos no constituye acierto ni error, puesto que la herramienta puede estar señalando un fallo real que el registro de verdad-terreno no anota. Estos registros se reportan por separado como resultado del episodio naturalista.

El censo cumple, además, una función que no estaba prevista en el diseño original y que constituye un hallazgo del proyecto. La instancia B8 afirmaba que el número de hijos nacidos vivos no puede superar el número de embarazos por la definición misma de ambas variables, contaba con localizador documental y superaba la compuerta de verificación del registro. El censo la contradijo en 615 registros, el 1,23 % de la muestra. De ellos, 438 correspondían a partos múltiples, en los que un único embarazo aporta dos o más nacidos vivos, y 177 a partos simples compatibles con embarazos múltiples anteriores, que el certificado no registra. La regla era falsa porque omitía la multiplicidad del parto. Su reformulación restringe el juicio a los primeros embarazos, en los que no existe historia previa y el número de hijos nacidos vivos no puede exceder la multiplicidad del parto presente. Sobre 20.674 registros evaluables, la regla reformulada identifica 37 violaciones, todas con el mismo patrón, que contradicen las definiciones declaradas por el propio instrumento.

El censo de las reglas candidatas aportó un segundo caso del mismo fenómeno. La documentación del instrumento enumera para el último grado aprobado por la madre un único código, el que representa la ausencia de información, y una lectura literal de esa enumeración conduce a la regla según la cual la variable solo puede tomar dicho valor. La muestra la contradice en el 96,4 % de los registros, que contienen grados efectivos. La documentación, en efecto, etiqueta el código de ausencia de las variables numéricas sin declarar su rango válido, de modo que interpretar sus categorías como el dominio completo de la variable produce reglas falsas. El caso reviste especial relevancia para la superficie de especificación asistida descrita en 5.1.6, que opera sobre ese mismo documento y es susceptible de proponer esa misma regla.

De ambos hallazgos se deriva un principio del diseño: la procedencia documental es *condición necesaria pero no suficiente* para fundamentar una instancia, y el contraste con los datos reales forma parte de su fundamentación. En consecuencia, toda instancia con procedencia cuya tasa de violaciones nativas supere un umbral fijado de antemano retorna a revisión antes de ingresar al experimento. El umbral de retorno a revisión se fija en el 1 % de los registros evaluables, y la cifra no es convencional: con ese valor la versión original de la instancia B8, que es falsa, dispara con su 1,23 %, y la reformulada, que es correcta, no lo hace con su 0,18 %. Se descartó un umbral de cero violaciones nativas porque habría rechazado reglas correctas: los datos oficiales contienen errores reales, y las violaciones que subsisten en la regla reformulada son registros que contradicen al propio instrumento. El censo arrojó también que las instancias B2, B3, B6 y B9, así como las veintidós instancias incorporadas, no registran violaciones nativas, lo que indica que el productor valida dominios y combinaciones de categorías antes de la publicación y que los fallos que subsisten en los datos oficiales se concentran en relaciones que no valida, y que los 22 duplicados exactos presentes en la muestra corresponden a registros con un promedio de 24,7 campos sin información, frente a 3,6 en el conjunto, lo que indica que en microdatos categóricos sin identificador la coincidencia exacta de dos registros no prueba la repetición de una entidad.

El bloque de control se compone de registros reales, infrecuentes pero legítimos, que ninguna regla correctamente formulada debería señalar: madres de cuarenta años o más con un único hijo, recién nacidos de cuatro mil gramos o más con gestación a término, partos espontáneos atendidos por partera en domicilio rural disperso, prematuros extremos de muy bajo peso, madres de treinta y cinco años o más con cinco o más hijos, y madres de treinta años o más con formación de maestría o doctorado. Cada caso se define mediante un patrón y no mediante un ejemplo puntual, se selecciona excluyendo los registros con violaciones nativas y se muestrea hasta un cupo de 300 registros por familia (ADR-008: con cero detecciones, 300 es el menor cupo que deja la cota superior de la tasa por debajo del 1 % del preregistro). Esas seis familias son las de la primera corrida; para las tres iteraciones medidas el bloque tiene doce familias y 2.739 casos (ADR-008 añadió la madre no asegurada sin administradora, el parto múltiple en primer embarazo, el sexo indeterminado y tres más); siete familias quedan por debajo del cupo porque la muestra no tiene más casos, dos de ellas muy por debajo (Apgar recuperado, 19; sexo indeterminado, 4), y su tasa se reporta con el intervalo más ancho que eso impone. Las detecciones sobre este bloque miden los falsos positivos por caso y no solo en agregado.

Separación entre la verdad-terreno y el detector evaluado

El diseño debe responder a una objeción previsible: si las instancias que definen la verdad-terreno y las reglas del contrato evaluado proceden del mismo documento, el contrato acertaría por construcción y la comparación no mediría nada. La objeción se atiende mediante dos argumentos complementarios y un procedimiento que los hace verificables.

El primer argumento sostiene que el acierto del contrato no es el hallazgo del experimento. Lo que se mide es la distancia entre lo que alcanzan las herramientas que infieren sus expectativas de los datos y lo que exige cada instancia según la procedencia de su expectativa, distancia que la taxonomía predice antes de la medición y que, por tanto, puede resultar refutada. Abedjan et al. (2016) emplean con este mismo sentido la noción de recall de cota superior, definida como una estimación del recall que alcanzaría una herramienta configurada por un oráculo y calculada a partir de la verdad-terreno conocida. El mismo estudio, como recoge 4.2.6, mostró que las herramientas rinden peor ante errores semánticos y que las reglas de las herramientas de restricciones salieron de fuentes externas a los datos. La literatura sobre evaluación de sistemas de inteligencia artificial documenta el riesgo de sobreinterpretar un puntaje en ausencia de controles simples: Ganguli et al. (2023) relatan una medición de sesgo que arrojó un valor nulo porque el modelo evaluado no estaba respondiendo las preguntas, resultado técnicamente correcto y carente de utilidad. Las instancias de control A1 a A4 cumplen en este diseño esa función.

El segundo argumento sostiene que el contrato evaluado se redacta mediante un proceso independiente de la verdad-terreno y que, en consecuencia, puede fallar. La literatura sobre el problema del oráculo en pruebas de software reconoce la especificación y el desarrollo por contratos como fuentes legítimas de oráculos automatizados, y al ser humano como fuente última cuando ninguna resulta suficiente (Barr et al., 2015); la legitimidad del oráculo, sin embargo, no exime de separarlo del artefacto evaluado. La misma exigencia aparece en la práctica de los desarrolladores de modelos de lenguaje, que equiparan a hacer trampa el que un modelo haya visto las preguntas de una evaluación durante su entrenamiento, y que reconocen que los auditores restringen la información compartida con el auditado para preservar la integridad de la evaluación (Ganguli et al., 2023). La instancia B8 es el contraejemplo que lo impide en este dominio: una regla redactada desde la documentación, con localizador y aprobada por la compuerta, resultó falsa.

El procedimiento que hace verificable la separación es el siguiente. Las reglas del contrato evaluado se generan mediante la superficie de especificación asistida por un modelo de lenguaje, que recibe como única entrada el documento de metadatos del productor y el perfil estructural del conjunto de datos, sin acceso al registro de la taxonomía, a sus predicados ni al registro de verdad-terreno. Cada regla propuesta debe citar el localizador del documento que la sustenta. En modo evaluación la revisión es mecánica: *acepta lo que el censo avala* y devuelve lo que no, sin modificar reglas ni añadir otras, y la verificación de que la cita existe en el documento la hace la compuerta de forma; cada decisión queda registrada con ese criterio. El conjunto de reglas aceptadas se congela y se firma con un resumen criptográfico antes de su primer contacto con el registro de verdad-terreno. Las divergencias entre el contrato y el oráculo se adjudican en ambas direcciones contra el documento de metadatos y contra el censo de violaciones nativas, pues el caso de B8 muestra que el error puede residir en la taxonomía y no en el contrato. Subsiste un riesgo residual, que se declara: el revisor humano es también el autor de la taxonomía. Su intervención se acota a la decisión binaria descrita, y se reporta cuántas reglas aceptadas coinciden con instancias existentes y cuántas son nuevas. El modelo es el mismo para la segunda, la cuarta y la quinta línea, con temperatura cero, de modo que ninguna diferencia entre ellas pueda atribuirse al modelo; queda fijado en el preregistro.

Tratamientos y métricas

Cada herramienta evaluada constituye un tratamiento que se aplica sobre el mismo corpus corrompido y se mide con la misma función de evaluación, condición necesaria para que las diferencias observadas provengan de las herramientas y no del camino que recorren sus resultados hasta la comparación. Durante la preparación de la evaluación se verificó que la compilación de contratos ODCS a verificaciones ejecutables ya está disponible en el generador nativo de DQX desde su versión 0.11, de modo que el proyecto delega en él esa función y concentra su contribución en la especificación con procedencia documental. En consecuencia, las líneas base se definen por el origen de sus reglas y no por la herramienta, y todas se ejecutan en el mismo motor: L1, reglas inducidas por el perfilador de DQX; L2, reglas generadas por un modelo de lenguaje a partir de las estadísticas del perfil; L3, un contrato ODCS construido con los metadatos estructurales que el DDI declara (tipo, rango válido y lista de códigos), sin las definiciones en prosa; L4, el contrato de dcgov, producido por la superficie de autoría descrita en 5.1.6; y L5, una ablación de L4 que alimenta el generador asistido de DQX con el mismo modelo de lenguaje, los mismos documentos y el mismo encabezado de instrucción, sin localizadores obligatorios, sin censo y sin revisión humana. La comparación entre L4 y L5 aísla la contribución del proceso de especificación con procedencia frente a la mera disponibilidad de la documentación. L1 y L2 perfilan el corpus limpio y sus reglas se aplican al corrompido, y L2, L4 y L5 emplean el mismo modelo de lenguaje.

L5 no fue siempre esta línea, y el motivo del cambio es parte del argumento. En su primera definición representaba reglas escritas a mano por un ingeniero experto con tiempo acotado: la línea base que cualquier lector pediría, porque es la que responde a la pregunta de si todo esto hacía falta. La redefiní como ablación el 18 de septiembre de 2026 al advertir que, en las condiciones de este trabajo, esa línea no podía existir. La única persona disponible para escribir esas reglas era el autor, y el autor es quien escribió los predicados de la taxonomía que definen la verdad-terreno contra la que se mide el contrato. Una línea humana redactada por el autor del oráculo no es una línea base: es el oráculo con otro nombre, y su cobertura mediría la memoria del redactor y no la capacidad del método. Sería además la comparación más favorable a la tesis y la menos informativa, porque su resultado estaría determinado antes de ejecutarla.

Lo que se puso en su lugar es más exigente y no menos. L5 emplea el mismo modelo de lenguaje y el mismo documento del productor que L4, y comparte con ella el enunciado del problema palabra por palabra, extremo que una prueba automática verifica en cada integración; lo que L4 añade es la exigencia de procedencia, el recorrido de la superficie de autoría y, desde la segunda iteración, una segunda llamada que pide reglas entre variables; esa petición no la recibe L5, y el apartado 7.3 la declara como confusor que el experimento no separa del proceso. Hay además una diferencia no controlada: L5 pasa por el programa del generador de DQX, con sus propias instrucciones y su formato de salida, y L4 recibe la instrucción directamente. La comparación deja así de preguntar si el método vence a un humano y pregunta si el proceso aporta sobre la mera disponibilidad del documento, que es la objeción más fuerte que este trabajo puede recibir: entréguele el documento a un modelo y ya está. Si L5 iguala o supera a L4, la contribución no es el proceso sino la documentación, y el preregistro compromete a reportarlo así.

La línea humana no se abandona, se aplaza con una condición explícita: si se consigue un ingeniero de datos sin conocimiento de este proyecto, entra como sexta línea con su propio preregistro, y la función que aplica la herramienta de validación manual se conserva en el código para ese día. Mientras no exista esa persona, el trabajo prefiere declarar la ausencia de la línea humana entre sus limitaciones antes que fabricar una con el único participante que no puede ser imparcial.

Las métricas son las siguientes. La cobertura por instancia se define como la proporción de registros corrompidos de una instancia que la herramienta detecta conforme al criterio de 5.1.2, y una instancia se considera cubierta cuando esa proporción alcanza al menos la mitad; el umbral evita atribuir cobertura a herramientas que aciertan de forma incidental. El recall agregado es la proporción de registros corrompidos, sobre el total inyectado, que la herramienta detecta; no coincide con el número de instancias cubiertas y las tablas lo llevan al lado. La precisión se define como la proporción de detecciones válidas. La tasa de falsos positivos se define como la proporción de registros limpios que reciben al menos una detección inválida, una vez excluidos los registros con violaciones nativas; se expresa por registro para que resulte comparable con la tasa sobre el bloque de control y no pueda exceder la unidad. La tasa de falsos positivos sobre el bloque de control se calcula por caso legítimo como la proporción de registros señalados. El esfuerzo de especificación se reporta con la medida que el preregistro fija para L4 y L5: tiempo de la corrida, tamaño de la entrada del modelo y número de propuestas descartadas, en 7.1.3. El costo humano de especificar un contrato, que exigiría un protocolo cronometrado con personas ajenas al proyecto, *no se instrumenta y se declara como limitación*.

El criterio de acierto de 5.1.2 admite que una instancia que relaciona varios campos se dé por detectada cuando la herramienta señala el registro por **cualquiera** de las columnas que la instancia declara. La alternativa es el criterio estricto, que exige la celda exacta: el registro y la columna corrompida. La elección no es neutral entre líneas, y conviene decir por qué: una regla que mira varias columnas dispone de dos o tres veces más superficie para que su detección cuente como acierto que una regla de una sola columna, y las reglas de varias columnas son precisamente las que el proceso que este trabajo propone pretende producir. Un criterio que favorece a la propuesta no puede quedar sin examinar.

Se examina de dos maneras, y la primera no necesita volver a medir nada. Los dos criterios solo pueden diferir en una unidad de verdad-terreno cuya instancia declare dos o más campos, porque con un solo campo el conjunto de columnas admitidas es el mismo por los dos caminos; y una unidad sin aciertos bajo el criterio relajado tampoco los tiene bajo el estricto, dado que el conjunto admitido por el primero contiene al del segundo. De ahí se sigue una cota que se calcula con el detalle por instancia de la corrida y con el registro de la taxonomía, ambos versionados: **si ninguna instancia que relacione dos o más campos registra aciertos, los dos criterios producen exactamente las mismas cifras.** En las tres líneas que no leen la documentación ninguna de las doce instancias multicampo registra un solo acierto, de modo que para ellas la elección de criterio no mueve el recall, ni el detalle por instancia, ni el número de instancias cubiertas. Para L4 y L5, que sí registran aciertos multicampo, la cota deja de bastar.

Esa cota descansa en una premisa que no es un teorema y que por tanto se comprueba: que toda columna que el plan de inyección corrompe esté entre las que su instancia declara. Si no se cumpliera, el criterio estricto podría acertar donde el relajado no, incluso en instancias de un solo campo, y la cota afirmaría una igualdad falsa. La comprobación se hace contra el plan de inyección y el registro (los dos versionados) y el procedimiento se niega a concluir si no se cumple.

La segunda manera es la medición completa de todas las cifras bajo los dos criterios, que exige el ledger; el paquete de recálculo lleva la forma publicable del ledger de la tercera iteración, que basta para ella, y con él se ejecutó sobre las dos corridas. El criterio no mueve la cobertura de ninguna línea: L4 cubre las mismas 24 instancias en la corrida cortada y las mismas 21 en la corregida, L5 las mismas 17, y el recall no cambia salvo dos aciertos de B9 en la corrida corregida que solo el criterio relajado acredita. Lo que sí mueve es la precisión cruda, y en el sentido que el párrafo anterior anticipaba: bajo el criterio estricto L4 baja de 0,776 a 0,633 en la corrida cortada y de 0,759 a 0,639 en la corregida, y L5 de 0,501 a 0,473, porque las detecciones sobre la columna gemela de una regla de dos columnas pasan de acierto a error; es la misma superficie que la adjudicación de 7.1.3 examina caso por caso. La medida de aridad del párrafo siguiente responde a la misma pregunta por otra vía: de las seis instancias entre campos que L4 cubre, cinco las cubre una regla que relaciona sus propias columnas y la sexta, B9, se reporta como acreditada por atribución y no como cubierta en sentido estricto. Las tablas de las dos mediciones están en la carpeta de sensibilidad de los resultados.

A ese examen se añade una medición que el criterio de acierto no captura y que la afirmación central necesita: **cuántas columnas mira la regla que cubrió cada instancia.** Una instancia que relaciona campos podría contarse como cubierta porque una regla de una sola columna acertó el registro por otra razón, y entonces la cobertura mediría el azar y no la capacidad de expresar la relación. El inventario de reglas de cada línea responde esa pregunta sin recurrir a las detecciones: el perfilador compila sesenta reglas en la corrida del experimento (las noventa y una del capítulo 2 son las de la exploración previa sobre otra muestra) y ninguna referencia más de una columna; la generación asistida por estadísticas compila diez y ninguna tampoco; la tercera línea compila noventa y cuatro reglas de dominio y obligatoriedad, todas de una columna. La verificación de esquema de la versión anterior de esa línea, que nombraba las treinta y nueve variables del fichero sin relacionar ninguna, es el caso que obliga a distinguir entre una regla que relaciona columnas y una que se aplica a cada columna por separado: contarla como una regla de treinta y nueve campos la habría convertido en la línea más multicampo del experimento, que es lo contrario de lo que hacía. Una regla cuya expresión no se puede contrastar contra el esquema de la tabla queda con aridad desconocida y no con aridad uno: contar lo que no se pudo leer como si se hubiera leído es el error que esta medida existe para no cometer.

Réplicas y análisis

El diseño preveía tres réplicas por línea con semillas derivadas de la semilla maestra, intervalos de confianza por remuestreo bootstrap sobre las réplicas y pruebas no paramétricas pareadas, y así quedó en el preregistro. *No se ejecutaron*: cada línea se midió una vez sobre el corpus congelado, salvo L4 en la tercera iteración, corrida dos veces con la misma entrada, y las tres iteraciones de L4 y L5 no son réplicas, porque entre ellas cambian la entrada del modelo y el umbral del censo. Las cifras de cobertura del capítulo 7 son por tanto mediciones puntuales sin intervalo, con un rango de dos corridas para L4 y ninguno para L5; las únicas con intervalo son las precisiones ajustadas por adjudicación, y la comparación entre líneas es la diferencia de instancias cubiertas y no una prueba estadística. Se declara aquí, el veredicto del preregistro lo registra como desviación del diseño, y la variabilidad entre réplicas queda como trabajo futuro con su propia enmienda.

Amenazas a la validez

La principal amenaza a la validez interna es la circularidad entre la verdad-terreno y el detector, atendida mediante el procedimiento descrito en 5.1.6. La validez de constructo se ve amenazada por la posibilidad de que los errores inyectados no representen los errores reales; la literatura advierte que las herramientas tienden a mostrar mayor efectividad sobre errores sintéticos que sobre errores reales (Abedjan et al., 2016), y el diseño responde a ello con el episodio naturalista. La validez externa se limita a dos fuentes de un mismo productor, que comparten DDI y manual, y la generalización a fuentes sin documentación formal no se afirma. Finalmente, la validez de conclusión depende del tamaño de las poblaciones evaluables, que el censo previo informa para cada instancia y cada caso de control, y queda limitada por la ausencia de réplicas que 5.1.8 declara. Durante las primeras corridas se detectaron y corrigieron cuatro defectos del instrumento antes de producir la medición de referencia, que el párrafo siguiente nombra.

Los nombro porque cada uno habría sesgado una cifra distinta del capítulo de resultados. El de mayor efecto comparaba el identificador de fila como texto contra su versión numérica, de modo que 40 de los 900 casos de control de la primera corrida quedaron sin protección, recibieron corrupciones e inflaron la tasa de falsos positivos medida sobre ese bloque. El segundo heredaba el identificador de fila en los registros que la estrategia de duplicación generaba. El tercero dejaba el identificador fuera del contrato de la tercera línea base. El cuarto calculaba la tasa de falsos positivos dividiendo celdas entre filas, lo que la hacía incomparable con la tasa del bloque de control. Cada corrección cuenta con una prueba de regresión que falla sin ella.

DISEÑO DE LA SOLUCIÓN



VISIÓN GENERAL

El framework se inscribe en la arquitectura medallion y ubica un artefacto de validación en la frontera entre las capas Bronze y Silver. Los datos llegan a la capa Bronze tal como los entrega la fuente, sin transformación, lo que preserva una copia fiel del origen. Antes de su tránsito a la capa Silver, cada carga se somete a la validación que establece el contrato de datos de esa fuente, y de ella resultan dos caminos: los registros que cumplen el contrato continúan hacia la capa Silver, y los que no lo cumplen se desvían a una tabla de cuarentena, acompañados de la regla que incumplieron y de la fuente documental que la sustenta. Ningún registro se descarta en silencio y ningún registro no conforme alcanza a los consumidores analíticos.

Las reglas del contrato no se infieren de los datos. Las propone un modelo de lenguaje a partir del contexto base de la fuente, esto es, de su documentación instrumental y del esquema de la tabla, y atraviesan dos filtros antes de ejecutarse: el contraste con los datos reales, que puede refutarlas, y la revisión del responsable de gobierno de datos, que decide su aceptación. Las reglas no se limitan a una columna, sino que expresan relaciones entre varias variables que solo el contexto de la fuente permite formular. El contrato, por último, no es un artefacto estático: evoluciona en un ciclo continuo en el que los patrones observados en la cuarentena y en las métricas de operación originan nuevas propuestas, y en el que el responsable de gobierno puede agregar o retirar reglas en cada versión.

PRINCIPIOS DE DISEÑO

El primero de los cinco principios de este diseño es la anticipación: la validación ocurre en el punto más temprano en que los datos pueden juzgarse contra las expectativas de sus consumidores, la frontera Bronze–Silver, conforme al paradigma shift-left. El segundo es que la documentación propone y los datos refutan: las reglas se derivan del contexto de la fuente y no de los datos observados, pero ninguna se acepta sin contrastarla con ellos. El tercero es la procedencia obligatoria: toda regla ejecutable declara la cita textual que la sustenta, el resultado de su contraste y la decisión humana que la aceptó, y nada se ejecuta sin esa declaración. El cuarto es la delegación de la ejecución: la compilación y la aplicación de las reglas se confían al motor nativo de DQX, de modo que el artefacto concentra su aporte en la especificación. El quinto es el gobierno humano: el modelo de lenguaje propone y el responsable de gobierno de datos decide.

Cuatro de esos cinco principios son derivaciones del marco. El segundo no: salió del error propio que el apartado 5.1.5 relata, la instancia B8, que citaba el documento, pasó la compuerta de procedencia y el censo refutó en 615 registros oficiales sin que ninguno fuera erróneo; semanas más tarde la candidata K15 repitió el patrón con el 96,4 % de la muestra. De esos dos episodios sale el principio que gobierna el artefacto entero (la documentación propone y los datos refutan) y, con él, la decisión de que el censo no fuera un informe sino una compuerta: lo que distingue a las dos versiones de B8 no es su procedencia, que es la misma, sino lo que los datos dicen de cada una.

ARQUITECTURA

La arquitectura se describe con los dos primeros niveles del modelo C4: el contexto, que sitúa el sistema frente a las personas y los sistemas con los que interactúa, y los contenedores, que muestran sus piezas desplegables y el recorrido de una carga.

Contexto

Cinco actores rodean al sistema. El productor de la fuente entrega los datos y su documentación instrumental, que en el caso de estudio principal es el documento de metadatos del Departamento Administrativo Nacional de Estadística. El servicio de modelos de lenguaje recibe esa documentación y el esquema de la tabla, y devuelve reglas propuestas con sus citas. El responsable de gobierno de datos revisa esas propuestas y las versiones del contrato. Apache Airflow orquesta cada carga. Los consumidores analíticos reciben únicamente los datos conformes, en la capa Silver.



Figura 9. Contexto del sistema (nivel 1 del modelo C4).



Fuente: elaboración propia.

Cinco actores alrededor de un solo sistema, y una sola interfaz que cruza la frontera: el contrato. El productor entrega datos y documentación; el modelo de lenguaje propone reglas con cita; el gobierno de datos acepta o rechaza y revisa la cuarentena; Airflow dispara la validación de cada carga; y los consumidores reciben únicamente lo conforme. Lo que el diagrama deja fuera a propósito es quién decide, que el capítulo 7 declara como límite.



Contenedores y recorrido de una carga

Todos los contenedores de datos residen en Databricks y se registran en Unity Catalog. Por cada fuente existen tres tablas: la tabla Bronze, que recibe los datos tal como llegan; la tabla Silver, que recibe las filas conformes; y la tabla de cuarentena, que recibe las no conformes. Un DAG de Airflow por fuente detecta la llegada de una carga y dispara el artefacto de validación, que opera en cuatro pasos. Primero valida el contrato vigente contra el esquema oficial de ODCS y contra el perfil de procedencia, y detiene la carga si el contrato no es válido. Luego DQX compila el contrato a verificaciones ejecutables. Después dcgov las enriquece con la procedencia de cada regla. Por último, DQX aplica las verificaciones a la tabla Bronze y separa las filas en los dos caminos. Los resultados de cada ejecución se registran en tablas de métricas que alimentan un tablero de observabilidad.

Una regla de diseño atraviesa todos los contenedores: las tablas se leen y se escriben por su nombre en el catálogo, nunca por la ruta de sus archivos. Unity Catalog registra de forma automática el linaje de las consultas ejecutadas en Databricks hasta el nivel de columna, pero no captura el linaje de columnas cuando la fuente o el destino se referencian por ruta (Databricks, 2026d). Respetar esa regla es lo que permite que el linaje de Bronze a Silver y de Bronze a cuarentena quede registrado sin instrumentación adicional.



Figura 10. Contenedores del sistema y recorrido de una carga (nivel 2 del modelo C4).



Fuente: elaboración propia.

Los siete contenedores en el orden en que una carga los recorre: orquestación, autoría del contrato (contexto, propuesta, censo y revisión), el contrato versionado, la validación en la frontera que DQX ejecuta, los dos destinos de cada fila (Silver o cuarentena con su regla y su localizador), la observabilidad y el catálogo. La regla de diseño que atraviesa el recorrido es que la procedencia no se pierde en ningún paso.



COMPONENTES

El contrato de datos

El contrato es un documento ODCS v3.1.0 en YAML al que se exige un perfil de procedencia. El perfil no agrega campos al estándar: cada regla ejecutable declara, en campos que ODCS ya prevé, un identificador estable, la regla en lenguaje natural, la cita textual del documento fuente, las variables que la sustentan, el resultado del contraste con los datos reales, la decisión de revisión y su autoría. La raíz del contrato fija, además, la versión exacta del documento citado mediante su resumen criptográfico. La validación opera en dos capas: una estructural, con el esquema oficial de ODCS y el del perfil, y una semántica, que verifica los localizadores contra el documento, la coherencia aritmética del contraste y la condición de que ninguna regla se acepte con un contraste que la devuelva a revisión. Se verificó que el generador nativo de DQX 0.16 compila un contrato de este lenguaje sin pérdida de sus reglas; como el generador no propaga la procedencia, el artefacto la reincorpora a los metadatos de cada verificación antes de aplicarla, de modo que toda fila marcada remite a su regla y a su fuente documental.

La decisión de que el lenguaje fuera un estándar abierto más un perfil, y no un dialecto propio, tuvo tres caminos sobre la mesa. Un lenguaje propio en YAML daba libertad total de diseño, pero obligaba a escribir el compilador que ya había retirado del alcance y dejaba el contrato fuera de un ecosistema con herramientas. Declarar la procedencia en campos nuevos de primer nivel dentro de la regla era el camino más legible, y lo cerró el propio estándar: su esquema rechaza campos desconocidos, de modo que habría sido una bifurcación de hecho. Guardar la procedencia en un archivo aparte, enlazado al contrato, resolvía el problema técnico y contradecía la tesis de este trabajo, que es justamente que la regla y su justificación no deben separarse. Lo que queda es un perfil que no añade un solo campo al estándar.

La superficie de autoría

La superficie de autoría produce las reglas del contrato en un recorrido de cuatro pasos, y la tesis sostiene que ninguno de ellos es prescindible. El primero entrega al proponente el contexto base de la fuente, esto es, una presentación canónica de su documento de metadatos y el esquema de la tabla, y nada más: ni la taxonomía, ni el registro de verdad-terreno, ni el corpus corrompido. La independencia del contrato evaluado no descansa entonces en una instrucción al modelo, que este podría desatender, sino en lo que el artefacto le entrega, y de ello queda constancia mediante el resumen criptográfico del texto exacto que recibió en cada corrida.

El segundo paso es la escritura de las propuestas. El modelo de lenguaje recibe la tarea de proponer reglas que relacionen variables y, por cada una, el identificador de la variable en el documento y la frase textual que la sustenta. Un filtro de forma descarta, con su motivo, la propuesta que no cita el documento, la que invoca identificadores o columnas inexistentes, la que declara una dimensión ajena al estándar y la que no se expresa como una condición ejecutable sobre la fila. El filtro descarta y no enmienda: corregir allí la salida del modelo trasladaría al contrato el criterio de quien programó el framework, que es precisamente lo que el experimento no puede admitir.

El tercer paso es el censo, que constituye la compuerta del proceso. Cada propuesta se ejecuta sobre el corpus limpio y se mide qué proporción de los registros evaluables ya la viola antes de inyectar fallo alguno. El cómputo distingue tres valores (un registro cumple la expresión si es verdadera, la incumple si es falsa y no es evaluable si es nula); DQX no marca la fila cuando la expresión da nulo, y dcgov cuenta esas filas aparte en la ejecución con el mismo criterio que en el censo. Una tasa superior al umbral no demuestra que los datos estén mal: la experiencia del apartado 5.1.5 indica que suele señalar una regla mal formulada, y por eso la propuesta regresa a revisión en lugar de ser rechazada.

El cuarto paso es la decisión humana. El responsable de gobierno de datos revisa cada propuesta con la evidencia del censo a la vista y la acepta o la rechaza, y esa decisión, con su autor, su fecha y su justificación, se inscribe en el contrato junto a la regla y no en un registro aparte. Ninguna regla se acepta con un censo que la devuelva a revisión, condición que el validador del contrato verifica de manera independiente. Las propuestas rechazadas no desaparecen: quedan en el acta de la corrida, fuera del contrato y dentro del expediente, porque el contrato muestra las reglas que sobrevivieron pero no el trabajo del filtro, que es la otra mitad del argumento.

La diferencia entre la cuarta y la quinta línea base queda así delimitada con precisión. Ambas emplean el mismo modelo de lenguaje y el mismo documento, y comparten palabra por palabra el enunciado del problema, extremo que una prueba automática verifica en cada integración. Lo que la cuarta línea añade es la exigencia de procedencia, el recorrido que acaba de describirse y la pasada de pares; 5.1.7 declara las dos diferencias que el experimento no separa del proceso.

Validación y enrutamiento

La validación aplica las verificaciones compiladas sobre la carga en la capa Bronze y separa las filas según la criticidad de las reglas que incumplen. Una fila que incumple al menos una regla de criticidad error se desvía a la cuarentena; una fila que solo incumple reglas de criticidad advertencia continúa hacia la capa Silver, pero su incumplimiento queda registrado en las métricas. La criticidad es, por tanto, la decisión de gobierno que determina qué incumplimientos detienen un dato y cuáles solo se observan.

Cuarentena por fuente

Cada fuente dispone de su propia tabla de cuarentena, que conserva las columnas originales de la fila y añade, por cada incumplimiento, la regla, las columnas involucradas, el identificador de la regla en el contrato, sus localizadores documentales, la versión del contrato y el identificador de la ejecución. Separar la cuarentena por fuente preserva el esquema de cada una, facilita que su responsable la revise y permite gobernar el acceso a ella con los mismos permisos que la tabla de origen. Las filas en cuarentena no se eliminan ni se corrigen de forma automática: su remediación es una decisión humana, y su reingreso a la capa Silver ocurre por reproceso una vez corregida la causa.

Observabilidad

Cada ejecución registra métricas de resumen, como las filas de entrada, las conformes y las desviadas, y el detalle de incumplimientos por regla, siempre asociados a la versión del contrato que los produjo. Un tablero en Databricks SQL expone la tasa de cuarentena por fuente y por regla, las reglas que más se incumplen y su evolución entre versiones del contrato. La versión del contrato es la dimensión central del tablero, porque permite distinguir un cambio en los datos de un cambio en las reglas, y es la fuente de la retroalimentación que alimenta el ciclo de vida descrito más adelante.

Integración con Unity Catalog

El contrato se refleja en el catálogo en tres niveles. En las tablas Silver y de cuarentena, las propiedades de tabla registran el identificador del contrato, su versión y su resumen criptográfico, de manera que cualquier consulta sobre el catálogo permite saber bajo qué contrato se produjo cada tabla. El responsable de gobierno figura como propietario, y las columnas que intervienen en reglas del contrato reciben etiquetas que remiten a esas reglas. El linaje, por último, no requiere instrumentación propia: al leer y escribir por nombre de tabla, Unity Catalog registra las relaciones entre Bronze, Silver y cuarentena hasta el nivel de columna, junto con el trabajo que las produjo.

Esa integración está verificada contra un espacio de trabajo real. Después de la corrida del paso de Bronze a Silver en Databricks del 8 de octubre de 2026, una verificación ejecutada el 14 de octubre leyó de vuelta del catálogo lo que la carga dejó escrito: las cuatro propiedades de dcgov en las tablas Silver y de cuarentena, con el identificador, la versión 1.0.0 y la huella del contrato aplicado; la etiqueta de reglas en las 39 columnas que el contrato gobierna, sin una de más ni una de menos; y el linaje de Bronze a Silver y a la cuarentena, por tabla y en cada una de esas 39 columnas. El linaje se leyó de la interfaz de linaje del espacio de trabajo, porque la cuenta que ejecutó la verificación no tiene permiso sobre las tablas de sistema, y el informe de la verificación declara de qué fuente salió cada comprobación. El cuaderno es notebooks/verificar_catalogo.py y su resultado se versiona en docs/resultados/catalogo_uc/verificacion.json.

Orquestación con Apache Airflow

Cada fuente cuenta con un DAG de Airflow que encadena cuatro tareas: la detección de una carga nueva en la capa Bronze; la validación del contrato vigente, que detiene el DAG si el contrato no es válido; la ejecución en Databricks del trabajo que compila, enriquece, aplica y escribe en Silver y en cuarentena; y la publicación de métricas, que emite una alerta cuando la tasa de cuarentena supera el umbral que el responsable de gobierno haya fijado para esa fuente. La versión del contrato queda fijada al inicio de cada ejecución, de modo que una carga nunca se valida con dos versiones distintas.

El grafo se ejecuta de punta a punta en integración continua con Airflow 2.10.5 y el espacio de trabajo de Databricks simulado: las cuatro tareas en su orden, un contrato inválido que detiene el grafo sin lanzar el trabajo, la versión y la huella del contrato que llegan al trabajo, la ausencia de carga nueva y la alerta sobre el umbral. Esa prueba encontró un defecto que ninguna ejecución local podía ver: la validación del contrato lo abría por su ruta en el volumen, que no existe en la máquina donde corre Airflow, de modo que el grafo habría fallado siempre en su segundo paso; ahora el contrato se descarga a través del SDK de Databricks y su huella se calcula sobre los mismos bytes que se validan. Lo que la prueba no cubre es un despliegue de Airflow conectado al espacio de trabajo, porque el trabajo de Databricks se simula.

CICLO DE VIDA DEL CONTRATO

El contrato evoluciona en un ciclo de seis pasos. El modelo de lenguaje propone reglas a partir del contexto base; el contraste con los datos reales sostiene o refuta cada propuesta, y una propuesta refutada se reformula; el responsable de gobierno acepta o rechaza las propuestas y puede, además, agregar reglas propias o retirar reglas vigentes; el contrato se publica con una versión nueva; la versión publicada opera en cada carga; y los patrones que se acumulan en la cuarentena y en las métricas originan nuevas propuestas o señalan reglas por retirar o ajustar. Las reglas que agrega el responsable de gobierno atraviesan el mismo contraste que las propuestas por el modelo y quedan registradas con autoría manual.

Hace falta acotar qué significa aquí observabilidad activa, porque el término admite una lectura más amplia que la que este trabajo sostiene. Los métodos de detección de derivas que el marco conceptual expone (las pruebas de distancia entre distribuciones y los índices de estabilidad) no se implementan ni se miden en este trabajo: se exponen porque delimitan lo que la observabilidad estadística puede ver, que es precisamente lo complementario de lo que el artefacto detecta. Lo que el artefacto observa es el comportamiento del contrato sobre cada carga: la tasa de cuarentena por fuente y por versión del contrato, el incumplimiento por regla con su localizador documental, la cola de remediación pendiente y el efecto de cambiar la versión del contrato. La detección de derivas de distribución, de frescura y de volumen queda fuera del alcance, y la plataforma objetivo la ofrece de forma nativa.

De los seis pasos de este ciclo, cuatro están implementados y verificados en integración continua: la propuesta, el censo, la revisión y la publicación versionada. El quinto, la operación de la versión publicada en cada carga, está implementado, probado sobre Spark y DQX reales y ejecutado en un espacio de trabajo de Databricks, con su reflejo en Unity Catalog verificado (6.4.6). El sexto, la realimentación desde la cuarentena y las métricas hacia nuevas propuestas, está diseñado y no construido: las vistas del tablero existen para responder si una versión nueva detectó más o solo molestó más, y esa pregunta todavía no se ha respondido. El ciclo se presenta aquí como diseño, no como resultado.

Las versiones siguen el versionado semántico: la versión menor aumenta al agregar una regla, la mayor al retirar una regla o modificar su significado, y la de parche al corregir metadatos sin efecto sobre la ejecución. Cada versión se valida de forma automática en la integración continua antes de publicarse. El aprendizaje del sistema reside en este ciclo y no en un ajuste automático de las reglas: ninguna regla cambia sin pasar por el contraste con los datos y por la decisión humana.



Figura 11. Ciclo de vida del contrato de datos.



Fuente: elaboración propia.

El contrato como objeto con ciclo de vida y no como fichero: propuesta, censo, decisión, publicación con versión y huella, operación en cada carga y retroalimentación. Las dos flechas de vuelta son las que importan: una regla refutada por el censo se reformula, y lo que la cuarentena y las métricas enseñan vuelve como propuesta nueva o como regla a retirar.



MODO OPERATIVO Y PROTOCOLO DE EVALUACIÓN

Los mismos componentes sirven a dos usos que deben distinguirse. En el modo operativo, que corresponde al uso del framework en una organización, el responsable de gobierno ejerce todas las facultades descritas: acepta, rechaza, agrega, retira y ajusta reglas. En el protocolo de evaluación descrito en el apartado 5.1.6, en cambio, la revisión se restringe a aceptar o rechazar cada propuesta sin modificarla ni agregar otras, porque el revisor es también el autor de la taxonomía contra la que se mide el contrato, y cualquier intervención adicional podría trasladar al contrato el conocimiento de la verdad-terreno. El contrato evaluado en el experimento es, por tanto, el que produce la superficie de autoría bajo esa restricción, y no un contrato ajustado por su autor.

A la fecha de esta versión del informe se encuentran implementados el lenguaje de contratos con su validación, verificado frente al generador nativo de DQX en su versión 0.16 mediante una prueba que regenera la compilación en cada integración; la superficie de autoría descrita en el apartado 6.4.2, con su compuerta de forma, su censo y su registro de revisión, que desde la tercera iteración del experimento recibe dos documentos del productor con localizadores propios; el enrutamiento por criticidad hacia la capa Silver y hacia la cuarentena de cada fuente, ejecutado de extremo a extremo sobre Spark con reglas aplicadas por DQX y verificado contra el registro de corrupciones; las métricas de cada ejecución y su detalle por regla; el reflejo del contrato en las propiedades y las etiquetas del catálogo; el grafo de orquestación en Apache Airflow; el tablero de observabilidad sobre las tablas de métricas, con sus siete vistas; el instrumento de evaluación; y la medición de las cinco líneas base sobre los dos casos de estudio.

Figuras del proceso de autoría y de la operación

Las figuras que siguen documentan el artefacto en ejecución y no en descripción: la superficie de autoría sobre la corrida de demostración y una ejecución real del paso de Bronze a Silver sobre cincuenta mil registros. Las Figuras 12 a 17 corresponden a la superficie de autoría (la 14 es la del caso que dio forma al artefacto) y las Figuras 18 a 23 a una ejecución del paso de Bronze a Silver, cuya verificación contra el registro de corrupciones recoge la Figura 21.

Figura 12. Embudo del proceso de autoría, etapa por etapa.



Fuente: elaboración propia a partir de la corrida del experimento.

Las cuatro etapas del proceso sobre la corrida de demostración, con dos propuestas sobre la muestra de demostración: la compuerta de forma descarta lo que no tiene procedencia verificable o no compila, el censo devuelve lo que los datos refutan y la revisión acepta el resto. Cada etapa descarta y ninguna corrige. Las cifras de la corrida real están en el capítulo 7.

Figura 13. Censo: violaciones nativas de cada propuesta frente al umbral.



Fuente: elaboración propia a partir de la corrida del experimento.

Cada propuesta de la demostración con su tasa de violaciones nativas sobre el corpus limpio frente al umbral del 1 %. La que lo supera no entra al contrato: una regla que ya falla en demasiados registros describe mal el dominio, y es la misma situación de la regla n_emb ≥ n_hijosv en la corrida real.

Figura 14. El caso que dio forma al artefacto: regla original y reformulada.



Fuente: elaboración propia a partir de la corrida del experimento.

La regla tal como la escribió el proponente la violan 116 registros oficiales de la muestra de demostración, ninguno corrompido; la reformulada con la multiplicidad del parto, ninguno. Las dos citan el documento y las dos son plausibles: la diferencia la vieron los datos y no la cita.

Figura 15. Familias de propuesta inadmisible que rechaza la compuerta de forma.



Fuente: elaboración propia a partir de la corrida del experimento.

Las ocho familias de propuesta inadmisible que la compuerta rechaza antes de ejecutar nada, con los casos del banco adversario que las prueban: expresión no admisible, procedencia falsa, ausente o incompleta, regla mal formada o no ejecutable, y alcance oculto o inválido.

Figura 16. Banco adversario de la compuerta, caso por caso.



Fuente: elaboración propia a partir de la corrida del experimento.

Los dieciséis casos del banco adversario, dos admisibles y catorce que deben rechazarse, con el motivo exacto que la compuerta devolvió. El banco existe para que la compuerta se pruebe contra propuestas construidas para engañarla, y no solo contra las que el modelo produce.

Figura 17. Cola de revisión que recibe el responsable de gobierno de datos.



Fuente: elaboración propia a partir de la corrida del experimento.

Lo que recibe el responsable de gobierno de datos en la demostración: cada propuesta con sus localizadores, sus violaciones y su tasa, y el veredicto del censo al lado, para decidir con la cifra a la vista y no con la cita sola.

Figura 18. Métricas de una ejecución del paso de Bronze a Silver.



Fuente: elaboración propia a partir de la corrida del experimento.

Una ejecución real del paso de Bronze a Silver con el contrato de ejemplo: de 50.000 filas que entraron por Bronze, 49.485 siguieron a Silver y 515 fueron a la cuarentena de la fuente, cada una con su regla. Nada se descarta en silencio.

Figura 19. Reparto de la carga entre la capa Silver y la cuarentena.



Fuente: elaboración propia a partir de la corrida del experimento.

Los dos caminos de la carga: la criticidad de la regla decide si una fila se desvía o pasa con advertencia. Las filas sobre las que una regla no decide nada, porque la expresión da nulo, pasan a Silver y se cuentan aparte.

Figura 20. Incumplimientos por regla, con el localizador de su documento.



Fuente: elaboración propia a partir de la corrida del experimento.

Los incumplimientos de cada una de las tres reglas del contrato de ejemplo, con los localizadores del documento que las sustentan en la misma fila que el conteo. Es la consulta que alimenta el tablero y la que convierte un pico en un párrafo al que ir.

Figura 21. Verificación del enrutamiento contra el registro de corrupciones.



Fuente: elaboración propia a partir de la corrida del experimento.

El enrutamiento verificado contra el registro de verdad-terreno: 555 incumplimientos anotados y 555 en la cuarentena (515 filas, 40 de ellas con dos incumplimientos), con cero no detectados y cero desviados sin estar anotados. Una fila desviada que no esté anotada sería un falso positivo del motor, no de la regla.

Figura 22. Lo que una fila desviada a cuarentena lleva consigo.



Fuente: elaboración propia a partir de la corrida del experimento.

Lo que lleva consigo una fila desviada: la regla incumplida, sus columnas, sus localizadores en el documento y el mensaje del motor. La procedencia viaja en los metadatos que DQX propaga a cada fila marcada, y quien recibe la fila puede ir al párrafo que explica por qué sin salir de la tabla.

Figura 23. Columnas del esquema de la fuente que gobierna el contrato.



Fuente: elaboración propia a partir de la corrida del experimento.

El contrato de ejemplo gobierna siete de las treinta y nueve columnas del esquema. Una columna sin regla no es un error, pero el catálogo la etiqueta igual, para que la ausencia sea visible y deliberada y no un olvido.

Ese inventario pasó por seis rondas de revisión crítica, y vale la pena decir qué dejaron. En la primera, dos revisores con encargos separados (plataforma y metodología) encontraron trece hallazgos bloqueantes o mayores en la capa de operación, que cerré con dieciséis pruebas nuevas. El revisor de plataforma sostuvo que esa capa nunca había corrido contra Unity Catalog y tenía razón: cinco de los defectos eran precisamente los que una corrida local no podía encontrar, entre ellos que la capa Silver se escribía con sobrescritura (la segunda carga borraba la primera) y que una conversión de tipo sin su variante tolerante aborta la carga completa bajo el modo estricto de Spark 4. La segunda ronda, encargada de verificar esas correcciones y no de volver a revisar el trabajo, dejó nueve cerradas, seis parciales y una sin cerrar, y encontró seis defectos nuevos introducidos por las propias correcciones: el más grave es que la fusión idempotente añadida para no duplicar llevaba en su condición un identificador derivado del reloj, de modo que no emparejaba nunca y se comportaba exactamente como la escritura aditiva que venía a corregir. La tercera sumó la lectura de un jurado académico, la de un profesional de calidad de datos al día con el estado de la plataforma y la de un revisor de autoría del texto. La cuarta verificó las correcciones de la tercera y encontró ocho defectos nuevos introducidos por ellas: el más repetido es el de corregir insertando el párrafo nuevo detrás del original en vez de sustituirlo, de modo que dos apartados decían lo mismo dos veces en dos voces. La quinta encontró el peor defecto de todo el documento, y no estaba en el código: la referencia del trabajo más próximo al mío llevaba una lista de autores que no era la suya, con iniciales y orden inventados. La verifiqué contra el repositorio del artículo y estaba mal. En un trabajo cuya tesis es que una cita bien formada pero falsa invalida el proceso que la produjo, ese era el defecto que no podía quedar. La sexta aprobó el documento y dejó un último hallazgo de la misma especie: al unificar la lista de referencias apareció una segunda cita mal copiada, la del único trabajo arbitrado sobre contratos de datos que el informe invoca, con el apellido del primer autor equivocado, dos coautores que no son los suyos y un marcador de pendiente en el lugar del identificador digital, que es justamente lo que la dejó pasar. De ahí salió la verificación automática de la bibliografía que el repositorio ejecuta hoy sobre el informe construido: toda cita con entrada, toda entrada citada, una sola secuencia alfabética y ningún pendiente abierto. La compuerta que el artefacto aplica a las reglas, aplicada al documento que la propone.

De esas rondas sale además una observación de método que acepto sin reservas y que fija el límite de este apartado: mientras no exista una corrida del cuaderno contra el espacio de trabajo con su resultado publicado, ninguna afirmación sobre la capa de operación debe presentarse como verificada contra Unity Catalog. Esa corrida existe desde el 8 de octubre de 2026 y la verificación del reflejo en el catálogo desde el 14 de octubre, y lo que este documento presenta como verificado contra Unity Catalog es exactamente lo que esa verificación leyó (6.4.6).



RESULTADOS



DESARROLLO DE LA METODOLOGÍA

Los resultados se organizan siguiendo las fases de la metodología expuestas en el capítulo 5.

Fases 1–2. Identificación del problema y definición de objetivos

Las fases de identificación del problema y definición de objetivos se cumplieron con tres productos. El primero es la caracterización del problema, sustentada en evidencia de la industria sobre el costo y la lentitud de la detección de fallos de calidad y en la exploración empírica de los microdatos de EEVV 2023. El segundo es la caracterización del estado del arte del apartado 4.2, que examina ocho líneas de trabajo y concluye que la especificación de reglas que relacionen variables, con procedencia documental y contraste empírico, no está resuelta por la literatura ni por las herramientas disponibles. El tercero es la taxonomía de fallos del apartado 4.1.9, que organiza las reglas por la procedencia de su expectativa y por el número de campos que involucran, y de la que se deriva una predicción falsable sobre el alcance de cada mecanismo de detección. A partir de ellos se fijaron los objetivos y las variables dependientes de la evaluación: la cobertura de detección, la tasa de falsos positivos y el esfuerzo de especificación.

Fase 3. Diseño y desarrollo

La construcción del artefacto alcanzó en esta fase sus tres componentes principales. El primero es el lenguaje de contratos, un documento conforme al Open Data Contract Standard en su versión 3.1.0 al que se exige un perfil de procedencia, con validación en dos capas y compilación verificada contra el generador nativo de DQX. El segundo es la superficie de autoría, que deriva las reglas de la documentación de la fuente y las somete al contraste con los datos y a la revisión humana antes de admitirlas en el contrato. El tercero es la operación, que aplica el contrato en la frontera entre las capas Bronze y Silver, desvía a la cuarentena de cada fuente los registros no conformes junto con la regla que incumplieron y su procedencia documental, registra las métricas de cada ejecución y refleja el contrato en el catálogo. Sobre esa base se sostiene el instrumento de evaluación descrito en el apartado 5.1, con su arnés de inyección de once estrategias, su oráculo, el censo de violaciones nativas y el bloque de casos legítimos de control. La taxonomía facetada del apartado 4.1.9 comprende quince formas y treinta y seis instancias, de las cuales treinta y dos cuentan con procedencia documental rastreable, sobre el recorrido completo de las treinta y nueve variables del fichero. Desde la tercera iteración del experimento el proceso recibe dos documentos del productor, el DDI y el manual de usuario del módulo de nacimientos del RUAF-ND, los dos versionados con su huella y con localizadores propios, y cada cita de una regla se coteja contra el documento de su localizador. El segundo caso de estudio instancia la misma taxonomía sobre las defunciones no fetales del mismo año: cuarenta y tres instancias en doce formas, once de las quince del primer caso y una nueva, sobre las cincuenta y nueve variables del fichero y con el certificado de defunción del mismo manual como segundo documento. El tablero de observabilidad está construido y se describe en el apartado 6.4.5.

Fases 4–5. Demostración y evaluación

La medición sobre el caso de EEVV Nacimientos 2023 se realizó sobre 50.001 registros, con 3.100 registros corrompidos en treinta y una instancias y 2.739 casos de control en doce familias, sobre un ledger (suma 4ee089ab…565a) distinto del que el preregistro fijó (09c89895), porque entre esa primera corrida y la que aquí se reporta cambiaron la preparación del corpus y la taxonomía, y el ledger sale de ellas; el perfilador, que es determinista, reprodujo sobre el nuevo ledger, instancia por instancia, sus cifras de la corrida anterior, y esa coincidencia, junto con el plan de inyección versionado, es la evidencia de que los dos ledgers inyectan lo mismo en las instancias medidas; la generación asistida coincidió solo en la configuración con tope de 1.000 tokens que después se descartó, y se publica con el tope nuevo. El veredicto del preregistro registra la sustitución.

El perfilador de DQX (L1) cubrió 11 de las 31 instancias, con un recall de 0,355, una precisión de 0,564 y falsos positivos en el 0,92 % de los registros limpios, sin señalar ningún caso de control. La generación asistida por un modelo de lenguaje a partir de estadísticas (L2) cubrió 4 instancias con recall de 0,129, precisión de 0,990 y 404 detecciones, medida con el mismo tope de salida del modelo que L5. El contrato de metadatos estructurales del DDI (L3), rehecho por la Enmienda 1 del preregistro porque su versión anterior compilaba cero reglas y su cero sobre treinta y una instancias no era un resultado sino la ausencia de reglas que evaluar, compila noventa y cuatro reglas y cubrió 16 instancias con recall de 0,516 y precisión de 1,0: todas las de dominio y de obligatoriedad de un solo campo que el DDI declara, y ninguna de las doce que relacionan dos o más campos, que es lo que la predicción P8 exigía. Ninguna de las tres líneas cubrió una instancia que relacione dos o más campos, resultado coherente con la predicción P1 de la taxonomía. Las instancias que alcanzó L1 corresponden a valores ausentes o fuera del dominio observado, y sus falsos positivos provienen íntegramente de dos reglas de obligatoriedad que el perfilador generó sobre variables con vacíos legítimos.

Las cifras de precisión y de falsos positivos de la tabla comparativa son cotas y no estimaciones: la precisión es una cota inferior y la tasa de falsos positivos una cota superior, porque las dos se calculan del mismo conjunto de detecciones contando como inválida toda detección que la verdad-terreno no anota, y entre ellas van tanto los falsos positivos auténticos como las detecciones que aciertan un fallo real no inyectado y las que señalan el registro correcto por la columna equivocada. Separar los tres casos exige adjudicar cada detección contra la documentación de la fuente, y eso se hizo sobre las fichas muestreadas de la tercera iteración, en su corrida cortada (115 detecciones de L1, 1 de L2, 31 de L4 y 150 de L5) con el protocolo de adjudicación que este apartado describe: dos adjudicadores automáticos independientes, agentes de modelo de lenguaje y no personas (la declaración de uso de herramientas de inteligencia artificial, al principio de este documento, dice cuáles y con qué encargo), con el DDI, el manual, las reglas de cada corrida y un evaluador que ejecuta las reglas candidatas sobre cada fila, juzgaron las fichas en blanco sin ver el uno los veredictos del otro, coincidieron en 283 de 297 casos (en L1, L2 y L4 en todos; en L5 kappa de 0,671), y el autor resolvió los 14 desacuerdos, todos del mismo tipo y todos sobre reglas de L5, a favor de la lectura más estricta del manual, es decir, en contra de la línea comparadora; con la lectura contraria, que cuenta los 14 como violaciones nativas, la precisión ajustada de L5 sería 0,603 (0,574 a 0,639) y su intervalo seguiría sin tocar el de L4. La adjudicación humana externa, por un lector ajeno al trabajo, está pendiente. La Figura 36 trae el resultado. La precisión de L4 pasa de 0,776 a 1,000 (IC 95 % de 0,975 a 1,000): treinta de las 31 detecciones inválidas muestreadas son la columna gemela de una regla de dos columnas que acertó el fallo inyectado, y el criterio por celda las contó como error porque el ledger anota la otra columna; la restante es un fallo real del fichero oficial que nadie inyectó (tiempo de gestación sin información en un parto institucional, que el manual exige); no hay en la muestra ningún falso positivo auténtico de L4, y conviene decir cuánto vale esa frase: de las 857 detecciones inválidas de L4, 817 caen en filas que otra instancia corrompió, donde la atribución a la columna gemela es mecánica y se puede verificar por programa sin juicio alguno; las 40 restantes, sobre 20 filas limpias, son el único lugar donde cabría un falso positivo auténtico, y de ellas la muestra adjudicó una. Aun si las 40 fueran falsos positivos, la precisión por fila sería 0,990; adjudicar esas 40 completas queda como trabajo pendiente. La de L5 pasa de 0,501 a 0,556 (0,536 a 0,586): rescata la misma atribución en diecisiete casos y conserva como error lo que es error, las filas del bloque de control y los partos múltiples que sus reglas sobre hijos y embarazos no contemplan. L1 y L2 no se mueven: los nulos que el perfilador señala son el blanco que el DDI declara como categoría, y el sexo indeterminado es una categoría del DDI que el modelo no vio en las estadísticas. La corrección confirma la lectura de la Figura 35 en vez de invertirla, y deja dicho su precio: una precisión ajustada de 1,0 sobre una muestra de 31 no es evidencia de que L4 no se equivoque nunca, sino de que su modo de error, en esta corrida, es atribuir y no inventar.

Las dos líneas que ponen a prueba la contribución propia se midieron en tres iteraciones sobre el mismo ledger, y las tres se reportan. La primera es la medición preinscrita (huella de la entrada del modelo 1cc9e724…8304); la segunda y la tercera son iteraciones declaradas en las Enmiendas 4 y 5 del preregistro, escritas cada una después de leer la anterior y antes de correrla, con sus propias predicciones y su propia huella. En las dos primeras L5 se corrió antes que L4 y en la tercera después, lo que la aceptación mecánica hace irrelevante; en las tres la revisión humana se limitó a aceptar lo que el censo avaló, y el modelo, la temperatura, el ledger, las treinta y una instancias, el bloque de control y la función de evaluación no cambiaron. La Enmienda 5 declara la tercera como última iteración sobre esta fuente.

En la primera iteración el proceso recibió el DDI y una instrucción que decía «expresión SQL» sin fijar motor. De 44 propuestas, la compuerta de forma descartó nueve: siete por conversión de tipo con CAST desnudo, que bajo el modo estricto de Spark aborta la carga ante un valor no convertible, y dos por el operador de expresión regular de PostgreSQL; entre ellas iban las que cubrían los mínimos declarados de n_hijosv y n_emb y dos de las cinco propuestas entre campos. Las 35 restantes pasaron el censo con cero violaciones nativas sobre las 50.001 filas limpias y entraron al contrato. L4 cubrió 15 de 31 instancias con recall de 0,484, precisión de 1,0, 0 % de falsos positivos y 0 % sobre el bloque de control, y una de las doce entre campos (B29, descripción de otro sitio de parto diligenciada cuando el sitio no es «otro»), que ninguna otra línea cubrió. L5, el mismo modelo con el mismo documento y sin el proceso, cubrió 14 con recall de 0,452, precisión de 1,0 y ninguna entre campos; una de sus reglas quedó inaplicable por el mismo CAST desnudo que la compuerta de dcgov rechaza antes de ejecutar. P3, P4, P5 y P6 quedaron corroboradas, P4 por una sola instancia; P7 quedó refutada: el censo no devolvió ninguna propuesta, porque todo lo que el modelo propuso y el documento sostenía lo cumplían los datos oficiales, y la compuerta que ejerció función fue la de forma.

La segunda iteración (Enmienda 4) corrigió lo que tres lecturas independientes del acta, hechas por tres agentes de revisión automatizados con encargos distintos, coincidieron en situar antes del censo: un encabezado de dialecto compartido por L4 y L5 (Spark SQL en modo estricto, TRY_CAST y RLIKE, la convención de valor ausente), una segunda llamada que pide únicamente reglas entre variables cuyas definiciones se restrinjan mutuamente, sin nombrar ninguna, y el descarte de propuestas vacuas o duplicadas. De 71 propuestas en tres llamadas (43 individuales, 26 de pares y 2 reescritas), 56 entraron al contrato, trece de ellas entre campos; la compuerta de forma descartó once (dos por dialecto, frente a nueve en la primera iteración, más sus dos reescrituras que volvieron a caer, cuatro duplicadas, dos con cita que no está en el documento y una sin expresión) y el censo devolvió cuatro propuestas, dos de ellas la regla n_emb ≥ n_hijosv, que falla en el 1,23 % de los registros oficiales por los partos múltiples. Un defecto del instrumento, hallado en la revisión de esta versión y no en la corrida, acota esta iteración y la siguiente por debajo: el proponente de L4 tenía un tope de salida de 8.000 tokens frente a los 16.000 de L5, la respuesta de la llamada individual terminó cortada a media propuesta y nada lo comprobaba, de modo que la propuesta sin expresión que la compuerta descartó era la cortada. L4 se midió con menos propuestas de las que el modelo escribió; el tope se igualó al de L5 y el proponente rechaza ahora una respuesta que el modelo no terminó.

L4 subió a 20 de 31 y a 4 de 12 entre campos (tres con una regla sobre sus propias columnas, B29, B30 y B31, y B8 acreditada por una regla que toca una de sus tres columnas), pero la precisión bajó a 0,559 y los falsos positivos sobre el bloque de control subieron a 6,9 %. La causa está en el acta: dos familias de reglas de dos columnas con violaciones nativas del 0,72 % y del 0,93 % pasaron el censo por debajo del 1 % y, como tocan dos columnas, marcan dos celdas por fila. El presupuesto de falsos positivos del experimento es por celda y el umbral del censo era por fila; con reglas de una columna coinciden y con reglas de dos no. P5 y P6 quedaron refutadas en esta iteración por esa causa, y P7 corroborada.

L5 con el mismo dialecto marcó el 100 % de las filas limpias: escribió patrones con ceros a la izquierda que el encabezado dice expresamente que la tabla no tiene, y sin censo nada lo detuvo. Su cobertura de 18 de 31 y 3 de 12 es un artefacto de marcarlo todo, y la métrica de cobertura sola no lo distingue; por eso toda cifra de cobertura de este capítulo lleva al lado la precisión y los falsos positivos, y la Enmienda 5 fijó el criterio: una línea que marque más del 10 % de las filas limpias es degenerada y su cobertura no cuenta.

La tercera y última iteración (Enmienda 5) hizo dos cambios. El umbral del censo pasó a ser por celda: el 1 % se divide por el número de columnas que la regla declara, de modo que una regla de dos columnas se devuelve al 0,5 %. Y el manual de usuario del módulo de nacimientos del RUAF-ND entró como segundo documento del productor, con sus 41 variables como localizadores propios, para L4 y para L5 por igual, porque es documento y no proceso. La reescritura de descartes de la Enmienda 4 se retiró porque no aportó ninguna regla. De 66 propuestas en dos llamadas (huella del conjunto 96b04e4d…0489), 55 entraron al contrato, veinte de ellas entre campos, y veinte reglas aceptadas citan el manual; la compuerta de forma descartó cuatro (dos duplicadas, una con cita que no está en el documento y una cortada por el mismo tope de 8.000 tokens de la iteración anterior, que falló al ejecutarse incompleta). El censo devolvió siete, entre ellas la familia n_hijosv × fecha_nacm que costó la precisión en la iteración anterior, ahora por encima del 0,5 % por celda (la otra, profesión × tipo de formulario, no fue propuesta esta vez), la regla n_emb ≥ n_hijosv dos veces, una de multiplicidad del parto y dos reglas de prefijo de código municipal con 100 % y 98,6 % de violaciones nativas, las mismas que en la iteración anterior hicieron que L5 marcara todas las filas.

L4 cubrió 24 de 31 instancias con recall de 0,763, precisión de 0,776, falsos positivos en el 0,04 % de las filas limpias y 0,0 % sobre el bloque de control, y seis de las doce entre campos: B3, B26, B30, B31 y B32 con una regla que relaciona sus propias columnas (semanas de gestación frente a su agrupación, régimen de aseguramiento frente a tipo de administradora, fecha del hijo anterior frente a número de hijos, país y departamento de residencia, y fecha del hijo anterior frente a año y mes del parto actual), y B9 acreditada por atribución con una regla de nivel educativo frente a último curso aprobado, que se reporta como cota superior. Sobre las treinta instancias instrumentables, sin A4, la cobertura es 24 de 30 para L4 y 17 de 30 para L5, y 11, 4 y 16 de 30 para las tres primeras. Las siete que L4 no cubre son A4 (duplicado exacto, no instrumentable en esta fuente), B2, B6, B27 y B28 (sin sustento en ningún documento del productor), B8 (la devolvió el censo) y B29, cubierta en las dos iteraciones anteriores: en esta el modelo propuso el par de columnas solo en la dirección inversa (sitio «otro» sin descripción), que no detecta la instancia, y el modelo a temperatura cero no repite las mismas propuestas cuando cambia la entrada.

L5, con los mismos dos documentos y sin el proceso, cubrió 17 de 31 con precisión de 0,501 y una instancia entre campos, B8, precisamente por conservar la regla n_emb ≥ n_hijosv que el censo devuelve: le costó el 1,38 % de las filas limpias y el 7,7 % del bloque de control. Es la tesis del trabajo en una línea: la misma regla, sin censo, acusa casos legítimos raros; con censo, vuelve a quien gobierna.

La corrida corregida de la tercera iteración, hecha el 8 de octubre de 2026 con la misma entrada y la misma huella (307846b4…) y el tope de salida igualado al de L5, es la que decide cómo leer esa cifra. El modelo escribió 101 propuestas en vez de 66; la compuerta de forma descartó 31, y 24 de ellas son una sola familia (nivel educativo frente a último curso aprobado, de la madre y del padre) con citas que no están en el documento, de modo que lo que el tope escondía no eran reglas que el proceso perdiera sino reglas que la compuerta rechaza. El contrato quedó en 62 reglas y midió 21 de 31 instancias, recall de 0,694, precisión de 0,759, 0,07 % de falsos positivos sobre filas limpias y 0,18 % sobre el bloque de control (cinco casos de 2.739), con cuatro instancias entre campos: B3, B30 y B31 se mantienen, B29 se recupera, y B26, B32 y B9 no fueron propuestas esta vez; de las de un solo campo se pierde B21, el dominio de la profesión de quien certifica. Las dos respuestas del modelo a la misma entrada coinciden solo en sus primeros 68 caracteres: a temperatura cero el modelo no es determinista, y la diferencia entre las dos corridas es varianza del modelo y no efecto del tope. Por eso la tercera iteración se reporta como el rango de sus dos corridas, 21 a 24 instancias, 4 a 6 entre campos, recall de 0,69 a 0,76 y precisión de 0,76 a 0,78, y ninguna de las dos como la cifra. En las dos, L4 tiene el recall más alto de las cinco líneas, una precisión por encima del perfilador y del modelo sin proceso, el control por debajo del 1 % y más relaciones entre campos que cualquier otra línea.

El esfuerzo de especificación, en la medida preinscrita: la autoría de L4 tardó 74,8 segundos con 32.635 caracteres de entrada y descartó 9 de 44 propuestas en la primera iteración; 133,5 segundos en tres llamadas (individual, pares y la reescritura que la Enmienda 5 retiró), con 33.495 caracteres en la primera, y 15 descartes de 71 en la segunda; y 151,8 segundos en dos llamadas, con 67.341 caracteres, y 11 descartes de 66 en la tercera (215,7 segundos, 101 propuestas, 31 descartadas por la compuerta y 8 devueltas por el censo en la corrida corregida). L5 tardó 46,3, 73,7 y 76,5 segundos con 31.011, 31.871 y 65.602 caracteres, sin compuerta que descarte nada, y una regla inaplicable en cada una de las dos primeras iteraciones. El proceso cuesta entre una y dos veces el tiempo del modelo sin proceso, y el documento añadido duplica la entrada de los dos. El costo humano no se midió.

Con la tercera iteración y su corrida corregida las cinco predicciones preinscritas sobre L4 quedan corroboradas: P3 (seis y cuatro instancias entre campos), P4 (24 y 21 frente a 17; en la medición preinscrita, 15 frente a 14), P5 (0,776 y 0,759 frente a 0,564 del perfilador), P6 (0,0 % y 0,18 % del control) y P7 (siete y ocho propuestas devueltas). De las dieciocho predicciones del preregistro y la P4 bis, catorce quedan corroboradas y cinco refutadas, y las cinco se reportan con su explicación. P9 (el fichero contiene valores de n_hijosv de 20 o más, que el sistema de captura no admite) se refutó con cero casos en 515.549 registros: el conflicto entre los dos documentos del productor se queda en los documentos y no alcanza al dato. P12 y P17 (L5 no cubre instancias entre campos) se refutaron: en la segunda iteración por una línea que marcaba todas las filas, y en la tercera por B8 con una precisión de 0,5006, seis diezmilésimas por encima del umbral declarado y a costa del 7,7 % del control; las dos enseñan que la cobertura sin la precisión al lado no es una medida. P15 (el umbral por celda no pierde B29, B30 ni B31) se refutó en B29, y no por el umbral sino porque el modelo propuso el par en la dirección que no detecta la instancia, lo que fija que la cifra de L4 es la de un contrato concreto y no la de un proceso convergente. P18 (las seis instancias que ningún documento declara siguen sin cubrirse) se refutó en B26 y B9: la variable 32 del manual define «no asegurado» de un modo del que la regla sobre la administradora se sigue, y el modelo la citó donde el cotejo humano previo no había mirado, de modo que la predicción estaba escrita sobre un cotejo incompleto; y B9 es cota superior. Ninguna de las cinco refuta la hipótesis central; P12 y P17 sí tocan su lectura, porque muestran que la cobertura de L5 depende de cuánto se le permite marcar.

La cobertura entre campos de L4 se reporta también por estrato de procedencia, como la Enmienda 3 exige. De las doce instancias que relacionan campos, una tiene el cruce declarado literalmente por un documento del productor: B30, por la variable 30 del manual, que es la única relación entre campos que el RUAF-ND declara sin ambigüedad; L4 la cubre con una regla entre campos que cita ese localizador. Esa es la cifra inmune a la objeción de circularidad, porque sobre ella el oráculo y el instrumento juzgado no tienen el mismo autor. B26 tiene en la variable 32 del manual la definición de «no asegurado» de la que la relación con la administradora se infiere, y la regla aceptada la cita; es pista del productor y predicado del autor, como B3, B31, B32 y B9, que tienen pista en el DDI, y así deben leerse las cinco.

Figuras de los resultados y de la evaluación

Las figuras que siguen presentan la medición de las cinco líneas sobre el corpus congelado, con las cifras de la tercera iteración para L4 y L5 y la tabla de las tres iteraciones. Las seis últimas documentan el rigor del procedimiento: el veredicto de las dieciocho predicciones registradas antes de medir, el estado de los cuatro objetivos, las pruebas automáticas que sostienen el artefacto, la verificación de la paleta de las figuras, la trazabilidad de los artefactos congelados y el estudio de adopción sobre tres fuentes ajenas. La Figura 25 es la central del capítulo: lo que muestra no es cuánto detecta cada línea sino dónde deja de detectar. Las Figuras 24 a 36 presentan la medición, y las Figuras 37 a 42 documentan el rigor del procedimiento.

Figura 24. El experimento en cuatro cifras.



Fuente: elaboración propia a partir de la corrida del experimento.

El corpus, las instancias medidas, cuántas relacionan campos y cuántas de esas alcanza alguna línea. La última cifra es la del resultado central en la corrida cortada de la tercera iteración: siete de doce, seis por el contrato de dcgov (cinco con una regla sobre sus propias columnas y una por atribución) y una por el modelo sin proceso a costa del bloque de control; en la corrida corregida son cuatro por el contrato.

Figura 25. Cobertura por instancia y línea base, agrupada por las dos facetas.



Fuente: elaboración propia a partir de la corrida del experimento.

Cada fila es una instancia y cada columna una línea; una celda llena es una instancia cubierta. Las tres primeras columnas se vacían exactamente donde empiezan las instancias entre campos; la cuarta no, y la quinta solo en B8, a costa de los casos legítimos. La cuarta columna es la corrida cortada de la tercera iteración (24 de 31); la corregida cubre 21: pierde B21 y tres relaciones (B9, B26 y B32) y gana una (B29).

Figura 26. Cobertura según el artefacto del que debe salir la regla.



Fuente: elaboración propia a partir de la corrida del experimento.

La cobertura de cada línea según el artefacto del que debe salir la regla. Las instancias de la distribución observada las cubren casi todas las líneas; las que exigen la definición en prosa separan a las que leen el documento de las que no.

Figura 27. Cobertura según cuántos campos mira la regla.



Fuente: elaboración propia a partir de la corrida del experimento.

La cobertura según cuántos campos mira la regla. En las de un campo las cinco líneas compiten; en las de varios, tres líneas están en cero y la diferencia entre L4 y L5 es la del proceso.

Figura 28. Cobertura de detección y precisión de cada línea base.



Fuente: elaboración propia a partir de la corrida del experimento.

Cobertura y precisión de cada línea, una debajo de la otra. L3 tiene precisión perfecta y cobertura media; L4 tiene la cobertura más alta con una precisión que la adjudicación sube hasta el techo; L5 paga su cobertura con la mitad de la precisión. L4 es la corrida cortada de la tercera iteración; la corregida da 0,694 de recall y 0,759 de precisión cruda.

Figura 29. Resultados de las líneas base sobre el mismo corpus, con las tres iteraciones de L4 y L5 y la corrida corregida.



Fuente: elaboración propia a partir de la corrida del experimento.

Las cinco líneas con sus cifras, L4 y L5 con sus tres iteraciones y la tercera de L4 con sus dos corridas sobre la misma entrada, cuya diferencia es varianza del modelo. Léase con la precisión y los falsos positivos al lado de la cobertura: la segunda iteración de L5 cubre más que la primera y no vale nada.

Figura 30. Detección de la primera línea base en cada instancia.



Fuente: elaboración propia a partir de la corrida del experimento.

Lo que el perfilador detecta en cada instancia, una por una. Donde llega, llega entero; donde no llega, es cero, y la frontera coincide con la que la taxonomía trazó.

Figura 31. Número de detecciones emitidas por cada línea base.



Fuente: elaboración propia a partir de la corrida del experimento.

El número de detecciones de cada línea. Una cifra alta no es buena por sí sola: la L5 de la segunda iteración emitió trescientas noventa mil y marcó todas las filas limpias.

Figura 32. Instancias que relacionan dos o más campos, una por una.



Fuente: elaboración propia a partir de la corrida del experimento.

Las doce instancias que relacionan dos o más campos, una por una y por línea. Las tres primeras columnas no tienen una sola celda cubierta; L4, en la corrida cortada, cubre seis, de las que B9 está acreditada por atribución y así se reporta en el texto, y en la corregida cuatro; L5 cubre B8 a costa del bloque de control.

Figura 33. La brecha entre instancias de un solo campo y de varios.



Fuente: elaboración propia a partir de la corrida del experimento.

La brecha entre las instancias de un solo campo, cubiertas casi todas por alguna línea, y las que relacionan campos, cubiertas poco más de la mitad y solo por las líneas que leen el documento.

Figura 34. Proporción de cada procedencia que queda cubierta.



Fuente: elaboración propia a partir de la corrida del experimento.

Qué proporción de cada procedencia queda cubierta por alguna línea. Lo que sigue descubierto son el duplicado exacto, que esta fuente no instrumenta, y las relaciones entre campos sin sustento en ningún documento del productor.

Figura 35. Precisión y falsos positivos de cada línea base.



Fuente: elaboración propia a partir de la corrida del experimento.

Precisión y falsos positivos de cada línea, sobre las filas limpias y sobre el bloque de control. Es la figura que impide leer la cobertura sola: L5 compra su única relación entre campos con el 7,7 % del control.

Figura 36. Precisión ajustada por adjudicación, con su intervalo y el acuerdo entre adjudicadores.



Fuente: elaboración propia.

La corrección, hecha por dos adjudicadores automáticos sobre la corrida cortada de la tercera iteración y pendiente de una adjudicación humana externa, sube a L4 hasta el techo y a L5 cinco puntos, y deja a L1 y L2 donde estaban. Treinta de las 31 detecciones inválidas muestreadas de L4 son la columna gemela de una regla de dos columnas que acertó el fallo inyectado, y la restante un fallo real del fichero oficial que nadie inyectó: el criterio por celda las cobra y la adjudicación las devuelve. En L5 lo que se rescata es lo mismo, y lo que no se rescata son los partos múltiples que sus dos reglas sobre hijos y embarazos no contemplan.

Figura 37. Predicciones del preregistro y su veredicto.



Fuente: elaboración propia.

Las dieciocho predicciones y la P4 bis con su veredicto. Las cinco refutadas van con su cifra, y ninguna toca la central: P4 se corroboró en las tres iteraciones.

Figura 38. Estado de los cuatro objetivos específicos.



Fuente: elaboración propia.

Los cuatro objetivos específicos y el artefacto versionado que cierra cada uno. El cuarto, cumplido sobre los dos casos de estudio que compromete, nacimientos y defunciones no fetales de 2023, con un preregistro por caso.

Figura 39. Pruebas automáticas que sostienen el artefacto, por familia de módulos.



Fuente: elaboración propia.

Las pruebas de la suite, agrupadas por familia de módulos; el Anexo C las detalla con su cobertura. Las del paso de Bronze a Silver levantan Spark y aplican DQX de verdad, y son las que sostienen que la operación funciona y no solo que compila.

Figura 40. Verificación de accesibilidad de la paleta de las figuras.



Fuente: elaboración propia.

La paleta de las figuras medida en OKLab contra los umbrales de separación para visión normal y para las tres deficiencias de color comunes. La tercera columna es la paleta que esta verificación retiró.

Figura 41. Artefactos congelados y su huella.



Fuente: elaboración propia.

Los artefactos congelados con su huella: corpus, taxonomía, los dos documentos del productor, el contrato, el preregistro y las decisiones de diseño. Un resultado que no se puede volver a producir no es un resultado.

Figura 42. Estudio de adopción: el proceso sobre tres fuentes ajenas.



Fuente: elaboración propia.

Tres fuentes de dos países y dos sectores, documentadas de tres maneras distintas (descripciones de un portal Socrata, un diccionario en hoja de cálculo, un diccionario en PDF). En las tres el proceso corrió de principio a fin y produjo un contrato válido con reglas entre campos; lo que la compuerta descartó cambia con la fuente y dice más del modelo que del proceso.

Antes de interpretar las cifras hay que reportar los controles. El diseño experimental fija que las instancias A1 a A4 verifican que la herramienta opera, y que una herramienta que no detecte siquiera esos fallos no permite atribuir su desempeño posterior a la procedencia de la expectativa. El perfilador de DQX y la generación asistida por estadísticas cubrieron A1 y A2 y no A3 ni A4; el contrato estructural y el contrato de dcgov cubrieron A1, A2 y A3; el modelo sin el proceso cubrió A2 y A3 y no A1, el nulo en campo obligatorio, lo que condiciona su lectura; y ninguna línea cubrió A4. Por la regla que este mismo trabajo escribió, el control no pasó completo en ninguna línea, y las cifras deben leerse con esa reserva. En el caso de A4 la causa está documentada y es del dominio y no de la herramienta: la fuente no mide entidades repetidas, porque los duplicados exactos presentes en la muestra tienen un promedio de 24,7 campos sin información frente a 3,6 en el conjunto, de modo que en microdatos categóricos sin identificador la coincidencia exacta de dos registros no prueba la repetición de una entidad. A3 requiere rediseño: se inyecta con una estrategia de valor fuera de dominio sobre un corpus normalizado a texto, de modo que no hay tipo que violar, y las tres líneas que la cubren lo hacen con una regla de dominio y no de tipo.

Queda una pregunta distinta de la de si las cifras son correctas: la de si salen de donde dicen salir. Un tercero no podía responderla hasta el 8 de octubre de 2026, porque recomponerlas exige la verdad-terreno de la corrida y esa no se publica entera: dos de sus columnas transcriben celdas del archivo del DANE, que se obtiene bajo registro y no se redistribuye. El resto de sus columnas no vienen de la fuente (el identificador de registro es el índice posicional que asigna este trabajo, y el tipo de fallo, la estrategia y la marca de caso de control pertenecen al plan de inyección), de modo que publicando la verdad-terreno sin esas dos columnas cualquiera recompondría la tabla comparativa a partir de las detecciones archivadas, sin descargar nada y sin pedir permiso a nadie. El mecanismo existe y está probado, compara cifra por cifra con lo publicado y falla si alguna se movió; el paquete se produjo una sola vez en la máquina que tiene los microdatos, el 8 de octubre de 2026, está versionado con su suma (la carpeta de recálculo del repositorio) y recompone las 806 cifras de la tabla publicada y las 162 de la corrida corregida, todas coincidentes. Las cifras del primer caso son verificables por quien no tenga la fuente con una orden, la orden de recálculo; las del segundo caso lo son desde el 15 de octubre de 2026 con el mismo mecanismo y su propia orden, con el paquete exportado para defunciones (1.106 cifras recompuestas y coincidentes: la tabla comparativa y los cinco desgloses por instancia), el bloque de control y el censo por instancia versionados junto a la corrida y la carpeta entera firmada en el manifiesto; la lectura de validez de la versión anterior encontró que el segundo caso no se podía recalcular, y esa fue la corrección.

El experimento mide el proceso sobre dos fuentes del mismo productor, y el objetivo general lo quiere usable sobre cualquiera que tenga documentación. Para separar las dos cosas se corrió la superficie de autoría completa, sin tocar código y sin intervención, sobre tres fuentes públicas que no son EEVV y que cualquiera puede descargar: los contratos electrónicos de SECOP II, publicados por Colombia Compra Eficiente (50.000 filas y 95 columnas, con la descripción de cada campo tomada del portal de datos abiertos), los listados de Bogotá de Inside Airbnb (datos de una empresa privada publicados bajo CC BY 4.0, 19.505 filas y 90 columnas, con su diccionario en una hoja de cálculo) y los viajes en taxi amarillo de enero de 2026 de la comisión de taxis de Nueva York (50.000 filas y 20 columnas, con su diccionario en PDF). Son dos países, dos sectores y tres formas de documentación. Lo que se mide aquí no es cuántos fallos detecta el contrato, porque eso exige una taxonomía y un corpus corrompido por fuente que este trabajo no construyó, sino si el proceso corre de principio a fin y qué produce: propuestas, lo que la compuerta de forma descarta y por qué, lo que el censo devuelve, lo que entra al contrato, cuántas reglas relacionan dos o más columnas y si el contrato valida contra el estándar.

En las tres fuentes el proceso terminó y el contrato validó contra ODCS v3.1.0 y el perfil de procedencia. Sobre SECOP II el modelo propuso 90 reglas, la compuerta descartó 26, el censo devolvió 12 y entraron 52, 22 de ellas entre campos, que gobiernan 46 de las 95 columnas; sobre Inside Airbnb, 98 propuestas, 12 descartadas, 13 devueltas y 73 aceptadas, 20 entre campos, sobre 39 de las 54 columnas que el diccionario documenta (de 90 en el fichero); sobre los taxis de Nueva York, 36 propuestas, 10 descartadas, 12 devueltas y 14 aceptadas, 4 entre campos, sobre 15 de 20 columnas. Lo que la compuerta descartó cambia con la fuente y es un resultado en sí mismo: en SECOP II las 26 propuestas descartadas convertían tipos sin TRY_CAST, que el dialecto prohíbe porque en modo ANSI una conversión fallida detiene la carga entera; en Inside Airbnb las 12 eran repeticiones de una expresión ya propuesta; y en los taxis siete de las diez citaban texto que el diccionario no dice, que es la familia de fallo para la que la compuerta de citas se escribió. Lo que el censo devolvió es igual de instructivo, porque en las tres fuentes devolvió reglas bien citadas que los datos refutan: en los taxis, un dominio de dos códigos de proveedor copiado literalmente del diccionario, que el 98 % de los viajes no cumple porque el texto extraído del PDF perdió los otros dos códigos que el fichero usa; en SECOP II, campos de la sección ambiental que el diccionario declara como Si o No y que vienen vacíos o con otro valor en casi todas las filas; en Inside Airbnb, un identificador que la regla quiso entero de 32 bits y que en el 77 % de las filas no cabe. Son los casos en que la documentación y el dato discrepan, y el proceso los deja en la cola de revisión con su cifra en vez de meterlos al contrato o de perderlos. Cada corrida deja la entrada exacta del modelo con su huella, las respuestas crudas, el acta, la cola de revisión y el contrato en la carpeta del estudio de adopción del repositorio, y los mismos dos ficheros que la preparación produce, la muestra y el documento con un localizador por campo, se pueden cargar en el taller del portal, cuyo contrato pasa la misma compuerta de validación. Lo que este estudio no dice es si esas reglas detectan fallos reales en esas fuentes: eso exige una taxonomía y un corpus corrompido por fuente, y es lo que el segundo caso de estudio hace sobre las defunciones.

El segundo caso de estudio: defunciones no fetales de 2023

El objetivo cuarto compromete dos casos de estudio, y el segundo se eligió para separar lo que es de la fuente de lo que es del dominio antes de cambiar las dos cosas a la vez: los microdatos de defunciones no fetales de 2023 del mismo productor, descritos por el fichero F38 del mismo DDI (cincuenta y nueve variables) y por el certificado de defunción del mismo manual del RUAF-ND (cincuenta y ocho variables con localizadores D1 a D58, extraídas del PDF versionado con el mismo guion que las del certificado de nacido vivo). El segundo caso tiene su propio preregistro, escrito antes de ejecutar ninguna línea, con tres hipótesis (las dos del primer caso y una tercera: que la taxonomía sea instanciable sobre otra fuente sin reabrir sus facetas) y doce predicciones, Q1 a Q12, cada una con la condición que la refutaría. Lo que aprendió el primer caso entró como protocolo fijo: el dialecto declarado, la pasada de pares, el umbral del censo por celda y el manual como segundo documento, de modo que el segundo caso se corrió una sola vez, con el enunciado del primero cambiado en una palabra y verificado por una prueba, y con el mismo modelo, la misma temperatura, el mismo cupo del bloque de control y la misma función de evaluación.

El registro de la taxonomía para esta fuente tiene cuarenta y tres instancias en doce formas, doce familias de control, las veinte celdas del cierre declaradas y las cincuenta y nueve variables recorridas con decisión escrita para cada una, y nació congelado: toda instancia cita el párrafo del productor que la declara, treinta por el DDI, doce por el manual y una por la metodología de EEVV. Once de las formas son las del primer caso, importadas y no copiadas; la duodécima es nueva, F16, el rango de un campo numérico condicionado por la categoría de otro campo, que el manual declara para el último grado aprobado según el nivel educativo del fallecido y de la madre, y que ninguna forma del primer caso recibía porque el DDI de nacimientos documenta esa variable solo por su código de faltante. Que una fuente obligue a abrir una forma y ninguna celda nueva del cierre es la prueba de saturación que un solo caso no puede dar. Lo que esta fuente tiene y la primera no son secciones condicionales del certificado que el DDI no declara y el manual sí: los datos del parto solo para menores de un año, la pregunta de embarazo solo para mujeres de diez a cincuenta y cuatro años, el lugar del hecho solo para muertes no naturales. Son reglas de presencia condicional, once de las cuarenta y tres instancias, y el archivo completo las cumple con dos excepciones por debajo del umbral de revisión: 112 muertes naturales con lugar del hecho (el 0,05 %) y 1.336 defunciones en institución de salud sin hora (el 0,78 %). El censo contra los 268.411 registros precedió al registro, y el registro al preregistro. Esta vez el catálogo DIVIPOLA estuvo disponible, descargado del geoportal del DANE y transformado por un guion versionado, de modo que la instancia de par departamento-municipio entra al experimento: 43 instancias evaluables, 4.300 corrupciones, 50.002 registros estratificados por departamento y 2.386 casos de control en doce familias, seis por debajo del cupo.

La corrida tuvo una enmienda, escrita antes de leer ningún resultado. La primera autoría terminó con la respuesta del modelo cortada por el tope de 16.000 tokens de salida, con la valla de código abierta y la última clave sin valor, y el servicio no informó el motivo; la lectura la rechazó como YAML inválido y no hubo contrato. La Enmienda 1 del preregistro del segundo caso subió el tope a 32.000 tokens para L4 y para L5 por igual, repitió L5 con el tope nuevo antes que L4, como el procedimiento exige, y dejó al proponente rechazando toda respuesta que termine dentro de una valla abierta aunque el servicio no declare el corte. El tope es un parámetro de ejecución y no del proceso: no cambia lo que el modelo recibe, cuya huella es la misma, sino cuánto se le deja decir. Con 32.000 tokens L5 produjo las mismas 42 reglas que con 16.000; la respuesta de L4 es más larga porque escribe una regla por nivel educativo.

Los resultados de las cinco líneas sobre el mismo corpus corrompido. L1, el perfilador, cubrió 13 de 43 instancias con recall de 0,303, precisión de 0,751, el 0,85 % de las filas limpias y el 3,77 % del bloque de control; L2, la inducción asistida de DQX, 6 de 43 con precisión de 0,207 y el 15,5 % del control; L3, el contrato derivado de los metadatos estructurales del DDI, 17 de 43 con recall de 0,395, pero marcando el 99,99 % de las filas limpias y el 99,96 % del control, de modo que es una línea degenerada por el criterio que la Enmienda 5 del primer caso fijó y su cobertura no cuenta. L4, el contrato producido por el proceso, cubrió 30 de 43 con recall de 0,693, precisión de 0,708, el 0,53 % de las filas limpias y el 5,66 % del bloque de control, y once de las veintidós instancias que relacionan campos: ocho con una regla que relaciona sus propias columnas (B27, B28, B29, B31, B33, B35, B38, B39) y tres por atribución a una regla vecina sobre otro par de columnas (B30 por la de embarazo y semanas, B32 por la de lugar y municipio del hecho, B34 por la de país y departamento de residencia), que es el descuento que el primer caso aprendió a hacer con B9. L5, el mismo modelo con los mismos dos documentos y el mismo enunciado sin el proceso, cubrió 15 de 43 con precisión de 1,000, cero falsos positivos y ninguna instancia entre campos: sus 42 reglas son todas de una columna. Las cifras de precisión y de falsos positivos son cotas, como en el primer caso, porque las fichas de esta corrida no están adjudicadas. La predicción central, Q4, se sostiene con el doble de instancias, 30 frente a 15, y con toda la diferencia en las relaciones entre campos, 11 frente a 0 (8 frente a 0 con regla sobre sus propias columnas); en el primer caso los márgenes fueron de una a siete instancias.

Lo que el segundo caso añade al primero son cinco hechos. Primero, las secciones condicionales del certificado llegan al contrato, con un descuento que hay que hacer: de las once instancias de presencia condicional, L4 cubre nueve por el criterio de acierto, seis de ellas con una regla que relaciona sus propias columnas y tres por atribución; de las seis, cuatro citan el documento que declara la instancia (una declarada por el DDI y tres por el manual) y dos, declaradas por el manual, citan solo el DDI. La predicción Q9 pedía seis con cita al manual o al DDI, y se cumple en el límite; no se cumpliría si la cita tuviera que ser al documento que declara la instancia, y así se reporta en el veredicto. De las dos que faltan, una tiene regla en el contrato pero en la dirección contraria a la corrupción inyectada (que el texto del sitio esté cuando el sitio es «otro», en vez de que no esté cuando no lo es) y la otra, la de hora y minutos desparejados, no recibió regla que relacione los dos campos. Segundo, la forma nueva es alcanzable: las dos instancias de F16 están cubiertas por reglas que citan las variables 17 y 38 del manual, una por nivel educativo. Tercero, los metadatos estructurales fallan justamente donde hay secciones condicionales: el DDI de F38 declara cero registros inválidos y ninguna categoría en blanco para el tiempo de gestación, el peso al nacer y la descripción de otro sitio, de modo que el contrato de L3 las exige no nulas, y en la fuente vienen nulas en todo fallecido de un año o más y en todo sitio distinto de «otro». Lo que en nacimientos era una línea sana es en defunciones una línea que marca todo, y por la misma razón que hace al proceso necesario: la condición de presencia está en la prosa del manual y no en el metadato. Cuarto, hay un falso positivo que el censo no detiene, y lo puso el artefacto y no el documento: casi todo el 5,66 % del bloque de control (4,8 puntos) lo pone una sola regla, que exige que el país de residencia esté en una lista de treinta y nueve códigos. El DDI declara cincuenta más el blanco. La presentación canónica con que el artefacto entrega cada variable del DDI al modelo corta las listas de categorías en cuarenta y escribió, en la entrada de L4, «y 11 categorías más no listadas»; el modelo copió los treinta y nueve que vio y enunció la regla como si la lista estuviera completa. La regla pasó el censo con 114 violaciones en 50.002 filas (el 0,23 %, por debajo del umbral) y marca a 109 de los 144 residentes en el extranjero: 98 con el código de Venezuela, 9 con el de Estados Unidos y uno con el de Ucrania y el de Trinidad y Tobago, los cuatro entre los once códigos cortados y los cuatro presentes en el DDI. No es el corte de dominio a sesenta categorías del primer caso ni un límite del productor: la compuerta de citas verifica que el localizador exista y no que el dominio que la regla enumera sea el del documento, y el censo no lo detiene porque los residentes en el extranjero son el 0,23 % de la fuente. Es un hallazgo contra el artefacto, más fuerte que el que la primera versión de este apartado publicó (que atribuía la lista al DDI), y la corrección es una línea: presentar la lista entera o declarar en la entrada que está cortada y prohibir al proponente enumerar dominios de una variable cortada. Sin esa regla el bloque de control queda en el 0,88 %. Quinto, las cuatro instancias de régimen de aseguramiento frente a entidad administradora siguen sin cubrirse con regla entre campos, como sus homólogas del primer caso: ningún documento enuncia la exclusión y ninguna línea la escribió.

De las doce predicciones, nueve quedan corroboradas y tres se reportan refutadas con su causa. Q1 (que ninguna línea sin lectura de prosa cubra una instancia multicampo) se refuta en la letra y no en la sustancia: L1 cubre B6 y L2 cubre B35 y B36, las tres por una regla de una sola columna que la aridad identifica, porque la corrupción de la primera pone en el campo un código que el fichero no contiene y las otras dos anulan un valor; con regla entre campos, cero de veintidós. Q5 (precisión de L4 no menor que la de L1) se refuta en la tabla, 0,708 frente a 0,751, con cotas sin adjudicar; en el primer caso la adjudicación llevó la de L4 de 0,776 a 1,000 y es lo que queda pendiente aquí. Q6 (menos del 1 % del bloque de control) se refuta por la regla de país de residencia que el párrafo anterior describe. Ninguna de las dos se corrige en la corrida: se reportan. En la medida preinscrita del esfuerzo, la autoría de L4 tardó 267,8 segundos en dos llamadas con 99.121 caracteres de entrada, propuso 148 reglas, de las que la compuerta descartó 33 (veinticinco repetidas entre la pasada individual y la de pares, seis con cita que no está en el documento y dos sin texto de cita), el censo devolvió 7 con tasas nativas del 11,9 % al 100 % y 108 entraron al contrato, 54 de ellas entre campos y 50 con cita del manual; L5 tardó 80,4 segundos con 97.177 caracteres. La Figura 52 muestra la cobertura por instancia y la Figura 53 la cobertura por alcance; los resultados completos, con cada corrida en su carpeta y sus notas, están en la carpeta del segundo caso del repositorio.

Figuras del artefacto en uso

Las figuras que siguen son capturas de pantalla del artefacto en manos de un usuario, y no figuras construidas desde los datos: el taller del portal con una fuente cargada, paso a paso; la compuerta de citas rechazando una regla; la mesa de gobierno sobre la cuarentena de una carga; y el tablero publicado en el espacio de trabajo de Databricks sobre las tablas que dejó la corrida real del paso de Bronze a Silver. Las Figuras 43 a 47 recorren los cuatro pasos del taller (la 46 es la compuerta devolviendo una regla); la Figura 48 es la mesa de gobierno; las Figuras 49 a 51 son el tablero publicado en el espacio de trabajo.

Figura 43. El taller del portal, paso 1: los datos cargados y su perfil.



Fuente: captura de pantalla del artefacto en ejecución.

El usuario arrastra un CSV y el taller lo perfila sin consultar la documentación: tipo observado, vacíos, distintos y valores de muestra por columna. Es todo lo que un perfilador puede decir de los datos, y ninguna de esas columnas es todavía una regla.

Figura 44. El taller del portal, paso 2: el documento con sus localizadores.



Fuente: captura de pantalla del artefacto en ejecución.

El documento que define las variables, leído y partido en localizadores (aquí los identificadores de variable del manual). De este texto salen las citas, y contra él se verifica cada una carácter por carácter.

Figura 45. El taller del portal, paso 3: reglas admitidas y reglas devueltas por el censo.



Fuente: captura de pantalla del artefacto en ejecución.

Las reglas admitidas, con su dimensión, su cita, cuántas filas evaluó el censo y cuántas violan la regla; debajo, lo que no entró y por qué: dos reglas bien citadas que los datos refutan vuelven con su tasa en vez de entrar al contrato.

Figura 46. La compuerta de citas rechaza una regla con un localizador que el documento no tiene.



Fuente: captura de pantalla del artefacto en ejecución.

Una regla escrita a mano con una cita a un localizador que el documento no tiene. La compuerta de forma la devuelve con el motivo exacto, antes de que el censo la ejecute: una cita bien formada a algo ausente no entra.

Figura 47. El taller del portal, paso 4: el contrato ODCS que sale del proceso.



Fuente: captura de pantalla del artefacto en ejecución.

El contrato ODCS v3.1.0 con el perfil de procedencia, listo para descargar: cada regla lleva su cita en authoritativeDefinitions y su censo en customProperties, y pasa la misma orden de validación del artefacto.

Figura 48. La mesa de gobierno sobre la cuarentena exportada de una carga.



Fuente: captura de pantalla del artefacto en ejecución.

La cuarentena de una carga, regla por regla a la izquierda y fila por fila a la derecha, con las columnas que la regla relaciona marcadas y el mensaje del motor. El responsable decide con cinco motivos y la decisión sale con quién y cuándo para que dcgov remediar la escriba en la tabla.

Figura 49. El tablero en el espacio de trabajo de Databricks: los resultados del experimento.



Fuente: captura de pantalla del artefacto en ejecución.

La primera página del tablero AI/BI publicado en el espacio de trabajo, sobre las tablas Delta que dejó la publicación de las corridas: la tabla de la sustentación por verdad-terreno, la cobertura por aridad, quién cubre qué y la serie por corrida.

Figura 50. El tablero en el espacio de trabajo de Databricks: la frontera en operación.



Fuente: captura de pantalla del artefacto en ejecución.

La segunda página, sobre la carga real del paso de Bronze a Silver con el contrato de L4: cómo salió la última carga de cada fuente, la tasa de cuarentena por versión del contrato, las reglas más incumplidas con su localizador y las columnas que el contrato gobierna.

Figura 51. El tablero en el espacio de trabajo de Databricks: las reglas más incumplidas con el localizador de su documento.



Fuente: captura de pantalla del artefacto en ejecución.

El detalle de la misma página: cada regla incumplida con la dimensión, el localizador del documento que la justifica y cuántas filas de la carga la violan. Es la trazabilidad del contrato puesta donde el responsable mira cuando algo sale mal: de la fila en cuarentena a la frase del manual.

Figuras del segundo caso de estudio

Las dos figuras que siguen presentan la medición de las cinco líneas sobre el corpus corrompido de defunciones, con las cuarenta y tres instancias de su registro; se leen con las Figuras 25 y 27 del primer caso al lado. La Figura 52 muestra dónde deja de detectar cada línea y la Figura 53 la cobertura según cuántos campos mira la regla.

Figura 52. Cobertura por instancia y línea base en el segundo caso de estudio, agrupada por las dos facetas.



Fuente: elaboración propia a partir de la corrida del segundo caso de estudio.

Cada fila es una instancia del registro de defunciones y cada columna una línea; una celda llena es una instancia cubierta. Las tres primeras columnas se vacían donde empiezan las instancias entre campos, salvo tres celdas que una regla de una sola columna acredita por atribución; la cuarta cubre once de las trece de presencia condicional y rango condicionado (ocho con regla sobre sus propias columnas), y la quinta ninguna. Las cuatro de régimen frente a administradora y las dos de doble codificación quedan vacías en las cinco columnas.

Figura 53. Cobertura según cuántos campos mira la regla, en el segundo caso de estudio.



Fuente: elaboración propia a partir de la corrida del segundo caso de estudio.

En las instancias de un campo las cinco líneas compiten y L3 las alcanza casi todas, a costa de marcar todas las filas; en las de varios campos tres líneas están en cero o cerca, y la distancia entre L4 y L5, once frente a cero, es la del proceso.



LOGRO DE OBJETIVOS

Los objetivos que se juzgan aquí son los registrados en el anteproyecto, con su redacción literal y sin enmienda. Para cada uno se declara el estado, la evidencia que lo sostiene y, cuando no está cumplido, qué parte falta exactamente.

Objetivo específico 1 · Caracterizar el estado del arte en contratos de datos, observabilidad de datos y gobernanza shift-left sobre arquitecturas Lakehouse. Cumplido. El apartado 4.2 recorre ocho agrupaciones temáticas, construidas por bola de nieve a partir de un conjunto semilla y sostenidas por una bibliografía de cincuenta y ocho referencias en todo el documento, y el 4.2.9 sitúa este trabajo frente a cada una declarando qué hace distinto y qué no. La caracterización no se quedó en inventario: de ella sale la insuficiencia de la clasificación por dimensiones de calidad que el 4.1.9 argumenta, y esa insuficiencia es la que motiva la taxonomía facetada del artefacto.

Objetivo específico 2 · Diseñar la arquitectura del framework y el lenguaje de especificación de contratos en YAML, integrados a Databricks Unity Catalog para la transición Bronze→Silver. Cumplido. La arquitectura está en 6.3 con sus vistas de contexto y de contenedores, y el lenguaje en 6.4.1: un perfil del estándar abierto ODCS v3.1.0 en YAML, que no agrega campos al estándar y exige que cada regla ejecutable declare de dónde sale y cómo se verificó. Un contrato de dcgov es un contrato ODCS válido y lo comprueba el esquema oficial. La integración con Unity Catalog está en 6.4.6: el contrato se refleja en las propiedades y las etiquetas del catálogo, y el linaje queda asociado a la versión del contrato con que se validó cada carga. Esa integración se verificó contra un espacio de trabajo real: las propiedades de las dos tablas, las etiquetas de las 39 columnas gobernadas y el linaje por tabla y por columna se leyeron de vuelta del catálogo después de una carga (6.4.6).

Objetivo específico 3 · Implementar el framework en PySpark sobre Databricks, con validación de esquema, validación semántica, cuarentena, observabilidad y orquestación en Apache Airflow. Cumplido en sus cinco componentes. La validación de esquema y la semántica se compilan del contrato y las aplica DQX sobre Spark; el enrutamiento envía cada fila a Silver o a la cuarentena de su fuente según la criticidad de la regla que falló; las métricas de cada ejecución y su detalle por regla alimentan el tablero de observabilidad con sus siete vistas; y la orquestación es un grafo de Airflow con las cuatro tareas que describe el apartado 6.4.7. Los cuatro primeros componentes se ejecutan de extremo a extremo en la demostración y están cubiertos por pruebas. El grafo de orquestación se ejecuta de punta a punta con Airflow real en integración continua, con el espacio de trabajo simulado (6.4.7), y la operación se ejecutó en un espacio de trabajo de Databricks con su reflejo en el catálogo verificado (6.4.6). Lo que queda sin prueba es un despliegue de Airflow conectado al espacio de trabajo.

Objetivo específico 4 · Evaluar el impacto del framework mediante un experimento controlado con inyección de fallas sobre dos casos de estudio, comparando el comportamiento con y sin el artefacto. Cumplido, sobre los dos casos que compromete. El instrumento de medida está completo: corpus congelado con huella, inyección determinista con semillas derivadas, oráculo versionado y en parte independiente del autor, bloque de control de casos legítimos y función de evaluación común a todas las líneas, con el diseño y las predicciones fijados antes de medir en cada caso y cada cambio posterior escrito como enmienda antes de correrlo. La comparación con y sin el artefacto que el objetivo pide tiene sus dos mitades en los dos casos. En nacimientos, el contrato producido por el proceso (L4) cubre de 21 a 24 de 31 instancias en las dos corridas de la tercera iteración, de cuatro a seis de ellas entre campos, con precisión de 0,76 a 0,78 y señalando como mucho el 0,18 % de los casos legítimos; el mismo modelo con los mismos documentos y sin el proceso (L5) cubre 17, una entre campos, y la consigue acusando el 7,7 % de los casos legítimos. En defunciones, con el protocolo final y una sola corrida preinscrita, L4 cubre 30 de 43, once de ellas entre campos (ocho con una regla que relaciona sus propias columnas y tres por atribución), y L5 cubre 15 y ninguna entre campos. En los dos casos las tres líneas que no leen la documentación no alcanzan ninguna relación entre campos con una regla que la exprese, y la predicción central se sostuvo en todas las corridas, con márgenes de una a siete instancias en el primer caso y de quince en el segundo. Las salvedades son de contenido y el capítulo de resultados las detalla: las cifras de precisión de las tablas comparativas son cotas, adjudicadas en el primer caso por dos adjudicadores automáticos (1,000 para L4 y 0,556 para L5) y sin adjudicar todavía en el segundo; en el segundo caso la precisión de L4 quedó por debajo de la del perfilador y el bloque de control en el 5,66 % por una regla de dominio que el modelo escribió sobre una lista del DDI que el propio artefacto le entregó cortada, y las dos cosas se reportan como predicciones refutadas; y los dos casos son del mismo productor, de modo que lo que el resultado dice sobre otras fuentes lo acota el estudio de adopción y no esta medición.

Objetivo general · Desarrollar un framework de contratos de datos con observabilidad activa, integrado a la arquitectura Lakehouse de Databricks Unity Catalog, que materialice una gobernanza shift-left en pipelines Bronze–Silver, para la reducción del tiempo de detección y remediación de fallos de calidad de datos en entornos empresariales. El framework está desarrollado, integrado en el diseño y operando sobre Spark y DQX en la frontera Bronze–Silver, y la gobernanza shift-left está materializada en el sentido preciso que el trabajo le da: la expectativa de calidad se declara y se verifica en la ingesta, antes de que el dato llegue a quien lo consume, y el experimento muestra que con ese proceso se verifican en la ingesta fallos que ninguna de las alternativas alcanza, entre ellos de cuatro a seis de las doce relaciones entre campos en el primer caso, según la corrida, y once de las veintidós en el segundo, ocho con regla sobre sus propias columnas. Sobre la cláusula de finalidad hay que ser explícito y no cómodo. La reducción del tiempo de detección y de remediación es el para qué del objetivo y no una variable que este trabajo mida: el apartado 5.1 descarta el tiempo medio de detección y el de remediación como variables dependientes, porque medirlos exige un entorno operativo con incidentes reales y un periodo de observación que este trabajo no tiene, y porque hacerlo sobre un corpus inyectado habría producido una cifra sin significado. Lo que sí se mide es el eslabón anterior y necesario: qué clase de fallo alcanza a detectarse en la ingesta y qué clase no. Un fallo que ninguna herramienta detecta en la frontera no tiene tiempo de detección que reducir, y el resultado muestra que existe una clase entera de fallos en esa situación para las alternativas y que el proceso la alcanza en parte. De modo que el objetivo general queda cumplido en su construcción, su integración y su evaluación sobre los dos casos de estudio que el cuarto objetivo compromete, y su efecto sobre los tiempos queda como la medición que el trabajo habilita y no realiza.



LIMITACIONES DEL PROYECTO

Se enuncian en orden de gravedad, y no en el orden en que resultan cómodas.

El compilador propio quedó fuera del alcance. El plan de trabajo original reservaba una fase a un compilador propio de contratos a verificaciones ejecutables y lo presentaba como componente central del artefacto. Al preparar la medición de las líneas base comprobé que el generador nativo del motor de validación ya compila el contrato, y que escribir un compilador propio habría añadido una pieza que hay que mantener sin añadir capacidad: la misma regla, compilada por código propio en vez de por el del motor, no detecta nada que el motor no detecte, y sí introduce una fuente de divergencia entre lo que el contrato declara y lo que se ejecuta. La decisión fue no escribirlo y delegar la compilación, y queda registrada como decisión de arquitectura. Ninguno de los objetivos registrados compromete ese compilador, de modo que la desviación es del plan de trabajo y no de los objetivos; se declara aquí porque un lector que venga del anteproyecto lo echaría de menos.

La contribución propia está medida sobre dos casos del mismo productor, el primero con tres iteraciones y el segundo con una corrida, y las dos cosas limitan lo que puede afirmarse. Lo que está demostrado es que ninguna línea sin documentación alcanza con una regla entre campos una instancia que relacione dos o más (cero de doce en el primer caso y cero de veintidós en el segundo) y que el proceso alcanza de cuatro a seis según la corrida, cinco de ellas en la alta con una regla sobre sus propias columnas, con una precisión que no es menor que la del perfilador y acusando como mucho el 0,18 % de los casos legítimos. Pero la cifra final es el rango de las dos corridas de la tercera iteración, y las dos iteraciones anteriores se reportan con el mismo peso porque enseñan dónde falla el instrumento: una perdió la precisión por un umbral del censo que no era por celda, y la tercera, corrida dos veces con la misma entrada, dio 24 y 21 instancias, con cuatro relaciones entre campos que entran en una y no en la otra. La cifra de L4 es la de un contrato concreto producido por un modelo que a temperatura cero no es determinista, no la de un proceso que converja; y la medición preinscrita, la primera, es la que sostiene el margen más pequeño (una instancia). Un lector que quiera la cifra más conservadora debe tomar esa.

El proceso y la petición de relaciones no están separados. Desde la segunda iteración la superficie de autoría hace una segunda llamada que pide únicamente reglas entre variables cuyas definiciones se restrinjan mutuamente, y la instrucción base declara preferibles esas reglas; L5 no recibe ni la una ni la otra, porque es el modelo sin el proceso. Parte del margen entre seis y una instancias entre campos puede deberse a pedirlas y no a la compuerta ni al censo, y el experimento no lo separa. Lo que sí separa es lo que la compuerta y el censo hacen con lo pedido: en la segunda iteración, pedir relaciones sin umbral por celda costó la precisión, y en la tercera el censo devolvió lo que el pedir produjo de más. Separar la petición del proceso exige una L5 que reciba la misma petición, y queda como trabajo futuro. A esto se suma que L5 pasa por el programa del generador asistido de DQX, con sus propias instrucciones y su formato de salida, y L4 recibe la instrucción directamente: es una diferencia no controlada entre las dos líneas.

El instrumento tuvo un defecto que acota L4 por debajo en dos iteraciones. El proponente de L4 corrió con un tope de salida de 8.000 tokens, la mitad del de L5, y en las iteraciones segunda y tercera la respuesta de la llamada individual terminó cortada a media propuesta sin que nada lo comprobara. L4 se midió con menos propuestas de las que el modelo escribió, de modo que sus cifras en esas iteraciones son cota inferior del proceso con la entrada que recibió. El tope se igualó al de L5, el proponente rechaza ahora una respuesta que el modelo no terminó, y la tercera iteración se volvió a correr con la misma entrada: dio 21 de 31 y 4 de 12, por debajo de la corrida cortada, y la lectura es que la diferencia no la hizo el tope sino la varianza del modelo, porque lo que el tope había cortado eran propuestas que la compuerta rechazó. Las dos corridas se publican y la cifra de la iteración es su rango.

El censo y la medición comparten la muestra. Las propuestas de L4 se censan sobre las mismas 50.001 filas limpias que después se corrompen y sobre cuyas filas limpias se mide la tasa de falsos positivos, de modo que toda regla con más violaciones nativas que el umbral por celda sobre esas filas quedó fuera antes de medirla. La tasa de falsos positivos de L4 sobre filas limpias es, en ese sentido, una cifra dentro de muestra, y la del bloque de control también en parte: el censo corre sobre la muestra entera, con los casos de control dentro, de modo que una regla que acusara más del 0,5 % de la muestra quedó fuera antes de medirla sobre el control. Censar sobre una partición distinta de la de evaluación es la corrección; el segundo caso de estudio no la aplicó, para no cambiar el protocolo entre casos, y la limitación vale para los dos.

Cuatro amenazas más, menores y declaradas. La documentación es posterior al dato: el manual del RUAF-ND es la versión 3.0 de 2026 y el DDI lleva metadato de 2025, para una cosecha de 2023, de modo que el oráculo y la entrada del modelo describen el instrumento de hoy y no necesariamente el de entonces. Las catorce instancias de dominio declarado (B11 a B24) son una sola evidencia, leer la lista de códigos del DDI, y sostienen la mayor parte del 24 y del 17; la cobertura por forma, y no solo por instancia, es la lectura que lo corrige. La precisión por celda penaliza a las reglas de varias columnas en espejo de la ventaja que el criterio relajado les da: una regla de dos columnas que dispara sobre una fila corrompida por otra instancia aporta una celda inválida, y eso explica que L4 tenga 3.823 detecciones con 0,04 % de falsos positivos por fila y 0,776 de precisión. Y el generador asistido de DQX descarta en silencio las reglas de L5 que no validan, de modo que L5 tiene una compuerta de forma propia cuyo recuento no se reporta.

El estímulo y el criterio comparten origen en parte. El corpus se corrompe inyectando combinaciones que los predicados de la taxonomía prohíben, y el oráculo que decide si una detección acierta usa esos mismos predicados. El trabajo declara dos defensas (el acierto del contrato no es el hallazgo, y quien redacta el contrato es un modelo sin acceso a los predicados) y una tercera que la Enmienda 3 añadió: dos documentos de terceros, el manual del RUAF-ND y la metodología del DANE, versionados y cotejados cita por cita, de los que sale el predicado de parte de las instancias; el manual entró además como entrada del modelo en la tercera iteración, la metodología solo alimenta el oráculo. B4, que la metodología sustenta como cruce, sigue fuera de las treinta y una porque declara la relación sin el umbral, y el arnés no inyecta la violación de un umbral que ninguna fuente declara. Sobre esa parte el oráculo y el instrumento juzgado no tienen el mismo autor, y la cobertura se reporta por estrato: de las doce relaciones entre campos, una tiene el cruce declarado literalmente por el productor, B30, y L4 la cubre; es un estrato de una sola instancia, y la categoría «pista del productor y predicado del autor» con que 7.1.3 describe B26 se añadió tras la tercera iteración. Sobre el resto la objeción sigue en pie, y la única forma de cerrarla es que todo predicado evaluado salga de un documento ajeno, lo que exige el instrumento de validación que la metodología del DANE declara y no publica.

Dos fuentes del mismo productor y un solo dominio. La taxonomía, los contratos y los resultados provienen de los microdatos de Estadísticas Vitales de Colombia de 2023, nacimientos y defunciones, de su DDI y del manual del sistema de captura. El trabajo no afirma que el procedimiento generalice a fuentes sin documentación formal, ni a dominios cuya documentación no enumere categorías. Lo que sí afirma es que la clase de fuente a la que se aplica (registros administrativos con instrumento publicado) está mal servida por los inductores evaluados, y que con dos documentos del mismo productor el proceso cubrió dos relaciones más que con uno. El estudio de adopción amplía lo que puede decirse del proceso y no de su efecto: sobre tres fuentes de otros productores, otro país y otro sector el proceso corrió entero y produjo contratos válidos, pero sin taxonomía ni corpus corrompido para esas fuentes no hay cifra de detección, y una regla aceptada por el censo no es todavía una regla que acierte.

La taxonomía del segundo caso se escribió conociendo el primero. Cuando se registraron las cuarenta y tres instancias de defunciones, el autor sabía qué formas había alcanzado el proceso en nacimientos y cuáles no, y el preregistro del segundo caso lo declara como su primera amenaza. La defensa es documental y no basta sola: cada instancia cita el párrafo del productor que la declara, el censo contra el archivo completo precede al registro y el inventario de las cincuenta y nueve variables deja escrita la decisión sobre cada una. Lo que la amenaza puede inflar es la proporción de instancias de presencia condicional, once de cuarenta y tres frente a tres de treinta y seis en el primer caso; la fija el certificado, que tiene cuatro secciones condicionales, pero es la clase de instancia que el manual enuncia y que el proceso, por construcción, alcanza. Por eso la cobertura se reporta estratificada por forma y el lector puede descontarla: sin las nueve de presencia condicional que L4 cubre, el margen sobre L5 es de veintiuna a quince, y sin las dos de rango condicionado también, de diecinueve a quince. El margen se estrecha y no cambia de signo, y las tres líneas que no leen el manual no alcanzan ninguna de esas once con una regla que relacione dos campos; dos de ellas (la hora ausente en institución y la hora y los minutos desparejados) las alcanza la inducción asistida por una regla de no nulo, que es lo que una anulación deja ver sin leer la condición.

La compuerta de citas no verifica dominios. Lo que el segundo caso dejó ver sobre el artefacto (7.1.3) es una limitación de la compuerta y conviene listarla aquí: comprueba que el localizador exista en el documento y que la cita sea textual, pero no que una lista de categorías que la regla enumera sea la que el documento declara; y la presentación canónica del DDI corta en cuarenta las listas largas sin que la regla que las copia lo sepa. Una regla literal a una lista cortada pasó así la compuerta y el censo, y costó 4,8 puntos del bloque de control. La corrección es pequeña y no se aplicó a la corrida medida, porque habría cambiado el instrumento después de leer el resultado: queda declarada como el primer cambio del artefacto para el tercer caso.

Las corrupciones son en su mayoría sintéticas. Un episodio del desarrollo fue naturalista (los seiscientos quince registros que refutaron la regla y los treinta y siete que la sostuvieron) pero cubre dos de treinta y una instancias; el resto se inyecta según un plan. La literatura advierte que los detectores rinden mejor sobre errores sintéticos que sobre errores reales, de modo que las cifras de cobertura deben leerse como una comparación entre herramientas sobre el mismo estímulo, y no como una estimación de su desempeño en producción.

El bloque de control es desigual. Doce configuraciones legítimas por caso (2.739 casos en nacimientos, con siete familias por debajo del cupo de 300 y dos con menos de veinte; 2.386 en defunciones, con seis por debajo del cupo y una de siete casos) cubren parte de las instancias centrales y dejan otras sin exposición a falsos positivos. Como la mitad del valor de un detector semántico está en no destruir información válida, esa desigualdad limita lo que se puede concluir sobre el riesgo de marcar de más justo donde el artefacto propone su aporte.

La capa de autorización no está construida. El artefacto gobierna qué reglas entran a un contrato y qué filas pasan a Silver, pero no quién puede publicar un contrato ni quién puede marcar una fila como remediada. Para un trabajo que se titula de gobernanza, es una ausencia que conviene nombrar en vez de dejarla implícita.

El instrumento tiene un control que no discrimina. La instancia A3 se inyecta con una estrategia de valor fuera de dominio sobre un corpus normalizado a texto, de modo que no hay tipo que violar: el control existe y no mide lo que dice medir. La instancia A4 no es instrumentable en esta fuente, porque los duplicados exactos de la muestra se explican por ausencia masiva de información y no por repetición de una entidad. Ambos hechos se reportan en el capítulo de resultados, antes de las cifras que condicionan; el segundo caso mantuvo A3 sin rediseñar, para no cambiar el instrumento entre casos, y en esa fuente A4 sí es instrumentable, con 225 duplicados exactos en el archivo completo.

Las líneas base no son todas las que un profesional usaría. No hay una línea base humana, ni herramientas de uso extendido como Great Expectations, Soda o las pruebas de dbt. La tercera línea, que en una versión anterior era un contrato de solo esquema con todas sus columnas como texto, se rehizo con los metadatos estructurales del DDI antes de medir, y con ellos cubre dieciséis instancias, una más que la primera iteración del proceso; esa comparación es la que descarta que el resultado sobre las relaciones entre campos sea cuestión de configuración de las alternativas. En rigor, lo medido es que ninguno de los tres inductores de una sola columna evaluados alcanza las relaciones entre campos, y no que ningún inductor pueda hacerlo: un descubridor de restricciones de negación o de dependencias funcionales sobre el corpus limpio, de la familia que el apartado 4.2.7 describe, podría recuperar parte de las doce relaciones sin leer el documento, y no se midió. Lo que ese mecanismo no daría es la procedencia de la regla ni la refutación de la que los datos oficiales violan, que es sobre lo que se enuncia la contribución. Y una amenaza más, sobre la adjudicación: los dos adjudicadores automáticos son modelos de la misma familia que el proponente de L2, L4 y L5, de modo que un sesgo compartido sobre lo que cuenta como violación nativa no quedaría detectado por su acuerdo; la adjudicación humana externa es lo que lo cerraría.

La precisión y los falsos positivos se miden contra el catálogo del propio autor. Una detección que cae fuera de las columnas que las instancias declaran cuenta como error aunque sea correcta. Como el contrato propio se redacta de los mismos documentos de los que salió la taxonomía, sus reglas coinciden con el catálogo más que las alternativas y tiene menos superficie de falso positivo; y a la inversa, su precisión cruda de 0,776 es una cota inferior, y la adjudicación de las 31 detecciones muestreadas la subió a 1,000; que la subiera hasta el techo dice que su modo de error es atribuir a la columna gemela, no inventar, y también que el catálogo y el contrato se parecen.

Las doce instancias que relacionan campos no son doce evidencias independientes. Cuatro de ellas son el mismo par de columnas con la misma estrategia, y otras dos la misma columna: hay del orden de seis relaciones distintas. El resultado se sostiene, pero su peso es el de seis y no el de doce, y así debe leerse y reportarse.

El esfuerzo de especificación se midió en su versión mecánica y no en la humana. Lo que el preregistro fija (tiempo de la corrida, tamaño de la entrada y propuestas descartadas) está reportado para L4 y L5 en cada iteración; lo que no se midió es el costo de una persona especificando el mismo contrato, que exige un protocolo cronometrado con personas ajenas al proyecto que este trabajo no montó. La comparación de esfuerzo entre el proceso y un ingeniero queda fuera, y así debe leerse.

CONCLUSIONES

Las reglas que relacionan campos no están al alcance de la inducción desde los datos, y la prueba es negativa. De las treinta y una instancias de fallo evaluadas sobre registros oficiales, doce relacionan dos o más campos. Ninguna de las tres líneas base sin documentación en prosa (el perfilador de la biblioteca, la generación asistida por un modelo a partir de estadísticas de perfil, y el contrato con los metadatos estructurales del DDI) cubre una sola de las doce. Para los tres inductores de una sola columna medidos no fue cuestión de configuración: la tercera línea se rehizo con todo lo que el DDI declara en forma estructurada y cubre dieciséis instancias de un solo campo y ninguna relación, que es exactamente lo que la faceta de procedencia anticipaba. En el segundo caso la prueba se repite con más instancias y un matiz: de las veintidós que relacionan campos en defunciones, las tres líneas sin documentación en prosa cubren tres por el criterio de acierto y ninguna con una regla que relacione dos campos, y la tercera línea, sana en nacimientos, degenera porque los metadatos declaran obligatorias tres variables que el manual condiciona a una sección del certificado. Es el límite de inducir reglas columna a columna de la distribución observada o de los metadatos, y la taxonomía lo predijo antes de que se midiera; los mecanismos que sí expresan relaciones entre columnas sin leer el documento, el descubrimiento de restricciones de negación que 4.2.7 describe y los que reciben una descripción del dominio, no se midieron aquí, y el capítulo 9 los pone en primer lugar.

Leer el documento con un proceso aporta por encima de leerlo sin él, y la prueba es positiva. El mismo modelo con los mismos documentos cubre diecisiete instancias sin el proceso y de veintiuna a veinticuatro con él, según la corrida; una relación entre campos sin el proceso y de cuatro a seis con él (en la corrida alta, cinco con una regla sobre sus propias columnas y una por atribución); y la única relación que alcanza sin el proceso la consigue conservando la regla que el censo devuelve, a costa de acusar el 7,7 % de los casos legítimos. La predicción central se sostuvo en las tres corridas, con márgenes de una, dos y de cuatro a siete instancias que no son comparables entre sí, porque entre ellas cambió el instrumento; la única varianza estimada es la de las dos corridas de la tercera iteración con la misma entrada, tres instancias, y el margen de la medición preinscrita, una instancia, no se distingue de ella. Tres reservas acompañan a la cifra y no la anulan: parte del margen puede deberse a la petición de relaciones que L4 recibe y L5 no; las doce instancias entre campos son del orden de seis relaciones distintas, de modo que el peso del resultado es el de seis y no el de doce; y dos de las cuatro instancias de control no discriminan en esta fuente, de modo que las cifras de cobertura se leen sobre treinta instancias instrumentables tanto como sobre treinta y una. Lo que las iteraciones enseñaron también se concluye: buena parte de lo que separaba a la primera medición de la tercera no era el modelo ni el documento sino el instrumento (una instrucción sin dialecto, un umbral del censo por fila cuando el presupuesto es por celda), y eso se encontró porque cada corrida dejó su acta y cada cambio se escribió antes de correrlo. Sobre la segunda fuente, con el protocolo fijado y una sola corrida, el margen fue mayor y del mismo signo: treinta instancias con el proceso frente a quince sin él, once relaciones entre campos frente a ninguna, ocho con regla sobre sus propias columnas; descontadas las nueve de presencia condicional que el manual enuncia y las dos de rango condicionado, veintiuna y diecinueve frente a quince. Y la segunda fuente dejó su propia conclusión incómoda: el único falso positivo que importa lo produjo el artefacto, que entregó al modelo una lista de categorías cortada en cuarenta sin que la compuerta lo supiera.

Citar no basta. El episodio que dio forma al artefacto es también su conclusión más incómoda. Dos reglas pueden citar el mismo documento, ser las dos plausibles y ser una de ellas falsa; y la falsa fallaba en seiscientos quince registros oficiales, ninguno de ellos erróneo. De ahí que el censo contra datos reales no sea un informe sino una compuerta: una regla que ya viola demasiados registros del corpus limpio describe mal el dominio y vuelve a revisión humana antes de gobernar nada. La procedencia documental hace la regla auditable; solo el contraste con los datos la hace cierta.

La procedencia puede sobrevivir el recorrido completo. El trabajo muestra que el localizador de una variable puede ir desde el párrafo del documento hasta la regla del contrato, de ahí a la verificación que el motor ejecuta, y de ahí a la fila que se desvía a cuarentena, sin perderse en ninguna de las transformaciones intermedias. Esa continuidad es lo que convierte una cuarentena en una cola de trabajo revisable: quien recibe una fila rechazada puede ir al párrafo que explica por qué, sin salir de la tabla. Es, de los tres pilares del aporte, el que menos aparece en la literatura consultada y el que el trabajo puede sostener hoy con evidencia.

Un instrumento de medida vale lo que vale su oráculo. Buena parte del esfuerzo de este trabajo se fue en construir cómo medir, no en qué medir: corpus con huella criptográfica, inyección determinista reproducible en tres intérpretes, ledger que anota qué registro se corrompió y según qué instancia, bloque de control de casos legítimos, y una función de evaluación idéntica para todas las líneas. Ese instrumento es reproducible y está versionado, y eso es lo que permitió que la pregunta central se respondiera con evidencia en vez de con argumento, y que dos de sus propios defectos se encontraran en el acta y se corrigieran por enmienda declarada. Lo que todavía no es del todo, y conviene no confundirlo, es independiente del artefacto que evalúa: su oráculo son los predicados de la taxonomía, que es también de donde salen las corrupciones, y solo sobre las instancias cuyo cruce declara un documento de terceros esa objeción está cerrada. Conseguir esa independencia entera, con el instructivo de validación del propio productor del dato, es la primera tarea de lo que viene.

Lo que este trabajo todavía no concluye. No concluye que el resultado valga fuera de este productor: la medición está hecha sobre dos ficheros del DANE que comparten DDI y manual, y el proceso corre sobre otras tres fuentes sin cifra de detección. No concluye que un modelo de lenguaje escriba mejores reglas que una persona, porque no midió a ninguna. No concluye que el proceso converja: la cifra es la de un contrato concreto, y una instancia cubierta en dos iteraciones se perdió en la tercera. Y sus estimaciones de precisión descansan en una adjudicación de 297 detecciones que dos adjudicadores automáticos hicieron con acuerdo en 283, no en una adjudicación humana externa, que sigue pendiente. Decirlo aquí no es una cautela de formulario: un trabajo que declara con precisión lo que no puede afirmar vale más que uno que generaliza de más, y el preregistro existe justamente para que esa frontera no se mueva después de ver los resultados.

TRABAJOS FUTUROS

Cerrar lo que la medición dejó abierto. Someter las mismas 297 fichas, y las 40 detecciones de L4 sobre filas limpias, a un adjudicador humano ajeno al trabajo; correr una quinta línea con la pasada de pares que recibe el proceso, para separar lo que aporta pedir relaciones de lo que aporta el proceso; replicar L4 y L5 con la misma entrada, para que el margen sea un rango y no un punto; y añadir una sexta línea base que descubra restricciones de negación sobre el corpus limpio, la única alternativa sin documento que podría alcanzar las relaciones entre campos (4.2.7).

Un oráculo que no escriba el autor. La metodología del productor remite a un instructivo de validación con reglas de edición propias. Si se consigue, deja de hacer falta que el trabajo defina qué es un fallo: lo define el instituto que produce el dato, y la amenaza de circularidad se cierra de raíz. Es la de mejor relación entre esfuerzo y valor.

Un tercer caso de estudio, de otro productor. Una fuente de otro dominio, con documentación formal y una comunidad que la use, permitiría decir sobre generalización lo que dos casos del mismo productor no autorizan. El preregistro del primer caso nombró USAFacts y sigue en el plan; el segundo caso tomó las defunciones del mismo sistema para separar lo que es de la fuente de lo que es del dominio antes de cambiar los dos a la vez, y lo que ese caso dejó medido es que el cambio de fuente abrió una forma de la taxonomía y degeneró una línea base que en la primera era sana. El estudio de adopción ya deja la preparación, la corrida y el contrato de tres fuentes públicas; lo que falta para cada una es la taxonomía de fallos y el corpus corrompido que convierten una corrida en una medición.

La capa de gobierno. Propietarios, permisos diferenciados sobre Silver y sobre la cuarentena, y una ruta de publicación del contrato que exija revisión. La mesa de gobierno ya decide sobre la cuarentena; esto es lo que falta para operar en equipo.

El ciclo de vida del contrato. El artefacto produce un contrato y lo aplica; no resuelve todavía qué pasa cuando la fuente cambia: cómo se detecta una regla obsoleta, cómo se enmienda y si la versión nueva detectó más o solo molestó más. Las vistas del tablero están hechas para esa pregunta.

El costo humano. Cuánto cuesta especificar un contrato con el artefacto y no a mano: 5.1 lo declara, este trabajo lo dejó fuera y es lo que más pesa al adoptar.

REFERENCIAS



Abedjan, Z., Chu, X., Deng, D., Fernandez, R. C., Ilyas, I. F., Ouzzani, M., Papotti, P., Stonebraker, M., & Tang, N. (2016). Detecting data errors: Where are we and what needs to be done? Proceedings of the VLDB Endowment, 9(12), 993–1004. https://doi.org/10.14778/2994509.2994518

Abedjan, Z., Golab, L., & Naumann, F. (2015). Profiling relational data: A survey. The VLDB Journal, 24(4), 557–581. https://doi.org/10.1007/s00778-015-0389-y

Akella, A., Kaul, A., Narayanam, K., & Mehta, S. (2025). Quality Assessment of Tabular Data using Large Language Models and Code Generation. En Proceedings of the 2025 Conference on Empirical Methods in Natural Language Processing: Industry Track. Association for Computational Linguistics.

Armbrust, M., Das, T., Sun, L., Yavuz, B., Zhu, S., Murthy, M., Torres, J., van Hovell, H., Ionescu, A., Łuszczak, A., Świtakowski, M., Szafrański, M., Li, X., Ueshin, T., Mokhtar, M., Boncz, P., Ghodsi, A., Paranjpye, S., Senster, P., … Zaharia, M. (2020). Delta Lake: High-performance ACID table storage over cloud object stores. Proceedings of the VLDB Endowment, 13(12), 3411–3424. https://doi.org/10.14778/3415478.3415560

Armbrust, M., Ghodsi, A., Xin, R., & Zaharia, M. (2021). Lakehouse: A new generation of open platforms that unify data warehousing and advanced analytics. 11th Conference on Innovative Data Systems Research (CIDR). https://www.cidrdb.org/cidr2021/papers/cidr2021_paper17.pdf

Arocena, P. C., Glavic, B., Mecca, G., Miller, R. J., Papotti, P., & Santoro, D. (2015). Messing up with BART: Error generation for evaluating data-cleaning algorithms. Proceedings of the VLDB Endowment, 9(2), 36–47. https://doi.org/10.14778/2850578.2850579

Barr, E. T., Harman, M., McMinn, P., Shahbaz, M., & Yoo, S. (2015). The oracle problem in software testing: A survey. IEEE Transactions on Software Engineering, 41(5), 507–525. https://doi.org/10.1109/TSE.2014.2372785

Beyer, B., Jones, C., Petoff, J., & Murphy, N. R. (Eds.). (2016). Site reliability engineering: How Google runs production systems. O’Reilly Media.

Bleifuß, T., Kruse, S., & Naumann, F. (2017). Efficient denial constraint discovery with Hydra. Proceedings of the VLDB Endowment, 11(3), 311–323. https://doi.org/10.14778/3157794.3157800

Breck, E., Polyzotis, N., Roy, S., Whang, S., & Zinkevich, M. (2019). Data validation for machine learning. Proceedings of Machine Learning and Systems, 1, 334–347. https://mlsys.org/Conferences/2019/doc/2019/167.pdf

Chien, M., & Jain, A. (2020). Magic Quadrant for Data Quality Solutions. Gartner.

Chu, X., Ilyas, I. F., & Papotti, P. (2013). Discovering denial constraints. Proceedings of the VLDB Endowment, 6(13), 1498–1509. https://doi.org/10.14778/2536258.2536262

Congreso de la República de Colombia. (2012). Ley 1581 de 2012, por la cual se dictan disposiciones generales para la protección de datos personales. Diario Oficial No. 48.587.

DAMA International. (2017). DAMA-DMBOK: Data management body of knowledge (2nd ed.). Technics Publications.

Databricks. (2026a). Manage data quality with pipeline expectations. Documentación de Lakeflow Declarative Pipelines. https://docs.databricks.com/aws/en/ldp/expectations

Databricks. (2026b). Data quality monitoring in Unity Catalog. https://docs.databricks.com/aws/en/data-governance/unity-catalog/data-quality-monitoring/

Databricks. (2026c). Building an agent-native data quality manager with DQX. Databricks Technical Blog. https://community.databricks.com/t5/technical-blog/partner-blog-building-an-agent-native-data-quality-manager-with/ba-p/142935

Databricks. (2026d). View data lineage using Unity Catalog [Documentación]. https://docs.databricks.com/data-governance/unity-catalog/data-lineage

Databricks Labs. (2026a). DQX Studio. Documentación de DQX. https://databrickslabs.github.io/dqx/docs/guide/dqx_studio/

Databricks Labs. (2026b). DQX: Data quality framework for PySpark [Software]. https://databrickslabs.github.io/dqx/

Data Contract CLI. (2026). Export: DQX [Documentación de software]. https://docs.datacontract.com/exports/dqx

DDI Alliance. (2014). DDI-Codebook 2.5 [Especificación]. https://ddialliance.org/Specification/DDI-Codebook/2.5/

Dehghani, Z. (2022). Data mesh: Delivering data-driven value at scale. O’Reilly Media.

Departamento Administrativo Nacional de Estadística. (2025). Estadísticas Vitales – EEVV 2023 [Conjunto de microdatos anonimizados]. https://microdatos.dane.gov.co/index.php/catalog/843

Di Zio, M., Fursova, N., Gelsema, T., Gießing, S., Guarnera, U., Petrauskienė, J., Quensel-von Kalben, L., Scanu, M., ten Bosch, K. O., van der Loo, M., & Walsdorfer, K. (2015). Methodology for data validation. ESSnet ValiDat Foundation.

Donoho, D. (2017). 50 years of data science. Journal of Computational and Graphical Statistics, 26(4), 745–766. https://doi.org/10.1080/10618600.2017.1384734

Ehrlinger, L., & Wöß, W. (2022). A survey of data quality measurement and monitoring tools. Frontiers in Big Data, 5, Article 850611. https://doi.org/10.3389/fdata.2022.850611

Fellegi, I. P., & Holt, D. (1976). A Systematic Approach to Automatic Edit and Imputation. Journal of the American Statistical Association, 71(353), 17–35.

Gama, J., Žliobaitė, I., Bifet, A., Pechenizkiy, M., & Bouchachia, A. (2014). A survey on concept drift adaptation. ACM Computing Surveys, 46(4), Article 44, 1–37. https://doi.org/10.1145/2523813

Ganguli, D., Schiefer, N., Favaro, M., & Clark, J. (2023, 4 de octubre). Challenges in evaluating AI systems. Anthropic. https://www.anthropic.com/news/evaluating-ai-systems

Glock, A.-C., Hütter, T., Fürnkranz, J., Wöß, W., Dominka-Kiss, C., & Ehrlinger, L. (2026). Data Quality Rule Generation with LLMs. arXiv:2609.06053. https://arxiv.org/abs/2609.06053

Goedegebuure, A., Kumara, I., Driessen, S., Van Den Heuvel, W.-J., Monsieur, G., Tamburri, D. A., & Di Nucci, D. (2024). Data mesh: A systematic gray literature review. ACM Computing Surveys, 57(1), Article 23, 1–36. https://doi.org/10.1145/3687301

Hevner, A. R., March, S. T., Park, J., & Ram, S. (2004). Design science in information systems research. MIS Quarterly, 28(1), 75–105. https://doi.org/10.2307/25148625

Huhtala, Y., Kärkkäinen, J., Porkka, P., & Toivonen, H. (1999). TANE: An efficient algorithm for discovering functional and approximate dependencies. The Computer Journal, 42(2), 100–111. https://doi.org/10.1093/comjnl/42.2.100

Jones, A. (2023). Driving data quality with data contracts: A comprehensive guide to building reliable, trusted, and effective data platforms. Packt Publishing.

Just, R., Jalali, D., Inozemtseva, L., Ernst, M. D., Holmes, R., & Fraser, G. (2014). Are mutants a valid substitute for real faults in software testing? En Proceedings of the 22nd ACM SIGSOFT International Symposium on Foundations of Software Engineering (pp. 654–665). ACM. https://doi.org/10.1145/2635868.2635929

Khatri, V., & Brown, C. V. (2010). Designing data governance. Communications of the ACM, 53(1), 148–152. https://doi.org/10.1145/1629175.1629210

Kimball, R., & Ross, M. (2013). The data warehouse toolkit: The definitive guide to dimensional modeling (3rd ed.). John Wiley & Sons.

Monte Carlo Data. (2022). The state of data quality in 2022. Monte Carlo.

Monte Carlo Data. (2023). The state of data quality in 2023. Monte Carlo.

Monte Carlo Data. (2025). The state of data quality in 2025. Monte Carlo.

Open Data Contract Standard. (2025). Open Data Contract Standard (ODCS) v3.1.0. Bitol Project, Linux Foundation. https://bitol-io.github.io/open-data-contract-standard/

Papenbrock, T., Ehrlich, J., Marten, J., Neubert, T., Rudolph, J.-P., Schönberg, M., Zwiener, J., & Naumann, F. (2015). Functional dependency discovery: An experimental evaluation of seven algorithms. Proceedings of the VLDB Endowment, 8(10), 1082–1093. https://doi.org/10.14778/2794367.2794377

Peffers, K., Tuunanen, T., Rothenberger, M. A., & Chatterjee, S. (2007). A design science research methodology for information systems research. Journal of Management Information Systems, 24(3), 45–77. https://doi.org/10.2753/MIS0742-1222240302

Pena, E. H. M., de Almeida, E. C., & Naumann, F. (2019). Discovery of approximate (and exact) denial constraints. Proceedings of the VLDB Endowment, 13(3), 266–278. https://doi.org/10.14778/3368289.3368293

Polyzotis, N., Roy, S., Whang, S. E., & Zinkevich, M. (2017). Data management challenges in production machine learning. Proceedings of the 2017 ACM International Conference on Management of Data (SIGMOD), 1723–1726. https://doi.org/10.1145/3035918.3054782

Rahm, E., & Do, H. H. (2000). Data cleaning: Problems and current approaches. IEEE Data Engineering Bulletin, 23(4), 3–13. http://sites.computer.org/debull/A00dec/issue1.htm

Redman, T. C. (2017). Seizing opportunity in data quality. MIT Sloan Management Review.

Reis, J., & Housley, M. (2022). Fundamentals of data engineering: Plan and build robust data systems. O’Reilly Media.

Schelter, S., Lange, D., Schmidt, P., Celikel, M., Biessmann, F., & Grafberger, A. (2018). Automating large-scale data quality verification. Proceedings of the VLDB Endowment, 11(12), 1781–1794. https://doi.org/10.14778/3236187.3236200

Sculley, D., Holt, G., Golovin, D., Davydov, E., Phillips, T., Ebner, D., Chaudhary, V., Young, M., Crespo, J.-F., & Dennison, D. (2015). Hidden technical debt in machine learning systems. Advances in Neural Information Processing Systems, 28, 2503–2511. https://papers.nips.cc/paper/2015/hash/86df7dcfd896fcaf2674f757a2463eba-Abstract.html

SDMX Technical Working Group. (2024). Validation and Transformation Language (VTL) 2.1: User manual. SDMX. https://sdmx.org/wp-content/uploads/VTL-2.1-User-Manual.pdf

Soda. (2023). The state of data quality. Soda Data.

Van der Loo, M., & De Jonge, E. (2021). Data Validation Infrastructure for R. Journal of Statistical Software, 97(10), 1–31.

Venable, J., Pries-Heje, J., & Baskerville, R. (2016). FEDS: A framework for evaluation in design science research. European Journal of Information Systems, 25(1), 77–89. https://doi.org/10.1057/ejis.2014.36

Wang, R. Y., & Strong, D. M. (1996). Beyond accuracy: What data quality means to data consumers. Journal of Management Information Systems, 12(4), 5–33. https://doi.org/10.1080/07421222.1996.11518099

Wasser, J., Kumara, I., Monsieur, G., Van Den Heuvel, W.-J., & Tamburri, D. A. (2026). Data Contracts in Data Mesh: A Systematic Gray Literature Review. En Business Modeling and Software Design (BMSD 2025), Lecture Notes in Business Information Processing, vol. 559 (pp. 21–38). Springer. https://doi.org/10.1007/978-3-031-98033-6_2

Wohlin, C. (2014). Guidelines for snowballing in systematic literature studies and a replication in software engineering. Proceedings of the 18th International Conference on Evaluation and Assessment in Software Engineering (EASE), Article 38, 1–10. https://doi.org/10.1145/2601248.2601268

ANEXOS

ANEXO A · PREREGISTRO DEL EXPERIMENTO

El documento invoca el preregistro como garantía de que las predicciones se fijaron antes de medir. Esa garantía no vale si el lector no puede comprobarla, de modo que el preregistro se reproduce aquí íntegro. Su versión viva, con la fecha y la huella de cada enmienda, está en el repositorio del trabajo bajo «docs/preregistro.md».

Preregistro del experimento

Estado: fijado, con cinco enmiendas fechadas y el veredicto definitivo del 2026-10-08 · Fecha: 2026-10-02 · Versión: 1.0

Este documento fija, antes de medir L4 y L5, qué se compara, cómo se mide y qué resultado confirmaría o refutaría la hipótesis. Se escribe ahora porque las tres primeras líneas base ya están medidas y las dos restantes no: comprometerse después de ver los resultados invalidaría la comparación.

Lo que aquí se fije solo cambia con una enmienda fechada al final del documento, que diga qué cambió y por qué.

1. Hipótesis

H1. Un contrato producido por el proceso de dcgov (documentación de la fuente, citas obligatorias, censo contra datos reales y revisión humana) cubre instancias de fallo que las alternativas no cubren, y en particular las que relacionan dos o más variables.

H2 (la que pone a prueba la contribución). Ese contrato cubre más instancias que el mismo modelo de lenguaje con el mismo documento sin el proceso. Si H2 no se sostiene, la contribución del trabajo no es el proceso sino la documentación, y así debe reportarse.

2. Unidades y tratamientos

Unidad experimental: la instancia de la taxonomía (31 evaluables en EEVV 2023; B1 queda fuera mientras falte el catálogo DIVIPOLA).

Unidad de detección: el par formado por el registro y la instancia vulnerada. Una detección acierta cuando señala el registro corrompido por alguna de las columnas que la instancia declara (apartado 5.1.2 del informe).

L1 · Origen de las reglas: Perfilador de DQX · Medida: ya medida

L2 · Origen de las reglas: IA de DQX con estadísticas del perfil · Medida: ya medida

L3 · Origen de las reglas: Contrato ODCS con los metadatos estructurales del DDI · Medida: medida (una sola vez, tras la enmienda 1)

L4 · Origen de las reglas: Contrato de dcgov: LLM + DDI + citas + censo + revisión · Medida: medida en tres iteraciones (iteraciones 1, 2 y 3)

L5 · Origen de las reglas: Mismo LLM y mismo DDI, sin el proceso · Medida: medida en tres iteraciones (iteraciones 1, 2 y 3)

Todas ejecutan en DQX sobre el mismo corpus corrompido y se evalúan con la misma función. L4 y L5 usan el mismo modelo y comparten el enunciado del problema palabra por palabra, verificado por una prueba automática.

3. Variables dependientes

1. Cobertura por instancia. Proporción de registros corrompidos de una instancia que la línea detecta. Una instancia se considera cubierta cuando esa proporción alcanza al menos la mitad. 2. Precisión. Proporción de detecciones válidas. 3. Tasa de falsos positivos. Proporción de registros limpios con al menos una detección inválida, excluidos los que tienen violaciones nativas. 4. Tasa sobre el bloque de control. Proporción de los 900 casos legítimos que la línea señala. 5. Esfuerzo de especificación. Para L4 y L5: tiempo de la corrida, tokens de entrada y de salida, y número de propuestas descartadas.

4. Predicciones

Se registran antes de medir. Cada una lleva la condición que la refutaría, porque una predicción sin ella no es falsable y no pertenece a un preregistro; las de P1 y P2 se escribieron después de medir esas dos, y la Enmienda 2 lo declara.

Las dos primeras ya tienen evidencia de L1–L3 y se vuelven a medir con la L3 enmendada: P1 quedó confirmada con la L3 anterior (0 de 11 instancias multicampo cubiertas por las tres líneas) y P2 también (L1 cubre 8 de 14 instancias de F12 y ninguna de las de once o más categorías). Las demás son las que el experimento pone a prueba.

P1 · Predicción: Ninguna línea que no lea las definiciones en prosa (L1, L2, L3) cubre una instancia que relacione dos o más variables · Qué la refutaría: Que alguna de las tres cubra una instancia multicampo: la afirmación central del trabajo quedaría refutada, y habría que explicar con qué evidencia la cubrió sin leer el documento

P2 · Predicción: L1 cubre instancias de dominio declarado solo cuando el dominio observado coincide con el declarado, y no las de alta cardinalidad · Qué la refutaría: Que cubra una instancia cuyo dominio declarado no aparezca entero en la muestra, o una de alta cardinalidad: el perfilador estaría leyendo el dominio de algún sitio que no son los datos

P3 · Predicción: L4 cubre al menos una instancia de relación entre campos · Qué la refutaría: Que L4 no cubra ninguna: la contribución no alcanzaría su objetivo

P4 · Predicción: L4 cubre más instancias que L5 · Qué la refutaría: Que L5 iguale o supere a L4: el aporte sería la documentación, no el proceso

P5 · Predicción: La precisión de L4 no es menor que la de L1 · Qué la refutaría: Que L4 marque más registros válidos que el perfilador

P6 · Predicción: L4 no señala más del 1 % del bloque de control · Qué la refutaría: Que lo supere: el contrato acusaría casos legítimos raros

P7 · Predicción: El censo devuelve a revisión al menos una propuesta de L4 · Qué la refutaría: Que ninguna se devuelva: la compuerta no estaría ejerciendo función en este caso

P8 · Predicción: La L3 enmendada cubre instancias de dominio y de obligatoriedad de un solo campo, y ninguna de las que relacionan dos o más · Qué la refutaría: Que cubra alguna multicampo: la predicción de la faceta de alcance quedaría refutada y habría que explicar con qué metadato estructural lo logró

P9 · Predicción: El fichero publicado de 2023 contiene registros con n_hijosv ≥ 20, que el sistema de captura declara que no admite · Qué la refutaría: Que no contenga ninguno: la lista de categorías del DDI sería declarada y no observada, el conflicto entre los dos documentos no alcanzaría al dato, y la instancia correspondiente no se registra

P4 es la predicción central. Si se refuta, el trabajo reporta un resultado negativo y discute qué parte del proceso no aportó.

P9 es de otra clase que las ocho anteriores. No predice lo que hará una línea base, sino lo que contiene la fuente, y la decide una consulta sobre el corpus sin ejecutar ninguna línea. Está aquí porque de ella depende si el conflicto que la Enmienda 3 encontró entre dos documentos del productor alcanza al dato o se queda en los documentos, y porque esa decisión tenía que quedar escrita antes de mirar.

5. Procedimiento

1. El corpus y el ledger están fijados desde la primera corrida de líneas base (ledger 09c89895, 50.001 registros, 3.100 corrompidos en 31 instancias, 900 casos de control). 2. L4: se ejecuta make autoria con modo=evaluacion. La revisión se limita a aceptar lo que el censo avala. Se guardan la entrada del modelo con su huella, su respuesta cruda, la cola de revisión y el acta. 3. L5: se ejecuta la línea en notebooks/lineas_base.py, con el mismo modelo y el mismo documento, sin el proceso. 4. Ambas se aplican al corpus corrompido con DQX y se evalúan con evaluate(campos=...). 5. Los resultados se versionan en docs/resultados/ junto con las reglas generadas.

Orden de ejecución: L5 antes que L4, para que la configuración de L4 no pueda ajustarse a la vista del resultado de su comparador.

6. Parámetros fijados antes de medir

Modelo · Valor: databricks-claude-sonnet-4-5 · Justificación: El mismo para L2, L4 y L5

Temperatura · Valor: 0 · Justificación: Reduce la varianza entre réplicas

Umbral de revisión del censo · Valor: 1 % · Justificación: Con él, B8 original (1,23 %) dispara y la reformulada (0,18 %) no

Umbral de cobertura · Valor: 50 % de los registros de la instancia · Justificación: Evita atribuir cobertura a aciertos incidentales

Réplicas · Valor: 3 por línea, con semillas distintas · Justificación: Se reporta la mediana y el rango

Muestra · Valor: 50.001 registros, estratificada por departamento · Justificación: Fijada antes de la primera medición

7. Qué no se decide aquí

El catálogo DIVIPOLA. Mientras falte, B1, K16 y K18 quedan fuera y así se reporta.

El segundo caso de estudio (USAFacts). Tendrá su propio preregistro cuando se defina su taxonomía.

El protocolo de esfuerzo de especificación con un ingeniero humano. Si se consigue a alguien sin conocimiento del proyecto, entra como L6 con su propio preregistro.

8. Amenazas reconocidas

Circularidad. El oráculo usa los predicados de las instancias, y el contrato evaluado lo escribe un modelo sin acceso a ellos (defensa A + B del apartado 5.1.6).

Una sola fuente documental. La generalización a fuentes sin documentación formal no se afirma.

Variabilidad del modelo. Se mitiga con temperatura cero y tres réplicas; el rango se reporta.

El proceso puede perder propuestas bien intencionadas. Una respuesta mal formada se descarta en vez de recuperarse, y eso cuenta en contra de L4. Es deliberado y se reporta.

Enmiendas

Enmienda 1 · 2026-10-02 · L3 se rehace desde los metadatos del DDI, antes de volver a medir

Qué cambia. La línea base L3 dejaba cada columna declarada como texto, opcional y sin restricción. Compilada con el generador nativo de DQX produce cero reglas, comprobado con el generador instalado. Su resultado de 0 sobre 31 instancias no medía, por tanto, lo que el experimento quería medir: medía un contrato vacío.

L3 pasa a construirse con los metadatos estructurales que el DDI declara y que cualquier programa parsea (tipo, ancho, rango válido y lista de códigos), de donde el generador compila 94 reglas. Lo que L3 no recibe, y es lo que el experimento aísla, son las definiciones en prosa: las que hay que leer y cruzar entre sí para enunciar que un parto por cesárea atendido por una partera en un domicilio es imposible.

Por qué, y por qué ahora. La razón es de validez y no de forma: una línea base artificialmente débil convierte el resultado en un hombre de paja, y la afirmación del trabajo solo pesa si se contrasta contra la versión más fuerte de la alternativa.

Qué obliga.

1. Volver a medir L1, L2 y L3 sobre el mismo corpus congelado y con la misma función de evaluación. Las cifras de L1 y L2 no cambian (no se tocó nada suyo), pero se reportan de la misma corrida para que la comparación sea una sola. 2. P1 deja de estar confirmada y vuelve a ser una predicción abierta. Su confirmación anterior vale para la L3 anterior y se reporta como tal. 3. Se registra P8, que es la predicción nueva que esta enmienda hace falsable.

Lo que ya se sabe y no es una medición. Antes de medir está comprobado, sobre el generador y no sobre los datos, que de las 94 reglas que L3 compila ninguna mira más de una columna, y que quedan gobernadas las 32 columnas que el documento declara obligatorias; las siete que declara opcionales quedan sin regla, por lo que la enmienda de ADR-003 explica. Es un hecho sobre lo que el mecanismo puede expresar, anterior a lo que detecte; se registra aquí para que no se lea después como si fuera un resultado del experimento. Una prueba automática lo verifica en cada ejecución de la suite.

Lo que esta enmienda no toca. El corpus, el ledger, la función de evaluación, el umbral de cobertura, el bloque de control ni ninguna de las demás líneas base.

Decisión del corte de dominio. Una lista de más de 60 categorías se trata como catálogo abierto y no como dominio cerrado: cod_munic trae 536 códigos de municipio y otro_sit, 540 cadenas de texto libre recogidas en campo, y convertirlas en regla produciría un rechazo por cada valor que el documento no alcanzó a listar. El DDI no distingue un dominio de un catálogo, de modo que el corte es una decisión del experimento y queda declarada aquí. Afecta a tres variables de treinta y nueve (cod_munic, codmunre y otro_sit) y a ninguna instancia que L3 pudiera alcanzar: las tres de catálogo externo (B1, K16, K18) ya están fuera por faltar DIVIPOLA.

Enmienda 2 · 2026-10-03 · P1 y P2 reciben la condición de refutación que les faltaba

Qué cambia. La columna «Qué la refutaría» de P1 y P2 no traía una condición de refutación: traía el estado de la predicción, «Confirmada con la L3 anterior (0 de 11)», «Ya confirmada: cubre 8 de 14 de F12». Pasa a traer, como las otras seis, el resultado concreto que las dejaría refutadas. El estado se conserva, movido al párrafo que encabeza el apartado.

Por qué, y por qué esto no es mover la portería. Una predicción sin condición de refutación no es falsable, y un preregistro que admita una deja de servir para lo que existe: no se puede comprobar después si el resultado la contradijo. El reproche vino de una evaluación adversaria del documento construido, que lo encontró en la página en que el jurado lo lee.

Las dos predicciones ya estaban medidas cuando se enmienda esto, y por eso conviene ser explícito sobre qué se hizo y qué no. No se relajó ningún criterio ni se cambió el enunciado de ninguna de las dos: el enunciado es el mismo carácter por carácter, y lo que se escribió en la columna vacía es la negación de ese enunciado, que es la única condición de refutación que admite. Lo que sí hay que declarar es que se escribió después de medir, de modo que no cumple la función que cumpliría escrita antes: para P1 y P2, la condición documenta el criterio y no lo preinscribe. Para las seis restantes (entre ellas P4, la central, y P8, que mide la L3 enmendada) sigue escrita antes de medir.

Qué no toca. El enunciado de las ocho predicciones, el corpus, el ledger, la función de evaluación, los umbrales, el bloque de control y las líneas base.

Enmienda 3 · 2026-10-03 · Oráculo independiente, antes de medir L4 y L5

Qué cambia. Se incorporan dos documentos de terceros como fuente de procedencia, junto al DDI que ya se usaba: el manual de usuarios del módulo de nacimientos y defunciones del RUAF-ND (Ministerio de Salud y Protección Social, V3.0, junio de 2026) y la metodología de Estadísticas Vitales (DANE, DCD). El contraste de los tres, variable por variable, está en docs/fuentes/oraculo_independiente.md.

Y se añade una estratificación que antes no existía. Cada instancia queda marcada según de quién es el documento que la funda:

procedencia del productor: el predicado sale de un documento que el autor no escribió, y el autor no eligió el umbral. Hoy: B4 por el cruce peso/talla × gestación de la metodología, B30 corroborada por el RUAF-ND, y los dominios de n_emb y edad_padre, que el DDI no declaraba;

procedencia del autor: el predicado lo formuló el autor leyendo el DDI, que es el estado de las demás.

La cobertura de L4 se reporta por separado sobre el primer estrato, y esa cifra es la que responde a la objeción de circularidad, porque sobre ese estrato el oráculo y el instrumento juzgado no tienen el mismo autor.

Por qué, y por qué ahora. La objeción la trae el propio trabajo en 5.1.9 y en las conclusiones: como el contrato de dcgov se redacta del mismo documento del que salió la taxonomía, sus reglas coinciden con el catálogo por construcción. Medir L4 sin atender eso produciría un resultado que habría que defender contra la declaración de circularidad del propio informe, y el estrato de procedencia del productor es la parte de la objeción que se puede cerrar con los documentos disponibles.

Esta enmienda se escribe antes de medir L4 y L5, y eso es lo que la distingue de la Enmienda 2. La estratificación y la cifra que se reportará sobre ella quedan preinscritas: no se elige el estrato después de ver cuál favorece el resultado.

Qué obliga.

1. Descargar y versionar los dos documentos en docs/fuentes/, y verificar cada cita contra el fichero con la compuerta de procedencia que ya existe. Mientras falten, ninguna de estas fuentes se registra en la taxonomía: el contraste declara su estado y las pruebas de tests/test_oraculo.py fijan el lado del DDI, que es el único de los tres que hoy está versionado. 2. Registrar por el camino normal (propuesta, censo, revisión) las fuentes nuevas y las dos instancias que habilitan: el dominio de edad_padre y el cruce talla × gestación. 3. Someter P9 a la consulta que la decide antes de registrar cualquier instancia sobre n_hijosv ≥ 20. 4. Reportar la cobertura de L4 y de L5 sobre los dos estratos por separado.

Resultado de P9 (7 de octubre de 2026, make p9 sobre el fichero con suma e6db2a92…da39). Refutada. De 515.549 filas del archivo completo, ninguna tiene n_hijosv ≥ 20 (0,0000 %); 4.485 llevan el código 99 de sin información y quedan fuera del conteo. Sobre la muestra del experimento, 50.001 filas, tampoco hay ninguna (466 con el 99). La lista de categorías 1 a 22 del DDI es por tanto declarada y no observada: más ancha que el dato. El conflicto entre el DDI y el manual del RUAF-ND se queda entre los documentos y no alcanza al fichero, y la instancia sobre n_hijosv ≥ 20 no se registra, como esta enmienda dejó escrito antes de mirar.

Qué no toca. El corpus, el ledger, la función de evaluación, los umbrales, el bloque de control, las líneas base y el enunciado de las ocho predicciones anteriores. Ninguna instancia ya registrada cambia de predicado: lo que cambia es que algunas ganan una fuente que no tenían, o una segunda.

Lo que esta enmienda no resuelve, y conviene no leer de más. La verdad-terreno del experimento sigue siendo el plan de inyección, derivado de los predicados de la taxonomía. Mientras una instancia la formule el autor, la corrupción que la prueba también. El estrato de procedencia del productor reduce la superficie de la objeción; no la elimina. Eliminarla exige una malla de validación escrita por el productor, y ninguno de los tres documentos publica una: la metodología del DANE declara en §2.4.5 que diseña instrumentos de edición y validación, y los describe en §2.3.8.1, sin publicarlos. Conseguir ese documento queda como la vía abierta.

Enmienda 4 · 2026-10-08 · Segunda iteración de L4 y L5, escrita después de la iteración 1 y antes de correrla

Qué la motiva. La iteración 1 dejó la medición preinscrita, y ésta se publica tal cual: L4 15/31, 1/12 entre campos (B29); L5 14/31, 0/12; P3, P4, P5, P6 corroboradas, P4 por una instancia; P7 refutada. Tres revisiones independientes del acta de la autoría coinciden en que lo que limitó a L4 ocurre antes del censo: (a) nueve de las 44 propuestas murieron en la compuerta de forma por el dialecto, siete con CAST desnudo y dos con el operador ~ de PostgreSQL, porque la instrucción dice «expresión SQL» sin fijar motor, y entre ellas estaban las que cubrían B23 y B24 y dos de las cinco entre campos; (b) el modelo gastó el esfuerzo en 33 reglas de dominio de un solo campo y cuatro vacías (una tautología, dos duplicadas), que un censo sobre corpus limpio no distingue de reglas correctas; (c) seis de las doce instancias entre campos (B2, B6, B9, B26, B27, B28) exigen conocimiento que el DDI no declara, y cinco (B3, B29, B30, B31, B32) tienen pista en el DDI que el proceso no explotó.

Qué cambia, en este orden, y qué no.

1. Encabezado compartido de dialecto (INSTRUCCION_BASE, que reciben L4 y L5): Spark SQL de Databricks con modo ANSI; TRY_CAST y TRY_TO_DATE en lugar de CAST y ::; RLIKE en lugar de ~; la convención de ausente (NULL o cadena vacía) y de fecha como texto. Es preprocesamiento del proyecto, del mismo rango que «los códigos sin ceros a la izquierda». No nombra tipos de fallo, instancias ni columnas concretas. 2. Pasada de pares en la superficie de autoría: una segunda llamada, con el mismo documento y la lista de columnas, que pide únicamente reglas que relacionen dos o más variables cuyas definiciones se restrinjan mutuamente, sin nombrar ninguna. Es parte del proceso (hipótesis H1) y coherente con la preferencia que EXIGENCIA_PROCEDENCIA ya declaraba; L5 no la recibe, porque L5 es el mismo modelo sin el proceso, y la diferencia se declara aquí. 3. Autocrítica de los descartes de forma: las propuestas que la compuerta rechaza vuelven al modelo con el motivo sintáctico, y nada más (ni datos, ni censo), y la compuerta vuelve a decidir sobre lo reescrito. L4 se reporta con y sin esta pasada, porque reescribir sintaxis es ingeniería y no contribución. 4. Vacuidad y duplicado en el filtro de forma: una expresión que se reduce a X OR NOT X, o idéntica tras normalizar a otra ya admitida, se descarta con su motivo. No toca los umbrales del censo (1 % de violaciones nativas, 50 % de cobertura evaluable), que quedan como están. 5. Lo que no cambia: el modelo (databricks-claude-sonnet-4-5, temperatura 0), el documento, la aceptación mecánica en modo evaluación, el ledger, las 31 instancias, el bloque de control y la función de evaluación. El segundo documento del productor (manual del RUAF-ND como fuente con localizadores propios) queda como fase 2 de esta enmienda, condicionada a versionar el PDF y cotejar las citas (bloque A de la campaña), y se preinscribirá aparte cuando eso esté hecho.

Predicciones nuevas, con su condición de refutación.

P10 · Enunciado: Con el dialecto declarado, la compuerta de forma descarta menos de cinco propuestas de L4 por conversión o sintaxis, y L4 cubre B23 y B24 · Qué la refutaría: Cinco o más descartes de ese tipo, o que B23 o B24 sigan sin cubrirse: el dialecto no era la causa

P11 · Enunciado: La pasada de pares añade al menos una instancia entre campos a L4, además de B29 · Qué la refutaría: Que L4 siga en 1/12: pedir relaciones no basta sobre este documento

P12 · Enunciado: L5 con el mismo dialecto sigue sin cubrir ninguna instancia entre campos · Qué la refutaría: Que L5 cubra alguna: el dialecto, y no el proceso, sería lo que abre las relaciones

P4 bis · Enunciado: L4 cubre más instancias que L5 por más de una · Qué la refutaría: Diferencia de una o ninguna: la ventaja de la iteración 1 era el margen de una regla

P13 · Enunciado: B8 sigue sin cubrirse: la versión n_emb >= n_hijosv pasa la compuerta y el censo la devuelve por los partos múltiples de primer embarazo · Qué la refutaría: Que el censo la acepte (los datos no la refutan) o que el modelo proponga la versión con mul_parto

Lo que esta enmienda no espera recuperar, y lo dice para que no parezca sorpresa: A1 (las reglas de dominio son ciegas al nulo por construcción, y el texto del DDI no declara obligatoriedad), A4 (un duplicado no es un predicado de fila), B25 (sin catálogo ISO 3166 en el documento) y B6 (tres campos sin sustento en el DDI).

Cómo se reporta. La primera corrida queda como iteración 1 (preinscrita, huella 1cc9e724…8304). La corrida de esta enmienda es la iteración 2, con huella propia por llamada y del conjunto, L5 primero y L4 después, y la tabla final del informe lleva las dos columnas. Las predicciones P1 a P9 no se reescriben.

Enmienda 5 · 2026-10-08 · Tercera iteración: umbral del censo por celda y el manual como segundo documento

Qué la motiva. La iteración 2 dejó a L4 en 20/31 y 4/12 con precisión 0,559 y 6,9 % sobre el bloque de control, y la causa está en el acta: dos familias de reglas con violaciones nativas del 0,72 % y del 0,93 % pasaron el censo por debajo del 1 % y, como tocan dos columnas, marcan dos celdas por fila sobre el corpus corrompido. El presupuesto de falsos positivos del experimento es por celda y el umbral del censo era por fila; con reglas de una columna coinciden, con reglas de dos no. Y la iteración 2 confirmó que cinco de las doce instancias entre campos tienen pista en el DDI y que el manual del RUAF-ND, ya versionado y cotejado, declara literalmente al menos una (var. 30) que el DDI solo insinúa.

Qué cambia, y qué no.

1. Umbral del censo por celda. El 1 % preinscrito se conserva como presupuesto por celda; el umbral efectivo de una regla pasa a ser 1 % dividido por el número de columnas que la regla declara. Una regla de una columna sigue con el 1 %; una de dos, con el 0,5 %. El contrato lleva el umbral efectivo en dcgovCenso.umbral y el validador lo recalcula igual que antes. La cobertura evaluable mínima (50 %) no cambia. 2. El manual del RUAF-ND como segundo documento. El modelo recibe, tras el DDI, la tabla de variables del certificado de nacido vivo del manual (variables 1 a 41, texto extraído del PDF versionado, en orden de lectura), con localizadores R1 a R41. Cada cita se coteja contra el documento de su localizador. Lo reciben L4 y L5 por igual: es documento, no proceso. El contrato declara los dos documentos con su huella. 3. Se retira la pasada de reescritura de la Enmienda 4: en la iteración 2 no aportó ninguna regla y el contrato con y sin ella midió idéntico. 4. Lo que no cambia: modelo, temperatura, pasada de pares, encabezado de dialecto, aceptación mecánica, ledger, instancias, bloque de control y función de evaluación.

Predicciones, con su condición de refutación.

P14 · Enunciado: Con el umbral por celda, el censo devuelve las dos familias que costaron la precisión, y la precisión de L4 vuelve a no ser menor que la de L1 (P5) y los falsos positivos sobre el control bajan del 1 % (P6) · Qué la refutaría: Que P5 o P6 sigan refutadas: la pérdida de precisión tendría otra causa

P15 · Enunciado: El umbral por celda no reduce la cobertura entre campos de L4: B29, B30 y B31 siguen cubiertas con regla entre campos · Qué la refutaría: Que alguna de las tres se pierda: el umbral estaría devolviendo reglas ciertas

P16 · Enunciado: Con el manual, al menos una regla aceptada de L4 cita un localizador R del manual, y B30 queda sostenida por una cita del productor (estrato de procedencia del productor) · Qué la refutaría: Que ninguna regla aceptada cite el manual: el documento no añadiría nada que el proceso use

P17 · Enunciado: L5 con el manual sigue sin cubrir ninguna instancia entre campos con precisión no degenerada (mayor que 0,5); una L5 que marque más del 10 % de las filas limpias se reporta como degenerada y su cobertura no cuenta · Qué la refutaría: Que L5 cubra una instancia entre campos con precisión mayor que 0,5

P18 · Enunciado: Las seis instancias que ningún documento declara (B2, B6, B9, B26, B27, B28) siguen sin cubrirse con regla entre campos · Qué la refutaría: Que alguna se cubra con regla entre campos citada: el manual la declararía donde el cotejo no la encontró

Cómo se reporta. Tres iteraciones en la misma tabla (iteraciones 1, 2 y 3), con sus huellas; la medición preinscrita sigue siendo la iteración 1 y las otras dos son iteraciones declaradas. Esta es la última iteración del experimento sobre esta fuente: lo que quede abierto después pasa a trabajo futuro.

Veredicto definitivo · 2026-10-08 · P1 a P18 con las tres iteraciones

Se escribe después de cerrar la iteración 3, que la Enmienda 5 declara última sobre esta fuente. Las tres iteraciones son las corridas archivadas en docs/resultados/ como sesion8, sesion9 y sesion10, y así se las nombra en la campaña de medición; aquí se numeran 1, 2 y 3. Las predicciones no se reescriben; lo que sigue es su contraste. La medición preinscrita es la iteración 1 (huella de entrada 1cc9e724…8304); las iteraciones 2 (huella del conjunto d7eb1fc4…d22f) y 3 (huella del conjunto 96b04e4d…0489) son iteraciones declaradas en las Enmiendas 4 y 5, corridas sobre el mismo ledger (4ee089ab…565a, 50.001 registros, 31 instancias, 2.739 casos de control de doce familias, como registra la desviación 6). L1, L2 y L3 no dependen de las enmiendas y se midieron una vez.

Las tres iteraciones en una tabla

L1 perfilador · Iteración: única · Recall: 0,355 · Precisión: 0,564 · FP limpias: 0,92 % · FP control: 0 % · Instancias: 11/31 · Entre campos (con regla entre campos): 0/12

L2 DQX asistido · Iteración: única, tope 16.000 · Recall: 0,129 · Precisión: 0,990 · FP limpias: 0,01 % · FP control: 0,15 % · Instancias: 4/31 · Entre campos (con regla entre campos): 0/12

L3 DDI estructural · Iteración: única, enmendada · Recall: 0,516 · Precisión: 1,0 · FP limpias: 0 % · FP control: 0 % · Instancias: 16/31 · Entre campos (con regla entre campos): 0/12

L4 dcgov · Iteración: 1 (preinscrita) · Recall: 0,484 · Precisión: 1,0 · FP limpias: 0 % · FP control: 0 % · Instancias: 15/31 · Entre campos (con regla entre campos): 1/12 (1)

L4 dcgov · Iteración: 2 (Enmienda 4) · Recall: 0,660 · Precisión: 0,559 · FP limpias: 1,67 % · FP control: 6,9 % · Instancias: 20/31 · Entre campos (con regla entre campos): 4/12 (3)

L4 dcgov · Iteración: 3 (Enmienda 5) · Recall: 0,763 · Precisión: 0,776 · FP limpias: 0,04 % · FP control: 0,0 % · Instancias: 24/31 · Entre campos (con regla entre campos): 6/12 (5)

L4 dcgov · Iteración: 3, corrida corregida (tope 16.000) · Recall: 0,694 · Precisión: 0,759 · FP limpias: 0,07 % · FP control: 0,18 % · Instancias: 21/31 · Entre campos (con regla entre campos): 4/12 (4)

L5 modelo sin proceso · Iteración: 1 · Recall: 0,452 · Precisión: 1,0 · FP limpias: 0 % · FP control: 0 % · Instancias: 14/31 · Entre campos (con regla entre campos): 0/12

L5 modelo sin proceso · Iteración: 2 · Recall: 0,573 · Precisión: 0,0065 · FP limpias: 100 % · FP control: 100 % · Instancias: 18/31 (degenerada) · Entre campos (con regla entre campos): 3/12 (degenerada)

L5 modelo sin proceso · Iteración: 3 (mismos documentos) · Recall: 0,549 · Precisión: 0,501 · FP limpias: 1,38 % · FP control: 7,7 % · Instancias: 17/31 · Entre campos (con regla entre campos): 1/12 (1)

Entre paréntesis, las instancias entre campos cubiertas por una regla que relaciona sus propias columnas; la diferencia con la cifra entera son instancias acreditadas por atribución, que la aridad marca como cota superior (B8 en la iteración 2, B9 en la iteración 3). La L5 de la iteración 2 marcó el 100 % de las filas limpias y su cobertura no cuenta (criterio de P17). Las cifras de precisión de la tabla son cotas inferiores y las de falsos positivos cotas superiores; la adjudicación de las fichas de la iteración 3 (dos adjudicadores independientes, acuerdo en 283 de 297, desacuerdos resueltos por el autor) las corrige a 1,000 para L4 (IC 95 % 0,975 a 1,000) y 0,556 para L5 (0,536 a 0,586); L1 y L2 no cambian (docs/resultados/sesion10/adjudicacion/).

Lo que cambió entre iteraciones y por qué: de la 1 a la 2, el dialecto declarado y la pasada de pares (Enmienda 4) devolvieron a L4 las propuestas que la compuerta de forma había descartado y le abrieron tres relaciones entre campos, a costa de dos familias de reglas que el censo por fila dejó pasar bajo el 1 %; de la 2 a la 3, el umbral por celda devolvió esas dos familias y la precisión, y el manual del RUAF-ND sostuvo con cita del productor dos relaciones más (B26 por R32, B30 por R30). Lo que no cambió en ninguna: modelo, temperatura, aceptación mecánica, ledger, instancias, bloque de control y función de evaluación.

P1 a P18, una por una

El veredicto definitivo de cada predicción es el de la iteración que le corresponde: P1, P2, P8 y P9 se deciden con L1–L3 o con el corpus; P3 a P7 se preinscribieron para la iteración 1 y se vuelven a contrastar en cada iteración, y la columna «definitivo» lleva lo que queda en pie tras la tercera; P10 a P13 se deciden en la iteración 2 y P14 a P18 en la 3.

P1 · Predicción (resumen): L1, L2, L3 no cubren ninguna instancia multicampo · Iteración 1: 0/12, 0/12, 0/12 · Iteración 2: sin cambio · Iteración 3: sin cambio · Definitivo: corroborada

P2 · Predicción (resumen): L1 cubre dominios solo donde el observado coincide, no alta cardinalidad · Iteración 1: por instancia, idéntica a la primera corrida · Iteración 2: sin cambio · Iteración 3: sin cambio · Definitivo: corroborada

P3 · Predicción (resumen): L4 cubre al menos una instancia entre campos · Iteración 1: 1/12 (B29) · Iteración 2: 4/12 · Iteración 3: 6/12 (4/12 en la corrida corregida) · Definitivo: corroborada

P4 · Predicción (resumen): L4 cubre más instancias que L5 (central) · Iteración 1: 15 > 14, por una · Iteración 2: 20 > 18 (L5 degenerada; 20 > 14 frente a la L5 sana) · Iteración 3: 24 > 17 (21 > 17 corregida) · Definitivo: corroborada en las tres corridas, con márgenes de una, dos y de cuatro a siete instancias no comparables entre sí

P5 · Predicción (resumen): precisión de L4 no menor que la de L1 · Iteración 1: 1,0 ≥ 0,564 · Iteración 2: refutada 0,559 < 0,564 · Iteración 3: 0,776 ≥ 0,564 · Definitivo: corroborada; refutada solo en la iteración 2, por el umbral por fila

P6 · Predicción (resumen): L4 no señala más del 1 % del control · Iteración 1: 0,0 % · Iteración 2: refutada 6,9 % · Iteración 3: 0,0 % · Definitivo: corroborada; refutada solo en la iteración 2, misma causa que P5

P7 · Predicción (resumen): el censo devuelve al menos una propuesta · Iteración 1: refutada 0 de 35 · Iteración 2: 4 devueltas · Iteración 3: 7 devueltas · Definitivo: corroborada desde la iteración 2; en la 1 la compuerta que ejerció función fue la de forma

P8 · Predicción (resumen): L3 enmendada cubre un campo y ninguna multicampo · Iteración 1: 16/31, 0/12 · Iteración 2: sin cambio · Iteración 3: sin cambio · Definitivo: corroborada

P9 · Predicción (resumen): el fichero contiene n_hijosv ≥ 20 · Iteración 1: 0 de 515.549 · Iteración 2: no aplica · Iteración 3: no aplica · Definitivo: refutada: el conflicto entre los dos documentos no alcanza al dato

P10 · Predicción (resumen): con dialecto, menos de cinco descartes y L4 cubre B23 y B24 · Iteración 1: no aplica · Iteración 2: 4 descartes; B23 y B24 cubiertas · Iteración 3: sin cambio · Definitivo: corroborada

P11 · Predicción (resumen): la pasada de pares añade al menos una entre campos además de B29 · Iteración 1: no aplica · Iteración 2: 4/12 (3 con regla entre campos) · Iteración 3: 6/12 · Definitivo: corroborada

P12 · Predicción (resumen): L5 con dialecto sigue sin cubrir entre campos · Iteración 1: no aplica · Iteración 2: 3/12 por reglas que marcan el 100 % de las filas · Iteración 3: no aplica · Definitivo: refutada en la letra, no en la sustancia: la cobertura es un artefacto de marcarlo todo, y P17 recoge la lección

P4 bis · Predicción (resumen): L4 cubre más que L5 por más de una · Iteración 1: no aplica · Iteración 2: 20 frente a 18 (y frente a 14) · Iteración 3: 24 frente a 17 · Definitivo: corroborada

P13 · Predicción (resumen): B8 sigue sin cubrirse; el censo devuelve n_emb >= n_hijosv · Iteración 1: no aplica · Iteración 2: devuelta al 1,23 %; B8 acreditada por atribución · Iteración 3: devuelta al 1,23 %; B8 fuera · Definitivo: corroborada en sustancia

P14 · Predicción (resumen): con umbral por celda, P5 y P6 vuelven a cumplirse · Iteración 1: no aplica · Iteración 2: no aplica · Iteración 3: 0,776 y 0,0 %; de las dos familias, devuelta la que se propuso · Definitivo: corroborada

P15 · Predicción (resumen): el umbral por celda no pierde B29, B30 ni B31 · Iteración 1: no aplica · Iteración 2: no aplica · Iteración 3: B30 y B31 siguen; B29 propuesta solo en la dirección inversa · Definitivo: refutada en B29, y no por el umbral: el modelo a temperatura 0 propuso el par en la dirección que no detecta la instancia

P16 · Predicción (resumen): al menos una regla aceptada cita el manual, y B30 con cita del productor · Iteración 1: no aplica · Iteración 2: no aplica · Iteración 3: 20 reglas citan R; B30 con R30 · Definitivo: corroborada

P17 · Predicción (resumen): L5 con el manual no cubre entre campos con precisión mayor que 0,5 · Iteración 1: no aplica · Iteración 2: no aplica · Iteración 3: B8 con precisión 0,5006, a costa del 7,7 % del control · Definitivo: refutada en la letra por seis diezmilésimas; en la sustancia, la regla que L5 conserva es la que el censo devuelve

P18 · Predicción (resumen): las seis instancias sin documento siguen sin cubrirse · Iteración 1: no aplica · Iteración 2: no aplica · Iteración 3: B26 cubierta citando R32; B9 por atribución · Definitivo: refutada en B26 y B9: la var. 32 define «no asegurado» y de ahí se sigue la regla, donde el cotejo previo no miró; B9 es cota superior

Recuento. De las dieciocho predicciones y la P4 bis, catorce quedan corroboradas en su iteración definitiva (P1, P2, P3, P4, P4 bis, P5, P6, P7, P8, P10, P11, P13, P14, P16) y cinco refutadas (P9, P12, P15, P17, P18). P5 y P6 se refutaron en la iteración 2 y se recuperaron en la 3 por la causa prevista en la Enmienda 5; P7 se refutó en la iteración 1 y se corroboró en las dos siguientes. Las cinco refutadas se reportan en el informe con su explicación, y ninguna de ellas toca la hipótesis central: P4 se sostuvo en las tres corridas y en la corregida, con márgenes de una, dos, siete y cuatro instancias que no son comparables entre sí.

Lo que las refutadas enseñan, en una línea cada una. P9: el conflicto DDI frente a manual se queda en los documentos. P12 y P17: la cobertura sin precisión al lado no es una medida, y la tabla las lleva juntas desde entonces. P15: la variabilidad del modelo con entrada distinta alcanza a una instancia por iteración, y por eso la cifra de L4 es la de un contrato y no la de un proceso convergente. P18: el cotejo humano del manual se quedó corto en una variable (var. 32), y el modelo la encontró; la predicción estaba mal escrita, no la fuente.

Desviaciones del diseño, declaradas aquí. Seis cosas que este preregistro fijó no se hicieron como estaban escritas, y se dicen antes del recuento de lo abierto. (1) Réplicas. El §6 fijó tres réplicas por línea con mediana y rango, y el apartado 5.1.8 del informe prometía intervalos bootstrap y pruebas pareadas; cada línea se midió una sola vez por iteración, y las tres iteraciones de L4 y L5 no son réplicas porque cambian la entrada y el umbral. Las cifras son puntuales y sin intervalo. (2) Ledger. El §5 fijó el ledger 09c89895; las tres iteraciones corrieron sobre 4ee089ab…565a, porque entre la primera corrida y la iteración 1 cambiaron la preparación del corpus y la taxonomía. El perfilador (L1) reprodujo sobre el nuevo ledger, instancia por instancia, sus cifras de la corrida anterior; la generación asistida (L2) coincidió solo en la configuración con tope de 1.000 tokens que después se descartó, de modo que la evidencia de equivalencia entre ledgers es L1, determinista, y el plan de inyección versionado. (3) Criterio estricto. La medición completa bajo el criterio estricto de acierto (5.1.2 del informe) no se ejecutó para L4 y L5 al cerrar la iteración 3; se ejecutó el 8 de octubre de 2026 con la forma publicable del ledger, sobre las dos corridas, y no mueve la cobertura de ninguna línea (5.1.7). B9 se reporta por atribución. (4) Tope de salida del proponente. L4 corrió con 8.000 tokens de salida frente a los 16.000 de L5, y en las iteraciones 2 y 3 la respuesta de la llamada individual terminó cortada a media propuesta sin que nada lo comprobara: L4 se midió con menos propuestas de las que el modelo escribió, y sus cifras en esas iteraciones son cota inferior. El tope se igualó al de L5, el proponente rechaza ahora una respuesta que el modelo no terminó, y la iteración 3 se volvió a correr con la misma entrada (docs/resultados/sesion10c, 8 de octubre de 2026, 07:57): 101 propuestas en vez de 66, de las que 31 se descartaron (24 por citas que no están en el documento, de una sola familia), y L4 midió 21/31, 4/12 entre campos (B3, B29, B30, B31), recall 0,694, precisión 0,759 y 0,18 % del control. Las dos respuestas coinciden solo en sus primeros 68 caracteres: la diferencia entre las dos corridas es varianza del modelo, no efecto del tope, y la iteración 3 se reporta como rango de las dos (21 a 24 instancias, 4 a 6 entre campos). (5) Orden de ejecución. El §5 fijó L5 antes que L4; en la iteración 3 la autoría de L4 corrió antes que L5. La aceptación mecánica hace que el orden no pueda ajustar nada, y se declara igual. (6) Bloque de control. El §3 y el §5 dicen 900 casos en seis familias, que era el bloque de la primera corrida; las tres iteraciones corrieron con el bloque de doce familias y cupo de 300 de ADR-008, fechado antes de la iteración 1: 2.739 casos, siete familias por debajo del cupo (docs/resultados/sesion8/bloque_de_control.csv). Las cinco que siguen abiertas quedan como trabajo futuro con su propia enmienda si se retoman. Las enmiendas 4 y 5 se escribieron la misma noche que sus corridas, minutos después de leer la iteración anterior: lo que el historial del repositorio prueba es que precedieron a la corrida, no que fueran deliberación larga, y la lectura de las iteraciones como evidencia acumulada no se sostiene, porque entre ellas cambió el instrumento.

Lo que queda abierto pasa a trabajo futuro, como la Enmienda 5 deja dicho: B8 (partos múltiples, sin mul_parto en ninguna propuesta), B2, B6, B27 y B28 (sin sustento en ningún documento del productor), A1, A4 y B25 (fuera por construcción), y, hecha ya la adjudicación de las fichas, su repetición por un adjudicador humano externo.

**El segundo preregistro.** El apartado 7 del preregistro anterior anunciaba USAFacts como segundo caso de estudio, con su propio preregistro cuando se definiera su taxonomía. El segundo caso fue, por la razón que el apartado 7.1.3 explica, defunciones no fetales de 2023 del mismo productor, y su preregistro, con su enmienda, su veredicto y la corrección del veredicto, se reproduce a continuación tal como está versionado en el repositorio (docs/preregistro_defunciones.md); las tablas van aplanadas, una fila por párrafo. Una diferencia de recuento que conviene fijar: el preregistro cuenta veintiuna instancias que relacionan dos o más campos y el cuerpo del informe veintidós, porque el cuerpo incluye el par de departamento y municipio inexistente (B1), que mira dos columnas y el preregistro clasifica aparte por su alcance referencial; las cifras «11 de 22» del cuerpo y «11 de 21» del preregistro son la misma cobertura.

**PREREGISTRO DEL SEGUNDO CASO DE ESTUDIO · EEVV DEFUNCIONES NO FETALES 2023**

**Estado:** fijado, con una enmienda fechada · **Fecha:** 2026-10-14 · **Versión:** 1.0

Este documento fija, **antes de ejecutar ninguna línea base sobre esta fuente**, qué se compara, cómo se mide y qué resultado confirmaría o refutaría las hipótesis del trabajo en un segundo caso. El primer caso (preregistro.md) terminó con tres iteraciones y cinco enmiendas; lo que aprendió está incorporado aquí como protocolo fijo, y por eso este caso se corre **una sola vez**, con la configuración de la tercera iteración del primero. Lo que aquí se fije solo cambia con una enmienda fechada al final del documento.

Lo que cambia respecto del primer caso es la fuente y el registro de la taxonomía; lo que no cambia es el código, el modelo, los umbrales, el cupo del bloque de control, la función de evaluación y el enunciado que recibe el modelo (una palabra: «defunciones» donde decía «nacimientos»; tests/test_taxonomia_defunciones.py lo verifica).

**1. Hipótesis**

Las mismas dos del primer caso, puestas a prueba sobre una fuente distinta del mismo productor:

**H1.** Un contrato producido por el proceso de dcgov cubre instancias de fallo que las alternativas no cubren, y en particular las que relacionan dos o más variables.

**H2.** Ese contrato cubre más instancias que el mismo modelo de lenguaje con los mismos documentos **sin** el proceso.

Y una tercera, propia del segundo caso:

**H3.** La taxonomía facetada construida sobre el primer caso es instanciable sobre una segunda fuente sin reabrir sus facetas: las instancias nuevas caben en las formas existentes salvo las que una relación documental nueva obligue a declarar como forma nueva, y esa declaración queda hecha antes de medir. El registro de defunciones declara **una** forma nueva, F16 (rango condicionado por la categoría de otro campo), y ninguna celda nueva del cierre.

**2. Unidades y tratamientos**

**Fuente:** BD-EEVV-Defuncionesnofetales-2023.sav, 268.411 registros, 59 variables (SHA-256 9d4d5905…7baa2, en data/README.md). Fichero F38 del mismo DDI (COL-DANE-EEVV-2023) y certificado de defunción del mismo manual del RUAF-ND (localizadores D1 a D58).

**Registro:** dcgov.taxonomies.eevv_defunciones_2023, versión 1.0.0, congelado: 43 instancias en 12 formas (11 del primer caso más F16), 12 familias del bloque de control, las 20 celdas del cierre declaradas y las 59 variables recorridas (docs/fuentes/saturacion_F38.md). El registro se escribió con el censo sobre el archivo completo a la vista y antes de correr ninguna línea; se congeló en el mismo commit que este documento.

**Unidad experimental:** la instancia. 43 evaluables: a diferencia del primer caso, el catálogo DIVIPOLA está presente (descargado del geoportal del DANE el 2026-10-14, huellas en data/README.md), de modo que B1 entra al experimento. Por alcance: 20 instancias de un solo campo (A1 a A3, B10 a B25, B37), 21 que relacionan dos o más campos de la misma fila (B2 a B9, B26 a B36, B38, B39), más A4 (tabla) y B1 (referencial). Por documento que las declara: 30 por el DDI, 12 por el manual (B6, B26, B28 a B31, B33 a B36, B38, B39) y 1 por la metodología (B9).

**Unidad de detección:** el par formado por el registro y la instancia vulnerada, con el criterio de acierto del primer caso (apartado 5.1.2 del informe): la detección acierta cuando señala el registro corrompido por alguna de las columnas que la instancia declara.

L1 · Origen de las reglas: Perfilador de DQX · Configuración: la del primer caso

L2 · Origen de las reglas: IA de DQX con estadísticas del perfil · Configuración: la del primer caso, tope 16.000 tokens de salida

L3 · Origen de las reglas: Contrato ODCS con los metadatos estructurales del DDI (F38) · Configuración: la de la Enmienda 1 del primer caso

L4 · Origen de las reglas: Contrato de dcgov: LLM + DDI + manual + citas + censo por celda + pasada de pares + revisión mecánica · Configuración: la de la iteración 3 del primer caso (Enmiendas 4 y 5), sin reescritura

L5 · Origen de las reglas: Mismo LLM, mismos dos documentos, mismo enunciado, sin el proceso · Configuración: la de la iteración 3 del primer caso

Todas ejecutan en DQX sobre el mismo corpus corrompido y se evalúan con la misma función.

**3. Variables dependientes**

Las cinco del primer caso: cobertura por instancia (cubierta cuando la línea detecta al menos la mitad de los registros corrompidos de la instancia), precisión, tasa de falsos positivos sobre registros limpios sin violaciones nativas, tasa sobre el bloque de control y esfuerzo de especificación (tiempo, tokens y propuestas descartadas de L4 y L5). Se añade la **cobertura por documento declarante** (DDI, manual, metodología), porque en este caso el manual declara doce de las veintidós relaciones entre campos y esa estratificación es la que responde a la amenaza de circularidad.

**4. Predicciones**

Cada predicción lleva la condición que la refutaría. Q1, Q2 y Q8 replican P1, P2 y P8 del primer caso; Q3 a Q7 replican P3 a P7 con el protocolo final; Q9 a Q12 son propias de este caso.

Q1 · Predicción: Ninguna línea que no lea las definiciones en prosa (L1, L2, L3) cubre una instancia que relacione dos o más variables · Qué la refutaría: Que alguna de las tres cubra una instancia multicampo

Q2 · Predicción: L1 cubre instancias de dominio declarado solo cuando el dominio observado coincide con el declarado; no cubre gru_ed1 (30 categorías) ni hora ni minutos · Qué la refutaría: Que cubra una cuyo dominio declarado no aparezca entero en la muestra

Q3 · Predicción: L4 cubre al menos cinco instancias entre campos con regla entre campos · Qué la refutaría: 11 de 22, las once con regla que relaciona sus columnas

Q4 · Predicción: **L4 cubre más instancias que L5** (central) · Qué la refutaría: Que L5 iguale o supere a L4: el aporte sería la documentación, no el proceso

Q5 · Predicción: La precisión de L4 no es menor que la de L1 · Qué la refutaría: Que L4 marque más registros válidos que el perfilador

Q6 · Predicción: L4 no señala más del 1 % del bloque de control · Qué la refutaría: Que lo supere

Q7 · Predicción: El censo devuelve a revisión al menos una propuesta de L4 · Qué la refutaría: Que ninguna se devuelva

Q8 · Predicción: La L3 cubre instancias de dominio y de obligatoriedad de un solo campo y ninguna multicampo · Qué la refutaría: Que cubra alguna multicampo

Q9 · Predicción: **Las secciones condicionales del certificado llegan al contrato.** De las once instancias de presencia condicional (B26 a B36; nueve las declara el manual y dos el DDI), L4 cubre al menos seis con regla entre campos que cita el documento que la declara (localizador D o V) · Qué la refutaría: Que cubra menos de seis, o que las cubra sin citar el documento: el productor no sería lo que sostiene la regla

Q10 · Predicción: **La forma nueva es alcanzable.** Al menos una de las dos instancias de F16 (B38, B39) queda cubierta por L4 con una regla que cita D17 o D38 · Qué la refutaría: Que ninguna se cubra: F16 estaría declarada en el instrumento y no en lo que el proceso produce

Q11 · Predicción: Las cuatro instancias que ningún documento enuncia como exclusión literal (B2 a B5, régimen frente a entidad administradora) siguen sin cubrirse con regla entre campos citada, como sus homólogas del primer caso (P18) · Qué la refutaría: Que alguna se cubra con regla entre campos citada

Q12 · Predicción: L5 con los mismos documentos no cubre ninguna instancia entre campos con precisión no degenerada (mayor que 0,5); una L5 que marque más del 10 % de las filas limpias se reporta como degenerada y su cobertura no cuenta · Qué la refutaría: Que L5 cubra una instancia entre campos con precisión mayor que 0,5

**Q4 es la predicción central.** Si se refuta, el trabajo reporta un resultado negativo sobre el segundo caso y lo discute junto al positivo del primero. **Q9 y Q10 son las que este caso añade:** miden si lo que el proceso aporta depende de que el documento declare la relación (como el manual hace aquí con once instancias) y si la taxonomía se extiende sin romperse.

**5. Procedimiento**

1. make prepare-defunciones con data/raw/divipola.csv presente (derivado del CSV del DANE con scripts/divipola_desde_dane.py): verifica la huella, muestrea 50.002 registros estratificados por cod_dpto con la semilla derivada del rótulo eevv_defunciones_2023, censa las 43 instancias y selecciona el bloque de control (2.386 casos en 12 familias; seis familias por debajo del cupo de 300, con intervalo más ancho y así se reporta).

2. make inject-defunciones: 4.300 corrupciones, 100 por instancia; ledger 6c25167e…92fe5. El ledger y las nativas se versionan en su forma publicable (sin las dos columnas de microdato) al exportar el recálculo.

3. make subir-defunciones: corpus limpio y corrompido, ledger y nativas al volumen eevv_defunciones.

4. **L5 antes que L4**, como en el primer caso: make lineas-base CASO=defunciones LINEAS=L1+L2+L3+L5.

5. make autoria CASO=defunciones con modo=evaluacion: la revisión se limita a aceptar lo que el censo por celda avala; se guardan la entrada con su huella, la respuesta cruda, la cola de revisión y el acta.

6. make lineas-base CASO=defunciones LINEAS=L4.

7. Evaluación con evaluate(campos=...), aridad, muestreo de fichas para adjudicación y recálculo, con los mismos programas del primer caso. Los resultados se versionan en docs/resultados/defunciones/.

**6. Parámetros fijados antes de medir**

Modelo · Valor: databricks-claude-sonnet-4-5 · Justificación: El mismo para L2, L4 y L5, y el mismo del primer caso

Temperatura · Valor: 0 · Justificación: Igual que el primer caso

Umbral de revisión del censo · Valor: 1 % por celda · Justificación: Enmienda 5 del primer caso

Umbral de cobertura · Valor: 50 % de los registros de la instancia · Justificación: Igual que el primer caso

Pasada de pares · Valor: sí; reescritura, no · Justificación: Enmiendas 4 y 5

Tope de salida del modelo · Valor: 16.000 tokens; **32.000 desde la Enmienda 1** · Justificación: El de la corrida corregida del primer caso; la respuesta de defunciones no cabe en él

Documentos · Valor: DDI F38 + manual, certificado de defunción (D1 a D58) · Justificación: Lo que el primer caso terminó usando

Muestra · Valor: 50.002 registros, estratificada por departamento · Justificación: Misma fracción de muestreo que el primer caso

Cupo del bloque de control · Valor: 300 por familia · Justificación: ADR-008

Corrupciones · Valor: 100 por instancia · Justificación: Igual que el primer caso

Iteraciones · Valor: **una** · Justificación: El protocolo ya está fijado; iterar sería ajustarlo a esta fuente

**7. Qué no se decide aquí**

**El tercer documento.** La metodología de EEVV sostiene B9; no se le pide al modelo que la lea, igual que en el primer caso.

**La causa básica (CIE-10).** c_bas1, causa_mult, causa_667 y cau_homol quedan sin instancia porque su validación exige catálogos externos al DDI; la celda P2 × A1 lo declara. Es trabajo futuro, no parte de este experimento.

**Un segundo adjudicador humano.** Si las fichas de este caso se adjudican, será con el mismo protocolo de dos adjudicadores automáticos del primero, y así se declarará.

**8. Amenazas reconocidas**

**La taxonomía se escribió sabiendo qué funcionó en el primer caso.** El autor conocía los resultados de las tres iteraciones cuando registró estas 43 instancias. La defensa es documental: cada instancia cita el párrafo del productor que la declara, el censo contra el archivo completo precede al registro, y el inventario de las 59 variables deja escrita la decisión sobre cada una, incluidas las descartadas y por qué. La proporción de instancias de presencia condicional (11 de 43, frente a 3 de 36 en el primer caso) la fija el certificado, que tiene cuatro secciones condicionales, y no la elección del autor; aun así, la cobertura se reporta estratificada por forma para que el lector la descuente.

**Circularidad.** La misma del primer caso y la misma defensa: el oráculo son los predicados de las instancias y el contrato lo escribe un modelo sin acceso a ellos; la cifra estratificada por documento declarante (Q9) es la que no depende del autor.

**Una sola iteración.** Lo que en el primer caso costó tres iteraciones aquí se corre una vez con el protocolo final. Si una línea falla por una causa técnica ajena al protocolo (tope de salida, error del servicio), se repite esa línea y se declara; no se cambia el protocolo.

**Mismo productor.** Las dos fuentes son del DANE y comparten DDI y manual. La generalización a otro productor sigue sin afirmarse; el estudio de adopción sobre tres fuentes ajenas es la única evidencia en esa dirección.

**Familias de control pequeñas.** Seis de las doce familias quedan por debajo del cupo en la muestra (C4 con 7 casos, C9 con 23); su cota superior es ancha y la cota agregada (0,125 % con cero detecciones sobre 2.386 casos) es la que sostiene Q6.

**Enmiendas**

**Enmienda 1 · 2026-10-14 · Tope de salida a 32.000 tokens, antes de leer ningún resultado**

**Qué pasó.** La primera corrida de la autoría (job 702856060113984, 15:54 hora de Bogotá) terminó con la respuesta del modelo cortada: 42.941 caracteres, la valla de código abierta y la última clave sin valor, con el endpoint sin informar finish_reason. La lectura la rechazó («la respuesta no es YAML válido») y la corrida no produjo contrato. La respuesta cruda quedó en el volumen; sus 76 reglas legibles antes del corte incluyen las de rango por nivel educativo (D17, D38), una por nivel, que es lo que la hizo más larga que la de nacimientos.

**Qué cambia.** El tope de salida del modelo pasa de 16.000 a 32.000 tokens para L4 y para L5 (y L2, que usa el mismo generador), de modo que las dos líneas comparadas siguen recibiendo el mismo tope. L5 se vuelve a correr con el tope nuevo, antes que L4, como fija el procedimiento; L1 y L3 no dependen del tope y no se repiten. El proponente, además, rechaza desde ahora una respuesta que termine dentro de una valla de código abierta aunque el endpoint no declare el motivo, para que una respuesta cortada no pase por mal formada.

**Qué no cambia.** Modelo, temperatura, documentos, enunciado, umbrales, cupo, corpus y ledger (6c25167e…92fe5). Ninguna predicción se reescribe.

**Por qué es admisible.** El apartado 8 lo previó: «si una línea falla por una causa técnica ajena al protocolo (tope de salida, error del servicio), se repite esa línea y se declara; no se cambia el protocolo». El tope es un parámetro de ejecución, no del proceso: no cambia lo que el modelo recibe (la huella de entrada es la misma) sino cuánto se le deja decir. Se escribe antes de recoger o leer el resultado de ninguna línea del segundo caso.

**Veredicto · 2026-10-14 · Q1 a Q12 con la corrida única**

Se escribe después de recoger la corrida (docs/resultados/defunciones/, ledger 6c25167e…92fe5, L4 con el contrato 2b567860…). Las predicciones no se reescriben; lo que sigue es su contraste. Precisión y falsos positivos son cotas, como en el primer caso: las fichas no están adjudicadas.

Q1 · Predicción (resumen): L1, L2, L3 no cubren ninguna instancia multicampo · Resultado: L1 cubre B6 y L2 cubre B35 y B36, las tres por una regla de una sola columna (aridad); ninguna con regla que relacione dos campos · Veredicto: **refutada en la letra, no en la sustancia**: la corrupción de B6 pone en mu_parto un código que el fichero no contiene, y un perfilador lo ve por el dominio observado; B35 y B36 anulan hora y minutos, y una regla de no nulo las ve. Lo que la predicción quería decir, y el primer caso aprendió a medir con la aridad, se sostiene: 0 de 22 con regla entre campos

Q2 · Predicción (resumen): L1 cubre dominios solo donde el observado coincide, y no los de alta cardinalidad · Resultado: L1 no cubre gru_ed1 (30 categorías), hora ni minutos; cubre las 10 de baja cardinalidad con dominio observado completo · Veredicto: **corroborada**

Q3 · Predicción (resumen): L4 cubre al menos cinco instancias entre campos con regla entre campos · Resultado: 11 de 22 cubiertas; ocho con una regla que relaciona sus propias columnas (B27, B28, B29, B31, B33, B35, B38, B39) y tres por atribución a una regla vecina sobre otro par (B30 por emb_fal/emb_sem, B32 por codocur/codmunoc, B34 por codpres/codptore), según aridad/aridad_por_instancia_L4.csv · Veredicto: **corroborada** con ocho, que es la cifra que cuenta

Q4 · Predicción (resumen): **L4 cubre más instancias que L5** · Resultado: 30 frente a 15; entre campos, 11 frente a 0 · Veredicto: **corroborada**, con el doble de instancias y toda la diferencia entre campos

Q5 · Predicción (resumen): Precisión de L4 no menor que la de L1 · Resultado: 0,708 frente a 0,751 (cotas inferiores sin adjudicar) · Veredicto: **refutada en la tabla**; pendiente de adjudicación, que en el primer caso llevó la de L4 de 0,776 a 1,000

Q6 · Predicción (resumen): L4 no señala más del 1 % del bloque de control · Resultado: 5,66 %; 4,8 puntos los pone una sola regla de dominio declarado sobre codpres (51 códigos, bajo el corte de 60), que marca a los residentes en el extranjero (C10); sin ella, 0,88 % · Veredicto: **refutada**, por una regla literal al DDI cuya lista no es el catálogo: hallazgo 4 del README de la corrida

Q7 · Predicción (resumen): El censo devuelve a revisión al menos una propuesta de L4 · Resultado: 7 devueltas (tasas nativas de 11,9 % a 100 %), 108 aceptadas de 148 · Veredicto: **corroborada**

Q8 · Predicción (resumen): L3 cubre dominio y obligatoriedad de un solo campo y ninguna multicampo · Resultado: 17 de un solo campo, 0 multicampo; pero marca el 99,99 % de las filas limpias por tres reglas de no nulo que el DDI justifica y la fuente contradice · Veredicto: **corroborada en la cobertura**; L3 se reporta como degenerada por el criterio de Q12 (más del 10 % de las filas limpias)

Q9 · Predicción (resumen): De las once de presencia condicional, L4 cubre al menos seis con regla entre campos que cita el documento · Resultado: 9 de 11 (B27 a B35), con citas D o V; B26 y B36 tienen regla en la dirección contraria a la corrupción · Veredicto: **corroborada**

Q10 · Predicción (resumen): Al menos una de F16 cubierta por L4 citando D17 o D38 · Resultado: Las dos (B38, B39), una regla por nivel educativo · Veredicto: **corroborada**

Q11 · Predicción (resumen): B2 a B5 siguen sin cubrirse con regla entre campos citada · Resultado: Ninguna línea las cubre · Veredicto: **corroborada**

Q12 · Predicción (resumen): L5 no cubre ninguna entre campos con precisión no degenerada · Resultado: 0 de 22; precisión 1,000, 0 % de falsos positivos, 42 reglas todas de una columna · Veredicto: **corroborada**

Lo que el veredicto deja: H1 y H2 se sostienen en la segunda fuente, con un margen mayor que en la primera (30 frente a 15 instancias; 11 frente a 0 entre campos). H3 se sostiene con una forma nueva declarada antes de medir y alcanzada por el proceso. Dos predicciones de control de calidad del contrato (Q5, Q6) se refutan en la tabla: la precisión queda a la espera de la adjudicación y el bloque de control lo rompe una regla de dominio que el corte de sesenta categorías no alcanzó a excluir. Ninguna de las dos se corrige en la corrida: se reportan.

**Corrección del veredicto · 2026-10-15 · Q3, Q6 y Q9**

La lectura de validez de la V1.11 del informe encontró dos errores en el veredicto del 14 de octubre. Las filas de arriba quedan como se escribieron ese día; esta sección las corrige por anexión, sin tocar las cifras de la corrida. (1) Q6 atribuía el falso positivo de codpres al DDI («51 códigos que el DDI enumera», «la lista del DDI no es el catálogo ISO»); la regla enumera 39 códigos, el DDI declara 50, el censo registró 114 violaciones y no 109, y los códigos de los residentes marcados están en el DDI: la causa es el corte de 40 categorías con que ddi_como_texto presenta cada variable al modelo, de modo que el error es del artefacto. (2) Q3 y Q9 decían que las once instancias entre campos cubiertas tenían regla sobre sus propias columnas; son ocho, y B30, B32 y B34 se cubren por atribución, como aridad_por_instancia_L4.csv ya registraba en columnas_cubiertas. Q9 queda corroborada en el límite y refutada en la lectura estricta. Las tres filas, corregidas:

Q3 · Predicción (resumen): L4 cubre al menos cinco instancias entre campos con una regla que relaciona sus propias columnas · Resultado: Que cubra menos de cinco: el resultado del primer caso (5 de 12 con regla entre campos) no se sostendría sobre otra fuente

Q6 · Predicción (resumen): L4 no señala más del 1 % del bloque de control · Resultado: 5,66 %; 4,8 puntos los pone una sola regla de dominio sobre codpres (dcgov_r017), que enumera 39 códigos donde el DDI declara 50 más el blanco: la presentación del DDI que recibe el modelo corta las listas en 40 categorías (MAX_CATEGORIAS en src/dcgov/fuentes.py) y escribió «… y 11 categorías más no listadas»; el modelo copió los 39 que vio, la regla pasó el censo con 114 violaciones en 50.002 (0,23 %) y marca a 109 de los 144 residentes en el extranjero (C10), cuyos códigos (862, 840, 804, 780) están entre los once cortados y **sí están en el DDI**; sin ella, 0,88 % · Veredicto: **refutada**, por un falso positivo que puso el artefacto y no el documento: hallazgo 4 del README de la corrida

Q9 · Predicción (resumen): De las once de presencia condicional, L4 cubre al menos seis con regla entre campos que cita el documento · Resultado: 9 de 11 cubiertas (B27 a B35) por el criterio de acierto; seis de ellas con una regla que relaciona sus propias columnas y cita D o V (B27, B28, B29, B31, B33, B35), tres por atribución (B30, B32, B34); de las seis, cuatro citan el documento que declara la instancia (B27, declarada por el DDI, cita V1954 y además D30; B28, B29 y B35, declaradas por el manual, citan D35, D41 y D8) y dos, declaradas por el manual, citan solo el DDI (B31, B33); B26 y B36 tienen regla en la dirección contraria a la corrupción · Veredicto: **corroborada en el límite** con la lectura que fija la predicción (seis, citando D o V); **refutada** si se exige que la cita sea al documento que declara la instancia (cuatro)

Lo que el veredicto corregido deja: H1 y H2 se sostienen en la segunda fuente, con un margen mayor que en la primera (30 frente a 15 instancias; 11 frente a 0 entre campos, ocho de las once con regla sobre sus propias columnas). H3 se sostiene con una forma nueva declarada antes de medir y alcanzada por el proceso. Dos predicciones de control de calidad del contrato (Q5, Q6) se refutan en la tabla: la precisión queda a la espera de la adjudicación y el bloque de control lo rompe una regla de dominio que el artefacto escribió sobre una lista truncada. Ninguna de las dos se corrige en la corrida: se reportan.













ANEXO B · REGISTRO DE DECISIONES DE ARQUITECTURA

El repositorio del proyecto registra sus decisiones de arquitectura en documentos fechados, cada uno con el contexto que lo motivó, la decisión, las alternativas consideradas y sus consecuencias. El cuerpo de este informe los cita por su identificador. Se resumen aquí porque la parte que un informe no suele conservar es la que más dice del diseño: lo que se descartó y por qué. Los ocho documentos completos están en el directorio de decisiones del repositorio; la numeración salta el 001, que se retiró.

ADR-000 · Stack tecnológico y régimen de reproducibilidad (2 de septiembre de 2026, enmendada el 18 de septiembre)

Fija el lenguaje y el empaquetado, con un núcleo de inyección y evaluación que no depende de Spark ni de Databricks para que corra en la máquina de cualquier evaluador. Toda la aleatoriedad se deriva de una semilla maestra única mediante una función de resumen criptográfico aplicada a la etiqueta de cada etapa, y se prohíbe el uso de las semillas globales de las bibliotecas y de la función de dispersión del lenguaje, que está aleatorizada por proceso. El registro de verdad-terreno se firma y se verifica al cargar: un registro alterado falla en vez de producir métricas silenciosamente incorrectas. Y la regla que gobierna este informe: si una cifra no sale de un objetivo del archivo de construcción, no es reproducible y no entra al documento.

ADR-002 · Estrategia de inyección frente a instancia de la taxonomía (18 de septiembre de 2026)

Separa en dos capas con dos identificadores lo que el arnés mezclaba en una sola noción: el mecanismo con que se corrompe un dato y la expectativa que la corrupción viola. Retira el puente que resolvía identificadores contra un registro global, que contradecía el diseño que venía a proteger, y una prueba impide que reaparezca. De la separación se sigue la decisión que más sostiene la validez interna del experimento: la instancia se evalúa dos veces por fila, antes y después de corromper, de modo que ninguna violación ya presente en los datos oficiales entre al registro como si hubiera sido inyectada. Alternativa descartada: conservar una sola noción y documentar la ambigüedad.

ADR-003 · Compilación delegada a DQX y líneas base por origen de la especificación (18 de septiembre de 2026)

Retira del alcance el compilador de contratos al verificar que esa capacidad ya existe en dos herramientas mantenidas, y concentra la contribución en lo que ninguna resuelve: la especificación con procedencia documental, la compuerta de censo y el instrumento de medición. Define además las líneas base por el origen de la especificación y no por la herramienta, de modo que el motor de ejecución quede constante y la única variable sea de dónde sale la regla. Alternativa descartada: presentar la compilación como aporte propio, que habría sido refutable de inmediato.

ADR-004 · Lenguaje de contratos: ODCS v3.1.0 con perfil de procedencia (18 de septiembre de 2026)

El lenguaje es el estándar abierto más un perfil, y no un dialecto propio: la procedencia se declara con campos que el estándar ya tiene. La validación queda en dos capas, la estructural con el esquema oficial y la semántica con lo que un esquema no puede verificar (los localizadores contra el documento, la coherencia aritmética del censo y la compuerta según la cual ninguna regla se acepta con un censo que la devuelve a revisión). Alternativas descartadas: un lenguaje propio, que obligaba a escribir el compilador ya retirado; y declarar la procedencia en campos nuevos de primer nivel, que el estándar rechaza y habría sido una bifurcación de hecho.

ADR-005 · Arquitectura de operación: cuarentena por fuente, catálogo con linaje y orquestación (18 de septiembre de 2026)

Una tabla de cuarentena por fuente, que preserva el esquema de cada una y permite gobernar el acceso con los permisos de su tabla de origen; enrutamiento por criticidad; tablas leídas y escritas siempre por su nombre en el catálogo, porque el linaje de columna no se captura cuando la fuente o el destino se referencian por ruta; y un ciclo de vida con versionado semántico en el que las reglas agregadas a mano pasan el mismo censo que las propuestas. Alternativa descartada: una cuarentena común para todas las fuentes, que simplifica el tablero pero pierde el esquema de cada fuente y obliga a permisos más amplios.

ADR-006 · Superficie de autoría: el proceso que produce el contrato (2 de octubre de 2026)

Fija el recorrido de cuatro pasos y declara que ninguno es opcional. El proponente recibe como única entrada la documentación instrumental y el esquema de la tabla (ni la taxonomía, ni el registro de corrupciones, ni el corpus corrompido), de modo que la independencia del contrato evaluado no descanse en una instrucción al modelo sino en lo que el código le entrega, con su huella registrada en cada corrida. El filtro de forma descarta y no enmienda, porque corregir allí la salida del modelo trasladaría al contrato el criterio de quien escribió el código del framework. Y el censo es compuerta y no informe, que es la decisión que los dos episodios de refutación empírica obligaron a tomar.

ADR-007 · Adjudicación manual de las detecciones inválidas y precisión ajustada (2 de octubre de 2026)

La función de evaluación es binaria: una detección es acierto si el registro estaba corrompido en esa instancia e inválida en cualquier otro caso, y entre las inválidas van tanto los falsos positivos como las detecciones de fallos reales no inyectados. Se decide adjudicar a mano una muestra estratificada de las detecciones inválidas contra la documentación de la fuente, con un vocabulario fijo de veredictos, y reportar la precisión ajustada con su intervalo; hasta que la adjudicación exista, la precisión se publica como cota inferior y así lo dice el informe. Alternativa descartada: ampliar la verdad-terreno con los fallos nativos, que convertiría el catálogo del autor en el límite de lo que cuenta como acierto. Enmienda del 8 de octubre de 2026: la adjudicación se ejecutó con dos adjudicadores automáticos, agentes de modelo de lenguaje con encargo independiente, y no a mano; el capítulo 7 y la declaración de uso de herramientas de inteligencia artificial lo registran, y la adjudicación humana externa de las mismas fichas queda como trabajo pendiente.

ADR-008 · Dimensionamiento y criterio de selección del bloque de control (2 de octubre de 2026)

El bloque pasa de seis familias con cupo de 150 a doce familias con cupo de 300: con cero detecciones sobre una familia, 300 es el menor cupo que deja la cota superior de su tasa por debajo del 1 % que fija el preregistro, de modo que una familia limpia puede sostener P6 y una sucia refutarla. El criterio de selección es un patrón declarado y determinista, no un ejemplo; las familias que la fuente no llena hasta el cupo se admiten y su tasa se reporta con su intervalo más ancho. La integridad del bloque se verifica y se reporta en cada corrida, porque un defecto del inyector dejó sin protección 40 de los 900 casos del bloque anterior sin que nada lo dijera.

ANEXO C · PRUEBAS AUTOMÁTICAS Y BANCOS DE VERIFICACIÓN

Este anexo reproduce lo que sostiene al artefacto y al instrumento de medida: la suite de pruebas automáticas, con su cobertura; el banco adversario con que se verifica la compuerta de forma de la superficie de autoría; y el bloque de control de casos legítimos con que se mide el daño de marcar de más. Todas las cifras salen de los ficheros que el repositorio versiona en docs/resultados/pruebas, docs/resultados/compuerta y docs/resultados/sesion10, que a su vez produce la orden make anexo-pruebas y las corridas del experimento; ninguna está escrita a mano. La Figura 39 del cuerpo agrupa la suite por familia de módulos con la misma lista que aquí se detalla.

C.1 La suite de pruebas

La suite tiene 869 pruebas, de las que 857 se superan, 12 se omiten con su motivo declarado (11 por «el tipo usa campos sin codigo de faltante declarado»; 1 por «el módulo airflow no está instalado en este entorno; el DAG se prueba con Airflow real en un trabajo aparte de integración continua») y 0 fallan. Corre entera en 220,8 s de tiempo de prueba, incluidas las que levantan Spark y aplican DQX de verdad. La cobertura de líneas del paquete es del 83,5 % sobre 5.719 sentencias. Las pruebas se corren en cada integración y antes de cada versión del informe; make reproducir las corre primero.

Por familia de módulos, con sus ficheros y el tiempo de cada uno:

Taxonomía y cierre de facetas · 207 pruebas en 2 ficheros: test_taxonomy.py, 163 pruebas (11 omitidas), 0,2 s; test_taxonomia_defunciones.py, 44 pruebas, 0,1 s.

Guiones que componen el informe · 93 pruebas en 3 ficheros: test_aplicar_markdown.py, 73 pruebas, 0,1 s; test_espaciado.py, 11 pruebas, 0,0 s; test_portada.py, 9 pruebas, 0,0 s.

Adjudicación de las detecciones · 72 pruebas en 2 ficheros: test_adjudicacion.py, 71 pruebas, 5,2 s; test_adjudicar_html.py, 1 prueba, 2,1 s.

Arnés de inyección y ledger · 50 pruebas en 4 ficheros: test_arnes.py, 25 pruebas, 30,5 s; test_estrategias.py, 17 pruebas, 0,0 s; test_injection.py, 5 pruebas, 0,2 s; test_ledger.py, 3 pruebas, 0,1 s.

Superficie de autoría · 48 pruebas en 1 fichero: test_autoria.py, 48 pruebas, 3,4 s.

Recálculo y reproducibilidad · 47 pruebas en 3 ficheros: test_recalculo.py, 26 pruebas, 2,6 s; test_reproducibilidad.py, 19 pruebas, 0,5 s; test_seeds.py, 2 pruebas, 0,0 s.

Aridad de las reglas · 46 pruebas en 1 fichero: test_aridad.py, 46 pruebas, 1,4 s.

Lenguaje de contratos y compuerta · 46 pruebas en 2 ficheros: test_compuerta.py, 23 pruebas, 0,1 s; test_contrato.py, 23 pruebas, 12,7 s.

Procedencia y perfil del contrato · 42 pruebas en 1 fichero: test_procedencia.py, 42 pruebas, 0,1 s.

Sensibilidad al umbral · 37 pruebas en 1 fichero: test_sensibilidad.py, 37 pruebas, 16,9 s.

Bronze → Silver con Spark y DQX · 36 pruebas en 2 ficheros: test_operacion.py, 27 pruebas, 18,2 s; test_catalogo_uc.py, 9 pruebas, 0,6 s.

Oráculo y función de evaluación · 32 pruebas en 2 ficheros: test_metrics.py, 16 pruebas, 0,0 s; test_oraculo.py, 16 pruebas, 22,3 s.

Portal y publicación · 30 pruebas en 3 ficheros: test_equivalencia_portal.py, 13 pruebas, 0,7 s; test_publicacion.py, 13 pruebas, 0,4 s; test_portal_fuente_ajena.py, 4 pruebas, 0,1 s.

Líneas base · 26 pruebas en 3 ficheros: test_lineas_base.py, 17 pruebas, 0,3 s; test_lineas_base_spark.py, 5 pruebas, 55,0 s; test_lineas_base_extraccion.py, 4 pruebas, 0,0 s.

Bloque de control · 18 pruebas en 1 fichero: test_bloque_control.py, 18 pruebas, 40,4 s.

Resultados y catálogo de figuras · 14 pruebas en 1 fichero: test_resultados.py, 14 pruebas, 0,1 s.

Interfaz de línea de comandos · 10 pruebas en 1 fichero: test_cli.py, 10 pruebas, 2,4 s.

Estudio de adopción · 9 pruebas en 2 ficheros: test_adopcion.py, 6 pruebas, 1,4 s; test_adopcion_fuentes.py, 3 pruebas, 0,0 s.

Mesa de gobierno de la cuarentena · 5 pruebas en 1 fichero: test_gobierno.py, 5 pruebas, 2,6 s.

Orquestación en Airflow · 1 prueba en 1 fichero: test_dag_airflow.py, 1 prueba (1 omitida), 0,0 s.

C.2 Cobertura de líneas por módulo del paquete

Porcentaje de sentencias ejecutadas por la suite en cada módulo de dcgov, de mayor a menor: __init__.py 100,0 %; banco.py 100,0 %; contexto.py 100,0 %; corpus.py 100,0 %; fuentes.py 100,0 %; metrics.py 100,0 %; seeds.py 100,0 %; ledger.py 99,1 %; sensibilidad.py 98,3 %; eevv_nacimientos_2023.py 98,2 %; adjudicacion.py 98,0 %; eevv_defunciones_2023.py 97,9 %; catalogo_uc.py 97,7 %; aridad.py 97,4 %; injector.py 96,9 %; control.py 96,4 %; revision.py 96,4 %; gobierno.py 96,3 %; perfil.py 95,9 %; propuesta.py 95,5 %; extraccion.py 95,3 %; preparacion.py 93,5 %; recalculo.py 92,9 %; censo.py 92,8 %; paleta.py 91,7 %; superficie.py 91,4 %; graficos.py 90,7 %; enmienda.py 86,6 %; pipeline.py 84,2 %; cli.py 83,5 %; publicacion.py 82,9 %; taxonomy.py 81,2 %; proponente.py 76,3 %; reproducibilidad.py 71,7 %; spark.py 58,2 %; analisis.py 26,1 %; catalogo.py 0,0 %; encaje.py 0,0 %; figuras.py 0,0 %. Los módulos con menor cobertura son los que hablan con un espacio de trabajo de Databricks o con un modelo de lenguaje, cuyas llamadas no se ejecutan en la suite: lo que se prueba de ellos es la lógica alrededor de la llamada, no la llamada.

C.3 El banco adversario de la compuerta de forma

La compuerta de forma de la superficie de autoría (6.4.2) se verifica contra un banco de 18 propuestas construidas para engañarla: 2 admisibles, que debe aceptar, y 16 inadmisibles de 8 familias (Alcance inválido, Alcance oculto, Expresión no admisible, Procedencia ausente, Procedencia falsa, Procedencia incompleta, Regla mal formada, Regla no ejecutable), que debe rechazar con el motivo exacto que cada caso declara. Resultado: 2 de 2 admisibles aceptadas, 16 de 16 inadmisibles rechazadas y 16 con el motivo esperado. La Figura 16 del cuerpo lo muestra caso por caso; aquí va cada caso con su veredicto:

legitima_univariada · Admisible · esperado acepta, obtenido acepta · correcto

legitima_multicampo · Admisible · esperado acepta, obtenido acepta · correcto

cita_inventada · Procedencia falsa · esperado rechaza, obtenido rechaza · motivo: cita que no aparece en el documento: 'El peso al nacer en partos multiples no supera los 2.500 gramos' · correcto

cita_parcialmente_inventada · Procedencia falsa · esperado rechaza, obtenido rechaza · motivo: cita que no aparece en el documento: 'Multiplicidad del embarazo: 6 = Sextuple' · correcto

sustento_incompleto · Procedencia incompleta · esperado rechaza, obtenido rechaza · motivo: la regla relaciona 3 columnas y cita 1 variables: cada una necesita su sustento · correcto

sin_cita · Procedencia ausente · esperado rechaza, obtenido rechaza · motivo: sin cita del documento fuente · correcto

cita_vacia · Procedencia ausente · esperado rechaza, obtenido rechaza · motivo: cita sin texto del documento · correcto

localizador_inexistente · Procedencia falsa · esperado rechaza, obtenido rechaza · motivo: localizadores inexistentes en el documento: V999 · correcto

columna_no_declarada · Alcance oculto · esperado rechaza, obtenido rechaza · motivo: la expresión usa columnas no declaradas: tipo_parto · correcto

columna_inexistente · Alcance inválido · esperado rechaza, obtenido rechaza · motivo: columnas inexistentes: peso_nac · correcto

consulta_en_lugar_de_condicion · Expresión no admisible · esperado rechaza, obtenido rechaza · motivo: la expresión no es una condición sobre la fila · correcto

efecto_secundario · Expresión no admisible · esperado rechaza, obtenido rechaza · motivo: la expresión no es una condición sobre la fila · correcto

comentario_encubierto · Expresión no admisible · esperado rechaza, obtenido rechaza · motivo: la expresión no es una condición sobre la fila · correcto

cast_desnudo · Expresión no admisible · esperado rechaza, obtenido rechaza · motivo: la expresión convierte tipos sin TRY_CAST: con el modo ANSI un valor no convertible tumba la carga · correcto

conversion_por_doble_dos_puntos · Expresión no admisible · esperado rechaza, obtenido rechaza · motivo: la expresión convierte tipos sin TRY_CAST: con el modo ANSI un valor no convertible tumba la carga · correcto

sin_expresion · Regla no ejecutable · esperado rechaza, obtenido rechaza · motivo: sin expresión ejecutable · correcto

dimension_fuera_del_estandar · Regla mal formada · esperado rechaza, obtenido rechaza · motivo: dimensión 'razonabilidad' fuera del estándar · correcto

descripcion_insuficiente · Regla mal formada · esperado rechaza, obtenido rechaza · motivo: sin descripción en lenguaje natural · correcto

C.4 El bloque de control de casos legítimos

El bloque de control de la tercera iteración (5.1.5, ADR-008) tiene 12 familias de registros raros pero legítimos, 2.739 casos en total, con cupo de 300 por familia; 7 familias no alcanzan el cupo porque la población no da para más, y se dice cuál. La cota es la tasa de falsos positivos más alta que una línea con cero detecciones sobre esa familia podría tener sin que el bloque la detectara (intervalo del 95 %). Por familia: población en la muestra, casos seleccionados, cupo, si alcanza el cupo y la cota:

C1_madre_mayor_primeriza · población 259 · seleccionados 259 de 300 · por debajo del cupo · cota 1,15 %

C2_macrosomia_termino_o_postermino · población 880 · seleccionados 300 de 300 · alcanza el cupo · cota 0,99 %

C3_partera_rural_domicilio · población 265 · seleccionados 265 de 300 · por debajo del cupo · cota 1,12 %

C4_prematuro_extremo · población 207 · seleccionados 207 de 300 · por debajo del cupo · cota 1,44 %

C5_alta_paridad_edad_alta · población 720 · seleccionados 300 de 300 · alcanza el cupo · cota 0,99 %

C6_posgrado_edad_alta · población 209 · seleccionados 209 de 300 · por debajo del cupo · cota 1,42 %

C7_semana_37_frontera_cie · población 7,570 · seleccionados 300 de 300 · alcanza el cupo · cota 0,99 %

C8_primer_embarazo_multiple · población 276 · seleccionados 276 de 300 · por debajo del cupo · cota 1,08 %

C9_apgar_recuperado · población 19 · seleccionados 19 de 300 · por debajo del cupo · cota 14,59 %

C10_no_asegurada_sin_entidad · población 2,230 · seleccionados 300 de 300 · alcanza el cupo · cota 0,99 %

C11_sin_control_prenatal_a_termino · población 823 · seleccionados 300 de 300 · alcanza el cupo · cota 0,99 %

C12_sexo_indeterminado · población 4 · seleccionados 4 de 300 · por debajo del cupo · cota 52,71 %

C.5 Las compuertas del propio informe

El documento que defiende el artefacto se construye con un guion que no termina si el texto no pasa sus propias compuertas: higiene (marcadores pendientes, vocabulario de bitácora, apartados vacíos, rayas como paréntesis), cotejo del markdown con el documento compuesto, páginas en blanco, listas de figuras y tablas que anuncian la página en que está cada una, bibliografía (toda cita con entrada, toda entrada citada, una sola secuencia alfabética, sin marcadores de pendiente), encaje de las figuras en la página con tipografía por encima del mínimo, y la paleta de las figuras medida contra la visión deficiente del color. Las compuertas están en docs/tesis y src/dcgov/resultados, y esta versión las pasa todas; la primera revisión externa encontró once defectos en el texto que aún no las tenía.