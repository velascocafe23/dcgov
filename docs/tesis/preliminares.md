# Preliminares del informe

Los textos que el formato exige y el documento todavía no tiene: agradecimientos,
resumen, *abstract* e introducción. Se escriben aquí primero para poder leerlos
sueltos y corregirlos antes de llevarlos al documento.

---

## AGRADECIMIENTOS

A mi esposo, que es quien me motiva a ser mejor cada día. Este trabajo se escribió
en los huecos de muchos meses, y en todos ellos estuvo él sosteniendo lo que yo
dejaba a un lado. Lo que aquí haya de bueno tiene su parte, y la tiene también lo
que no se ve: la paciencia con los fines de semana ocupados, la confianza cuando
yo no la tenía, y la costumbre suya de creer que esto iba a terminar bien antes de
que hubiera razones para creerlo.

A mis compañeros de SIS Analytics, con quienes sé que voy a construir un gran
proyecto. Buena parte de las preguntas que este trabajo intenta responder no se me
ocurrieron solo: salieron de conversaciones con ellos sobre datos que no cuadraban,
reglas que nadie recordaba haber escrito y decisiones que había que tomar sin la
información completa. Un trabajo de grado se firma con un nombre, pero se piensa
entre varios.

A Andrés García, que hace mucho tiempo me mostró el maravilloso mundo de los
datos. Hay personas que enseñan una herramienta y personas que enseñan a mirar; él
fue de las segundas. De esa primera curiosidad (la de ver que detrás de una tabla
hay un mundo que se puede preguntar) sale, por un camino largo, todo lo que viene
después de esta página.

A la Universidad Pontificia Bolivariana y a los docentes de la Maestría en Ciencia
de Datos, por el rigor; y al Departamento Administrativo Nacional de Estadística,
cuyos microdatos y documentación pública hicieron posible que este trabajo se
midiera contra registros reales y no contra un ejemplo inventado.

---

## RESUMEN

Las herramientas que derivan sus reglas de calidad de los datos las formulan columna por columna y ninguna las deriva del documento del instrumento. Eso deja fuera, por construcción, los fallos que solo existen en la relación entre variables, cuya definición está en la documentación y no en los datos.

Este trabajo diseña y evalúa **dcgov**, un marco de contratos de datos con procedencia documental para la frontera entre las capas Bronze y Silver de una arquitectura de medallón en Databricks. Su tesis es que la documentación de la fuente es un artefacto ejecutable: de ella se derivan reglas que relacionan variables, cada una con su cita, y la cita llega hasta la fila desviada a cuarentena. Sigue Design Science Research sobre los microdatos de Estadísticas Vitales de nacimientos de Colombia de 2023. Sus piezas son una taxonomía facetada de fallos, un perfil de ODCS v3.1.0, una superficie de autoría en la que un modelo propone reglas, una compuerta verifica la procedencia y un censo contra el corpus limpio refuta las falsas, y una capa de operación sobre DQX y Spark.

La evaluación compara cinco líneas sobre el mismo corpus corrompido, en un experimento preinscrito. Ninguna de las tres líneas que no leen la documentación alcanza una sola de las doce instancias que relacionan dos o más campos. En la tercera de tres iteraciones declaradas, corrida dos veces con la misma entrada, el contrato del proceso cubre de veintiuna a veinticuatro de treinta y una, de cuatro a seis entre campos, con precisión de 0,76 a 0,78 y señalando como mucho el 0,18 % de los casos legítimos de control; el mismo modelo con los mismos documentos y sin el proceso cubre diecisiete, una entre campos, conservando una regla que acusa el 7,7 % de los casos legítimos. La medición preinscrita dio quince frente a catorce. Son cifras de una corrida por línea, sin más réplica que la segunda corrida de la tercera iteración y sin intervalo salvo en la precisión ajustada por dos adjudicadores automáticos, pendiente de una adjudicación humana. Cinco de las diecinueve predicciones se refutaron y todas se reportan con su explicación.

**Palabras clave:** contratos de datos, calidad de datos, gobierno de datos, procedencia, arquitectura de medallón, Databricks, Design Science Research, Estadísticas Vitales.

## ABSTRACT

Tools that derive their quality rules from the data state them one column at a time, and none derives them from the instrument's documentation. That leaves out, by construction, the failures that exist only in the relationship between variables, whose definition is in the documentation and not in the data.

