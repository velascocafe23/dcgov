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

Este trabajo diseña y evalúa dcgov, un marco de contratos de datos con procedencia documental para la frontera entre las capas Bronze y Silver de una arquitectura de medallón en Databricks. Su tesis es que la documentación de la fuente es un artefacto ejecutable: de ella se derivan reglas que relacionan variables, cada una con su cita, y la cita llega hasta la fila desviada a cuarentena. Sigue Design Science Research sobre los microdatos de Estadísticas Vitales de nacimientos de Colombia de 2023. Sus piezas son una taxonomía facetada de fallos, un perfil de ODCS v3.1.0, una superficie de autoría en la que un modelo propone reglas, una compuerta verifica la procedencia y un censo contra el corpus limpio refuta las falsas, y una capa de operación sobre DQX y Spark.

La evaluación compara cinco líneas sobre el mismo corpus corrompido, en un experimento preinscrito. Ninguna de las tres líneas que no leen la documentación alcanza una sola de las doce instancias que relacionan dos o más campos. En la tercera de tres iteraciones declaradas, corrida dos veces con la misma entrada, el contrato del proceso cubre de veintiuna a veinticuatro de treinta y una, de cuatro a seis entre campos, con precisión de 0,76 a 0,78 y señalando como mucho el 0,18 % de los casos legítimos de control; el mismo modelo con los mismos documentos y sin el proceso cubre diecisiete, una entre campos, conservando una regla que acusa el 7,7 % de los casos legítimos. La medición preinscrita dio quince frente a catorce. Son cifras de una corrida por línea, sin más réplica que la segunda corrida de la tercera iteración y sin intervalo salvo en la precisión ajustada por dos adjudicadores automáticos, pendiente de una adjudicación humana. Cinco de las diecinueve predicciones se refutaron y todas se reportan con su explicación.

Palabras clave: contratos de datos, calidad de datos, gobierno de datos, procedencia, arquitectura de medallón, Databricks, Design Science Research, Estadísticas Vitales.





ABSTRACT



Tools that derive their quality rules from the data state them one column at a time, and none derives them from the instrument's documentation. That leaves out, by construction, the failures that exist only in the relationship between variables, whose definition is in the documentation and not in the data.

This work designs and evaluates dcgov, a data contract framework with documentary provenance for the boundary between the Bronze and Silver layers of a medallion architecture on Databricks. Its thesis is that source documentation is an executable artifact: rules relating variables are derived from it, each with its citation, and the citation reaches the row diverted to quarantine. It follows Design Science Research on the 2023 Colombian Vital Statistics microdata on live births. Its parts are a faceted taxonomy of failures, a profile of ODCS v3.1.0, an authoring surface in which a model proposes rules, a gate verifies provenance and a census against the clean corpus refutes the false ones, and an operations layer on DQX and Spark.

The evaluation compares five baselines over the same corrupted corpus, in a preregistered experiment. None of the three baselines that do not read the documentation reaches a single one of the twelve instances relating two or more fields. In the third of three declared iterations, run twice on the same input, the process's contract covers twenty-one to twenty-four of thirty-one, four to six cross-field, with a precision of 0.76 to 0.78 and flagging at most 0.18 % of the legitimate control cases; the same model with the same documents and without the process covers seventeen, one cross-field, by keeping a rule that flags 7.7 % of the legitimate cases. The preregistered measurement gave fifteen against fourteen. They are single-run figures, with no replicate other than the second run of the third iteration and no interval except for the precision adjusted by two automated adjudicators, pending human adjudication. Five of the nineteen predictions were refuted and all are reported with their explanation.

Keywords: data contracts, data quality, data governance, provenance, medallion architecture, Databricks, Design Science Research, Vital Statistics.



INTRODUCCIÓN



Un dato puede estar mal sin que ninguno de sus valores lo esté.

Esa frase, que parece un juego, describe el problema que este trabajo aborda y explica por qué las herramientas disponibles no lo resuelven. Un registro de nacimiento puede declarar un parto por cesárea, atendido por una partera, ocurrido en un domicilio. Ninguno de los tres códigos está fuera de su catálogo. Ninguno está vacío. Ninguno tiene el tipo equivocado. Cualquier verificación aplicada a cada columna por separado lo deja pasar, y sin embargo el registro es imposible: el instrumento que lo produjo define esas tres variables de modo que esa combinación no puede ocurrir. El fallo no está en un valor; está en la relación entre tres, y la información que lo convierte en un fallo no está en la tabla sino en el documento que define las variables.

El problema importa porque esos registros no se quedan quietos. En una arquitectura de medallón, los datos entran por una capa Bronze que los recibe tal como llegan y avanzan hacia una capa Silver donde se los considera aptos para el consumo. Lo que atraviesa esa frontera sin ser visto se convierte en el insumo de un tablero, de un indicador o de un modelo, y para entonces el error ya no es un error de datos sino una decisión mal tomada. Detectarlo allí cuesta mucho más que detectarlo al entrar, y esa diferencia de costo es la que da nombre al principio de gobernanza shift-left: mover la verificación hacia la izquierda del flujo, hacia el momento en que todavía es barata.

Las plataformas actuales han hecho bien la mitad del camino. Databricks ofrece con DQX una biblioteca que perfila una tabla, propone reglas y las ejecuta sobre Spark; el estándar abierto ODCS da un lenguaje para declarar lo que una tabla promete; los catálogos registran el linaje de columna a columna. Lo que falta no es dónde escribir la regla ni cómo ejecutarla: falta de dónde sacarla. Un perfilador aprende de la distribución que observa, de modo que solo puede proponer reglas que esa distribución ya contiene; y una regla que relaciona tres variables no está en la distribución marginal de ninguna de las tres, y los perfiladores evaluados solo examinan marginales. Una exploración propia sobre los microdatos de Estadísticas Vitales de Colombia lo mostró sin ambigüedad: el perfilador produjo noventa y una reglas, todas sobre una sola columna, y ninguna detectó las inconsistencias entre campos que el instrumento del productor excluye explícitamente.

La hipótesis de este trabajo es que esa información existe, está escrita y no se está usando. Los institutos de estadística publican la documentación de sus instrumentos: el DDI de Estadísticas Vitales define cada variable, enumera sus categorías y explica qué significa cada código. De ahí salen las reglas que el perfilado no puede inducir. Pero sacarlas de ahí plantea de inmediato dos dificultades que el trabajo toma como problema central y no como detalle de implementación.

La primera es la procedencia. Si un modelo de lenguaje lee el documento y propone reglas, hace falta poder comprobar que cada regla dice lo que el documento dice, y no lo que el modelo supuso. Una cita bien formada pero inventada entraría al contrato presentándose como fundamento, y eso dejaría sin sentido a todo el proceso. De ahí que en el lenguaje de contratos de este trabajo cada regla esté obligada a declarar el localizador de la variable que la sustenta, que ese localizador se verifique contra el documento, y que acompañe a la regla hasta la fila que desvía a cuarentena: un revisor tiene que poder ir de una fila rechazada al párrafo que explica por qué, sin salir de la tabla.

La segunda es que el documento también se equivoca, o más bien, la lectura del documento se equivoca. Durante el desarrollo apareció el caso que terminó dando forma al artefacto. La definición de dos variables (número de hijos nacidos vivos y número de embarazos) sugiere de inmediato una regla: los hijos no pueden superar a los embarazos. La regla cita el documento, es plausible y es falsa: una madre de gemelos primerizos tiene dos hijos y un solo embarazo. Sobre los registros oficiales la regla fallaba en seiscientos quince casos, ninguno de ellos erróneo. La corrección no vino de los datos ni del modelo, sino de una tercera definición del mismo documento, la multiplicidad del embarazo. De ese episodio sale la regla de trabajo que gobierna el artefacto entero: el documento propone y los datos refutan. Ninguna regla entra a un contrato sin haber sido contrastada contra el corpus limpio, y una que ya viola demasiados registros oficiales vuelve a revisión humana antes de gobernar nada.

El trabajo persigue cuatro objetivos específicos. El primero, caracterizar qué formas de fallo permite detectar la documentación y cuáles no, con una taxonomía facetada que pueda predecir (antes de medir) dónde se va a quedar corta cada herramienta. El segundo, diseñar el lenguaje en el que esos contratos se escriben, como perfil de un estándar abierto y no como formato propio. El tercero, construir el artefacto que produce esos contratos y los opera sobre la frontera Bronze–Silver. El cuarto, evaluarlo frente a las alternativas con un instrumento de medida que un tercero pueda repetir.

Ese cuarto objetivo impuso la decisión metodológica más costosa del trabajo. Medir si una herramienta detecta fallos exige saber cuáles hay, y en datos reales no se sabe. El trabajo construye entonces un arnés de inyección: toma una muestra estratificada de registros oficiales, anota en un ledger con huella criptográfica qué registro se corrompió y según qué instancia, y mide a todas las herramientas contra ese mismo registro. Añade además un bloque de control de configuraciones raras pero legítimas (una madre primeriza de edad avanzada, un parto atendido por partera en zona rural dispersa) porque la mitad del valor de un detector semántico está en no destruir información válida, y una herramienta que marca mucho no es necesariamente una herramienta que detecta bien.

El documento está organizado de la manera que esa cadena sugiere. El capítulo 2 plantea el problema y lo sitúa con evidencia propia y ajena. El capítulo 3 fija los objetivos. El capítulo 4 recorre el estado del arte y delimita qué parte del problema sigue abierta. El capítulo 5 expone la metodología y el diseño experimental, con el preregistro de las predicciones y las amenazas reconocidas. El capítulo 6 describe el artefacto, pieza por pieza y con las decisiones de diseño que lo explican. El capítulo 7 presenta los resultados medidos y dice con la misma claridad qué no se ha medido todavía. Los capítulos 8 y 9 discuten los límites y concluyen.

Conviene decir desde aquí lo que este trabajo no afirma. No afirma que un modelo de lenguaje escriba mejores reglas que una persona. No afirma que la documentación baste: el caso de los seiscientos quince registros lo refuta. Y no afirma todavía que su proceso aporte por encima de la mera disponibilidad del documento, porque esa es precisamente la comparación que queda por hacer y cuyo resultado, favorable o no, el preregistro compromete a reportar.

PLANTEAMIENTO DEL PROBLEMA



PROBLEMA

Planteamiento

En las organizaciones que han adoptado arquitecturas Lakehouse sobre Databricks, los equipos de Ingeniería de Datos descubren los incidentes de calidad de manera tardía y reactiva: cuando un tablero muestra cifras anómalas, cuando un modelo degrada su desempeño o cuando un usuario de negocio reporta inconsistencias. Como consecuencia, la organización incurre en sobrecostos de remediación, reprocesa pipelines completos, toma decisiones sobre información errónea y erosiona la confianza en sus datos. Buena parte del tiempo del equipo se consume investigando y corrigiendo fallos originados aguas arriba, en el punto de ingesta, en lugar de generar valor analítico.

El hecho problemático observable es, entonces, el alto costo y la lentitud con que estas organizaciones detectan y remedian fallos de calidad de datos en pipelines Bronze→Silver, junto con su limitada capacidad para impedir que cambios disruptivos de esquema o de distribución se propaguen hasta los consumidores río abajo. La evidencia de la industria respalda la magnitud del fenómeno: los ingenieros de datos dedican alrededor del 40 % de su tiempo a evaluar o verificar la calidad de los datos, y la detección de un incidente toma cuatro horas o más en el 75 % de los casos, con una resolución promedio de nueve horas (Monte Carlo Data, 2022). Un estudio posterior muestra que el problema se agrava con el tiempo: el porcentaje de equipos que tarda cuatro horas o más en detectar un incidente subió del 62 % al 68 %, y el tiempo promedio de resolución pasó de nueve a quince horas de un año a otro (Monte Carlo Data, 2023).

Causas

El problema central no obedece a una sola causa, sino a un conjunto de factores estructurales en la operación de los pipelines Lakehouse:

Schema drift no controlado: las fuentes modifican estructuras —renombran columnas, cambian tipos, eliminan campos— sin notificación formal, y los pipelines downstream fallan o producen resultados incorrectos sin alerta temprana.

Data drift estadístico no monitoreado: las distribuciones de los datos cambian gradualmente y afectan a modelos analíticos y predictivos sin que existan mecanismos sistemáticos de vigilancia continua.

Origen aguas arriba de los fallos: dos tercios de los ingenieros consideran que los datos de mala calidad en la fuente son la causa raíz de los incidentes, lo que subraya la importancia de validar al inicio del pipeline (Soda, 2023).

Propiedad y responsabilidad difusas: no se documenta formalmente quién responde por un dataset, cuáles son sus garantías de servicio ni los procedimientos ante incumplimientos.

Despliegue de cambios sin coordinación: no se clasifica entre cambios compatibles y rupturas, ni se notifica a los consumidores afectados.

Especificación y vigilancia en planos separados: la plataforma integró en el catálogo la vigilancia no supervisada de frescura, volumen y deriva, pero no el acuerdo que declara qué debe cumplirse ni de dónde sale esa exigencia, de modo que las métricas operativas siguen viviendo aparte, sin integración con el catálogo de datos ni con el gobierno.

Evidencias

El impacto económico del problema está documentado de forma consistente. Gartner, en su Magic Quadrant for Data Quality Solutions, estima un costo promedio de USD 12,9 millones anuales por mala calidad de datos a partir de una encuesta a 154 clientes de referencia de 16 proveedores (Chien & Jain, 2020). En el mismo sentido, una investigación de MIT Sloan estima que las compañías pierden entre el 15 % y el 25 % de sus ingresos anuales por mala calidad de datos (Redman, 2017). A escala de empresa, las encuestas de la industria reportan que más de la mitad de los encuestados indica que el 25 % o más de los ingresos está expuesto a problemas de calidad de datos —con un promedio de ingresos afectados del 31 %— y que el 74 % afirma que son los usuarios de negocio quienes detectan primero los problemas la mayor parte del tiempo (Monte Carlo Data, 2025).

La carga operativa es igualmente severa: una encuesta a cerca de 100 ingenieros de datos encontró que el 61 % dedica la mitad o más de su tiempo a atender problemas de datos, y los propios ingenieros describen los procesos actuales de detección y corrección como lentos e ineficientes, basados en cadenas de correos y recreación manual de datos desde la fuente (Soda, 2023). En conjunto, la evidencia sostiene que el problema no es la talla del equipo, sino la naturaleza reactiva de la tarea y la ausencia de validación en el punto de ingesta.

En el plano colombiano, la adopción acelerada de plataformas Lakehouse en banca, salud, retail y gobierno supera la madurez de las prácticas de gobierno de datos, mientras que la Ley 1581 de 2012 sobre protección de datos personales exige niveles de trazabilidad y gobierno que los pipelines actuales raramente garantizan de forma auditable (Congreso de la República de Colombia, 2012).

A la evidencia documental se suma una exploración empírica efectuada por el autor sobre los microdatos de Estadísticas Vitales del Departamento Administrativo Nacional de Estadística correspondientes al año 2023 (Departamento Administrativo Nacional de Estadística, 2025). Sobre una muestra estratificada por departamento de 50.001 registros de nacidos vivos se contrastaron relaciones entre campos derivadas de las definiciones del propio instrumento. Entre los registros que corresponden a un primer embarazo con parto simple, 37 declaran dos hijos nacidos vivos, situación que las definiciones de ambas variables excluyen y que ninguna verificación aplicada sobre una columna individual permite advertir. La misma exploración mostró que la formulación inmediata de la regla, según la cual el número de hijos nacidos vivos no puede exceder el de embarazos, resulta falsa en 615 registros, explicados en su mayoría por partos múltiples, lo que anticipa que la dificultad no reside únicamente en ejecutar verificaciones sino en especificarlas correctamente. El ejercicio evidencia que la detección tardía de fallos de calidad no constituye una problemática circunscrita a los entornos empresariales privados, sino que alcanza igualmente a los registros administrativos oficiales que sustentan la estadística pública nacional.



JUSTIFICACIÓN

La realización del presente proyecto encuentra su justificación en los beneficios que su desarrollo proyecta sobre tres ámbitos complementarios e interdependientes: el académico, el práctico-organizacional y el profesional. La articulación de estos tres planos evidencia no solo la pertinencia del trabajo, sino también su contribución sostenible al conocimiento, al tejido productivo y a la formación especializada en el país.

Elegí este problema porque lo encontré midiéndolo. Ejecuté el perfilador automático de DQX sobre una muestra de 50.001 registros de los microdatos de Estadísticas Vitales de 2023 y produjo noventa y una reglas, todas sobre una sola columna, ninguna capaz de expresar una relación entre campos; además incorporó como admisibles varios de los valores erróneos presentes en los datos perfilados, porque induce la restricción de lo observado y no de lo declarado. Ese resultado negativo, obtenido sobre registros oficiales y no sobre un ejemplo construido, es la justificación de este trabajo, y delimita su aporte en la especificación y no en la ejecución. Lo que el trabajo no puede prometer, y por tanto no promete aquí, es una reducción del tiempo de los equipos técnicos: el diseño experimental no instrumenta el esfuerzo de especificación ni el tiempo de remediación, y así se declara en el capítulo de limitaciones.

Desde la perspectiva académica, el proyecto se inscribe en un campo de estudio incipiente cuya producción formal resulta aún limitada. Si bien la temática ha recibido amplia atención en la literatura divulgativa y en la documentación de carácter comercial, el cuerpo de investigación arbitrada y empíricamente sustentada permanece notablemente escaso, situación que se acentúa en el contexto académico colombiano. La revisión preliminar de los repositorios institucionales de las principales universidades del país no evidencia trabajos de grado que aborden esta materia con un enfoque de evaluación empírica y rigor metodológico. En consecuencia, el proyecto aporta un artefacto sometido a experimentación controlada y a validación cuantitativa, cuyos resultados, además de ser verificables, constituyen un punto de partida para investigaciones posteriores. La decisión de divulgar el resultado como software de acceso abierto, acompañado de la publicación de los datos que sustentan su evaluación, asegura la reproducibilidad del estudio y habilita a la comunidad científica para verificar, replicar y extender sus hallazgos. Este compromiso con la ciencia abierta fortalece la producción investigativa de la Universidad Pontificia Bolivariana y abre la posibilidad de divulgación en escenarios editoriales especializados de reconocimiento internacional.

Desde la perspectiva práctica y organizacional, el proyecto ofrece una solución de aplicación directa para las organizaciones que gestionan volúmenes considerables de información en sus procesos analíticos. El artefacto propuesto habilita la identificación temprana y automatizada de las inconsistencias en la información, en contraste con los esquemas convencionales en los que tales inconsistencias se advierten únicamente cuando ya han incidido sobre decisiones, reportes o procesos derivados. De esta capacidad se desprenden beneficios tangibles: la reducción del esfuerzo destinado a la corrección de errores, el incremento de la confianza depositada en la información que respalda la toma de decisiones, y la trazabilidad de la expectativa que cada verificación comprueba, que hoy rara vez queda escrita en ninguna parte en lugar de la atención reactiva de incidentes. De manera complementaria, la solución contribuye a que las organizaciones evidencien el cumplimiento de las disposiciones normativas vigentes en materia de tratamiento y protección de datos, en tanto provee registros trazables y auditables sobre la gestión de la información, aspecto de creciente relevancia para los sectores regulados de la economía nacional.

Desde la perspectiva profesional, el proyecto consolida la trayectoria de su autor en un área caracterizada por una elevada demanda y una limitada disponibilidad de talento especializado en Colombia y en la región latinoamericana. La iniciativa permite, asimismo, que la experiencia adquirida en el ejercicio profesional se transforme en una contribución original y formalizada para la disciplina, articulando el conocimiento práctico con el rigor propio de la investigación de posgrado.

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

Definición y naturaleza interdisciplinar

La Ciencia de Datos es un campo de conocimiento orientado al aprendizaje a partir de los datos, cuya consolidación como disciplina autónoma responde a una larga maduración antes que a una aparición súbita. Más de cincuenta años atrás, John Tukey anticipó la existencia de una ciencia aún no reconocida cuyo objeto de interés era el aprendizaje a partir de los datos, una intuición que autores posteriores como Cleveland y Wu retomaron al proponer que la estadística académica expandiera sus fronteras más allá del modelado teórico (Donoho, 2017). Donoho (2017), en su influyente revisión histórica, conceptualiza la Ciencia de Datos no como una mera rama de la estadística, sino como un campo más amplio que la contiene y que incorpora de manera central el escalamiento computacional necesario para operar sobre grandes volúmenes de información. En esta visión, la disciplina se define por la actividad de personas que aprenden de los datos y por el esfuerzo sistemático de mejorar esa actividad de forma fundamentada en evidencia.

El rasgo definitorio de la Ciencia de Datos es su naturaleza interdisciplinar. No se trata de una sola tradición intelectual, sino de la confluencia de varias: la tradición probabilística e inferencial de la estadística, las preocupaciones algorítmicas y de diseño de sistemas propias de las ciencias de la computación, y el conocimiento del dominio en el que se plantean las preguntas. Esta convergencia explica que la disciplina sea descrita, de forma recurrente en la literatura, como la intersección entre estadística, computación y experticia de dominio, y que su valor no resida únicamente en los métodos, sino en el uso de esos métodos en el contexto de un problema concreto.

Disciplinas que la componen: estadística, computación y conocimiento de dominio

El primer pilar es la estadística, que aporta el aparato formal para razonar bajo incertidumbre: la inferencia, la cuantificación de la variabilidad, el diseño de experimentos y la prueba de hipótesis. El segundo pilar es la computación, que provee las estructuras de datos, los algoritmos y las arquitecturas de sistemas que permiten almacenar, mover y procesar información a escalas que desbordan la capacidad de las herramientas estadísticas tradicionales. El tercer pilar, frecuentemente subestimado, es el conocimiento de dominio, que determina qué preguntas son relevantes, cómo interpretar los resultados y qué significa que un dato sea correcto en un contexto particular. La ausencia de cualquiera de estos tres componentes empobrece el ejercicio: la estadística sin computación no escala, la computación sin estadística carece de rigor inferencial, y ambas sin dominio producen análisis técnicamente correctos pero sustantivamente vacíos.

