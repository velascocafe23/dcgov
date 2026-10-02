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
fue de las segundas. De esa primera curiosidad —la de ver que detrás de una tabla
hay un mundo que se puede preguntar— sale, por un camino largo, todo lo que viene
después de esta página.

A la Universidad Pontificia Bolivariana y a los docentes de la Maestría en Ciencia
de Datos, por el rigor; y al Departamento Administrativo Nacional de Estadística,
cuyos microdatos y documentación pública hicieron posible que este trabajo se
midiera contra registros reales y no contra un ejemplo inventado.

---

## RESUMEN

Las herramientas que **derivan automáticamente** sus reglas de calidad a partir de
los datos las formulan columna por columna: que un valor no esté vacío, que
pertenezca a un dominio, que tenga el tipo declarado. Expresar una regla que
relacione varias columnas es posible en todas ellas; proponerla es otra cosa. Existen
ya trabajos que la generan con modelos de lenguaje, y rinden mal donde más importa:
el mejor resultado publicado sobre contradicciones entre columnas está en torno a un
F1 de 0,4. Y ninguno deriva la regla del documento del instrumento ni verifica que la
cita que la sustenta exista. Ese modo de derivar reglas deja fuera una clase entera de fallos —los que solo
existen en la relación entre varias variables— y los deja fuera por construcción, no
por descuido: una herramienta que induce sus reglas de la distribución observada no
puede detectar que un parto por cesárea fue atendido por una partera en un
domicilio, porque cada uno de los tres valores es, por separado, perfectamente
válido. La información que lo convierte en un fallo no está en los datos: está en la
documentación del instrumento que los produjo.

Este trabajo diseña y evalúa **dcgov**, un marco de contratos de datos con
procedencia documental para la frontera entre las capas Bronze y Silver de una
arquitectura de medallón en Databricks. Su tesis es que la documentación de la
fuente es un artefacto ejecutable y no solo un anexo: de ella se pueden derivar
reglas que relacionan variables, cada una obligada a citar el párrafo que la
sustenta, y esa cita puede acompañar a la regla hasta la fila que se desvía a
cuarentena. El trabajo sigue la metodología de Design Science Research y se
construye sobre un caso de estudio real, los microdatos de Estadísticas Vitales
de nacimientos de Colombia de 2023.

El artefacto tiene cuatro piezas. Una **taxonomía facetada** de las formas de fallo
del dominio, organizada por el artefacto del que debe salir la regla y por cuántos
campos mira, con quince formas y treinta y seis instancias y sin celdas del plano
sin declarar. Un **lenguaje de contratos**, perfil del estándar abierto ODCS v3.1.0,
en el que cada regla ejecutable lleva su cita documental, su contraste con datos
reales y la decisión humana que la aceptó. Una **superficie de autoría** en la que un
modelo de lenguaje propone reglas a partir del documento, una compuerta de forma
verifica que la procedencia sea real y un censo contra el corpus limpio refuta las
que el dominio contradice. Y una **capa de operación** que aplica el contrato con DQX
sobre Spark, enruta las filas conformes a Silver y las no conformes a una cuarentena
que conserva, en la misma fila, la regla incumplida y el localizador de su documento.

La evaluación compara cinco líneas sobre el mismo corpus corrompido y con la misma
función de medida. Las tres primeras ya están medidas: el perfilador de la
biblioteca cubre once de treinta y una instancias, la generación asistida por un
modelo a partir de estadísticas cubre tres y el contrato de solo esquema ninguna.
**Ninguna de las tres alcanza una sola de las doce instancias que relacionan dos o
más campos**, que es la predicción que la taxonomía deriva de su faceta de procedencia y que el
preregistro recoge como ya confirmada. Las dos
líneas que ponen a prueba la contribución propia —el contrato producido por el
proceso y su ablación sin el proceso— están especificadas y preregistradas, y su
medición queda pendiente.