This work designs and evaluates **dcgov**, a data contract framework with documentary provenance for the boundary between the Bronze and Silver layers of a medallion architecture on Databricks. Its thesis is that source documentation is an executable artifact: rules relating variables are derived from it, each with its citation, and the citation reaches the row diverted to quarantine. It follows Design Science Research on the 2023 Colombian Vital Statistics microdata on live births. Its parts are a faceted taxonomy of failures, a profile of ODCS v3.1.0, an authoring surface in which a model proposes rules, a gate verifies provenance and a census against the clean corpus refutes the false ones, and an operations layer on DQX and Spark.

The evaluation compares five baselines over the same corrupted corpus, in a preregistered experiment. None of the three baselines that do not read the documentation reaches a single one of the twelve instances relating two or more fields. In the third of three declared iterations, run twice on the same input, the process's contract covers twenty-one to twenty-four of thirty-one, four to six cross-field, with a precision of 0.76 to 0.78 and flagging at most 0.18 % of the legitimate control cases; the same model with the same documents and without the process covers seventeen, one cross-field, by keeping a rule that flags 7.7 % of the legitimate cases. The preregistered measurement gave fifteen against fourteen. They are single-run figures, with no replicate other than the second run of the third iteration and no interval except for the precision adjusted by two automated adjudicators, pending human adjudication. Five of the nineteen predictions were refuted and all are reported with their explanation.

**Keywords:** data contracts, data quality, data governance, provenance, medallion architecture, Databricks, Design Science Research, Vital Statistics.

## 1 INTRODUCCIÓN

Un dato puede estar mal sin que ninguno de sus valores lo esté.

Esa frase, que parece un juego, describe el problema que este trabajo aborda y
explica por qué las herramientas disponibles no lo resuelven. Un registro de
nacimiento puede declarar un parto por cesárea, atendido por una partera, ocurrido
en un domicilio. Ninguno de los tres códigos está fuera de su catálogo. Ninguno está
vacío. Ninguno tiene el tipo equivocado. Cualquier verificación aplicada a cada
columna por separado lo deja pasar, y sin embargo el registro es imposible: el
instrumento que lo produjo define esas tres variables de modo que esa combinación no
puede ocurrir. El fallo no está en un valor; está en la relación entre tres, y la
información que lo convierte en un fallo no está en la tabla sino en el documento
que define las variables.

El problema importa porque esos registros no se quedan quietos. En una arquitectura
de medallón, los datos entran por una capa Bronze que los recibe tal como llegan y
avanzan hacia una capa Silver donde se los considera aptos para el consumo. Lo que
atraviesa esa frontera sin ser visto se convierte en el insumo de un tablero, de un
indicador o de un modelo, y para entonces el error ya no es un error de datos sino
una decisión mal tomada. Detectarlo allí cuesta mucho más que detectarlo al entrar,
y esa diferencia de costo es la que da nombre al principio de gobernanza
*shift-left*: mover la verificación hacia la izquierda del flujo, hacia el momento
en que todavía es barata.

Las plataformas actuales han hecho bien la mitad del camino. Databricks ofrece con
DQX una biblioteca que perfila una tabla, propone reglas y las ejecuta sobre Spark;
el estándar abierto ODCS da un lenguaje para declarar lo que una tabla promete; los
catálogos registran el linaje de columna a columna. Lo que falta no es dónde escribir
la regla ni cómo ejecutarla: falta de dónde sacarla. Un perfilador aprende de la
distribución que observa, de modo que solo puede proponer reglas que esa distribución
ya contiene; y una regla que relaciona tres variables no está en la distribución
marginal de ninguna de las tres, y los perfiladores evaluados solo examinan
marginales. Una exploración propia sobre los microdatos de Estadísticas
Vitales de Colombia lo mostró sin ambigüedad: el perfilador produjo noventa y una
reglas, todas sobre una sola columna, y ninguna detectó las inconsistencias entre
campos que el instrumento del productor excluye explícitamente.

La hipótesis de este trabajo es que esa información existe, está escrita y no se
está usando. Los institutos de estadística publican la documentación de sus
instrumentos: el DDI de Estadísticas Vitales define cada variable, enumera sus
categorías y explica qué significa cada código. De ahí salen las reglas que el
perfilado no puede inducir. Pero sacarlas de ahí plantea de inmediato dos
dificultades que el trabajo toma como problema central y no como detalle de
implementación.