Es pertinente notar que la formulación clásica de Donoho (2017) excluye explícitamente de su tipología la componente de ingeniería, esto es, las actividades de construcción de los sistemas que mueven y distribuyen los datos a distintas escalas. Precisamente esa componente, la Ingeniería de Datos, es la que ha cobrado protagonismo creciente en la práctica contemporánea y la que enmarca el presente proyecto, según se desarrolla en la sección siguiente.

El ciclo de vida del dato

El dato no es un objeto estático, sino que recorre una trayectoria desde su origen hasta su consumo, trayectoria que suele describirse como ciclo de vida. Una primera fase es la captura e ingesta, en la que los datos se generan en sistemas fuente heterogéneos y se trasladan hacia los sistemas analíticos. Esta fase es crítica porque las decisiones que se toman en ella, en particular las relativas a qué se valida y qué se deja pasar, condicionan la confiabilidad de todo lo que ocurre aguas abajo. Una segunda fase es el almacenamiento y procesamiento, donde los datos se persisten, se transforman y se preparan para el análisis. Una tercera fase comprende el análisis, el modelado y el consumo, en la que los datos se convierten en información accionable mediante exploración, visualización, modelos predictivos o tableros de control. Las distintas ramas de la Ciencia de Datos intervienen con distinta intensidad en cada fase, y el proyecto que aquí se plantea se concentra deliberadamente en las dos primeras, esto es, en garantizar la calidad del dato en el momento de su ingesta y conformación, antes de que llegue al consumo analítico.

Las ramas de la Ciencia de Datos

Dentro del campo se distinguen comúnmente tres grandes áreas de especialización. La analítica de datos se ocupa de describir, diagnosticar y, en su versión más avanzada, anticipar fenómenos a partir de datos estructurados, con énfasis en la generación de conocimiento para la toma de decisiones. La inteligencia artificial y el aprendizaje automático se orientan a construir sistemas que aprenden patrones y realizan predicciones o clasificaciones, frecuentemente sobre datos de alta dimensionalidad. El Big Data, por su parte, agrupa las tecnologías y arquitecturas que hacen viable operar sobre volúmenes, velocidades y variedades de datos que exceden la capacidad de los sistemas convencionales. Estas ramas no son compartimentos estancos, sino que se solapan y se nutren mutuamente; el presente proyecto se inscribe principalmente en la rama de Big Data, en tanto aborda la infraestructura de datos sobre arquitecturas distribuidas, con componentes transversales de analítica para la evaluación cuantitativa de su impacto.

Big Data y la datasfera contemporánea

El fenómeno del Big Data suele caracterizarse mediante un conjunto de dimensiones conocidas como las cinco V. El volumen se refiere a la escala de los datos. La velocidad alude al ritmo al que se generan y deben procesarse, incluyendo el procesamiento en tiempo real. La variedad describe la heterogeneidad de los formatos, que abarcan datos estructurados, semiestructurados y no estructurados. La veracidad apunta a la confiabilidad y exactitud de los datos. El valor remite a la utilidad efectiva que se extrae de ellos. De estas cinco dimensiones, la veracidad resulta especialmente crítica para los fines de este proyecto, pues es la que conecta el Big Data con la problemática de la calidad: un mayor volumen y una mayor velocidad de datos de baja veracidad no producen valor, sino que amplifican el riesgo de decisiones erróneas. El crecimiento de la datasfera, lejos de resolver el problema de la confiabilidad, lo agrava, en la medida en que cada vez más datos fluyen a través de pipelines sin mecanismos formales que garanticen el cumplimiento de las expectativas de quienes los consumen. Esta tensión entre la escala creciente y la confiabilidad decreciente es la que motiva, en última instancia, el desarrollo de marcos de contratos de datos con observabilidad activa que se aborda en las secciones posteriores.

Ingeniería de Datos

Definición y alcance de la disciplina

La Ingeniería de Datos constituye la disciplina encargada del diseño, la construcción y el mantenimiento de los sistemas que gestionan el ciclo de vida de los datos desde su origen hasta su consumo. Reis y Housley (2022) la definen como el desarrollo, la implementación y el mantenimiento de sistemas y procesos que transforman datos crudos en información consistente y de alta calidad, apta para habilitar usos posteriores como la analítica, la ciencia de datos o el aprendizaje automático. Su alcance abarca las etapas sucesivas mediante las cuales el dato es generado en los sistemas fuente, ingerido, almacenado, transformado y, finalmente, servido a los consumidores que lo requieren. A diferencia de disciplinas orientadas al análisis, cuyo propósito es extraer conocimiento del dato, la Ingeniería de Datos se ocupa de garantizar que ese dato llegue de manera confiable, oportuna y estructurada a quienes lo utilizan, de modo que su materia prima son los datos en bruto y su producto es información dispuesta para el consumo analítico. Esta orientación sitúa a la disciplina como el fundamento sobre el cual se construyen las capacidades analíticas de una organización: la confiabilidad, la calidad y la observabilidad de los datos se establecen precisamente en esta capa, y de su solidez depende la validez de todo uso posterior de la información.

El rol del ingeniero de datos y sus responsabilidades

El ejercicio de la Ingeniería de Datos descansa sobre una base técnica altamente especializada, orientada a garantizar el flujo correcto, continuo y eficiente de los pipelines que sostienen el ciclo de vida del dato. Reis y Housley (2022) organizan estas responsabilidades en dos dimensiones complementarias. La dimensión técnica comprende el dominio de las etapas de generación, ingesta, almacenamiento, transformación y servicio, así como la operación de las tecnologías que las soportan; en este plano, el ingeniero de datos actúa con frecuencia como integrador de componentes y servicios más que como programador de soluciones desde cero, y debe aplicar a su trabajo la misma disciplina propia de la ingeniería de software, esto es, el versionado, las pruebas y el despliegue controlado, en lugar de recurrir a desarrollos aislados y carentes de gobierno. La dimensión de negocio, por su parte, exige comprender a los consumidores de los datos, traducir las necesidades organizacionales en requisitos técnicos y poseer el conocimiento de dominio suficiente para que la información entregada resulte significativa. A ambas dimensiones subyace el concepto de madurez de datos, entendido como el grado de desarrollo de una organización en la gestión de su información, el cual condiciona el alcance del rol y, sobre todo, la capacidad de identificar las necesidades de los consumidores y trasladarlas técnicamente a quienes producen los datos. De este modo, el ingeniero de datos no solo asegura la calidad, la seguridad y la eficiencia que permiten a las organizaciones confiar en el flujo de información, sino que también garantiza la disponibilidad requerida para maximizar el aprovechamiento de los datos, articulando así las expectativas del consumidor con las obligaciones del productor.

Pipelines de datos

El pipeline de datos constituye la pieza fundamental del ejercicio de la Ingeniería de Datos. Reis y Housley (2022) lo describen como la combinación de arquitectura, sistemas y procesos que trasladan los datos a través de las etapas de su ciclo de vida. Se trata de un proceso orquestado, dinámico, ordenado y observable que materializa de manera activa dicho ciclo: establece de forma segura las conexiones con los distintos orígenes, aplica las reglas de transformación —de formatos, tipologías y reglas de negocio— y dispone finalmente la información conforme a las necesidades de consumo. En el marco de una arquitectura por capas, estas transformaciones progresivas conducen el dato desde su ingesta hasta su disposición analítica, de modo que el pipeline opera como el vehículo mediante el cual el dato adquiere, etapa tras etapa, la calidad y la estructura requeridas para su aprovechamiento.

La forma en que un pipeline integra los datos responde habitualmente a uno de dos patrones clásicos, ETL y ELT, que se distinguen por el orden en que ejecutan la transformación respecto de la carga. En el patrón ETL (extracción, transformación y carga), el dato se extrae del origen, se transforma en un área intermedia y se carga ya conformado en el destino, esquema propio de los entornos en que el almacenamiento y el cómputo resultaban costosos. En el patrón ELT (extracción, carga y transformación), en cambio, el dato crudo se carga directamente en el destino y se transforma con posterioridad en el mismo entorno, aprovechando la elasticidad y el bajo costo del almacenamiento en la nube. La diferencia entre ambos radica, por tanto, en las características del proceso y en la eficiencia que cada uno ofrece según el contexto tecnológico. Esta distinción resulta especialmente relevante para el presente trabajo, por cuanto en el modelo ELT —predominante en las arquitecturas Lakehouse— el dato aterriza sin transformación previa, lo que acentúa la necesidad de verificar su conformidad en el punto de entrada, antes de que avance hacia las capas sucesivas de refinamiento.

Con independencia del patrón de integración adoptado, el procesamiento de los datos puede asumir dos modalidades según la inmediatez con que la información deba estar disponible. El procesamiento por lotes (batch) opera sobre bloques de datos acumulados y se ejecuta en intervalos definidos, mientras que el procesamiento en streaming actúa de manera continua, tratando los datos evento por evento a medida que se generan. La elección entre una y otra modalidad, o su combinación, depende de la urgencia con que se requiera cargar, transformar y analizar el dato. El presente proyecto se inscribe principalmente en el contexto de procesamiento por lotes sobre la transición entre las capas iniciales de la arquitectura, si bien los mecanismos de contrato que propone resultan conceptualmente aplicables a ambas modalidades.

Orquestación de flujos de trabajo

La orquestación es el mecanismo que permite que las tareas de un pipeline se ejecuten de manera ordenada, coordinando su secuencia conforme a las dependencias que existen entre ellas. Reis y Housley (2022) la sitúan como una de las corrientes transversales del ciclo de vida del dato, por cuanto no constituye una etapa en sí misma, sino una función que atraviesa todas las etapas: determina qué tareas se ejecutan, en qué orden y bajo qué condiciones, y define el comportamiento del flujo ante eventos como fallos o reintentos. Además de gobernar la secuencia, la orquestación habilita el monitoreo por actividad, en tanto registra la metadata de cada proceso y permite su evaluación posterior.

Esta coordinación se representa habitualmente mediante grafos acíclicos dirigidos (DAG, por su sigla en inglés), una estructura en la que cada nodo corresponde a una tarea y cada arista expresa una dependencia orientada entre tareas. Su carácter dirigido establece el sentido en que deben trazarse los pasos sucesivos a partir de cada evento, mientras que su naturaleza acíclica impide la formación de bucles infinitos y garantiza que el flujo posea un inicio y un fin definidos. De este modo, el DAG ofrece una representación lógica y procesal del pipeline que asegura el orden de ejecución. Entre las herramientas que implementan este modelo, Apache Airflow constituye la de uso más extendido en la industria: mantenido por la Apache Software Foundation, permite definir los pipelines como grafos descritos en código Python, lo que facilita su versionado, prueba y mantenimiento con la disciplina propia de la ingeniería de software, y se integra de manera nativa con entornos de procesamiento como Databricks.

La orquestación reviste una relevancia particular para el presente proyecto, pues constituye el punto en el que la verificación del contrato se inserta dentro del flujo. Al modelarse el pipeline como un grafo de tareas, la validación puede disponerse como una actividad inicial del proceso, ejecutada en el punto de ingesta, de manera que opere como paso fundamental para decidir la continuidad del flujo. Esta disposición permite evitar el sobrecosto que implica activar un pipeline completo sobre datos erróneos o con características que habrán de generar fallos en etapas posteriores, alineando así la orquestación con el principio de anticipación que orienta la propuesta.

Arquitecturas de datos analíticas

Evolución histórica de las arquitecturas de datos

La evolución de las arquitecturas de datos analíticas ha estado estrechamente ligada al crecimiento sostenido del volumen, la velocidad y la variedad de los datos que las organizaciones recopilan y desean procesar. El primer hito significativo lo constituyó el data warehouse, surgido entre las décadas de 1980 y 1990, concebido para el análisis de datos estructurados y la generación de reportería corporativa. Si bien representó un avance determinante, su orientación casi exclusiva hacia datos estructurados se reveló insuficiente ante la diversidad de formatos que trajo consigo la era del Big Data. Esta limitación motivó, durante la década de 2010, la aparición del data lake, orientado a almacenar grandes cantidades de datos en su estado nativo y a bajo costo. Finalmente, hacia el inicio de la década de 2020, la arquitectura Lakehouse emergió con el propósito de converger las virtudes de ambos enfoques, dando lugar a la generación de plataformas que sustenta el presente trabajo (Armbrust et al., 2021).

El data warehouse

El data warehouse constituye un repositorio centralizado de datos estructurados, integrados desde múltiples fuentes y organizados para optimizar las consultas analíticas y la reportería de negocio. Una de sus características definitorias es la aplicación del esquema en el momento de la escritura (schema-on-write), de modo que los datos deben ajustarse a una estructura predefinida antes de ser almacenados, lo que garantiza consistencia y alto rendimiento en la consulta. Su técnica de organización por excelencia es el modelado dimensional, que estructura la información en tablas de hechos y dimensiones conforme a esquemas de tipo estrella o copo de nieve, con el fin de hacer el análisis de negocio intuitivo y eficiente (Kimball y Ross, 2013). No obstante, esta misma orientación constituye su principal limitación: diseñado para datos estructurados, el data warehouse no gestiona con eficacia los datos heterogéneos —semiestructurados o no estructurados, como texto, registros de eventos o documentos—, y su escalamiento resulta costoso, lo que evidenció su insuficiencia frente a la creciente diversidad de los datos contemporáneos.

El data lake

El data lake surgió como respuesta a las limitaciones del data warehouse, ofreciendo un repositorio capaz de almacenar datos de cualquier tipología en su formato crudo y nativo, a bajo costo y típicamente sobre almacenamiento de objetos. A diferencia del data warehouse, el data lake aplica el esquema en el momento de la lectura (schema-on-read), de manera que los datos se conservan sin estructura previa y esta se define únicamente cuando se consumen, lo que confiere una notable flexibilidad. Sin embargo, esa misma flexibilidad encierra su principal riesgo: en ausencia de gobierno, control de calidad y gestión de metadatos, el data lake tiende a degradarse en lo que la literatura denomina data swamp o pantano de datos, un estado en el cual la información se acumula sin orden ni confiabilidad, tornándose difícil de localizar y de aprovechar. Este fenómeno revela que la mera capacidad de almacenamiento flexible, desprovista de mecanismos de validación y gobierno en la entrada, resulta insuficiente para garantizar el valor analítico de los datos, consideración que anticipa la necesidad de las soluciones que este trabajo aborda.

La arquitectura Lakehouse

La arquitectura Lakehouse constituye la convergencia entre las virtudes del data warehouse y las del data lake, al combinar la confiabilidad y el rendimiento del primero con la flexibilidad y el bajo costo del segundo en una única plataforma. Armbrust et al. (2021) la definen como un sistema que implementa, directamente sobre el almacenamiento de objetos de bajo costo propio del data lake, las estructuras y las capacidades de gestión de datos características del data warehouse. Su motivación principal radica en superar la duplicación que imponía el modelo anterior, en el cual las organizaciones mantenían un data lake y un data warehouse como sistemas separados, enlazados por procesos que copiaban datos de uno a otro y que generaban costos, inconsistencias y desactualización. El elemento que hace posible esta convergencia es una capa de metadatos transaccional dispuesta sobre el almacenamiento de objetos, la cual aporta a un sustrato originalmente carente de garantías las propiedades de las que dependía el data warehouse: transacciones confiables, control de esquema, indexación y versionado. De este modo, el Lakehouse transforma un conjunto de archivos sin gobierno en un entorno que se comporta con la consistencia de una base de datos, conservando al mismo tiempo la capacidad de albergar datos de tipologías diversas.

Formatos de tabla transaccionales abiertos

La capa de metadatos que sustenta al Lakehouse se materializa mediante los formatos de tabla transaccionales abiertos, especificaciones no propietarias que definen cómo organizar los archivos de datos —habitualmente en formato Parquet— junto con un registro de transacciones que les confiere garantías propias de una base de datos. Entre los principales formatos de esta naturaleza se encuentran Delta Lake, Apache Iceberg y Apache Hudi, de los cuales el presente trabajo adopta Delta Lake. Delta Lake (Armbrust et al., 2020) organiza su funcionamiento en torno a un registro de transacciones (transaction log) que documenta cada modificación efectuada sobre la tabla, y de ese mecanismo se derivan tres garantías fundamentales. La primera son las propiedades ACID —atomicidad, consistencia, aislamiento y durabilidad—, que aseguran que las escrituras sobre las tablas analíticas se completen de manera íntegra y que las operaciones concurrentes no comprometan la integridad de los datos, una garantía que el almacenamiento de objetos no ofrece por sí mismo. La segunda es el time travel o viaje en el tiempo, que aprovecha el historial de versiones para consultar el estado de una tabla en un momento anterior, lo que favorece la auditoría, la reproducibilidad y la recuperación ante errores. La tercera es el schema enforcement o cumplimiento de esquema, mediante el cual el formato rechaza las escrituras que no se ajustan a la estructura esperada de la tabla. Esta última garantía resulta especialmente significativa para el presente trabajo, por cuanto constituye un mecanismo nativo de validación estructural sobre el cual el framework propuesto se apoya y al que extiende con las capacidades que el formato no contempla por sí solo, a saber, la validación semántica de reglas de negocio, la formalización de la propiedad y la gestión de las políticas de cambio.

La arquitectura medallion

Las arquitecturas de datos buscan ejercer un control completo sobre el flujo de la información, optimizando los tiempos de procesamiento, minimizando los costos y aportando claridad sobre cada etapa del proceso. En el contexto del Lakehouse, este propósito se materializa en la arquitectura medallion propuesta por Databricks, un patrón de organización que estructura el flujo de datos en capas sucesivas de refinamiento progresivo, de manera que la información avanza desde su estado crudo hasta su disposición final mejorando su calidad en cada transición. Esta organización se compone de tres capas denominadas Bronze, Silver y Gold.

La capa Bronze constituye el punto de entrada del dato y cumple la función de preservar una copia fiel e incorrupta del origen, almacenada con mínima o nula transformación. Su valor reside en conservar el registro original de cuanto ingresa al sistema, lo que garantiza trazabilidad y permite reconstruir el proceso ante cualquier eventualidad. El tránsito hacia la capa Silver depende del tratamiento que los datos requieran, e involucra las transformaciones, derivaciones, depuraciones y optimizaciones mediante las cuales el dato crudo se conforma en información consistente, validada y confiable. La capa Gold, finalmente, contiene los datos agregados, organizados y optimizados para el consumo, y constituye el nivel a partir del cual se construyen los modelos y productos de datos que se exponen al consumidor final, tanto para el análisis como para la minería de datos.

Dentro de esta estructura, la transición de la capa Bronze a la capa Silver representa el punto crítico de calidad, por cuanto es el momento preciso en que el dato crudo debe transformarse en dato confiable. Es en este pipeline donde resulta necesario monitorear tanto el formato de entrada, del que depende el flujo correcto de los datos, como la calidad y la coherencia de su contenido. Conviene observar que, en esta frontera, las verificaciones aplicables corresponden más a reglas de aceptación de datos que a reglas de negocio propiamente dichas, en tanto su finalidad es determinar la admisibilidad de la información antes de que constituya una ingesta limpia en la capa Silver. La relevancia de este punto radica en que cualquier dato no conforme que franquee esta transición sin control habrá de propagarse hacia las capas posteriores, comprometiendo la integridad de los productos analíticos que de ellas se derivan. Por esta razón, la transición Bronze–Silver se erige como el lugar idóneo para disponer un mecanismo de monitoreo activo que verifique la conformidad de los datos en el punto de ingesta, consideración que sitúa esta frontera como el ámbito específico de intervención del presente trabajo.

Calidad de datos

Definición y relevancia de la calidad de datos

La calidad de datos se define como la aptitud de los datos para el uso que se pretende dar de ellos, noción que desplaza el foco desde una concepción puramente técnica hacia una perspectiva centrada en el consumidor. Wang y Strong (1996), en su trabajo seminal, establecieron que la calidad no se reduce a la exactitud, sino que comprende el conjunto de atributos que resultan relevantes para quien utiliza los datos en una tarea determinada; en consecuencia, un dato es de calidad en la medida en que sirve efectivamente al propósito de su consumidor. Esta orientación reviste particular importancia para el presente trabajo, por cuanto coincide con la lógica que subyace a los contratos de datos, en los que las expectativas del consumidor constituyen el criterio que define la conformidad de la información.

Dimensiones de la calidad de datos

La calidad de datos no constituye una propiedad única, sino un constructo multidimensional susceptible de ser medido a través de distintas dimensiones. Wang y Strong (1996) consolidaron quince dimensiones agrupadas en cuatro categorías, y el cuerpo de conocimiento DAMA-DMBOK (DAMA International, 2017) las recoge y sistematiza como referencia estándar de la disciplina. Entre las dimensiones de mayor relevancia operativa en la Ingeniería de Datos se cuentan la exactitud, entendida como el grado en que los datos reflejan correctamente la realidad que representan; la completitud, que alude a la ausencia de datos faltantes que debieran estar presentes; la consistencia, que exige que los datos no se contradigan entre sí ni entre los distintos sistemas; la validez o conformidad, que requiere que los datos se ajusten al formato, el tipo y el rango esperados; la unicidad, que demanda la ausencia de duplicados indebidos, de modo que cada entidad aparezca una sola vez; y la oportunidad, que se refiere a la disponibilidad de los datos en el momento requerido y con la actualización suficiente. Estas dimensiones proporcionan el vocabulario formal mediante el cual un contrato de datos declara y verifica el nivel de calidad exigible a la información en el punto de ingesta.

El costo de la mala calidad de datos

La deficiente calidad de los datos acarrea consecuencias que trascienden el plano estrictamente técnico. En el ámbito operativo, los datos no conformes obligan a reprocesos y a la ejecución completa de pipelines que, de no detectarse a tiempo, propagan errores hacia los modelos y productos de datos finales, comprometiendo su validez. En el plano organizacional y económico, la mala calidad se traduce en decisiones de negocio fundamentadas en información errónea, en pérdida de confianza sobre los activos de datos y en costos financieros asociados tanto a la remediación como a las oportunidades desaprovechadas. Esta doble incidencia —operativa y económica— evidencia que la calidad no representa una preocupación accesoria, sino una condición determinante para el aprovechamiento confiable de los datos, lo que justifica la incorporación de mecanismos sistemáticos de validación en las etapas tempranas del flujo.