El resultado disponible no demuestra todavía que el proceso aporte: demuestra que el
hueco existe, que es consistente en las seis relaciones distintas evaluadas y que
coincide con lo que la taxonomía predijo. El
trabajo entrega además un instrumento de medida reproducible —corpus con huella,
inyección determinista y oráculo versionado— que permite que la pregunta se responda
con evidencia y no con argumento.

**Palabras clave:** contratos de datos, calidad de datos, gobierno de datos,
procedencia, arquitectura de medallón, Databricks, Design Science Research,
Estadísticas Vitales.

---

## ABSTRACT

Tools that **automatically derive** their quality rules from the data state them one
column at a time: that a value is not null, that it belongs to a domain, that it has
the declared type. Expressing a rule that relates several columns is possible in all
of them; proposing one is another matter. Work that generates such rules with
language models already exists, and it performs poorly exactly where it matters most:
the best published result on cross-column contradictions sits around an F1 of 0.4. And
none of it derives the rule from the instrument's documentation, nor verifies that the
citation supporting it exists. This way of deriving rules leaves
out an entire class of failures — those that exist only in the relationship between several
variables — and it leaves them out by construction rather than by oversight. A tool
that induces its rules from the observed distribution cannot detect that a caesarean
birth was attended by a midwife at home, because each of the three values is, on its
own, perfectly valid. The information that turns the combination into a failure is
not in the data: it is in the documentation of the instrument that produced it.

This work designs and evaluates **dcgov**, a data contract framework with documentary
provenance for the boundary between the Bronze and Silver layers of a medallion
architecture on Databricks. Its thesis is that source documentation is an executable
artifact and not merely an annex: rules relating several variables can be derived
from it, each one required to cite the passage that supports it, and that citation
can travel with the rule all the way to the row diverted to quarantine. The work
follows the Design Science Research methodology and is built on a real case study,
the 2023 Colombian Vital Statistics microdata on live births.

The artifact has four parts. A **faceted taxonomy** of the domain's failure forms,
organised by which artifact the rule must come from and by how many fields it looks
at, with fifteen forms and thirty-six instances and no undeclared cell in the plane.
A **contract language**, a profile of the open ODCS v3.1.0 standard, in which every
executable rule carries its documentary citation, its contrast against real data and
the human decision that accepted it. An **authoring surface** in which a language
model proposes rules from the document, a form gate verifies that the provenance is
genuine, and a census against the clean corpus refutes those the domain contradicts.
And an **operations layer** that applies the contract with DQX on Spark, routing
conforming rows to Silver and non-conforming ones to a quarantine that preserves, in
the same row, the violated rule and the locator of its source document.

The evaluation compares five baselines over the same corrupted corpus using the same
measurement function. The first three have been measured: the library's profiler
covers eleven of thirty-one instances, model-assisted generation from profile
statistics covers three, and the schema-only contract covers none. **None of the
three reaches a single one of the twelve instances that relate two or more fields**,
which is the prediction the taxonomy derives from its provenance facet and that the
preregistration records as already confirmed. The two baselines
that test the work's own contribution — the contract produced by the process, and its
ablation without the process — are specified and preregistered, and their measurement
remains pending.

The available result does not yet demonstrate that the process contributes: it
demonstrates that the gap exists, that it is consistent across the six distinct
relationships evaluated, and that it matches what the taxonomy predicted. The work further delivers a reproducible measurement instrument —
a fingerprinted corpus, deterministic fault injection and a versioned oracle — that
allows the question to be answered with evidence rather than argument.

**Keywords:** data contracts, data quality, data governance, provenance, medallion
architecture, Databricks, Design Science Research, Vital Statistics.

---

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
forma al artefacto. La definición de dos variables —número de hijos nacidos vivos y
número de embarazos— sugiere de inmediato una regla: los hijos no pueden superar a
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
facetada que pueda predecir —antes de medir— dónde se va a quedar corta cada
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
raras pero legítimas —una madre primeriza de edad avanzada, un parto atendido por
partera en zona rural dispersa— porque la mitad del valor de un detector semántico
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