La primera es la **procedencia**. Si un modelo de lenguaje lee el documento y
propone reglas, hace falta poder comprobar que cada regla dice lo que el documento
dice, y no lo que el modelo supuso. Una cita bien formada pero inventada entraría al
contrato presentándose como fundamento, y eso dejaría sin sentido a todo el proceso.
De ahí que en el lenguaje de contratos de este trabajo cada regla esté obligada a
declarar el localizador de la variable que la sustenta, que ese localizador se
verifique contra el documento, y que acompañe a la regla hasta la fila que desvía a
cuarentena: un revisor tiene que poder ir de una fila rechazada al párrafo que
explica por qué, sin salir de la tabla.

La segunda es que **el documento también se equivoca, o más bien, la lectura del
documento se equivoca**. Durante el desarrollo apareció el caso que terminó dando
forma al artefacto. La definición de dos variables (número de hijos nacidos vivos y
número de embarazos) sugiere de inmediato una regla: los hijos no pueden superar a
los embarazos. La regla cita el documento, es plausible y es falsa: una madre de
gemelos primerizos tiene dos hijos y un solo embarazo. Sobre los registros oficiales
la regla fallaba en seiscientos quince casos, ninguno de ellos erróneo. La
corrección no vino de los datos ni del modelo, sino de una tercera definición del
mismo documento, la multiplicidad del embarazo. De ese episodio sale la regla de
trabajo que gobierna el artefacto entero: **el documento propone y los datos
refutan**. Ninguna regla entra a un contrato sin haber sido contrastada contra el
corpus limpio, y una que ya viola demasiados registros oficiales vuelve a revisión
humana antes de gobernar nada.

El trabajo persigue cuatro objetivos específicos. El primero, caracterizar qué
formas de fallo permite detectar la documentación y cuáles no, con una taxonomía
facetada que pueda predecir (antes de medir) dónde se va a quedar corta cada
herramienta. El segundo, diseñar el lenguaje en el que esos contratos se escriben,
como perfil de un estándar abierto y no como formato propio. El tercero, construir
el artefacto que produce esos contratos y los opera sobre la frontera
Bronze–Silver. El cuarto, evaluarlo frente a las alternativas con un instrumento de
medida que un tercero pueda repetir.

Ese cuarto objetivo impuso la decisión metodológica más costosa del trabajo. Medir
si una herramienta detecta fallos exige saber cuáles hay, y en datos reales no se
sabe. El trabajo construye entonces un arnés de inyección: toma una muestra
estratificada de registros oficiales, anota en un ledger con huella criptográfica
qué registro se corrompió y según qué instancia, y mide a todas las herramientas
contra ese mismo registro. Añade además un bloque de control de configuraciones
raras pero legítimas (una madre primeriza de edad avanzada, un parto atendido por
partera en zona rural dispersa) porque la mitad del valor de un detector semántico
está en no destruir información válida, y una herramienta que marca mucho no es
necesariamente una herramienta que detecta bien.

El documento está organizado de la manera que esa cadena sugiere. El capítulo 2
plantea el problema y lo sitúa con evidencia propia y ajena. El capítulo 3 fija los
objetivos. El capítulo 4 recorre el estado del arte y delimita qué parte del
problema sigue abierta. El capítulo 5 expone la metodología y el diseño
experimental, con el preregistro de las predicciones y las amenazas reconocidas. El
capítulo 6 describe el artefacto, pieza por pieza y con las decisiones de diseño que
lo explican. El capítulo 7 presenta los resultados medidos y dice con la misma
claridad qué no se ha medido todavía. Los capítulos 8 y 9 discuten los límites y
concluyen.

Conviene decir desde aquí lo que este trabajo no afirma. No afirma que un modelo de
lenguaje escriba mejores reglas que una persona. No afirma que la documentación
baste: el caso de los seiscientos quince registros demuestra lo contrario. Y no
afirma todavía que su proceso aporte por encima de la mera disponibilidad del
documento, porque esa es precisamente la comparación que queda por hacer y cuyo
resultado, favorable o no, el preregistro compromete a reportar.