Validación de datos

La validación de datos consiste en el proceso de verificar que la información cumple un conjunto de reglas o expectativas predefinidas antes de ser aceptada como conforme, operando así como un control de admisión en el flujo de datos. Esta verificación se distingue en dos tipos fundamentales. La validación de esquema, de naturaleza estructural, comprueba la forma del dato: la presencia de las columnas esperadas, la corrección de sus tipos y la correspondencia de sus nombres; se trata de la verificación más elemental, provista de manera nativa por el cumplimiento de esquema de Delta Lake examinado en el apartado precedente. La validación semántica, por su parte, verifica el contenido y el significado del dato más allá de su estructura, comprobando que los valores se ajusten a los rangos permitidos, que satisfagan reglas lógicas de negocio o que mantengan coherencia con otras fuentes mediante relaciones de integridad. Mientras la primera responde a si el dato posee la estructura correcta, la segunda responde a si el dato tiene sentido. Esta distinción resulta determinante para el presente trabajo, dado que la validación estructural se encuentra ya resuelta por la plataforma, en tanto que la validación semántica constituye el ámbito en el que el framework propuesto aporta su valor diferencial.

Validación automatizada a gran escala

En contextos que involucran volúmenes masivos de información, la validación no puede ejecutarse de manera manual, sino que debe ser automatizada y escalable. El trabajo seminal de Schelter et al. (2018), origen de la biblioteca Deequ, estableció el principio de concebir la validación de datos como pruebas unitarias para datos, en analogía con las pruebas automatizadas que un desarrollador define para verificar su código: del mismo modo, el ingeniero declara comprobaciones que se ejecutan automáticamente en cada carga, de manera que la verificación deja de ser un control ocasional para integrarse como parte permanente del pipeline. El fundamento de esta aproximación es su carácter declarativo, en tanto el ingeniero no programa el procedimiento de verificación, sino que declara las restricciones y expectativas que los datos deben satisfacer —la ausencia de nulos, la unicidad de ciertos valores o la pertenencia a un rango determinado—, y el sistema se encarga de comprobarlas. Este enfoque declarativo guarda correspondencia directa con la noción de contrato, que constituye en esencia una especificación declarativa de las expectativas de calidad. Entre las herramientas que materializan este paradigma se encuentran Deequ, Great Expectations, Soda y Pandera, cuya elección para una implementación concreta corresponde a una decisión arquitectónica que habrá de sustentarse en sus respectivas capacidades. Sobre esta tradición de validación automatizada y declarativa se apoya el presente trabajo. Lo que esa tradición no resuelve, y lo que este trabajo aborda, es de dónde salen las restricciones que se declaran: todas ellas admiten expresar una condición entre varias columnas, y ninguna sabe proponerla a partir del documento que define las variables.

Mecanismos de contención

Una vez que la validación identifica datos que no cumplen las expectativas declaradas, resulta necesario determinar qué hacer con ellos, decisión que define el mecanismo de contención. Ante datos no conformes existen distintas estrategias, cuya elección depende de las reglas de calidad establecidas por el negocio y del impacto que los datos defectuosos puedan tener sobre la información ya disponible en producción. Una primera estrategia consiste en rechazar la carga por completo, deteniendo el pipeline ante cualquier registro no conforme, lo que ofrece seguridad a costa de una considerable rigidez. Una segunda opción es descartar los registros defectuosos y continuar el flujo, alternativa flexible pero riesgosa, en tanto implica la pérdida silenciosa de información. Una tercera estrategia consiste en aislar los registros no conformes, dejando avanzar los válidos y conservando los defectuosos para su posterior inspección, lo que constituye un punto de equilibrio entre las dos anteriores.

Esta última estrategia se materializa en el patrón de cuarentena de datos, que el presente trabajo adopta como mecanismo de contención. La cuarentena consiste en desviar los datos no conformes hacia una ubicación separada, acompañados de la metadata que documenta las razones de su incumplimiento, esto es, la regla vulnerada, el momento de la detección y la fuente de origen. Esta disposición ofrece tres ventajas determinantes: evita la pérdida de información, por cuanto ningún dato se descarta de manera silenciosa y todo registro defectuoso queda almacenado y trazable; preserva la continuidad del flujo, dado que los datos válidos prosiguen su curso hacia la capa Silver sin que el pipeline se detenga ni se bloquee; y habilita la remediación posterior, puesto que la conservación del dato fallido junto con la causa de su rechazo permite su inspección, corrección y eventual reintegración. De este modo, el patrón de cuarentena se alinea con el principio según el cual el framework aísla y alerta sobre los datos no conformes, mientras que la decisión última de remediación permanece bajo criterio humano, configurando una postura intermedia y coherente con la naturaleza de las verificaciones de admisibilidad aplicadas en la frontera Bronze–Silver.

El paradigma shift-left

Origen en la ingeniería de software y DevOps

El paradigma shift-left tiene su origen en la ingeniería de software, disciplina en la que el desarrollo se ejecuta como una secuencia lógica de etapas, de manera análoga a como lo hacen los pipelines de datos. En el enfoque tradicional, las pruebas y los controles de calidad se situaban al final de esa secuencia, próximos a la entrega, lo que implicaba que los defectos se descubrían en una fase avanzada del ciclo. El planteamiento shift-left, consolidado con la adopción de las prácticas de DevOps y de integración continua, propone precisamente invertir esa disposición: desplazar hacia la izquierda, esto es, hacia las etapas tempranas del ciclo, las actividades de verificación que antes se relegaban al final. De este modo, la calidad deja de evaluarse como un control terminal para incorporarse desde el inicio del proceso.

El principio del costo creciente del defecto

El fundamento que justifica el desplazamiento de los controles hacia las etapas tempranas es el principio del costo creciente del defecto, ampliamente establecido en la ingeniería de software. Según este principio, cuanto más tarde se detecta un defecto en el ciclo, mayor resulta el costo de corregirlo, en una progresión que no es lineal: un error identificado en las fases iniciales se subsana con un esfuerzo reducido, mientras que ese mismo error, descubierto en producción, exige rehacer trabajo, afecta a procesos posteriores y demanda un esfuerzo considerablemente mayor tanto en su localización como en su corrección. Esta consideración económica explica la conveniencia de verificar en cada etapa del proceso y, en particular, de hacerlo cuanto antes. En el contexto del presente trabajo, este principio sustenta la decisión de validar los datos en la transición Bronze–Silver: detectar un dato no conforme en el punto de ingesta resulta sustancialmente menos costoso que descubrir sus consecuencias una vez propagado a las capas de consumo, donde su impacto sobre dashboards, modelos y decisiones ya se ha materializado.

Del testing temprano a la gobernanza temprana

El shift-left, en su formulación original, se aplica a las pruebas del software. El presente trabajo extiende ese principio desde el dominio del testing hacia el de la gobernanza de datos, dando lugar a lo que cabe denominar una gobernanza temprana. No se trata únicamente de probar de manera anticipada, sino de gobernar de manera anticipada: aplicar en el punto de ingesta las reglas de calidad, propiedad, contratos y políticas de cambio que, de otro modo, se ejercerían tardíamente o no se ejercerían en absoluto. Este traslado de la filosofía shift-left desde la verificación de código hacia el gobierno del dato constituye uno de los aportes conceptuales que orientan la propuesta, en tanto persigue evitar sobrecostos y mitigar impactos mediante la anticipación de los controles que tradicionalmente operaban río abajo.

Gobernanza shift-left aplicada a los datos

La gobernanza de datos puede entenderse como el control que una organización ejerce sobre sus datos, y dicho control puede materializarse por dos vías de naturaleza opuesta. La gobernanza reactiva corresponde al procedimiento más extendido: una vez que se observan datos atípicos o que un pipeline presenta fallos, se procede a identificar el error y a remediarlo, de modo que la intervención ocurre cuando el daño ya se ha producido. La gobernanza preventiva, en cambio, consiste en disponer controles de entrada sobre los datos con el fin de evitar daños futuros, actuando antes de que la información no conforme se propague. La aplicación del paradigma shift-left a los datos consiste precisamente en este giro de lo reactivo hacia lo preventivo, trasladando el control desde las etapas finales del flujo hacia su punto de origen.

Este control preventivo se concreta en la validación en el punto de ingesta, que en la arquitectura adoptada corresponde a la frontera entre las capas Bronze y Silver. Validar en ese punto significa que el contrato opera como guardián en la entrada del flujo, de manera que ningún dato accede a la capa Silver sin haber sido verificado contra las expectativas declaradas. Esta disposición constituye la materialización del principio shift-left dentro del pipeline de datos, al situar el control en la posición más temprana posible, y articula los elementos examinados en los apartados precedentes: el cumplimiento de esquema nativo de la plataforma, el mecanismo de cuarentena y la verificación dispuesta como actividad inicial en la orquestación del flujo.

La adopción de esta gobernanza preventiva conlleva implicaciones concretas para el diseño de los pipelines. Su incorporación exige insertar una etapa explícita de verificación entre las capas Bronze y Silver, disponer una ubicación de cuarentena para los datos no conformes e integrar la comprobación del contrato en la orquestación y el monitoreo del flujo. En consecuencia, el pipeline deja de concebirse como un mero traslado de datos de un origen a un destino para constituirse en un flujo gobernado, dotado de un punto de control explícito. Esta transformación favorece la eficiencia global del proceso, en tanto previene daños mayores sobre los datos ya cargados y evita el reprocesamiento de operaciones complejas, si bien introduce un costo de verificación en la etapa de ingesta que debe equilibrarse adecuadamente, consideración que el componente de evaluación del presente trabajo habrá de examinar.

Observabilidad de datos

Origen: observabilidad de sistemas distribuidos

La observabilidad tiene su origen en la ingeniería de sistemas y, en particular, en la teoría de control, según la cual un sistema se considera observable cuando es posible inferir su estado interno a partir de sus salidas externas. Trasladada a la ingeniería de software, esta noción se concretó en el monitoreo de sistemas distribuidos mediante métricas, registros (logs) y trazas, elementos que permiten comprender el comportamiento interno de un sistema en producción sin necesidad de interrumpirlo. Su propósito esencial no se limita a constatar que un sistema ha fallado, sino a esclarecer la razón del fallo, dando un paso más allá del resultado para alcanzar su origen. En el dominio de los datos, el equivalente de esos registros lo constituye la metadata, que deja la huella a partir de la cual se reconstruye el comportamiento del flujo.

Definición de observabilidad de datos

La observabilidad de datos consiste en la capacidad de diagnosticar de manera continua el estado de salud tanto de los datos como de los procesos que los gestionan, con el fin de detectar problemas antes de que alcancen a los consumidores. Conviene distinguirla de la validación: mientras esta verifica el cumplimiento de reglas puntuales en un momento determinado, habitualmente en la ingesta, la observabilidad opera como un monitoreo constante que revela el estado activo tanto del flujo como de sus resultados. La validación constituye, en este sentido, una verificación en la puerta de entrada, en tanto que la observabilidad representa una vigilancia permanente a lo largo del tiempo. Ambas son complementarias, y su articulación permite no solo admitir datos conformes, sino además advertir las desviaciones que puedan surgir durante la operación continua.

Los pilares de la observabilidad de datos

Por analogía con los pilares de la observabilidad de software, tal como los sistematiza la práctica de la ingeniería de fiabilidad de sitio (Beyer et al., 2016), la observabilidad de datos se sustenta en un conjunto de pilares propios que guardan correspondencia parcial con algunas dimensiones del Big Data examinadas anteriormente. El primero es la frescura (freshness), que evalúa si los datos se encuentran suficientemente actualizados y si las cargas se producen dentro de los plazos esperados. El segundo es el volumen, que verifica si la cantidad de datos recibida corresponde a la prevista, dado que tanto una caída como un incremento anómalo en el número de registros señalan posibles incidencias. El tercero es la deriva de esquema (schema drift), que detecta las alteraciones estructurales no anunciadas, tales como el renombramiento de una columna, el cambio de un tipo de dato o la desaparición de un campo. El cuarto es la deriva de distribución (data drift), que identifica los cambios en el comportamiento estadístico de los datos, los cuales conservan su estructura correcta pero modifican la distribución de sus valores. Estos pilares constituyen la dimensión observable de la propuesta y fundamentan la incorporación de un mecanismo de monitoreo capaz de diagnosticar el estado del flujo y anticipar el resultado de un pipeline.

Fundamentos matemáticos de la detección de derivas

El concepto estadístico de deriva (drift) y concept drift

La deriva o drift designa el cambio que experimentan las propiedades estadísticas de los datos a lo largo del tiempo. Conviene distinguir dos manifestaciones de este fenómeno. La deriva de datos (data drift) se refiere al cambio en la distribución de las propias variables de entrada, con independencia de cualquier variable objetivo. La deriva de concepto (concept drift), por su parte, alude al cambio en la relación entre las variables de entrada y aquello que se pretende predecir. En el ámbito del presente trabajo, el interés recae sobre la deriva de datos, por cuanto la observación se efectúa en la frontera Bronze–Silver, donde se monitorea el comportamiento distribucional de los datos de entrada antes de cualquier modelado posterior. Su detección se fundamenta en la comparación entre una muestra de referencia, que representa el estado esperado de los datos, y una muestra actual, que representa su estado observado.

Pruebas para variables numéricas

Para las variables de naturaleza numérica se emplean dos pruebas complementarias. La prueba de Kolmogorov–Smirnov (KS), en su versión de dos muestras, es una prueba no paramétrica que no asume ninguna distribución específica y que compara las funciones de distribución acumulada empíricas de ambas muestras, calculando la máxima distancia vertical entre ellas. Su estadístico se expresa como D = sup|F₁(x) − F₂(x)|, donde F₁ y F₂ denotan las funciones de distribución acumulada de las dos muestras y el operador supremo identifica la mayor diferencia absoluta entre ambas; un valor elevado de dicho estadístico revela una diferencia significativa entre las distribuciones y, por tanto, la presencia de deriva. Cabe advertir que la prueba KS resulta especialmente sensible cuando se aplica a muestras de gran tamaño, en las que puede señalar como significativas diferencias de escasa magnitud práctica. La distancia de Wasserstein, conocida también como earth mover's distance, complementa a la anterior al cuantificar el costo mínimo de transformar una distribución en la otra, entendido como la cantidad de masa de probabilidad que es preciso desplazar y la distancia a la que debe trasladarse. A diferencia del estadístico KS, su valor varía de manera proporcional a la magnitud del cambio, lo que la hace particularmente adecuada para medir cuánta deriva existe, y no únicamente para determinar si la hay.

Pruebas para variables categóricas

Para las variables categóricas, que no admiten un tratamiento numérico continuo, se emplea la prueba Chi-cuadrado. Esta compara las frecuencias observadas en la muestra actual con las frecuencias esperadas según la distribución de referencia, evaluando si las discrepancias entre ambas son estadísticamente significativas. Una divergencia relevante entre las frecuencias observadas y las esperadas indica la presencia de deriva en la variable categórica, de modo que esta prueba constituye el complemento natural de las pruebas numéricas, al cubrir el tipo de variable que aquellas no abordan.

Índices de monitoreo continuo

Más allá de las pruebas de hipótesis puntuales, el monitoreo continuo de la estabilidad de las distribuciones se apoya en el Population Stability Index (PSI), índice ampliamente utilizado en entornos de riesgo y analítica para cuantificar el desplazamiento de una variable entre un período de referencia y uno actual. Su cálculo divide el rango de la variable en intervalos y compara las proporciones de observaciones en cada uno, conforme a la expresión PSI = Σ (pₐ − pᵣ) · ln(pₐ / pᵣ), donde pₐ y pᵣ representan las proporciones actual y de referencia en cada intervalo. El índice se interpreta mediante umbrales convencionales: un valor inferior a 0,1 denota estabilidad, un valor entre 0,1 y 0,25 sugiere un cambio moderado, y un valor superior a 0,25 evidencia un cambio significativo que amerita una alerta. Esta interpretabilidad mediante umbrales accionables hace del PSI un instrumento idóneo para el monitoreo continuo en operación.

Métricas operativas de gestión de incidentes

La evaluación del comportamiento de los datos en operación se apoya en métricas provenientes del ámbito de la confiabilidad de sistemas, entre las cuales destacan el tiempo medio de detección y el tiempo medio de remediación. El tiempo medio de detección (MTTD, por su sigla en inglés) corresponde al lapso promedio que transcurre entre el momento en que se produce un incidente y aquel en que este es advertido, de modo que cuantifica la rapidez con que la organización toma conocimiento de una anomalía. El tiempo medio de remediación (MTTR) mide, por su parte, el lapso promedio entre la detección del incidente y su resolución efectiva, reflejando la celeridad con que el problema es subsanado. Ambas métricas resultan especialmente visibles en la práctica de la Ingeniería de Datos, donde la detección y la remediación de incidentes concentran una proporción considerable del tiempo y la dedicación de los equipos, situación que se agrava ante daños poco perceptibles que dificultan tanto el hallazgo como la corrección del problema. En el contexto del presente trabajo, estas métricas adquieren una relevancia particular, por cuanto constituyen las variables mediante las cuales se evaluará el nivel de éxito de la propuesta: la hipótesis que orienta la investigación sostiene que la incorporación del framework reduce de manera verificable tanto el tiempo medio de detección como el de remediación respecto de una línea base que prescinde de él.

Herramientas y panorama de la observabilidad de datos

El ecosistema de la observabilidad de datos comprende en la actualidad diversas plataformas especializadas, tanto soluciones comerciales como capacidades integradas en los propios entornos de procesamiento, orientadas a monitorear la salud de los datos en producción. No obstante, este panorama se caracteriza por una marcada fragmentación: las métricas de observabilidad tienden a residir en herramientas separadas, desvinculadas del catálogo de datos y de los procesos de gobierno, lo que obliga a las organizaciones a operar con visiones parciales y dispersas del estado de su información. Esta fragmentación constituye, precisamente, una de las limitaciones que el presente trabajo busca superar. El aporte de la propuesta no reside en concebir la observabilidad como disciplina, que se encuentra ya consolidada, sino en integrarla con los contratos de datos y la gobernanza shift-left dentro de un mismo flujo, de manera que el monitoreo del comportamiento de los datos deje de operar de forma aislada para articularse con los mecanismos de validación y gobierno examinados en los apartados siguientes.

Contratos de datos

Definición: el contrato como acuerdo formal productor–consumidor

Un contrato de datos es un acuerdo formal y explícito entre quien produce los datos y quien los consume, que define la estructura, la semántica, la calidad, la propiedad y los términos de uso de la información intercambiada. Su función esencial consiste en establecer una relación clara entre el productor, el consumidor y los eventuales intermediarios del dato, de manera que las expectativas sobre la información queden documentadas y sean verificables. La analogía más extendida y esclarecedora lo asimila a una interfaz de programación de aplicaciones (API) aplicada a los datos: así como una API especifica con precisión qué puede esperar quien consume un servicio de software —su formato, sus campos y sus garantías—, el contrato de datos evoluciona hacia una interfaz que refleja el acuerdo de entrega entre las partes, precisando qué puede esperar el consumidor respecto de los datos que recibe. Esta formalización convierte un intercambio tácito y frágil en un compromiso explícito y exigible.

Origen y evolución del concepto

El concepto de contrato de datos es de aparición reciente, lo que lo sitúa en la frontera del conocimiento en Ingeniería de Datos. Surgió en los círculos profesionales de la disciplina hacia 2021, impulsado por figuras como Andrew Jones —autor, en 2023, de la primera obra publicada sobre la materia— y Chad Sanderson, quienes identificaron que la ausencia de acuerdos explícitos entre productores y consumidores constituía la causa raíz de una amplia categoría de fallos de confiabilidad de los datos. Su evolución más significativa se produjo en noviembre de 2023, cuando el proyecto Bitol, de la Linux Foundation, liberó el Open Data Contract Standard (ODCS), derivado de una plantilla interna de PayPal y cuya versión vigente a la fecha de este informe es la 3.2.0, que añade un bloque de contexto orientado a su consumo por modelos de lenguaje. Este trabajo fija la 3.1.0 por compatibilidad con el generador nativo que compila el contrato, y la elección queda registrada como tal. El hecho de que la estandarización de los contratos de datos esté ocurriendo apenas en el período comprendido entre 2023 y 2025 reviste particular relevancia para el presente trabajo, por cuanto evidencia que se trata de un objeto de estudio en proceso de consolidación, todavía no abordado por la literatura académica arbitrada. Esta circunstancia fundamenta la pertinencia de aportar evidencia formal y empírica sobre el uso de los contratos y su contribución a un procesamiento de datos eficiente y confiable.

Arquitecturas de datos descentralizadas como contexto

Los contratos de datos surgen estrechamente ligados al paradigma de arquitecturas de datos descentralizadas, y en particular a la propuesta de Data Mesh formulada por Dehghani (2022). Este paradigma propone descentralizar la responsabilidad sobre los datos, de modo que cada dominio de negocio asuma la propiedad de los suyos y los exponga como un producto de datos destinado al resto de la organización. Tal autonomía, sin embargo, plantea un interrogante fundamental: si cada dominio produce sus datos de manera independiente, resulta necesario un mecanismo que garantice que los demás puedan confiar en ellos. El contrato de datos cumple precisamente esa función, al constituirse en la interfaz formal entre dominios que permite la autonomía sin renunciar a la coherencia, identificando con claridad las responsabilidades de cada parte. De este modo, el contrato es el elemento que hace viable la noción del dato como producto, dotando de confiabilidad al intercambio entre productores y consumidores en un entorno descentralizado.

Anatomía de un contrato de datos

Un contrato de datos se compone de un conjunto de elementos que, en conjunto, formalizan las expectativas sobre la información intercambiada. El primero es el esquema, que define la forma estructural de los datos que se recibirán: las entidades, los atributos, los tipos y los formatos. El segundo lo constituyen las reglas semánticas y de negocio, que establecen la calidad permitida del contenido mediante restricciones sobre rangos, valores admisibles y condiciones lógicas. El tercero es la propiedad y las responsabilidades, que identifican quién asume el control sobre el dato, quién lo produce y quién lo consume, dotando de rendición de cuentas a la relación. El cuarto son los acuerdos de nivel de servicio (SLA), que precisan las garantías de frecuencia de actualización, disponibilidad y frescura de los datos. El quinto son las políticas de gestión de cambios, relacionadas con los procesos de integración y despliegue continuos (CI/CD), que determinan cómo se versiona el contrato, cómo se comunican las modificaciones y qué distingue un cambio compatible de uno disruptivo. Estos cinco elementos corresponden precisamente a los que el presente trabajo se propone formalizar, de manera que el marco conceptual aquí desarrollado fundamenta directamente los objetivos de la investigación.

Representación de contratos

La representación de un contrato de datos exige que este resulte legible tanto por las personas como por los sistemas que han de procesarlo. Con tal propósito, el contrato se especifica habitualmente en formato YAML, un lenguaje de serialización declarativo que combina la legibilidad humana con la capacidad de ser interpretado por máquinas, y que se ha consolidado como estándar de facto en la especificación de contratos, conforme lo adopta el Open Data Contract Standard. La validez del contrato así especificado se verifica, a su vez, mediante JSON Schema, que comprueba que el documento se encuentre correctamente formado y contenga los campos requeridos. Se configura de este modo una doble verificación complementaria: JSON Schema valida la estructura del contrato, en tanto que el contrato valida los datos. Esta forma de representación, declarativa y verificable, es coherente con el entorno tecnológico adoptado para la implementación y sustenta la decisión de diseño de especificar los contratos en un lenguaje legible y validable de manera automatizada.

Síntesis conceptual: convergencia de contratos, observabilidad y gobernanza shift-left

El recorrido conceptual desarrollado a lo largo de este marco converge en la propuesta que articula el presente trabajo. Los contratos de datos, examinados en este apartado, definen de manera formal las expectativas que la información debe satisfacer. La observabilidad de datos proporciona los mecanismos para vigilar de manera continua el cumplimiento de tales expectativas a lo largo de la operación. La gobernanza shift-left, por su parte, dispone ambos elementos en el punto de ingesta, confiriéndoles un carácter preventivo antes que reactivo. La tesis que orienta esta investigación sostiene que estos tres elementos, tradicionalmente abordados de manera separada y fragmentada tanto por la literatura como por las herramientas disponibles, deben converger en un único artefacto integrado, dispuesto sobre la arquitectura Lakehouse y operante en la frontera entre las capas Bronze y Silver. Esta convergencia constituye el núcleo de la contribución propuesta: un framework que unifica la definición formal de los contratos, la vigilancia continua de la observabilidad y la anticipación de la gobernanza shift-left, allí donde el estado actual de la práctica ofrece soluciones dispersas. De este modo, el marco conceptual establece el fundamento sobre el cual se erige el artefacto, y abre el paso al examen de los trabajos previos que han abordado aspectos parciales de esta propuesta, objeto del estado del arte.

Taxonomía de fallos de calidad en la frontera Bronze–Silver

El examen precedente de la validación automatizada describe cómo se verifican los datos, pero no qué debe verificarse ni con arreglo a qué criterio se determina que un conjunto de verificaciones resulta suficiente. Esta segunda cuestión, habitualmente relegada en la literatura de herramientas, es determinante para el presente trabajo: si el artefacto propuesto ha de evaluarse comparando su capacidad de detección frente a una línea base, la unidad de medida no puede ser la regla concreta que un ingeniero decida escribir, pues tal conjunto resulta contingente respecto del proceso mediante el cual fue elaborado. Se requiere una clasificación de los fallos que anteceda a las reglas y que permita afirmar, con criterio explícito, por qué el conjunto considerado es el que corresponde y no otro.

Insuficiencia de la clasificación por dimensiones de calidad

La literatura ofrece una respuesta parcial. Wang y Strong (1996) consolidaron un conjunto de dimensiones de calidad —exactitud, completitud, consistencia, validez, unicidad y oportunidad, entre otras— que el cuerpo de conocimiento DAMA-DMBOK (DAMA International, 2017) recoge como referencia estándar de la disciplina. Estas dimensiones constituyen un vocabulario indispensable y se emplean en este trabajo con carácter descriptivo. Resultan, sin embargo, insuficientes como criterio de clasificación por dos razones. La primera es que no particionan el espacio: un mismo fallo vulnera simultáneamente varias dimensiones, de modo que la adscripción de un caso a una de ellas constituye una decisión del autor y no una propiedad del fallo. La segunda, más relevante para esta investigación, es que las dimensiones clasifican aquello que se vulnera y no la evidencia que se requiere para advertirlo. Una clasificación construida sobre ellas no permite anticipar qué fallos resultan accesibles a un mecanismo que induce reglas a partir de los datos observados y cuáles no, que es precisamente la distinción sobre la que descansa la contribución de este trabajo.

Procedencia de la expectativa

Se propone, en consecuencia, ordenar los fallos por la procedencia de la expectativa que vulneran, entendida como el artefacto del que necesariamente debe extraerse la regla para que esta pueda siquiera enunciarse. Se distinguen cuatro niveles.

El primero corresponde a las expectativas inducibles de la distribución observada, aquellas que un mecanismo puede formular examinando únicamente los datos, sin recurrir a información alguna que resida fuera de ellos. La presencia de valores, su tipo, su pertenencia al conjunto de categorías efectivamente observadas y la repetición de registros pertenecen a este nivel.

El segundo comprende las expectativas que exigen la definición instrumental de la variable, esto es, el documento mediante el cual el productor establece qué significa cada código. Ninguna propiedad estadística de una columna revela que el código correspondiente a un nivel educativo de posgrado sea incompatible con un grupo etario determinado; tal incompatibilidad solo se sigue de leer ambas definiciones.

El tercero abarca las expectativas que requieren un catálogo de autoridad externa, mantenido por una entidad distinta del productor de los datos y susceptible de cambiar de vigencia con independencia de ellos. La verificación de que un par de códigos territoriales corresponde a una entidad existente no puede resolverse dentro del conjunto de datos ni dentro de su documentación.

El cuarto nivel corresponde a las expectativas que exigen confrontar dos definiciones del mismo hecho. Cuando un instrumento codifica un mismo fenómeno mediante dos esquemas distintos, la correspondencia admisible entre ambos no es necesariamente la identidad, y determinarla obliga a leer las dos definiciones y advertir que designan lo mismo.

De esta ordenación se sigue una predicción falsable que antecede a toda medición: un mecanismo que induce reglas a partir de los datos observados solo puede alcanzar el primer nivel, con independencia de su sofisticación estadística, porque los tres restantes exigen información que no está contenida en los datos. La limitación no es de implementación sino de principio.

Alcance del predicado

A la procedencia se superpone una segunda faceta, el alcance del predicado, que determina sobre qué se evalúa la regla y, por tanto, qué capacidad exige del motor que haya de ejecutarla: un solo campo de una fila, varios campos de la misma fila, la relación entre filas de una tabla, el contraste contra un artefacto externo, o la comparación entre la carga actual y las precedentes. Esta faceta cumple una función instrumental, pues traza la correspondencia entre la taxonomía y las capacidades de los motores de validación disponibles, y una función analítica, pues junto con la procedencia define el plano sobre el cual se afirma el cierre de la clasificación.

Forma e instancia

Un conjunto de reglas redactado por un ingeniero refleja el orden en que este concibió los problemas antes que la estructura del dominio. Dos reglas pueden aparecer como verificaciones separadas por haberse formulado en momentos distintos, aun cuando expresen relaciones del mismo tipo; e inversamente, una sola regla puede encubrir dos relaciones heterogéneas. Esta contingencia constituye, en sí misma, una manifestación del fenómeno que este trabajo aborda: cuando la especificación se elabora de manera artesanal, su granularidad es un artefacto del proceso de autoría y no una propiedad del objeto especificado.

Para sustraer la clasificación de esa contingencia se distinguen dos niveles. La forma designa la relación que el fallo vulnera, con independencia de los campos concretos que intervengan, y lleva asociado un criterio explícito de pertenencia que enuncia qué hace que una regla corresponda a esa forma y no a otra. La instancia es la regla concreta sobre columnas concretas, y constituye la unidad ejecutable y medible. Una forma admite varias instancias; el registro de verdad-terreno del experimento refiere instancias, pues es la unidad que un motor puede ejecutar y respecto de la cual cabe calcular cobertura, mientras que la afirmación de exhaustividad se formula sobre formas.

La utilidad de esta distinción se aprecia al aplicarla. Tres verificaciones que en su formulación original aparecían como independientes —el número de consultas prenatales frente a la duración de la gestación, el número de hijos frente al grupo etario de la madre y el nivel educativo frente a ese mismo grupo etario— resultan ser instancias de una sola forma: un conteo de eventos acotado por la ventana de tiempo que otro campo declara. El criterio de esa forma explica además por qué su fundamentación no se agota en la documentación del instrumento, pues la cota depende de una tasa máxima de ocurrencia que ningún diccionario de datos establece. La distinción no solo agrupa: identifica dónde la documentación resulta insuficiente y qué clase de fuente adicional se requiere.

La afirmación de exhaustividad

No se afirma cobertura del espacio de fallos posibles, pretensión que sería indefendible. Se formulan dos afirmaciones verificables por un tercero. La primera es un cierre facetado: el plano definido por la procedencia y el alcance se declara celda por celda como poblada, vacía con justificación o imposible por definición, de modo que una celda vacía documentada constituye un hallazgo y no una omisión. La segunda es la saturación documental: cada instancia se rastrea a un localizador concreto de la documentación del productor, y el registro declara qué variables fueron recorridas, con lo cual la exhaustividad se afirma relativa a una fuente declarada y mediante un procedimiento replicable.

La verificación de ambas afirmaciones se implementa como una compuerta ejecutable que se ejecuta en integración continua. Una versión de la taxonomía solo puede declararse congelada si toda instancia dispone de procedencia documental, si toda forma declara su criterio, si toda celda del plano está declarada y si cada instancia satisface su propio ejemplo sin marcar como defectuoso ninguno de los casos legítimos registrados. La condición de exhaustividad deja así de ser una afirmación en prosa para constituirse en un estado verificable del artefacto.

Evidencia en la fuente examinada

El examen de los microdatos de estadísticas vitales de nacimientos correspondientes a 2023 (DANE, 2025) ofrece sustento empírico a la distinción propuesta. El archivo distribuido contiene 515.549 registros descritos por 39 variables categóricas y no incorpora etiqueta alguna de valor: los códigos que lo componen carecen de significado dentro del propio archivo. La semántica reside en un documento de metadatos separado, en formato DDI, que las herramientas de validación de calidad de datos no consultan (Ehrlinger y Wöß, 2022). Un mecanismo que observe exclusivamente el artefacto de datos dispone, por tanto, de la totalidad de la distribución y de ninguna parte del significado.

Dos observaciones sobre esa documentación ilustran las consecuencias. La primera concierne al tiempo de gestación, codificado simultáneamente mediante dos esquemas cuyos puntos de corte no coinciden: la semana treinta y siete pertenece a una categoría según el primero y a la siguiente según el segundo, de manera que la correspondencia admisible entre ambas codificaciones no es la identidad. Ninguna propiedad estadística de las dos columnas revela esta asimetría, y una regla que presuponga identidad marca como defectuosos registros legítimos. La segunda concierne al nivel educativo de la madre, cuyos códigos no son ordinales: a los valores que representan maestría y doctorado sigue un código superior que representa la ausencia de estudios. Un tratamiento numérico de esa columna produce estadísticos formalmente correctos y sustantivamente carentes de sentido, sin que el resultado exhiba señal alguna de anomalía.

Ambos casos comparten estructura: la información necesaria para verificar el dato existe, es pública y está documentada, pero reside fuera del artefacto sobre el cual operan las herramientas de validación. Esta disociación entre el dato y su significado constituye el fundamento empírico de la propuesta desarrollada en los capítulos siguientes.

ESTADO DEL ARTE

La revisión de los trabajos previos que aquí se presenta se orientó por un objeto de estudio doblemente delimitado: de una parte, los contratos de datos como artefacto formal de ingeniería; de otra, su articulación con la observabilidad activa y la gobernanza shift-left sobre arquitecturas Lakehouse. Dado el carácter emergente de esta materia y la consiguiente dispersión de la literatura arbitrada, se adoptó como estrategia de búsqueda el método de bola de nieve (snowballing) propuesto por Wohlin (2014), por resultar más eficiente que una revisión sistemática exhaustiva ante un cronograma acotado y un corpus académico todavía en formación. Partiendo de un núcleo de obras seminales en validación de datos a gran escala, arquitecturas Lakehouse y contratos de datos, se rastrearon de manera iterativa sus referencias hacia atrás y las citas que las recogen hacia adelante, hasta alcanzar la saturación temática. La consulta se apoyó en las bases Scopus, IEEE Xplore, ACM Digital Library y Web of Science, complementadas con repositorios de actas de conferencias de bases de datos y sistemas.

A esta estrategia se sumó un recorrido en espiral por ámbitos geográficos, de lo local a lo global, con el propósito de fundamentar la afirmación de originalidad en el contexto nacional. La indagación en los repositorios institucionales de las principales universidades colombianas no evidenció trabajos de grado de maestría o doctorado que aborden los contratos de datos como artefacto de ingeniería evaluado empíricamente sobre arquitecturas Lakehouse, lo que sitúa la presente propuesta en un vacío verificable de la producción local. Los hallazgos se organizan a continuación en cinco agrupaciones temáticas que avanzan de los fundamentos de la validación de datos hacia el frente emergente de los contratos, y se cierran con una discusión que articula los aportes y las limitaciones de cada línea frente a la contribución propuesta.

Validación de datos a gran escala y deuda técnica

Una primera línea de trabajo sienta las bases del problema al reconocer que la calidad de los datos constituye una fuente estructural de costos en los sistemas que los procesan. Sculley et al. (2015) introdujeron el marco de la deuda técnica al dominio del aprendizaje automático y argumentaron que las dependencias de datos resultan más costosas que las dependencias de código, en la medida en que se acumulan de forma silenciosa y comprometen el mantenimiento a largo plazo. Su noción de consumidores no declarados —aquellos que utilizan un dato sin que medie un acuerdo explícito con quien lo produce— anticipa con precisión el problema que el presente trabajo aborda, pues describe la ausencia de un compromiso formal entre productor y consumidor como causa raíz de una amplia categoría de fallos. No obstante, el trabajo se limita a diagnosticar el fenómeno y a proponer patrones de diseño que evitar, sin ofrecer un mecanismo que formalice dicho acuerdo ni que lo gobierne en el punto de ingesta.

Sobre ese diagnóstico se erige una tradición de validación automatizada y declarativa. Polyzotis et al. (2017) sistematizaron los desafíos de la gestión de datos en sistemas de aprendizaje automático en producción, y subrayaron la necesidad de validar y monitorear los datos de manera continua antes que puntual. En esa dirección, Schelter et al. (2018) propusieron, con la biblioteca Deequ, concebir la verificación de la calidad como pruebas unitarias para los datos: el ingeniero declara las restricciones que la información debe satisfacer y el sistema las comprueba automáticamente en cada carga, a escala de grandes volúmenes. Breck et al. (2019) extendieron este enfoque al diseñar un sistema de validación de datos para canalizaciones de aprendizaje automático capaz de detectar anomalías y desviaciones de esquema antes que degraden el desempeño de los modelos. El aporte de esta línea es directo y fundacional para el presente proyecto, pues establece el carácter declarativo de la verificación, que es precisamente la naturaleza de un contrato de datos. Su límite, sin embargo, es nítido: estas herramientas validan la conformidad de los datos en un instante dado, pero no formalizan un acuerdo versionado entre las partes, no gobiernan la evolución del esquema en el tiempo ni integran la verificación con el catálogo y las políticas de cambio de la organización.

Al preparar esta versión verifiqué qué parte de lo que había construido existía ya, y la respuesta reduce el aporte y lo precisa. La expongo aquí porque es lo primero que un lector del oficio va a preguntar, y porque la contribución solo se sostiene enunciada en lo que queda fuera de estos cuatro frentes.

Los pipelines declarativos de Databricks ofrecen expectativas sobre los datos que, al incumplirse, descartan el registro o detienen la actualización, y cuyo comportamiento por omisión es dejar pasar la fila y registrar la métrica; desde comienzos de 2026 esas expectativas pueden además gobernarse en tablas del propio catálogo (Databricks, 2026a). Resuelven la ejecución, y no enrutan: desviar la fila conservando el esquema de su fuente es un patrón que el ingeniero escribe aparte. Tampoco resuelven la especificación, porque la expectativa se expresa como una condición booleana sin metadatos y no puede declarar de dónde sale ni llevar esa procedencia a la fila que desvía. Este trabajo complementa ese mecanismo y no compite con él.

El monitoreo de calidad del catálogo detecta anomalías de frescura y de completitud a nivel de esquema y perfila las tablas sin que nadie escriba una regla, y una versión agéntica en vista previa amplía esa detección con patrones históricos y estacionalidad (Databricks, 2026b). Es la respuesta de la plataforma a la dispersión de las métricas operativas, y obliga a precisar la motivación de este trabajo: lo que ese monitoreo no puede ver, por construcción, es que un parto por cesárea atendido por una partera en un domicilio sea imposible, porque no es una anomalía estadística sino una combinación que el instrumento excluye.

Sobre la propia biblioteca de calidad existen ya dos superficies de autoría. Una es una aplicación de espacio de trabajo, marcada como experimental, con generación de reglas asistida, revisión con separación entre quien redacta y quien aprueba, y roles diferenciados (Databricks Labs, 2026a). La otra es una implementación de referencia que va de una descripción en lenguaje natural a una regla, la prueba contra datos en vivo antes de desplegarla y la somete a revisión humana (Databricks, 2026c). Esa prueba previa es, en lo esencial, el censo de este trabajo. El recorrido propuesta, contraste y revisión no es, por tanto, la contribución: es convergencia, y así se reporta.

La generación de reglas de calidad con modelos de lenguaje sobre datos tabulares es un frente activo, y el trabajo más próximo mide exactamente la frontera en que este se sitúa. Glock et al. (2026) derivan reglas de perfiles de columna y de una descripción del dominio, y las filtran contra los datos antes de aceptarlas; su desempeño es bueno en restricciones de una sola columna y, en su propia evaluación desagregada por clase de regla, las contradicciones entre columnas son su debilidad declarada, con una medida F1 cercana a 0,4. Akella et al. (2025), arbitrado, recorre un camino emparentado desde requisitos en lenguaje natural y recuperación sobre fuentes externas. Ninguno de los dos deriva la regla del documento del instrumento que produjo el dato, ni verifica que la cita que la sustenta exista en ese documento. Ese número merece leerse con cuidado, porque dice algo más fino que una coincidencia. Un F1 cercano a 0,4 no es cobertura cero: significa que un modelo al que se le entrega una descripción del dominio sí alcanza parcialmente las reglas entre columnas, mientras que las tres líneas base sin documentación de este trabajo no alcanzan ninguna. La diferencia entre ambos resultados no está en el mecanismo sino en lo que cada uno recibe como entrada, que es exactamente lo que la faceta de procedencia aísla; y el frente más próximo reporta su peor desempeño justo en la clase de regla que esa faceta señala como la más dependiente del documento.

Fuera de la plataforma, la edición estadística de datos lleva medio siglo resolviendo un problema emparentado. El método de Fellegi y Holt (1976) y los manuales de validación de la estadística pública europea (Van der Loo y De Jonge, 2021; Di Zio et al., 2015) organizan las reglas de edición por su alcance de una manera notablemente cercana a la faceta de alcance de esta taxonomía, y disponen de herramientas que detectan reglas infactibles, redundantes o contradictorias. Ese cuerpo de trabajo antecede a este en la idea de derivar reglas multicampo de la documentación de un instrumento, y lo reconozco sin matices: la faceta de alcance de esta taxonomía es convergente con esa tradición y no original frente a ella.

Enunciada en los términos que sobreviven a lo anterior, la contribución de este trabajo es un perfil de un estándar abierto de contratos de datos que obliga a cada regla a declarar el localizador del documento del productor que la sustenta, junto con un proceso que verifica ese localizador contra el documento, somete la regla al contraste con el corpus limpio antes de admitirla y propaga la cita, sin pérdida, hasta la fila desviada a cuarentena. Lo nuevo no es la faceta de alcance, que la edición estadística ya organizaba, ni el recorrido de propuesta y contraste, que las superficies de autoría ya implementan: es la faceta de procedencia cruzada con la de alcance, que convierte a la taxonomía en un instrumento falsable sobre de dónde tiene que salir cada regla, y es la procedencia verificable y trazable de extremo a extremo como requisito del contrato.

Arquitecturas Lakehouse y formatos transaccionales

Una segunda línea define el sustrato tecnológico sobre el cual opera el artefacto propuesto. Armbrust et al. (2021) formalizaron la arquitectura Lakehouse como un paradigma que implementa, directamente sobre el almacenamiento de objetos de bajo costo propio del data lake, las estructuras y garantías de gestión características del data warehouse, superando así la duplicación y las inconsistencias del modelo de dos sistemas separados. Esta convergencia se sostiene en los formatos de tabla transaccionales abiertos, entre los cuales Delta Lake (Armbrust et al., 2020) aporta, mediante un registro de transacciones, propiedades ACID, viaje en el tiempo y cumplimiento de esquema sobre un sustrato originalmente carente de tales garantías.

El aporte de esta línea para el presente trabajo es doble: provee la plataforma de referencia y, en particular, el cumplimiento de esquema nativo, que constituye un primer mecanismo de validación estructural sobre el cual el framework se apoya. Su límite, no obstante, marca el punto de partida de la contribución: el cumplimiento de esquema verifica la forma del dato —la presencia de columnas, la corrección de tipos—, pero no su contenido ni su significado, de modo que la validación semántica de reglas de negocio, la formalización de la propiedad y la gestión de las políticas de cambio quedan por fuera de lo que la plataforma ofrece de manera nativa. El Lakehouse define, pues, dónde ocurre el problema, pero no lo resuelve en su dimensión semántica ni contractual.

Observabilidad de datos y detección de derivas

Una tercera línea aborda la vigilancia continua del estado de los datos en operación. Ehrlinger y Wöß (2022) ofrecieron una revisión del panorama de herramientas de medición y monitoreo de la calidad de datos, y constataron tanto la madurez creciente de la disciplina como la heterogeneidad de las soluciones disponibles. En el plano de los fundamentos estadísticos, Gama et al. (2014) sistematizaron el problema de la adaptación a la deriva de concepto, estableciendo el vocabulario formal con que se distinguen los cambios en la distribución de los datos de los cambios en la relación entre las variables de entrada y la variable objetivo, distinción que resulta determinante para delimitar el tipo de deriva que un mecanismo de observabilidad en la ingesta debe vigilar.

El aporte de esta línea reside en consolidar la observabilidad como capacidad diagnóstica y en proveer los métodos estadísticos para detectar desviaciones distribucionales. Su límite, sin embargo, es el que la presente propuesta busca superar: las plataformas de observabilidad tienden a operar como sistemas separados, desacoplados del catálogo de datos y de los procesos de gobierno, lo que obliga a las organizaciones a sostener visiones parciales y dispersas del estado de su información. La observabilidad existe, pero rara vez se articula con la definición formal de las expectativas ni con la anticipación de los controles, que es justamente la integración que el framework propone.

Gobernanza de datos y arquitecturas descentralizadas

Una cuarta línea aporta el marco organizacional en el que los contratos adquieren sentido. Khatri y Brown (2010) propusieron un modelo clásico de gobernanza de datos a partir de cinco dominios de decisión, estableciendo que el gobierno consiste en definir quién decide qué sobre los activos de datos. Dehghani (2022), por su parte, formuló el paradigma de Data Mesh, que descentraliza la responsabilidad sobre los datos hacia los dominios de negocio y propone tratar el dato como un producto expuesto al resto de la organización. Revisiones recientes del campo, como la de Goedegebuure et al. (2024), confirman la consolidación de estos enfoques y la creciente atención a los mecanismos que hacen viable la confianza entre dominios autónomos.

El aporte central de esta línea para el presente trabajo es que postula explícitamente la necesidad del contrato: si cada dominio produce sus datos de manera independiente, se requiere una interfaz formal que permita a los demás confiar en ellos sin renunciar a la autonomía. El contrato de datos cumple esa función y hace viable la noción del dato como producto. Su límite, empero, es que esta literatura enuncia el contrato como principio organizacional y conceptual, pero no entrega un artefacto técnico ejecutable, versionable y evaluado empíricamente que materialice dicho principio en la frontera de ingesta de una arquitectura concreta.

Contratos de datos: el frente emergente

La quinta y más próxima línea de trabajo aborda directamente los contratos de datos, objeto que se sitúa en la frontera del conocimiento de la disciplina. Jones (2023) publicó la primera obra de referencia sobre la materia, en la que articula los contratos como mecanismo para conducir la calidad de los datos y describe sus elementos constitutivos a partir de la experiencia profesional. En el plano de la estandarización, el Open Data Contract Standard, liberado por el proyecto Bitol de la Linux Foundation, constituye el esfuerzo más significativo por normalizar la especificación de los contratos en formato legible por máquina (Open Data Contract Standard, 2025). Su versión vigente a la fecha de este informe es la 3.2.0, que añade un bloque de contexto orientado a su consumo por modelos de lenguaje; este trabajo fija la 3.1.0 por compatibilidad con el generador nativo que compila el contrato, y la elección queda registrada como tal. Aportes académicos incipientes, como el de Wasser et al. (2026), comienzan a examinar los contratos de datos desde una perspectiva arbitrada, lo que evidencia el tránsito del concepto desde la literatura divulgativa hacia la investigación formal.

El aporte de esta línea es que define y delimita el objeto de estudio y proporciona estándares de especificación sobre los cuales construir. Su límite, que es a la vez la principal oportunidad del presente trabajo, radica en que la producción existente es predominantemente práctica y divulgativa, que la estandarización ocurre apenas en el período comprendido entre 2023 y 2025, y que la evidencia empírica arbitrada sobre la utilidad de los contratos y su impacto cuantitativo en métricas operativas resulta prácticamente inexistente. El concepto está formulado, pero no evaluado.

Detección de errores y generación automática de reglas

Una sexta línea, de desarrollo reciente en su vertiente industrial, se ocupa de cómo detectar errores en los datos y de cómo generar las reglas que los detectan. En el plano académico, Abedjan et al. (2016) evaluaron herramientas de detección de errores sobre conjuntos de datos reales con verdad-terreno conocida y encontraron que las herramientas de transformación rindieron deficientemente cuando los errores eran semánticos, esto es, valores sintácticamente válidos y pertenecientes al dominio correcto pero erróneos; las reglas de las herramientas basadas en restricciones, por su parte, debieron obtenerse del propietario de los datos o del código de limpieza de la organización, es decir, de fuentes externas a los datos. El mismo estudio introdujo la noción de recall de cota superior para estimar lo que alcanzaría una herramienta configurada por un oráculo. Arocena et al. (2015) propusieron con BART un generador de errores controlado por restricciones, que produce errores detectables en proporciones definidas y verifica que cada uno viola la restricción de la que se deriva, práctica que la comunidad de bases de datos ha adoptado para evaluar herramientas de limpieza.

En el plano industrial, las bibliotecas de calidad sobre Spark han incorporado en los últimos dos años tres mecanismos de generación de reglas. El primero es el perfilado: DQX, la biblioteca de Databricks Labs, perfila un conjunto de datos y propone reglas candidatas a partir de sus estadísticas de resumen, columna por columna. El segundo es la generación asistida por modelos de lenguaje, que la misma biblioteca ofrece a partir de las estadísticas del perfil o de una descripción en lenguaje natural de los requisitos. El tercero es la compilación de contratos: DQX genera verificaciones ejecutables directamente desde contratos conforme al Open Data Contract Standard, con reglas derivadas de las propiedades del esquema, reglas explícitas embebidas en el contrato y reglas redactadas en lenguaje natural que un modelo de lenguaje traduce, conservando metadatos que trazan cada verificación hasta el contrato de origen (Databricks Labs, 2026b). La herramienta de línea de comandos del proyecto Data Contract exporta, asimismo, las reglas de calidad de un contrato a verificaciones de DQX (Data Contract CLI, 2026).

El aporte de esta línea es doble: la literatura provee el marco para evaluar detectores contra una verdad-terreno, y la industria resuelve la ejecución y la compilación de las reglas, de modo que el presente trabajo no necesita construir un compilador propio y delega esa función en el generador nativo de DQX. Su límite es que ninguno de los tres mecanismos resuelve el origen de las reglas que relacionan variables. El perfilado examina cada columna de forma independiente y toma como norma lo que los datos ya contienen; la generación asistida produce reglas a partir de estadísticas o de requisitos que alguien debe haber redactado previamente; y la compilación de contratos traduce con fidelidad las reglas que el contrato declara, sin pronunciarse sobre si esas reglas son correctas.

Descubrimiento de dependencias y restricciones a partir de los datos

Validación dirigida por metadatos estadísticos

Discusión

El examen conjunto de las seis líneas revela un patrón consistente: cada una resuelve una pieza del problema, pero ninguna resuelve la especificación. La tradición de validación a gran escala aporta el carácter declarativo de la verificación; las arquitecturas Lakehouse, el sustrato tecnológico y el cumplimiento de esquema; la observabilidad, la vigilancia continua; los paradigmas de gobierno, la necesidad del contrato como interfaz de confianza; la literatura sobre contratos, el objeto y su estándar; y las bibliotecas de calidad, la ejecución y la compilación de las reglas. Lo que ninguna aborda es de dónde deben salir las reglas y cómo se establece que son correctas antes de ejecutarlas.

Las herramientas disponibles infieren sus expectativas de los datos observados y las formulan columna por columna. Esa estrategia alcanza los fallos que se manifiestan en un solo campo, como un valor ausente o una categoría nunca vista, pero no los que surgen de la combinación de variables: un parto por cesárea atendido por una partera en un domicilio se compone de tres valores individualmente válidos cuya conjunción el instrumento de recolección excluye. En esos casos el contexto que da sentido al dato no se encuentra en el dato registrado, sino en la documentación de la fuente, que define qué significa cada variable y qué combinaciones admite. Inducir las reglas de los datos introduce, además, un sesgo estructural: la regla aprendida convierte en norma lo que los datos ya contienen, incluidos sus errores.

Las consecuencias de una especificación inadecuada son de dos tipos. Una regla formulada sin contexto puede declarar erróneos registros legítimos, desviándolos a cuarentena y descartando información válida, o bien aceptar como correctos registros que el instrumento excluye. La exploración empírica de este trabajo aporta evidencia de ambos efectos: el perfilador de DQX generó reglas de obligatoriedad sobre variables con vacíos legítimos, y ninguna de las herramientas evaluadas detectó una sola de las contradicciones entre variables inyectadas en el corpus (véase el apartado 7.1.3).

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

Justificación de la elección frente a CRISP-DM: el entregable principal de este proyecto es un artefacto técnico evaluable (un framework), no un modelo predictivo o descriptivo. CRISP-DM está optimizada para proyectos cuyo producto es un modelo analítico, mientras que DSR está diseñada específicamente para investigaciones cuyo producto es un artefacto cuya utilidad debe demostrarse empíricamente. DSR es un marco internacional reconocido en venues de ingeniería de software, sistemas de información y bases de datos. Por ello se adopta DSR como marco metodológico, con evaluación cuantitativa rigurosa en su fase de evaluación.

La articulación entre las fases de la metodología y los objetivos específicos del proyecto se sintetiza en la siguiente tabla, que asocia cada fase de DSR con el objetivo que la materializa y con su producto entregable.

Tabla 1. Correspondencia entre las fases de DSR, los objetivos específicos y sus productos entregables.

Fase DSR

Objetivo específico asociado

Producto entregable

1–2. Identificación del problema y definición de objetivos

Caracterizar el estado del arte

Marco conceptual y estado del arte; matriz de criterios de evaluación

3. Diseño y desarrollo (parte de diseño)

Diseñar la arquitectura y el DSL en YAML

Diagramas de arquitectura; ADR; especificación del DSL; JSON Schema

3. Diseño y desarrollo (parte de construcción)

Implementar el framework en PySpark

Framework v1.0 en repositorio; documentación técnica; cobertura de pruebas > 70 %

4–5. Demostración y evaluación

Evaluar el impacto mediante experimento controlado

Capítulo de resultados; dataset experimental publicado con DOI; análisis estadístico

6. Comunicación

Transversal a todos los objetivos

Documento final; repositorio público; sustentación

Fuente: elaboración propia.



DISEÑO EXPERIMENTAL DE LA FASE DE EVALUACIÓN

Enfoque de la evaluación

La evaluación del artefacto responde a una pregunta acotada: si un mecanismo de validación cuyas expectativas provienen de la documentación instrumental de la fuente detecta una clase de fallos que las herramientas que infieren sus expectativas de los datos observados no alcanzan, y a qué costo de especificación. En correspondencia con esa pregunta, las variables dependientes son la cobertura de detección, la tasa de falsos positivos y el esfuerzo de especificación. El tiempo medio de detección y el tiempo medio de remediación, presentes en el planteamiento del problema como evidencia de la magnitud del fenómeno, no se adoptan como variables del experimento, puesto que su medición exige un entorno operativo con incidentes reales y equipos de respuesta que el diseño no controla.

Siguiendo el marco de evaluación para la investigación en ciencia del diseño propuesto por Venable et al. (2016), que caracteriza cada episodio de evaluación según su propósito, formativo o sumativo, y según su paradigma, artificial o naturalista, el diseño combina dos episodios complementarios. El primero es artificial: se corrompe de manera controlada un corpus real y se mide la capacidad de cada herramienta para recuperar las corrupciones. El segundo es naturalista: se examinan los fallos que los datos oficiales ya contienen sin intervención alguna. La combinación responde a una advertencia explícita de la literatura, según la cual los errores sintéticos son adecuados para verificar la corrección de un algoritmo pero no bastan para juzgar su efectividad frente a errores reales, al punto que la mayoría de las herramientas estudiadas resultaron más efectivas sobre datos sintéticos que sobre datos reales (Abedjan et al., 2016).

Corpus y unidad de análisis

El caso de estudio principal emplea los microdatos de nacimientos de las Estadísticas Vitales 2023 del Departamento Administrativo Nacional de Estadística, fichero F35, con 515.549 registros y 39 variables. La integridad del archivo se verifica mediante su resumen SHA-256 antes de cualquier procesamiento, y la preparación del corpus rechaza el archivo si el resumen no coincide con el publicado en el repositorio. Cada registro recibe un identificador asignado sobre el archivo completo y antes de cualquier muestreo, de modo que toda fila del corpus experimental remite a una posición verificable del archivo oficial.

El experimento opera sobre una muestra estratificada por departamento de nacimiento, que arroja 50.001 registros; la diferencia de un registro respecto del tamaño nominal obedece al redondeo por estrato. La muestra se confirmó contra el archivo completo durante la preparación, y su huella criptográfica queda registrada junto al corpus. Antes de la inyección, la preparación normaliza la representación de los valores, de manera que todas las herramientas evaluadas reciben un único formato por celda y ninguna diferencia de desempeño pueda atribuirse a la forma en que los datos llegan a cada una.

La unidad de análisis es el par formado por el registro y la instancia vulnerada. Una detección se considera acertada cuando señala el registro corrompido por alguna de las columnas que la instancia declara: una herramienta que reporta la contradicción entre el tipo de parto, el atendiente y el sitio por una columna distinta de la que se corrompió ha visto el fallo, mientras que señalar el registro por una columna ajena a la instancia no constituye una detección. Sin el registro de la taxonomía, el criterio se reduce al de la celda corrompida. Se exceptúan las anotaciones que refieren al registro completo, a saber, los duplicados inyectados y los casos del bloque de control descrito en 5.1.5, que se evalúan por registro.

Generación de la verdad-terreno

La verdad-terreno se construye mediante un arnés de inyección que distingue dos capas conceptualmente independientes. La primera es la estrategia de corrupción, un mecanismo definido sin referencia a dominio alguno: sustituir un valor por otro del mismo catálogo, fijar varios campos a una combinación, romper una relación de orden entre dos cantidades o anular un valor, entre once estrategias. La segunda es la instancia de la taxonomía descrita en el apartado 4.1.9, que expresa una expectativa del dominio con procedencia documental. El plan del experimento une ambas capas bloque a bloque, y cada anotación del registro de verdad-terreno consigna por separado la estrategia aplicada y la instancia vulnerada. La cobertura se mide contra instancias; la validez interna de la manipulación se argumenta con estrategias.

El arnés no nació con esta separación. En su primera versión tenía una sola noción, el tipo de error, que mezclaba el mecanismo con que se corrompe un dato y la expectativa que la corrupción viola. Al formalizar la taxonomía detecté que el inyector validaba sus identificadores de estrategia contra el registro de este caso de estudio, lo que ataba un mecanismo agnóstico a un único dominio; corté el acoplamiento y dejé un puente que seguía resolviendo nombres contra un registro global por defecto, es decir, que contradecía el diseño que venía a proteger. ADR-002, del 18 de septiembre de 2026, lo retira (ANEXO B), y una prueba impide que el registro global reaparezca. De la separación resultante se siguió además un hallazgo que no estaba previsto: ninguna de las diez estrategias de corrupción anulaba un valor, de modo que la instancia de control de valor ausente era inalcanzable y el control no controlaba nada. Añadí la estrategia de anulación (un control que no puede ejecutarse no controla nada) y al implementarla descubrí que la línea de órdenes escribía el corpus convirtiendo todo a texto, lo que transformaba el nulo inyectado en la cadena «None»; sin esa corrección, la única estrategia que el control necesitaba habría quedado inoperante en silencio.

Cuando un bloque declara la instancia que pretende vulnerar, el arnés la emplea como oráculo en dos momentos. Antes de corromper un registro exige que este sea evaluable y conforme con la instancia, con lo cual ninguna violación presente en los datos oficiales ingresa al registro de verdad-terreno como si hubiese sido inyectada. Después de corromperlo exige que el registro resultante viole efectivamente la instancia, y descarta toda propuesta que no lo haga. El caso que motiva este segundo control es la doble codificación del tiempo de gestación: un desplazamiento aleatorio de la codificación agrupada produce en ocasiones el par correspondiente a la semana 37, que es legítimo porque los puntos de corte de ambas codificaciones difieren, y que sin el oráculo habría ingresado a la verdad-terreno como fallo.

Este procedimiento tiene precedente directo en la literatura de limpieza de datos, que desde sus primeras sistematizaciones distingue la detección de la corrección de un dato sucio (Rahm y Do, 2000). El generador de errores BART produce, para cada restricción declarada, una proporción controlada de errores detectables, y tras aplicar los cambios ejecuta la consulta de detección de cada restricción para verificar las violaciones generadas (Arocena et al., 2015). La analogía más amplia proviene de la ingeniería de software, donde la calidad de una batería de pruebas se estima sembrando en el programa fallas artificiales, denominadas mutantes, generadas por operadores sistemáticos. Just et al. (2014), sobre 357 fallas reales en cinco aplicaciones, encontraron una correlación estadísticamente significativa entre la capacidad de una batería para detectar mutantes y su capacidad para detectar fallas reales. En la correspondencia con el presente diseño, las estrategias cumplen el papel de los operadores de mutación, las herramientas evaluadas el de la batería de pruebas y las violaciones nativas el de las fallas reales.

Toda aleatoriedad del arnés se deriva de una semilla maestra mediante una función de resumen criptográfico aplicada a la etiqueta de cada etapa, y el registro de verdad-terreno se firma con un resumen SHA-256 que se verifica al cargarlo, de manera que una alteración posterior impide la evaluación en lugar de producir métricas silenciosamente erróneas.

Instancias incluidas

Ingresan al experimento las instancias con procedencia documental. Las instancias B4, B5, B7 y B10 se excluyen, puesto que su formulación depende de una tasa clínica que la documentación del instrumento no establece, y el arnés no puede inyectar la violación de un umbral que ninguna fuente declara sin que la verdad-terreno pase a depender de una elección del autor. La instancia B1, que exige contrastar el par departamento-municipio contra la División Político-Administrativa, permanece fuera del experimento mientras no se incorpore el catálogo oficial. Mientras el catálogo oficial de la División Político-Administrativa no esté disponible, esas instancias quedan fuera del experimento y así se reporta. Las instancias de control A1 a A4, cuyas violaciones cualquier perfilador debe detectar, se incluyen como verificación de que las herramientas operan correctamente: si una herramienta no detecta siquiera estos fallos, su desempeño en los restantes no puede atribuirse a la procedencia de la expectativa.

La taxonomía se amplió durante la preparación del experimento. A partir del recorrido de las veintiuna variables del fichero que la primera versión no examinaba, se formularon veinticinco reglas candidatas que, antes de su registro, se sometieron al censo descrito en 5.1.5. Veintidós lo superaron sin violaciones nativas y se registraron como instancias, lo que eleva el registro a treinta y seis instancias agrupadas en quince formas y completa el recorrido de las treinta y nueve variables del fichero. Las nuevas instancias pueblan dos celdas del plano de clasificación que la primera versión declaraba vacías: la del valor fuera del dominio que el instrumento declara, distinta del dominio observado en los datos, y la del código aislado contrastado contra un catálogo externo, en este caso el estándar ISO 3166-1 para el país de residencia. Dos reglas adicionales permanecen a la espera del catálogo de la División Político-Administrativa, y una se descartó por la razón expuesta en 5.1.5.

Esas veinticinco candidatas no salieron de una lectura general: recorrí variable por variable las veintiuna del fichero que la primera versión de la taxonomía no había examinado, y dejé escrita una decisión por cada una. Tres no entraron, y los motivos son distintos: una la descarté porque la muestra la contradecía en el 96,4 %, y dos esperan el catálogo oficial de la División Político-Administrativa. Hubo además una decisión que no es técnica y que conviene declarar: la variable de pertenencia étnica del nacido vivo admite formalmente reglas de dominio, y resolví no construir ninguna sobre ella, porque no identifiqué una expectativa de calidad que justifique someter ese campo a una regla de aceptación. Cuatro variables más están documentadas solo por su código de ausencia: el instrumento no declara su rango válido, y de esa omisión del documento salió la lección de que interpretar las categorías enumeradas como el dominio completo produce reglas falsas.

Violaciones nativas y bloque de control

Antes de la inyección, cada instancia se evalúa sobre el corpus sin intervenir, con el fin de establecer cuántos registros son evaluables y cuántos ya la violan. Los registros que ya violan alguna instancia se excluyen de la inyección, de la selección de casos de control y del cómputo de falsos positivos: una detección sobre ellos no constituye acierto ni error, puesto que la herramienta puede estar señalando un fallo real que el registro de verdad-terreno no anota. Estos registros se reportan por separado como resultado del episodio naturalista.

El censo cumple, además, una función que no estaba prevista en el diseño original y que constituye un hallazgo del proyecto. La instancia B8 afirmaba que el número de hijos nacidos vivos no puede superar el número de embarazos por la definición misma de ambas variables, contaba con localizador documental y superaba la compuerta de verificación del registro. El censo la contradijo en 615 registros, el 1,2 % de la muestra. De ellos, 438 correspondían a partos múltiples, en los que un único embarazo aporta dos o más nacidos vivos, y 177 a partos simples compatibles con embarazos múltiples anteriores, que el certificado no registra. La regla era falsa porque omitía la multiplicidad del parto. Su reformulación restringe el juicio a los primeros embarazos, en los que no existe historia previa y el número de hijos nacidos vivos no puede exceder la multiplicidad del parto presente. Sobre 20.674 registros evaluables, la regla reformulada identifica 37 violaciones, todas con el mismo patrón, que contradicen las definiciones declaradas por el propio instrumento.

El censo de las reglas candidatas aportó un segundo caso del mismo fenómeno. La documentación del instrumento enumera para el último grado aprobado por la madre un único código, el que representa la ausencia de información, y una lectura literal de esa enumeración conduce a la regla según la cual la variable solo puede tomar dicho valor. La muestra la contradice en el 96,4 % de los registros, que contienen grados efectivos. La documentación, en efecto, etiqueta el código de ausencia de las variables numéricas sin declarar su rango válido, de modo que interpretar sus categorías como el dominio completo de la variable produce reglas falsas. El caso reviste especial relevancia para la superficie de especificación asistida descrita en 5.1.6, que opera sobre ese mismo documento y es susceptible de proponer esa misma regla.

De ambos hallazgos se deriva un principio del diseño: la procedencia documental es condición necesaria pero no suficiente para fundamentar una instancia, y el contraste con los datos reales forma parte de su fundamentación. En consecuencia, toda instancia con procedencia cuya tasa de violaciones nativas supere un umbral fijado de antemano retorna a revisión antes de ingresar al experimento. El umbral de retorno a revisión se fija en el 1 % de los registros evaluables, y la cifra no es convencional: con ese valor la versión original de la instancia B8, que es falsa, dispara con su 1,24 %, y la reformulada, que es correcta, no lo hace con su 0,18 %. Se descartó un umbral de cero violaciones nativas porque habría rechazado reglas correctas: los datos oficiales contienen errores reales, y las violaciones que subsisten en la regla reformulada son registros que contradicen al propio instrumento. El censo arrojó también que las instancias B2, B3, B6 y B9, así como las veintidós instancias incorporadas, no registran violaciones nativas, lo que indica que el productor valida dominios y combinaciones de categorías antes de la publicación y que los fallos que subsisten en los datos oficiales se concentran en relaciones que no valida, y que los 22 duplicados exactos presentes en la muestra corresponden a registros con un promedio de 24,7 campos sin información, frente a 3,6 en el conjunto, lo que indica que en microdatos categóricos sin identificador la coincidencia exacta de dos registros no prueba la repetición de una entidad.

El bloque de control se compone de registros reales, infrecuentes pero legítimos, que ninguna regla correctamente formulada debería señalar: madres de cuarenta años o más con un único hijo, recién nacidos de cuatro mil gramos o más con gestación a término, partos espontáneos atendidos por partera en domicilio rural disperso, prematuros extremos de muy bajo peso, madres de treinta y cinco años o más con cinco o más hijos, y madres de treinta años o más con formación de maestría o doctorado. Cada caso se define mediante un patrón y no mediante un ejemplo puntual, se selecciona excluyendo los registros con violaciones nativas y se muestrea hasta un cupo de 150 registros, cifra que el estudio exploratorio mostró necesaria para que el intervalo de la tasa de falsos positivos resulte interpretable. Las detecciones sobre este bloque miden los falsos positivos por caso y no solo en agregado. En la muestra, la población de los seis casos oscila entre 209 y 880 registros, de modo que todos alcanzan el cupo.

Separación entre la verdad-terreno y el detector evaluado

El diseño debe responder a una objeción previsible: si las instancias que definen la verdad-terreno y las reglas del contrato evaluado proceden del mismo documento, el contrato acertaría por construcción y la comparación no mediría nada. La objeción se atiende mediante dos argumentos complementarios y un procedimiento que los hace verificables.

El primer argumento sostiene que el acierto del contrato no es el hallazgo del experimento. Lo que se mide es la distancia entre lo que alcanzan las herramientas que infieren sus expectativas de los datos y lo que exige cada instancia según la procedencia de su expectativa, distancia que la taxonomía predice antes de la medición y que, por tanto, puede resultar refutada. Abedjan et al. (2016) emplean con este mismo sentido la noción de recall de cota superior, definida como una estimación del recall que alcanzaría una herramienta configurada por un oráculo y calculada a partir de la verdad-terreno conocida. El mismo estudio reporta que las herramientas de transformación rindieron deficientemente sobre el conjunto de datos cuyos errores eran de naturaleza semántica, con valores sintácticamente válidos y pertenecientes al dominio correcto pero erróneos, y que las reglas de las herramientas basadas en restricciones se obtuvieron del propietario de los datos o del código de limpieza de la organización, es decir, de fuentes externas a los datos. La literatura sobre evaluación de sistemas de inteligencia artificial documenta el riesgo de sobreinterpretar un puntaje en ausencia de controles simples: Ganguli et al. (2023) relatan una medición de sesgo que arrojó un valor nulo porque el modelo evaluado no estaba respondiendo las preguntas, resultado técnicamente correcto y carente de utilidad. Las instancias de control A1 a A4 cumplen en este diseño esa función.

El segundo argumento sostiene que el contrato evaluado se redacta mediante un proceso independiente de la verdad-terreno y que, en consecuencia, puede fallar. La literatura sobre el problema del oráculo en pruebas de software reconoce la especificación y el desarrollo por contratos como fuentes legítimas de oráculos automatizados, y al ser humano como fuente última cuando ninguna resulta suficiente (Barr et al., 2015); la legitimidad del oráculo, sin embargo, no exime de separarlo del artefacto evaluado. La misma exigencia aparece en la práctica de los desarrolladores de modelos de lenguaje, que equiparan a hacer trampa el que un modelo haya visto las preguntas de una evaluación durante su entrenamiento, y que reconocen que los auditores restringen la información compartida con el auditado para preservar la integridad de la evaluación (Ganguli et al., 2023). La instancia B8 es el contraejemplo que lo impide en este dominio: una regla redactada desde la documentación, con localizador y aprobada por la compuerta, resultó falsa.

El procedimiento que hace verificable la separación es el siguiente. Las reglas del contrato evaluado se generan mediante la superficie de especificación asistida por un modelo de lenguaje, que recibe como única entrada el documento de metadatos del productor y el perfil estructural del conjunto de datos, sin acceso al registro de la taxonomía, a sus predicados ni al registro de verdad-terreno. Cada regla propuesta debe citar el localizador del documento que la sustenta. La revisión humana se limita a aceptar o rechazar cada propuesta verificando que la cita la sustente, sin modificar reglas ni añadir otras, y cada decisión se registra con su justificación. El conjunto de reglas aceptadas se congela y se firma con un resumen criptográfico antes de su primer contacto con el registro de verdad-terreno. Las divergencias entre el contrato y el oráculo se adjudican en ambas direcciones contra el documento de metadatos y contra el censo de violaciones nativas, pues el caso de B8 muestra que el error puede residir en la taxonomía y no en el contrato. Subsiste un riesgo residual, que se declara: el revisor humano es también el autor de la taxonomía. Su intervención se acota a la decisión binaria descrita, y se reporta cuántas reglas aceptadas coinciden con instancias existentes y cuántas son nuevas. El modelo es el mismo para la segunda, la cuarta y la quinta línea, con temperatura cero, de modo que ninguna diferencia entre ellas pueda atribuirse al modelo; queda fijado en el preregistro.

Tratamientos y métricas

Cada herramienta evaluada constituye un tratamiento que se aplica sobre el mismo corpus corrompido y se mide con la misma función de evaluación, condición necesaria para que las diferencias observadas provengan de las herramientas y no del camino que recorren sus resultados hasta la comparación. Durante la preparación de la evaluación se verificó que la compilación de contratos ODCS a verificaciones ejecutables ya está disponible en el generador nativo de DQX desde su versión 0.11, de modo que el proyecto delega en él esa función y concentra su contribución en la especificación con procedencia documental. En consecuencia, las líneas base se definen por el origen de sus reglas y no por la herramienta, y todas se ejecutan en el mismo motor: L1, reglas inducidas por el perfilador de DQX; L2, reglas generadas por un modelo de lenguaje a partir de las estadísticas del perfil; L3, un contrato ODCS que declara únicamente el esquema; L4, el contrato de dcgov, producido por la superficie de autoría descrita en 5.1.6; y L5, una ablación de L4 que emplea el mismo modelo de lenguaje y el mismo documento de metadatos, sin localizadores obligatorios, sin censo y sin revisión humana. La comparación entre L4 y L5 aísla la contribución del proceso de especificación con procedencia frente a la mera disponibilidad de la documentación. L1 y L2 perfilan el corpus limpio y sus reglas se aplican al corrompido, y L2, L4 y L5 emplean el mismo modelo de lenguaje.

L5 no fue siempre esta línea, y el motivo del cambio es parte del argumento. En su primera definición representaba reglas escritas a mano por un ingeniero experto con tiempo acotado: la línea base que cualquier lector pediría, porque es la que responde a la pregunta de si todo esto hacía falta. La redefiní como ablación el 18 de septiembre de 2026 al advertir que, en las condiciones de este trabajo, esa línea no podía existir. La única persona disponible para escribir esas reglas era el autor, y el autor es quien escribió los predicados de la taxonomía que definen la verdad-terreno contra la que se mide el contrato. Una línea humana redactada por el autor del oráculo no es una línea base: es el oráculo con otro nombre, y su cobertura mediría la memoria del redactor y no la capacidad del método. Sería además la comparación más favorable a la tesis y la menos informativa, porque su resultado estaría determinado antes de ejecutarla.

Lo que se puso en su lugar es más exigente y no menos. L5 emplea el mismo modelo de lenguaje y el mismo documento del productor que L4, y comparte con ella el enunciado del problema palabra por palabra, extremo que una prueba automática verifica en cada integración; lo único que L4 añade es la exigencia de procedencia y el recorrido de la superficie de autoría. La comparación deja así de preguntar si el método vence a un humano y pregunta si el proceso aporta sobre la mera disponibilidad del documento, que es la objeción más fuerte que este trabajo puede recibir: entréguele el documento a un modelo y ya está. Si L5 iguala o supera a L4, la contribución no es el proceso sino la documentación, y el preregistro compromete a reportarlo así.

La línea humana no se abandona, se aplaza con una condición explícita: si se consigue un ingeniero de datos sin conocimiento de este proyecto, entra como sexta línea con su propio preregistro, y la función que aplica la herramienta de validación manual se conserva en el código para ese día. Mientras no exista esa persona, el trabajo prefiere declarar la ausencia de la línea humana entre sus limitaciones antes que fabricar una con el único participante que no puede ser imparcial.

Las métricas son las siguientes. La cobertura por instancia se define como la proporción de registros corrompidos de una instancia que la herramienta detecta conforme al criterio de 5.1.2, y una instancia se considera cubierta cuando esa proporción alcanza al menos la mitad; el umbral evita atribuir cobertura a herramientas que aciertan de forma incidental. La precisión se define como la proporción de detecciones válidas. La tasa de falsos positivos se define como la proporción de registros limpios que reciben al menos una detección inválida, una vez excluidos los registros con violaciones nativas; se expresa por registro para que resulte comparable con la tasa sobre el bloque de control y no pueda exceder la unidad. La tasa de falsos positivos sobre el bloque de control se calcula por caso legítimo como la proporción de registros señalados. El esfuerzo de especificación se mide en la sesión 13 mediante un protocolo cronometrado. El esfuerzo de especificación no se instrumenta en este trabajo y se declara como limitación: medirlo exige un protocolo cronometrado con personas ajenas al proyecto, que queda como trabajo futuro.

Réplicas y análisis

Cada corrida del experimento se repite con semillas derivadas de la semilla maestra mediante etiquetas distintas, de modo que cada réplica selecciona registros y valores de corrupción diferentes y reproducibles. Las métricas se reportan con intervalos de confianza obtenidos por remuestreo bootstrap sobre las réplicas, y la comparación entre herramientas emplea pruebas no paramétricas pareadas sobre las mismas réplicas. Cada línea se mide con tres réplicas de semillas distintas y se reporta la mediana y el rango. Estos valores quedaron fijados en el preregistro antes de medir, y su modificación posterior exige una enmienda fechada en ese documento.

Amenazas a la validez

La principal amenaza a la validez interna es la circularidad entre la verdad-terreno y el detector, atendida mediante el procedimiento descrito en 5.1.6. La validez de constructo se ve amenazada por la posibilidad de que los errores inyectados no representen los errores reales; la literatura advierte que las herramientas tienden a mostrar mayor efectividad sobre errores sintéticos que sobre errores reales (Abedjan et al., 2016), y el diseño responde a ello con el episodio naturalista, y la validez externa se limita en consecuencia a una sola fuente documental., y la generalización a fuentes sin documentación formal no se afirma. Finalmente, la validez de conclusión depende del número de réplicas y del tamaño de las poblaciones evaluables, que el censo previo informa para cada instancia y cada caso de control. Durante las primeras corridas se detectaron y corrigieron cuatro defectos del instrumento antes de producir la medición de referencia; el de mayor efecto dejaba sin protección a 40 de los 900 casos de control, que recibieron corrupciones y sesgaban la tasa medida sobre ese bloque. Cada corrección cuenta con una prueba de regresión que falla sin ella.

Los nombro porque cada uno habría sesgado una cifra distinta del capítulo de resultados. El de mayor efecto comparaba el identificador de fila como texto contra su versión numérica, de modo que 40 de los 900 casos de control quedaron sin protección, recibieron corrupciones e inflaron la tasa de falsos positivos medida sobre ese bloque. El segundo heredaba el identificador de fila en los registros que la estrategia de duplicación generaba. El tercero dejaba el identificador fuera del contrato de la tercera línea base. El cuarto calculaba la tasa de falsos positivos dividiendo celdas entre filas, lo que la hacía incomparable con la tasa del bloque de control. Cada corrección cuenta con una prueba de regresión que falla sin ella.

DISEÑO DE LA SOLUCIÓN



VISIÓN GENERAL

El framework se inscribe en la arquitectura medallion y ubica un artefacto de validación en la frontera entre las capas Bronze y Silver. Los datos llegan a la capa Bronze tal como los entrega la fuente, sin transformación, lo que preserva una copia fiel del origen. Antes de su tránsito a la capa Silver, cada carga se somete a la validación que establece el contrato de datos de esa fuente, y de ella resultan dos caminos: los registros que cumplen el contrato continúan hacia la capa Silver, y los que no lo cumplen se desvían a una tabla de cuarentena, acompañados de la regla que incumplieron y de la fuente documental que la sustenta. Ningún registro se descarta en silencio y ningún registro no conforme alcanza a los consumidores analíticos.

Las reglas del contrato no se infieren de los datos. Las propone un modelo de lenguaje a partir del contexto base de la fuente, esto es, de su documentación instrumental y del esquema de la tabla, y atraviesan dos filtros antes de ejecutarse: el contraste con los datos reales, que puede refutarlas, y la revisión del responsable de gobierno de datos, que decide su aceptación. Las reglas no se limitan a una columna, sino que expresan relaciones entre varias variables que solo el contexto de la fuente permite formular. El contrato, por último, no es un artefacto estático: evoluciona en un ciclo continuo en el que los patrones observados en la cuarentena y en las métricas de operación originan nuevas propuestas, y en el que el responsable de gobierno puede agregar o retirar reglas en cada versión.

PRINCIPIOS DE DISEÑO

El primero de los cinco principios de este diseño es la anticipación: la validación ocurre en el punto más temprano en que los datos pueden juzgarse contra las expectativas de sus consumidores, la frontera Bronze–Silver, conforme al paradigma shift-left. El segundo es que la documentación propone y los datos refutan: las reglas se derivan del contexto de la fuente y no de los datos observados, pero ninguna se acepta sin contrastarla con ellos. Es el único de los cinco que no salió del marco conceptual, y el párrafo que sigue cuenta de dónde salió. El tercero es la procedencia obligatoria: toda regla ejecutable declara la cita textual que la sustenta, el resultado de su contraste y la decisión humana que la aceptó, y nada se ejecuta sin esa declaración. El cuarto es la delegación de la ejecución: la compilación y la aplicación de las reglas se confían al motor nativo de DQX, de modo que el artefacto concentra su aporte en la especificación. El quinto es el gobierno humano: el modelo de lenguaje propone y el responsable de gobierno de datos decide.

Cuatro de esos cinco principios son derivaciones del marco. El segundo no: salió de un error propio. En septiembre de 2026, al construir la taxonomía, escribí la instancia B8 (los hijos nacidos vivos no pueden superar el número de embarazos), la fundamenté con el localizador del instrumento y pasó la compuerta de procedencia. Era falsa. El censo sobre la muestra de 50.001 registros la contradijo en 615 registros oficiales: 438 eran partos múltiples, en los que un único embarazo aporta dos o más nacidos vivos, y 177 partos simples compatibles con embarazos múltiples anteriores que el certificado no registra. Ninguno de los 615 era un error de los datos. La corrección no vino de los datos ni del modelo, sino de una tercera definición del mismo documento, la multiplicidad del embarazo: restringida a los primeros embarazos, la regla reformulada deja 37 violaciones sobre 20.674 registros evaluables, y esas sí contradicen al propio instrumento. Semanas más tarde la candidata K15, leyendo literalmente la misma documentación, resultó contradicha en el 96,4 % de la muestra. De esos dos episodios sale el principio que gobierna el artefacto entero (la documentación propone y los datos refutan) y, con él, la decisión de que el censo no fuera un informe sino una compuerta: lo que distingue a las dos versiones de B8 no es su procedencia, que es la misma, sino lo que los datos dicen de cada una.

ARQUITECTURA

La arquitectura se describe con los dos primeros niveles del modelo C4: el contexto, que sitúa el sistema frente a las personas y los sistemas con los que interactúa, y los contenedores, que muestran sus piezas desplegables y el recorrido de una carga.

Contexto

Cinco actores rodean al sistema. El productor de la fuente entrega los datos y su documentación instrumental, que en el caso de estudio principal es el documento de metadatos del Departamento Administrativo Nacional de Estadística. El servicio de modelos de lenguaje recibe esa documentación y el esquema de la tabla, y devuelve reglas propuestas con sus citas. El responsable de gobierno de datos revisa esas propuestas y las versiones del contrato. Apache Airflow orquesta cada carga. Los consumidores analíticos reciben únicamente los datos conformes, en la capa Silver.



Figura 9. Contexto del sistema (nivel 1 del modelo C4).



Fuente: elaboración propia.

Cinco actores alrededor de un solo sistema, y una sola interfaz que cruza la frontera: el contrato. El productor entrega datos y documentación; el modelo de lenguaje propone reglas con cita; el gobierno de datos acepta o rechaza y revisa la cuarentena; Airflow dispara la validación de cada carga; y los consumidores reciben únicamente lo conforme. Lo que el diagrama deja fuera a propósito es quién decide, que el capítulo 7 declara como límite.



Contenedores y recorrido de una carga

Todos los contenedores de datos residen en Databricks y se registran en Unity Catalog. Por cada fuente existen tres tablas: la tabla Bronze, que recibe los datos tal como llegan; la tabla Silver, que recibe las filas conformes; y la tabla de cuarentena, que recibe las no conformes. Un DAG de Airflow por fuente detecta la llegada de una carga y dispara el artefacto de validación, que opera en cuatro pasos. Primero valida el contrato vigente contra el esquema oficial de ODCS y contra el perfil de procedencia, y detiene la carga si el contrato no es válido. Luego DQX compila el contrato a verificaciones ejecutables y dcgov las enriquece con la procedencia de cada regla. Por último, DQX aplica las verificaciones a la tabla Bronze y separa las filas en los dos caminos. Los resultados de cada ejecución se registran en tablas de métricas que alimentan un tablero de observabilidad.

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

El tercer paso es el censo, que constituye la compuerta del proceso. Cada propuesta se ejecuta sobre el corpus limpio y se mide qué proporción de los registros evaluables ya la viola antes de inyectar fallo alguno. El cómputo emplea la misma semántica de tres valores con que DQX juzga una expresión —un registro la cumple si la expresión es verdadera, la incumple si es falsa y no es evaluable si es nula—, de modo que el censo cuenta lo mismo que contará la ejecución. Una tasa superior al umbral no demuestra que los datos estén mal: la experiencia del apartado 4.2 indica que suele señalar una regla mal formulada, y por eso la propuesta regresa a revisión en lugar de ser rechazada.

El cuarto paso es la decisión humana. El responsable de gobierno de datos revisa cada propuesta con la evidencia del censo a la vista y la acepta o la rechaza, y esa decisión, con su autor, su fecha y su justificación, se inscribe en el contrato junto a la regla y no en un registro aparte. Ninguna regla se acepta con un censo que la devuelva a revisión, condición que el validador del contrato verifica de manera independiente. Las propuestas rechazadas no desaparecen: quedan en el acta de la corrida, fuera del contrato y dentro del expediente, porque el contrato muestra las reglas que sobrevivieron pero no el trabajo del filtro, que es la otra mitad del argumento.

La diferencia entre la cuarta y la quinta línea base queda así delimitada con precisión. Ambas emplean el mismo modelo de lenguaje y el mismo documento, y comparten palabra por palabra el enunciado del problema, extremo que una prueba automática verifica en cada integración. Lo único que la cuarta línea añade es la exigencia de procedencia y el recorrido que acaba de describirse. Si la comparación la favorece, la ventaja es atribuible a ese proceso y no a una formulación más afortunada de la tarea.

Validación y enrutamiento

La validación aplica las verificaciones compiladas sobre la carga en la capa Bronze y separa las filas según la criticidad de las reglas que incumplen. Una fila que incumple al menos una regla de criticidad error se desvía a la cuarentena; una fila que solo incumple reglas de criticidad advertencia continúa hacia la capa Silver, pero su incumplimiento queda registrado en las métricas. La criticidad es, por tanto, la decisión de gobierno que determina qué incumplimientos detienen un dato y cuáles solo se observan.

Cuarentena por fuente

Cada fuente dispone de su propia tabla de cuarentena, que conserva las columnas originales de la fila y añade, por cada incumplimiento, la regla, las columnas involucradas, el identificador de la regla en el contrato, sus localizadores documentales, la versión del contrato y el identificador de la ejecución. Separar la cuarentena por fuente preserva el esquema de cada una, facilita que su responsable la revise y permite gobernar el acceso a ella con los mismos permisos que la tabla de origen. Las filas en cuarentena no se eliminan ni se corrigen de forma automática: su remediación es una decisión humana, y su reingreso a la capa Silver ocurre por reproceso una vez corregida la causa.

Observabilidad

Cada ejecución registra métricas de resumen, como las filas de entrada, las conformes y las desviadas, y el detalle de incumplimientos por regla, siempre asociados a la versión del contrato que los produjo. Un tablero en Databricks SQL expone la tasa de cuarentena por fuente y por regla, las reglas que más se incumplen y su evolución entre versiones del contrato. La versión del contrato es la dimensión central del tablero, porque permite distinguir un cambio en los datos de un cambio en las reglas, y es la fuente de la retroalimentación que alimenta el ciclo de vida descrito más adelante.

Integración con Unity Catalog

El contrato se refleja en el catálogo en tres niveles. En las tablas Silver y de cuarentena, las propiedades de tabla registran el identificador del contrato, su versión y su resumen criptográfico, de manera que cualquier consulta sobre el catálogo permite saber bajo qué contrato se produjo cada tabla. El responsable de gobierno figura como propietario, y las columnas que intervienen en reglas del contrato reciben etiquetas que remiten a esas reglas. El linaje, por último, no requiere instrumentación propia: al leer y escribir por nombre de tabla, Unity Catalog registra las relaciones entre Bronze, Silver y cuarentena hasta el nivel de columna, junto con el trabajo que las produjo.

Orquestación con Apache Airflow

Cada fuente cuenta con un DAG de Airflow que encadena cuatro tareas: la detección de una carga nueva en la capa Bronze; la validación del contrato vigente, que detiene el DAG si el contrato no es válido; la ejecución en Databricks del trabajo que compila, enriquece, aplica y escribe en Silver y en cuarentena; y la publicación de métricas, que emite una alerta cuando la tasa de cuarentena supera el umbral que el responsable de gobierno haya fijado para esa fuente. La versión del contrato queda fijada al inicio de cada ejecución, de modo que una carga nunca se valida con dos versiones distintas.

CICLO DE VIDA DEL CONTRATO

El contrato evoluciona en un ciclo de seis pasos. El modelo de lenguaje propone reglas a partir del contexto base; el contraste con los datos reales sostiene o refuta cada propuesta, y una propuesta refutada se reformula; el responsable de gobierno acepta o rechaza las propuestas y puede, además, agregar reglas propias o retirar reglas vigentes; el contrato se publica con una versión nueva; la versión publicada opera en cada carga; y los patrones que se acumulan en la cuarentena y en las métricas originan nuevas propuestas o señalan reglas por retirar o ajustar. Las reglas que agrega el responsable de gobierno atraviesan el mismo contraste que las propuestas por el modelo y quedan registradas con autoría manual.

Hace falta acotar qué significa aquí observabilidad activa, porque el término admite una lectura más amplia que la que este trabajo sostiene. Los métodos de detección de derivas que el marco conceptual expone (las pruebas de distancia entre distribuciones y los índices de estabilidad) no se implementan ni se miden en este trabajo: se exponen porque delimitan lo que la observabilidad estadística puede ver, que es precisamente lo complementario de lo que el artefacto detecta. Lo que el artefacto observa es el comportamiento del contrato sobre cada carga: la tasa de cuarentena por fuente y por versión del contrato, el incumplimiento por regla con su localizador documental, la cola de remediación pendiente y el efecto de cambiar la versión del contrato. La detección de derivas de distribución, de frescura y de volumen queda fuera del alcance, y la plataforma objetivo la ofrece de forma nativa.

De los seis pasos de este ciclo, cuatro están implementados y verificados en integración continua: la propuesta, el censo, la revisión y la publicación versionada. El quinto, la operación de la versión publicada en cada carga, está implementado y probado sobre Spark y DQX reales, pero no contra Unity Catalog. El sexto, la realimentación desde la cuarentena y las métricas hacia nuevas propuestas, está diseñado y no construido: las vistas del tablero existen para responder si una versión nueva detectó más o solo molestó más, y esa pregunta todavía no se ha respondido. El ciclo se presenta aquí como diseño, no como resultado.

Las versiones siguen el versionado semántico: la versión menor aumenta al agregar una regla, la mayor al retirar una regla o modificar su significado, y la de parche al corregir metadatos sin efecto sobre la ejecución. Cada versión se valida de forma automática en la integración continua antes de publicarse. El aprendizaje del sistema reside en este ciclo y no en un ajuste automático de las reglas: ninguna regla cambia sin pasar por el contraste con los datos y por la decisión humana.



Figura 11. Ciclo de vida del contrato de datos.



Fuente: elaboración propia.

El contrato como objeto con ciclo de vida y no como fichero: propuesta, censo, decisión, publicación con versión y huella, operación en cada carga y retroalimentación. Las dos flechas de vuelta son las que importan: una regla refutada por el censo se reformula, y lo que la cuarentena y las métricas enseñan vuelve como propuesta nueva o como regla a retirar.



MODO OPERATIVO Y PROTOCOLO DE EVALUACIÓN

Los mismos componentes sirven a dos usos que deben distinguirse. En el modo operativo, que corresponde al uso del framework en una organización, el responsable de gobierno ejerce todas las facultades descritas: acepta, rechaza, agrega, retira y ajusta reglas. En el protocolo de evaluación descrito en el apartado 5.1.6, en cambio, la revisión se restringe a aceptar o rechazar cada propuesta sin modificarla ni agregar otras, porque el revisor es también el autor de la taxonomía contra la que se mide el contrato, y cualquier intervención adicional podría trasladar al contrato el conocimiento de la verdad-terreno. El contrato evaluado en el experimento es, por tanto, el que produce la superficie de autoría bajo esa restricción, y no un contrato ajustado por su autor.

A la fecha de esta versión del informe se encuentran implementados el lenguaje de contratos con su validación, verificado frente al generador nativo de DQX en su versión 0.16 mediante una prueba que regenera la compilación en cada integración; la superficie de autoría descrita en el apartado 6.4.2, con su compuerta de forma, su censo y su registro de revisión; el enrutamiento por criticidad hacia la capa Silver y hacia la cuarentena de cada fuente, ejecutado de extremo a extremo sobre Spark con reglas aplicadas por DQX y verificado contra el registro de corrupciones; las métricas de cada ejecución y su detalle por regla; el reflejo del contrato en las propiedades y las etiquetas del catálogo; el grafo de orquestación en Apache Airflow; el tablero de observabilidad sobre las tablas de métricas, con sus siete vistas; y el instrumento de evaluación. Resta el segundo caso de estudio y la medición de las líneas base cuarta y quinta.

Figuras del proceso de autoría y de la operación

Las figuras que siguen documentan el artefacto en ejecución y no en descripción: la superficie de autoría sobre la corrida de demostración y una ejecución real del paso de Bronze a Silver sobre cincuenta mil registros. Las Figuras 12 a 17 corresponden a la superficie de autoría (la 14 es la del caso que dio forma al artefacto) y las Figuras 18 a 23 a una ejecución del paso de Bronze a Silver, cuya verificación contra el registro de corrupciones recoge la Figura 21.

Figura 12. Embudo del proceso de autoría, etapa por etapa.



Fuente: elaboración propia a partir de la corrida del experimento.

Las cuatro etapas del proceso sobre la corrida de demostración, con dos propuestas sobre un corpus sintético: la compuerta de forma descarta lo que no tiene procedencia verificable o no compila, el censo devuelve lo que los datos refutan y la revisión acepta el resto. Cada etapa descarta y ninguna corrige. Las cifras de la corrida real están en el capítulo 7.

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

El enrutamiento verificado contra el ledger: 555 incumplimientos anotados y 555 en la cuarentena, con cero no detectados y cero desviados sin estar en el ledger. Lo que se verifica no es la calidad de las reglas sino la del motor que las aplica.

Figura 22. Lo que una fila desviada a cuarentena lleva consigo.



Fuente: elaboración propia a partir de la corrida del experimento.

Lo que lleva consigo una fila desviada: la regla incumplida, sus columnas, sus localizadores en el documento y el mensaje del motor. La procedencia viaja en los metadatos que DQX propaga a cada fila marcada, y quien recibe la fila puede ir al párrafo que explica por qué sin salir de la tabla.

Figura 23. Columnas del esquema de la fuente que gobierna el contrato.



Fuente: elaboración propia a partir de la corrida del experimento.

El contrato de ejemplo gobierna siete de las treinta y nueve columnas del esquema. Una columna sin regla no es un error, pero el catálogo la etiqueta igual, para que la ausencia sea visible y deliberada y no un olvido.

Ese inventario pasó por seis rondas de revisión crítica, y vale la pena decir qué dejaron. En la primera, dos revisores con encargos separados (plataforma y metodología) encontraron trece hallazgos bloqueantes o mayores en la capa de operación, que cerré con dieciséis pruebas nuevas. El revisor de plataforma sostuvo que esa capa nunca había corrido contra Unity Catalog y tenía razón: cinco de los defectos eran precisamente los que una corrida local no podía encontrar, entre ellos que la capa Silver se escribía con sobrescritura (la segunda carga borraba la primera) y que una conversión de tipo sin su variante tolerante aborta la carga completa bajo el modo estricto de Spark 4. La segunda ronda, encargada de verificar esas correcciones y no de volver a revisar el trabajo, dejó nueve cerradas, seis parciales y una sin cerrar, y encontró seis defectos nuevos introducidos por las propias correcciones: el más grave es que la fusión idempotente añadida para no duplicar llevaba en su condición un identificador derivado del reloj, de modo que no emparejaba nunca y se comportaba exactamente como la escritura aditiva que venía a corregir. La tercera sumó la lectura de un jurado académico, la de un profesional de calidad de datos al día con el estado de la plataforma y la de un revisor de autoría del texto. La cuarta verificó las correcciones de la tercera y encontró ocho defectos nuevos introducidos por ellas: el más repetido es el de corregir insertando el párrafo nuevo detrás del original en vez de sustituirlo, de modo que dos apartados decían lo mismo dos veces en dos voces. La quinta encontró el peor defecto de todo el documento, y no estaba en el código: la referencia del trabajo más próximo al mío llevaba una lista de autores que no era la suya, con iniciales y orden inventados. La verifiqué contra el repositorio del artículo y estaba mal. En un trabajo cuya tesis es que una cita bien formada pero falsa invalida el proceso que la produjo, ese era el defecto que no podía quedar. La sexta aprobó el documento y dejó un último hallazgo de la misma especie: al unificar la lista de referencias apareció una segunda cita mal copiada, la del único trabajo arbitrado sobre contratos de datos que el informe invoca, con el apellido del primer autor equivocado, dos coautores que no son los suyos y un marcador de pendiente en el lugar del identificador digital, que es justamente lo que la dejó pasar. De ahí salió la verificación automática de la bibliografía que el repositorio ejecuta hoy sobre el informe construido: toda cita con entrada, toda entrada citada, una sola secuencia alfabética y ningún pendiente abierto. La compuerta que el artefacto aplica a las reglas, aplicada al documento que la propone.

De esas rondas sale además una observación de método que acepto sin reservas y que fija el límite de este apartado: mientras no exista una corrida del cuaderno contra el espacio de trabajo con su resultado publicado, ninguna afirmación sobre la capa de operación debe presentarse como verificada contra Unity Catalog, y en este documento no se presenta así.



RESULTADOS



DESARROLLO DE LA METODOLOGÍA

Los resultados se organizan siguiendo las fases de la metodología expuestas en el capítulo 5.

Fases 1–2. Identificación del problema y definición de objetivos

Las fases de identificación del problema y definición de objetivos se cumplieron con tres productos. El primero es la caracterización del problema, sustentada en evidencia de la industria sobre el costo y la lentitud de la detección de fallos de calidad y en la exploración empírica de los microdatos de EEVV 2023. El segundo es la caracterización del estado del arte del apartado 4.2, que examina seis líneas de trabajo y concluye que la especificación de reglas que relacionen variables, con procedencia documental y contraste empírico, no está resuelta por la literatura ni por las herramientas disponibles. El tercero es la taxonomía de fallos del apartado 4.1.9, que organiza las reglas por la procedencia de su expectativa y por el número de campos que involucran, y de la que se deriva una predicción falsable sobre el alcance de cada mecanismo de detección. A partir de ellos se fijaron los objetivos y las variables dependientes de la evaluación: la cobertura de detección, la tasa de falsos positivos y el esfuerzo de especificación.

Fase 3. Diseño y desarrollo

[La construcción del artefacto alcanzó en esta fase sus tres componentes principales. El primero es el lenguaje de contratos, un documento conforme al Open Data Contract Standard en su versión 3.1.0 al que se exige un perfil de procedencia, con validación en dos capas y compilación verificada contra el generador nativo de DQX. El segundo es la superficie de autoría, que deriva las reglas de la documentación de la fuente y las somete al contraste con los datos y a la revisión humana antes de admitirlas en el contrato. El tercero es la operación, que aplica el contrato en la frontera entre las capas Bronze y Silver, desvía a la cuarentena de cada fuente los registros no conformes junto con la regla que incumplieron y su procedencia documental, registra las métricas de cada ejecución y refleja el contrato en el catálogo. Sobre esa base se sostiene el instrumento de evaluación descrito en el apartado 5.1, con su arnés de inyección de once estrategias, su oráculo, el censo de violaciones nativas y el bloque de casos legítimos de control. La taxonomía facetada del apartado 4.1.9 comprende quince formas y treinta y seis instancias, de las cuales treinta y dos cuentan con procedencia documental rastreable, sobre el recorrido completo de las treinta y nueve variables del fichero. Resta el tablero de observabilidad y el segundo caso de estudio.]

Fases 4–5. Demostración y evaluación

La primera medición sobre el caso de EEVV Nacimientos 2023 se realizó sobre 50.001 registros, con 3.100 registros corrompidos en treinta y una instancias y 900 casos de control. El perfilador de DQX (L1) cubrió 11 de las 31 instancias, con un recall de 35,5 %, una precisión de 56,4 % y falsos positivos en el 0,92 % de los registros limpios, sin señalar ningún caso de control. La generación asistida por un modelo de lenguaje a partir de estadísticas (L2) cubrió 3 instancias con precisión de 100 %, y el contrato de solo esquema (L3) no cubrió ninguna. Ninguna de las tres líneas cubrió una instancia que relacione dos o más campos, resultado coherente con la predicción de la taxonomía. Las instancias que alcanzó L1 corresponden a valores ausentes o fuera del dominio observado, y sus falsos positivos provienen íntegramente de dos reglas de obligatoriedad que el perfilador generó sobre variables con vacíos legítimos.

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

Las dieciocho predicciones con su veredicto. Las cinco refutadas van con su cifra, y ninguna toca la central: P4 se corroboró en las tres iteraciones.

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

Cada fila es una instancia del registro de defunciones y cada columna una línea; una celda llena es una instancia cubierta. Las tres primeras columnas se vacían donde empiezan las instancias entre campos, salvo tres celdas que una regla de una sola columna acredita por atribución; la cuarta cubre once de las diecinueve de presencia condicional y rango condicionado, y la quinta ninguna. Las cuatro de régimen frente a administradora y las dos de doble codificación quedan vacías en las cinco columnas.

Figura 53. Cobertura según cuántos campos mira la regla, en el segundo caso de estudio.



Fuente: elaboración propia a partir de la corrida del segundo caso de estudio.

En las instancias de un campo las cinco líneas compiten y L3 las alcanza casi todas, a costa de marcar todas las filas; en las de varios campos tres líneas están en cero o cerca, y la distancia entre L4 y L5, once frente a cero, es la del proceso.

[PENDIENTE — Medición de L4 y L5 con la superficie de autoría ya implementada, réplicas preregistradas y segundo caso de estudio.]



LOGRO DE OBJETIVOS

Los objetivos que se juzgan aquí son los registrados en el anteproyecto, con su redacción literal y sin enmienda. Para cada uno se declara el estado, la evidencia que lo sostiene y, cuando no está cumplido, qué parte falta exactamente.

Objetivo específico 1 · Caracterizar el estado del arte en contratos de datos, observabilidad de datos y gobernanza shift-left sobre arquitecturas Lakehouse. Cumplido. El apartado 4.2 recorre siete líneas de trabajo con cincuenta referencias, construidas por búsqueda sistemática y bola de nieve, y el 4.2.7 sitúa este trabajo frente a cada una declarando qué hace distinto y qué no. La caracterización no se quedó en inventario: de ella sale la insuficiencia de la clasificación por dimensiones de calidad que el 4.1.9 argumenta, y esa insuficiencia es la que motiva la taxonomía facetada del artefacto.

Objetivo específico 2 · Diseñar la arquitectura del framework y el lenguaje de especificación de contratos en YAML, integrados a Databricks Unity Catalog para la transición Bronze→Silver. Cumplido. La arquitectura está en 6.3 con sus vistas de contexto y de contenedores, y el lenguaje en 6.4.1: un perfil del estándar abierto ODCS v3.1.0 en YAML, que no agrega campos al estándar y exige que cada regla ejecutable declare de dónde sale y cómo se verificó. Un contrato de dcgov es un contrato ODCS válido y lo comprueba el esquema oficial. La integración con Unity Catalog está en 6.4.6: el contrato se refleja en las propiedades y las etiquetas del catálogo, y el linaje queda asociado a la versión del contrato con que se validó cada carga.

Objetivo específico 3 · Implementar el framework en PySpark sobre Databricks, con validación de esquema, validación semántica, cuarentena, observabilidad y orquestación en Apache Airflow. Cumplido en sus cinco componentes, con una salvedad que conviene declarar. La validación de esquema y la semántica se compilan del contrato y las aplica DQX sobre Spark; el enrutamiento envía cada fila a Silver o a la cuarentena de su fuente según la criticidad de la regla que falló; las métricas de cada ejecución y su detalle por regla alimentan el tablero de observabilidad con sus siete vistas; y la orquestación es un grafo de Airflow con las cuatro tareas que describe el apartado 6.4.7. Los cuatro primeros componentes se ejecutan de extremo a extremo en la demostración y están cubiertos por pruebas. El grafo de orquestación no lo está: existe y encadena lo que el apartado dice, pero su ejecución no se verifica en integración continua, de modo que es el único componente del artefacto cuyo funcionamiento se afirma sin una prueba que lo sostenga.

Objetivo específico 4 · Evaluar el impacto del framework mediante un experimento controlado con inyección de fallas sobre dos casos de estudio, comparando el comportamiento con y sin el artefacto. Parcialmente cumplido, y hay que decir con precisión qué parte. El instrumento de medida está completo y es la parte más sólida del trabajo: corpus congelado con huella, inyección determinista con semillas derivadas, oráculo versionado, bloque de control de casos legítimos y función de evaluación común a todas las líneas, con el diseño y las predicciones fijados antes de medir. Lo que falta es de dos clases distintas. La primera es de alcance: el experimento corrió sobre un caso de estudio y el objetivo compromete dos, de modo que el segundo queda pendiente y con él la evidencia de que el resultado no es propio de una sola fuente. La segunda es de contenido: de las cinco líneas base, tres están medidas y las dos que ponen a prueba la contribución propia, L4 y L5, no lo están, de modo que la comparación con y sin el artefacto que el objetivo pide todavía no tiene las dos mitades. La razón de que L4 y L5 no estén medidas no es de capacidad de cómputo: el contrato de la cuarta línea todavía no se ha producido, y antes de generarlo deben entrar las enmiendas del preregistro que la revisión interna identificó como condición para que la comparación signifique algo, a saber la aceptación mecánica de lo que el censo avala y el oráculo independiente de la Enmienda 3. Cada una de ellas, introducida después de medir, obligaría a repetir la medición. La tercera línea, además, hay que volver a medirla: la Enmienda 1 del preregistro la rehízo por compilar cero reglas.

Objetivo general · Desarrollar un framework de contratos de datos con observabilidad activa, integrado a la arquitectura Lakehouse de Databricks Unity Catalog, que materialice una gobernanza shift-left en pipelines Bronze–Silver, para la reducción del tiempo de detección y remediación de fallos de calidad de datos en entornos empresariales. El framework está desarrollado, integrado y operando sobre la frontera Bronze–Silver, y la gobernanza shift-left está materializada en el sentido preciso que el trabajo le da: la expectativa de calidad se declara y se verifica en la ingesta, antes de que el dato llegue a quien lo consume. Sobre la cláusula de finalidad hay que ser explícito y no cómodo. La reducción del tiempo de detección y de remediación es el para qué del objetivo y no una variable que este trabajo mida: el apartado 5.1 descarta el tiempo medio de detección y el de remediación como variables dependientes, porque medirlos exige un entorno operativo con incidentes reales y un periodo de observación que este trabajo no tiene, y porque hacerlo sobre un corpus inyectado habría producido una cifra sin significado. Lo que sí se mide es el eslabón anterior y necesario: qué clase de fallo alcanza a detectarse en la ingesta y qué clase no. Un fallo que ninguna herramienta detecta en la frontera no tiene tiempo de detección que reducir, y el resultado disponible muestra que existe una clase entera de fallos en esa situación. De modo que el objetivo general queda cumplido en su construcción y su integración, y su efecto sobre los tiempos queda como la medición que el trabajo habilita y no realiza.



LIMITACIONES DEL PROYECTO

Se enuncian en orden de gravedad, y no en el orden en que resultan cómodas.

El compilador propio quedó fuera del alcance. El plan de trabajo original reservaba una fase a un compilador propio de contratos a verificaciones ejecutables y lo presentaba como componente central del artefacto. Al preparar la medición de las líneas base comprobé que el generador nativo del motor de validación ya compila el contrato, y que escribir un compilador propio habría añadido una pieza que hay que mantener sin añadir capacidad: la misma regla, compilada por código propio en vez de por el del motor, no detecta nada que el motor no detecte, y sí introduce una fuente de divergencia entre lo que el contrato declara y lo que se ejecuta. La decisión fue no escribirlo y delegar la compilación, y queda registrada como decisión de arquitectura. Ninguno de los objetivos registrados compromete ese compilador, de modo que la desviación es del plan de trabajo y no de los objetivos; se declara aquí porque un lector que venga del anteproyecto lo echaría de menos.

La contribución propia no está medida. Es la limitación principal y de ella dependen las demás. Lo que hoy está demostrado es que ninguna línea sin documentación alcanza una instancia que relacione dos o más campos: cero de doce. Ese resultado es sólido, está preregistrado y coincide con lo que la taxonomía predijo, pero es, en rigor, un resultado sobre el límite de las alternativas y no sobre el valor del artefacto. La afirmación de que el proceso aporta por encima de la mera disponibilidad del documento se decidirá con la comparación entre L4 y L5, y el preregistro compromete a reportar su resultado sea cual sea.

El estímulo y el criterio comparten origen. El corpus se corrompe inyectando combinaciones que los predicados de la taxonomía prohíben, y el oráculo que decide si una detección acierta usa esos mismos predicados. El trabajo declara dos defensas (el acierto del contrato no es el hallazgo, y quien redacta el contrato no es quien escribió la taxonomía) pero ninguna separa del todo el estímulo del criterio. La corrección prevista, registrada antes de medir L4, es reservar testigos: declarar varias combinaciones por instancia, inyectar unas y guardar otras fuera del texto que recibe el modelo, y reportar la cobertura sobre las vistas y sobre las reservadas por separado.

Una sola fuente documental y un solo dominio. La taxonomía, el contrato y los resultados provienen de los microdatos de Estadísticas Vitales de nacimientos de Colombia de 2023 y de su DDI. El trabajo no afirma que el procedimiento generalice a fuentes sin documentación formal, ni a dominios cuya documentación no enumere categorías. Lo que sí afirma es que la clase de fuente a la que se aplica (registros administrativos con instrumento publicado) es amplia y está mal servida por las herramientas disponibles.

Las corrupciones son en su mayoría sintéticas. Un episodio del desarrollo fue naturalista (los seiscientos quince registros que refutaron la regla y los treinta y siete que la sostuvieron) pero cubre dos de treinta y una instancias; el resto se inyecta según un plan. La literatura advierte que los detectores rinden mejor sobre errores sintéticos que sobre errores reales, de modo que las cifras de cobertura deben leerse como una comparación entre herramientas sobre el mismo estímulo, y no como una estimación de su desempeño en producción.

El bloque de control es pequeño y desigual. Seis configuraciones legítimas cubren parte de las instancias centrales y dejan otras sin exposición a falsos positivos. Como la mitad del valor de un detector semántico está en no destruir información válida, esa desigualdad limita lo que se puede concluir sobre el riesgo de marcar de más justo donde el artefacto propone su aporte.

La capa de autorización no está construida. El artefacto gobierna qué reglas entran a un contrato y qué filas pasan a Silver, pero no quién puede publicar un contrato ni quién puede marcar una fila como remediada. Para un trabajo que se titula de gobernanza, es una ausencia que conviene nombrar en vez de dejarla implícita.

El instrumento tiene un control que no discrimina. La instancia A3 se inyecta con una estrategia de valor fuera de dominio sobre un corpus normalizado a texto, de modo que no hay tipo que violar: el control existe y no mide lo que dice medir. La instancia A4 no es instrumentable en esta fuente, porque los duplicados exactos de la muestra se explican por ausencia masiva de información y no por repetición de una entidad. Ambos hechos se reportan en el capítulo de resultados, antes de las cifras que condicionan, y el rediseño de A3 queda para el segundo caso de estudio.

Las líneas base no son todas las que un profesional usaría, y una es débil por construcción. La tercera línea es un contrato de solo esquema con las cuarenta columnas declaradas como texto: no puede detectar nada, y el estándar admite tipos lógicos y enumeraciones que habrían cubierto buena parte de las instancias de dominio. No hay tampoco una línea base humana, ni herramientas de uso extendido como Great Expectations, Soda o las pruebas de dbt. En rigor, lo medido es que ningún inductor automático de reglas alcanza las relaciones entre campos, y no que ninguna herramienta pueda expresarlas.

La precisión y los falsos positivos se miden contra el catálogo del propio autor. Una detección que cae fuera de las columnas que las instancias declaran cuenta como error aunque sea correcta. Como el contrato propio se redacta del mismo documento del que salió la taxonomía, sus reglas coinciden con el catálogo por construcción y tiene menos superficie de falso positivo que las alternativas.

Las doce instancias que relacionan campos no son doce evidencias independientes. Cuatro de ellas son el mismo par de columnas con la misma estrategia, y otras dos la misma columna: hay del orden de seis relaciones distintas. El resultado se sostiene, pero su peso es el de seis y no el de doce, y así debe leerse y reportarse.

El esfuerzo de especificación no se midió. El objetivo general menciona la reducción del tiempo de detección y remediación, y el diseño experimental no lo instrumenta. Lo que el trabajo mide es cobertura, precisión y falsos positivos; el costo humano de especificar un contrato queda fuera, y así debe leerse.

CONCLUSIONES

Las reglas que relacionan campos no están al alcance de la inducción desde los datos, y la prueba es negativa. De las treinta y una instancias de fallo evaluadas sobre registros oficiales, doce relacionan dos o más campos. Ninguna de las tres líneas base sin documentación (el perfilador de la biblioteca, la generación asistida por un modelo a partir de estadísticas de perfil, y el contrato de solo esquema) cubre una sola de las doce. No es cuestión de grado: es el límite de inducir reglas de la distribución observada, y la taxonomía lo predijo antes de que se midiera. Queda por descartar que sea cuestión de configuración, porque la tercera línea se declaró con todas sus columnas como texto y ni la primera ni la segunda recibieron el documento; esa comprobación está en el plan, y hasta hacerla la afirmación se limita a los inductores tal como vienen configurados por defecto. Lo que el perfilador alcanza (once de las treinta y una instancias, todas de valor ausente o fuera del dominio observado) es exactamente lo que la faceta de procedencia anticipaba que alcanzaría.

Citar no basta. El episodio que dio forma al artefacto es también su conclusión más incómoda. Dos reglas pueden citar el mismo documento, ser las dos plausibles y ser una de ellas falsa; y la falsa fallaba en seiscientos quince registros oficiales, ninguno de ellos erróneo. De ahí que el censo contra datos reales no sea un informe sino una compuerta: una regla que ya viola demasiados registros del corpus limpio describe mal el dominio y vuelve a revisión humana antes de gobernar nada. La procedencia documental hace la regla auditable; solo el contraste con los datos la hace cierta.

La procedencia puede sobrevivir el recorrido completo. El trabajo muestra que el localizador de una variable puede ir desde el párrafo del documento hasta la regla del contrato, de ahí a la verificación que el motor ejecuta, y de ahí a la fila que se desvía a cuarentena, sin perderse en ninguna de las transformaciones intermedias. Esa continuidad es lo que convierte una cuarentena en una cola de trabajo revisable: quien recibe una fila rechazada puede ir al párrafo que explica por qué, sin salir de la tabla. Es, de los tres pilares del aporte, el que menos aparece en la literatura consultada y el que el trabajo puede sostener hoy con evidencia.

Un instrumento de medida vale lo que vale su oráculo. Buena parte del esfuerzo de este trabajo se fue en construir cómo medir, no en qué medir: corpus con huella criptográfica, inyección determinista reproducible en tres intérpretes, ledger que anota qué registro se corrompió y según qué instancia, bloque de control de casos legítimos, y una función de evaluación idéntica para todas las líneas. Ese instrumento es reproducible y está versionado, y eso es lo que permite que la pregunta central se responda con evidencia en vez de con argumento, incluso si la respuesta resulta desfavorable. Lo que todavía no es, y conviene no confundirlo, es independiente del artefacto que evalúa: su oráculo son los predicados de la taxonomía, que es también de donde salen las corrupciones. Conseguir esa independencia (con testigos reservados, o con el instructivo de validación del propio productor del dato) es la primera tarea de lo que viene.

Lo que este trabajo todavía no concluye. No concluye que el proceso de dcgov aporte por encima de la mera disponibilidad de la documentación: esa es la comparación entre L4 y L5, está preregistrada y no está hecha. No concluye que un modelo de lenguaje escriba mejores reglas que una persona. Y no concluye que el procedimiento generalice a fuentes sin documentación formal. Decirlo aquí no es una cautela de formulario: un trabajo que declara con precisión lo que no puede afirmar vale más que uno que generaliza de más, y el preregistro existe justamente para que esa frontera no se mueva después de ver los resultados.

TRABAJOS FUTUROS

Cerrar la medición pendiente. Ejecutar L5 antes que L4 (el orden está fijado para que la configuración de L4 no pueda ajustarse a la vista del resultado de su comparador), con los testigos reservados y con la aceptación de propuestas vuelta mecánica y preespecificada, de modo que la diferencia entre las dos líneas no pueda atribuirse a la intervención de quien escribió el oráculo.

Un oráculo que no escriba el autor. La metodología del productor del dato remite a un instructivo de validación y depuración con reglas de edición propias. Si se consigue, deja de hacer falta que el trabajo defina qué es un fallo: lo define el instituto que produce el dato, y la amenaza de circularidad se cierra de raíz. Es la línea de trabajo con mejor relación entre esfuerzo y valor de todas las aquí listadas.

Un segundo caso de estudio. Una fuente de dominio distinto, con documentación formal y con una comunidad que la use, permitiría decir algo sobre generalización que un solo caso no autoriza a decir.

La capa de gobierno. Propietarios, permisos diferenciados sobre Silver y sobre la cuarentena, y una ruta de publicación del contrato que exija revisión. Es lo que convierte el artefacto de demostración en algo que un equipo puede operar.

El ciclo de vida del contrato. Hoy el artefacto produce un contrato y lo aplica. Lo que no resuelve todavía es qué pasa cuando la fuente cambia: cómo se detecta que una regla quedó obsoleta, cómo se propone su enmienda y cómo se mide si la versión nueva detectó más o solo molestó más. Las vistas del tablero están diseñadas para responder esa pregunta y la respuesta aún no se ha dado.

El costo humano. Medir cuánto cuesta especificar un contrato con el artefacto frente a hacerlo a mano, con un protocolo cronometrado y personas ajenas al proyecto. Es la variable que el objetivo general insinúa y que este trabajo dejó fuera, y la que más le importa a quien tenga que decidir si adopta esto o no.

REFERENCIAS



Abedjan, Z., Chu, X., Deng, D., Fernandez, R. C., Ilyas, I. F., Ouzzani, M., Papotti, P., Stonebraker, M., & Tang, N. (2016). Detecting data errors: Where are we and what needs to be done? Proceedings of the VLDB Endowment, 9(12), 993–1004. https://doi.org/10.14778/2994509.2994518

Akella, A., Kaul, A., Narayanam, K. y Mehta, S. (2025). Quality Assessment of Tabular Data using Large Language Models and Code Generation. En Proceedings of the 2025 Conference on Empirical Methods in Natural Language Processing: Industry Track. Association for Computational Linguistics.

Armbrust, M., Das, T., Sun, L., Yavuz, B., Zhu, S., Murthy, M., Torres, J., van Hovell, H., Ionescu, A., Łuszczak, A., Świtakowski, M., Szafrański, M., Li, X., Ueshin, T., Mokhtar, M., Boncz, P., Ghodsi, A., Paranjpye, S., Senster, P., … Zaharia, M. (2020). Delta Lake: High-performance ACID table storage over cloud object stores. Proceedings of the VLDB Endowment, 13(12), 3411–3424. https://doi.org/10.14778/3415478.3415560

Armbrust, M., Ghodsi, A., Xin, R., & Zaharia, M. (2021). Lakehouse: A new generation of open platforms that unify data warehousing and advanced analytics. 11th Conference on Innovative Data Systems Research (CIDR). https://www.cidrdb.org/cidr2021/papers/cidr2021_paper17.pdf

Arocena, P. C., Glavic, B., Mecca, G., Miller, R. J., Papotti, P., & Santoro, D. (2015). Messing up with BART: Error generation for evaluating data-cleaning algorithms. Proceedings of the VLDB Endowment, 9(2), 36–47. https://doi.org/10.14778/2850578.2850579

Barr, E. T., Harman, M., McMinn, P., Shahbaz, M., & Yoo, S. (2015). The oracle problem in software testing: A survey. IEEE Transactions on Software Engineering, 41(5), 507–525. https://doi.org/10.1109/TSE.2014.2372785

Beyer, B., Jones, C., Petoff, J., & Murphy, N. R. (Eds.). (2016). Site reliability engineering: How Google runs production systems. O’Reilly Media.

Breck, E., Polyzotis, N., Roy, S., Whang, S., & Zinkevich, M. (2019). Data validation for machine learning. Proceedings of Machine Learning and Systems, 1, 334–347. https://mlsys.org/Conferences/2019/doc/2019/167.pdf

Chien, M., & Jain, A. (2020). Magic Quadrant for Data Quality Solutions. Gartner.

Congreso de la República de Colombia. (2012). Ley 1581 de 2012, por la cual se dictan disposiciones generales para la protección de datos personales. Diario Oficial No. 48.587.

DAMA International. (2017). DAMA-DMBOK: Data management body of knowledge (2nd ed.). Technics Publications.

Databricks. (2026a). Manage data quality with pipeline expectations. Documentación de Lakeflow Declarative Pipelines. https://docs.databricks.com/aws/en/ldp/expectations

Databricks. (2026b). Data quality monitoring in Unity Catalog. https://docs.databricks.com/aws/en/data-governance/unity-catalog/data-quality-monitoring/

Databricks. (2026c). Building an agent-native data quality manager with DQX. Databricks Technical Blog. https://community.databricks.com/t5/technical-blog/partner-blog-building-an-agent-native-data-quality-manager-with/ba-p/142935

Databricks. (2026d). View data lineage using Unity Catalog [Documentación]. https://docs.databricks.com/data-governance/unity-catalog/data-lineage

Databricks Labs. (2026a). DQX Studio. Documentación de DQX. https://databrickslabs.github.io/dqx/docs/guide/dqx_studio/

Databricks Labs. (2026b). DQX: Data quality framework for PySpark [Software]. https://databrickslabs.github.io/dqx/

Data Contract CLI. (2026). Export: DQX [Documentación de software]. https://docs.datacontract.com/exports/dqx

Dehghani, Z. (2022). Data mesh: Delivering data-driven value at scale. O’Reilly Media.

Departamento Administrativo Nacional de Estadística. (2025). Estadísticas Vitales – EEVV 2023 [Conjunto de microdatos anonimizados]. https://microdatos.dane.gov.co/index.php/catalog/843

Di Zio, M., Fursova, N., Gelsema, T., Gießing, S., Guarnera, U., Petrauskienė, J., Quensel-von Kalben, L., Scanu, M., ten Bosch, K. O., van der Loo, M. y Walsdorfer, K. (2015). Methodology for data validation. ESSnet ValiDat Foundation.

Donoho, D. (2017). 50 years of data science. Journal of Computational and Graphical Statistics, 26(4), 745–766. https://doi.org/10.1080/10618600.2017.1384734

Ehrlinger, L., & Wöß, W. (2022). A survey of data quality measurement and monitoring tools. Frontiers in Big Data, 5, Article 850611. https://doi.org/10.3389/fdata.2022.850611

Fellegi, I. P. y Holt, D. (1976). A Systematic Approach to Automatic Edit and Imputation. Journal of the American Statistical Association, 71(353), 17–35.

Gama, J., Žliobaitė, I., Bifet, A., Pechenizkiy, M., & Bouchachia, A. (2014). A survey on concept drift adaptation. ACM Computing Surveys, 46(4), Article 44, 1–37. https://doi.org/10.1145/2523813

Ganguli, D., Schiefer, N., Favaro, M., & Clark, J. (2023, 4 de octubre). Challenges in evaluating AI systems. Anthropic. https://www.anthropic.com/news/evaluating-ai-systems

Glock, A.-C., Hütter, T., Fürnkranz, J., Wöß, W., Dominka-Kiss, C. y Ehrlinger, L. (2026). Data Quality Rule Generation with LLMs. arXiv:2609.06053. https://arxiv.org/abs/2609.06053

Goedegebuure, A., Kumara, I., Driessen, S., Van Den Heuvel, W.-J., Monsieur, G., Tamburri, D. A., & Di Nucci, D. (2024). Data mesh: A systematic gray literature review. ACM Computing Surveys, 57(1), Article 23, 1–36. https://doi.org/10.1145/3687301

Hevner, A. R., March, S. T., Park, J., & Ram, S. (2004). Design science in information systems research. MIS Quarterly, 28(1), 75–105. https://doi.org/10.2307/25148625

Jones, A. (2023). Driving data quality with data contracts: A comprehensive guide to building reliable, trusted, and effective data platforms. Packt Publishing.

Just, R., Jalali, D., Inozemtseva, L., Ernst, M. D., Holmes, R., & Fraser, G. (2014). Are mutants a valid substitute for real faults in software testing? En Proceedings of the 22nd ACM SIGSOFT International Symposium on Foundations of Software Engineering (pp. 654–665). ACM. https://doi.org/10.1145/2635868.2635929

Khatri, V., & Brown, C. V. (2010). Designing data governance. Communications of the ACM, 53(1), 148–152. https://doi.org/10.1145/1629175.1629210

Kimball, R., & Ross, M. (2013). The data warehouse toolkit: The definitive guide to dimensional modeling (3rd ed.). John Wiley & Sons.

Monte Carlo Data. (2022). The state of data quality in 2022. Monte Carlo.

Monte Carlo Data. (2023). The state of data quality in 2023. Monte Carlo.

Monte Carlo Data. (2025). The state of data quality in 2025. Monte Carlo.

Open Data Contract Standard. (2025). Open Data Contract Standard (ODCS) v3.1.0. Bitol Project, Linux Foundation. https://bitol-io.github.io/open-data-contract-standard/

Peffers, K., Tuunanen, T., Rothenberger, M. A., & Chatterjee, S. (2007). A design science research methodology for information systems research. Journal of Management Information Systems, 24(3), 45–77. https://doi.org/10.2753/MIS0742-1222240302

Polyzotis, N., Roy, S., Whang, S. E., & Zinkevich, M. (2017). Data management challenges in production machine learning. Proceedings of the 2017 ACM International Conference on Management of Data (SIGMOD), 1723–1726. https://doi.org/10.1145/3035918.3054782

Rahm, E., & Do, H. H. (2000). Data cleaning: Problems and current approaches. IEEE Data Engineering Bulletin, 23(4), 3–13. http://sites.computer.org/debull/A00dec/issue1.htm

Redman, T. C. (2017). Seizing opportunity in data quality. MIT Sloan Management Review.

Reis, J., & Housley, M. (2022). Fundamentals of data engineering: Plan and build robust data systems. O’Reilly Media.

Schelter, S., Lange, D., Schmidt, P., Celikel, M., Biessmann, F., & Grafberger, A. (2018). Automating large-scale data quality verification. Proceedings of the VLDB Endowment, 11(12), 1781–1794. https://doi.org/10.14778/3236187.3236200

Sculley, D., Holt, G., Golovin, D., Davydov, E., Phillips, T., Ebner, D., Chaudhary, V., Young, M., Crespo, J.-F., & Dennison, D. (2015). Hidden technical debt in machine learning systems. Advances in Neural Information Processing Systems, 28, 2503–2511. https://papers.nips.cc/paper/2015/hash/86df7dcfd896fcaf2674f757a2463eba-Abstract.html

Soda. (2023). The state of data quality. Soda Data.

Van der Loo, M. y De Jonge, E. (2021). Data Validation Infrastructure for R. Journal of Statistical Software, 97(10), 1–31.

Venable, J., Pries-Heje, J., & Baskerville, R. (2016). FEDS: A framework for evaluation in design science research. European Journal of Information Systems, 25(1), 77–89. https://doi.org/10.1057/ejis.2014.36

Wang, R. Y., & Strong, D. M. (1996). Beyond accuracy: What data quality means to data consumers. Journal of Management Information Systems, 12(4), 5–33. https://doi.org/10.1080/07421222.1996.11518099

Wasser, J., Kumara, I., Monsieur, G., Van Den Heuvel, W.-J. y Tamburri, D. A. (2026). Data Contracts in Data Mesh: A Systematic Gray Literature Review. En Business Modeling and Software Design (BMSD 2025), Lecture Notes in Business Information Processing, vol. 559 (pp. 21–38). Springer. https://doi.org/10.1007/978-3-031-98033-6_2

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

L3 · Origen de las reglas: Contrato ODCS con los metadatos estructurales del DDI · Medida: pendiente de volver a medir (enmienda 1)

L4 · Origen de las reglas: Contrato de dcgov: LLM + DDI + citas + censo + revisión · Medida: pendiente

L5 · Origen de las reglas: Mismo LLM y mismo DDI, sin el proceso · Medida: pendiente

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

Por qué, y por qué ahora. Lo pidió el jurado académico en la ronda 6 de revisión interna, y la razón es de validez y no de forma: una línea base artificialmente débil convierte el resultado en un hombre de paja, y la afirmación del trabajo solo pesa si se contrasta contra la versión más fuerte de la alternativa.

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

Cómo se reporta. La primera corrida queda como iteración 1 (preinscrita, huella 1cc9e724…8304). La corrida de esta enmienda es la medición 2, con huella propia por llamada y del conjunto, L5 primero y L4 después, y la tabla final del informe lleva las dos columnas. Las predicciones P1 a P9 no se reescriben.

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













ANEXO B · REGISTRO DE DECISIONES DE ARQUITECTURA

El repositorio del proyecto registra sus decisiones de arquitectura en documentos fechados, cada uno con el contexto que lo motivó, la decisión, las alternativas consideradas y sus consecuencias. El cuerpo de este informe los cita por su identificador. Se resumen aquí porque la parte que un informe no suele conservar es la que más dice del diseño: lo que se descartó y por qué. Los seis documentos completos están en el directorio de decisiones del repositorio.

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