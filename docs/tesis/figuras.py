"""Las 37 figuras del catalogo, dentro del documento.

El catalogo vive en `docs/resultados/catalogo/` y se regenera con `make catalogo`
desde los datos de las corridas. Este guion lo lleva al informe: una figura por
pagina horizontal, cada una con su pie numerado y su nota de fuente, y la lista
de figuras del documento al dia.

Van en cuatro sitios y no todas juntas, porque una figura separada del texto que
la explica no se lee: las de la taxonomia cierran el capitulo 4, las del proceso
y de la operacion cierran el 6, y las de resultados y de rigor van en el 7, que
es donde el lector las busca.

Pagina horizontal por el mismo motivo que las tres figuras de arquitectura: a la
anchura del area util de una pagina vertical los rotulos quedan por debajo de
cinco puntos y no se leen impresos.
"""

import hashlib
import html
import pathlib
import re

from PIL import Image

DOC = pathlib.Path("un/word/document.xml")
RELS = pathlib.Path("un/word/_rels/document.xml.rels")
CAT = pathlib.Path("/home/claude/dcgov/docs/resultados/catalogo/informe")
DOCS = pathlib.Path("/home/claude/dcgov/docs")
MEDIA = pathlib.Path("un/word/media")

ANCHO_CM, ALTO_MAX_CM = 13.5, 14.5
"""La caja de una figura en la pagina vertical, en centimetros.

Sale de la pagina y no de un gusto: 21,59 cm de ancho menos los margenes de 4 y 3
dejan 14,59 de caja de texto, y la altura util -27,94 menos 2,75 y 2,5- deja 22,69,
de la que el pie y la nota de fuente ocupan algo menos de cuatro.

Hasta la V1.3 esta caja media 20,4 por 13,0 porque cada figura abria su propia
seccion horizontal. Eran cuarenta y ocho secciones alternadas, y leer el informe
obligaba a girar el documento cuarenta veces. La V1.4 es vertical de principio a
fin: una sola orientacion, un salto de pagina por figura y ninguna seccion nueva."""
FUENTE_PROPIA = "Fuente: elaboración propia."
FUENTE_CORRIDA = "Fuente: elaboración propia a partir de la corrida del experimento."
FUENTE_TAX = "Fuente: elaboración propia a partir del registro de la taxonomía."
FUENTE_CAPTURA = "Fuente: captura de pantalla del artefacto en ejecución."
FUENTE_SEGUNDO = "Fuente: elaboración propia a partir de la corrida del segundo caso de estudio."

esc = lambda t: html.escape(t, quote=False)  # noqa: E731

# (archivo, pie, nota de fuente). El orden es el del documento.
BLOQUES = [
    (
        "4",  # cierra el capitulo 4, tras la taxonomia
        "Figuras de la caracterización del problema",
        "Las figuras que siguen describen la taxonomía facetada construida en este capítulo: qué formas de "
        "fallo tiene el dominio, de qué artefacto debe salir la regla de cada una, cuántos campos mira y qué "
        "parte del plano de las dos facetas queda poblada.",
        [
            ("a01_inventario_de_formas", "Formas de fallo del dominio y número de instancias de cada una.", FUENTE_TAX),
            ("a02_instancias_por_procedencia", "Instancias según el artefacto del que debe salir su regla.", FUENTE_TAX),
            ("a03_instancias_por_alcance", "Instancias según cuántos campos relaciona la regla.", FUENTE_TAX),
            ("a04_matriz_de_cierre", "Plano de las dos facetas, con el estado declarado de cada celda.", FUENTE_TAX),
            ("a05_instancias_por_numero_de_campos", "Distribución de las instancias por número de campos.", FUENTE_TAX),
            ("a06_campos_mas_implicados", "Campos que intervienen en mayor número de instancias.", FUENTE_TAX),
            ("a07_bloque_de_control", "Bloque de control: configuraciones poco frecuentes y legítimas.", FUENTE_TAX),
            ("a08_alcance_del_perfilador", "Instancias alcanzables por inducción frente a las que exigen documentación.", FUENTE_TAX),
        ],
   ),
    (
        "6",  # cierra el capitulo 6, tras la descripcion del artefacto
        "Figuras del proceso de autoría y de la operación",
        "Las figuras que siguen documentan el artefacto en ejecución y no en descripción: la superficie de "
        "autoría sobre la corrida de demostración y una ejecución real del paso de Bronze a Silver sobre "
        "cincuenta mil registros.",
        [
            ("c01_embudo_de_autoria", "Embudo del proceso de autoría, etapa por etapa.", FUENTE_CORRIDA),
            ("c02_censo_de_propuestas", "Censo: violaciones nativas de cada propuesta frente al umbral.", FUENTE_CORRIDA),
            ("c03_caso_del_hallazgo", "El caso que dio forma al artefacto: regla original y reformulada.", FUENTE_CORRIDA),
            ("c04_compuerta_por_familia", "Familias de propuesta inadmisible que rechaza la compuerta de forma.", FUENTE_CORRIDA),
            ("c05_banco_adversario", "Banco adversario de la compuerta, caso por caso.", FUENTE_CORRIDA),
            ("c06_cola_de_revision", "Cola de revisión que recibe el responsable de gobierno de datos.", FUENTE_CORRIDA),
            ("d01_metricas_de_ejecucion", "Métricas de una ejecución del paso de Bronze a Silver.", FUENTE_CORRIDA),
            ("d02_reparto_de_la_carga", "Reparto de la carga entre la capa Silver y la cuarentena.", FUENTE_CORRIDA),
            ("d03_incumplimientos_por_regla", "Incumplimientos por regla, con el localizador de su documento.", FUENTE_CORRIDA),
            ("d04_verificacion_del_enrutamiento", "Verificación del enrutamiento contra el registro de corrupciones.", FUENTE_CORRIDA),
            ("d05_procedencia_en_la_cuarentena", "Lo que una fila desviada a cuarentena lleva consigo.", FUENTE_CORRIDA),
            ("d06_columnas_gobernadas", "Columnas del esquema de la fuente que gobierna el contrato.", FUENTE_CORRIDA),
        ],
   ),
    (
        "7",  # va en el capitulo 7, tras los resultados medidos
        "Figuras de los resultados y de la evaluación",
        "Las figuras que siguen presentan la medición de las cinco líneas sobre el corpus congelado, con las "
        "cifras de la tercera iteración para L4 y L5 y la tabla de las tres iteraciones. Las seis últimas "
        "documentan el rigor del procedimiento: el veredicto de las dieciocho predicciones registradas antes "
        "de medir, el estado de los cuatro objetivos, las pruebas automáticas que sostienen el artefacto, la "
        "verificación de la paleta de las figuras, la trazabilidad de los artefactos congelados y el estudio "
        "de adopción sobre tres fuentes ajenas.",
        [
            ("b01_cifras_del_experimento", "El experimento en cuatro cifras.", FUENTE_CORRIDA),
            ("b02_cobertura_por_instancia", "Cobertura por instancia y línea base, agrupada por las dos facetas.", FUENTE_CORRIDA),
            ("b03_cobertura_por_procedencia", "Cobertura según el artefacto del que debe salir la regla.", FUENTE_CORRIDA),
            ("b04_cobertura_por_alcance", "Cobertura según cuántos campos mira la regla.", FUENTE_CORRIDA),
            ("b05_perfil_de_lineas", "Cobertura de detección y precisión de cada línea base.", FUENTE_CORRIDA),
            ("b06_tabla_comparativa", "Resultados de las líneas base sobre el mismo corpus, con las tres iteraciones de L4 y L5 y la corrida corregida.", FUENTE_CORRIDA),
            ("b07_recall_por_instancia", "Detección de la primera línea base en cada instancia.", FUENTE_CORRIDA),
            ("b08_detecciones_por_linea", "Número de detecciones emitidas por cada línea base.", FUENTE_CORRIDA),
            ("b09_relaciones_entre_campos", "Instancias que relacionan dos o más campos, una por una.", FUENTE_CORRIDA),
            ("b10_brecha_multicampo", "La brecha entre instancias de un solo campo y de varios.", FUENTE_CORRIDA),
            ("b11_reparto_de_instancias", "Proporción de cada procedencia que queda cubierta.", FUENTE_CORRIDA),
            ("b12_precision_y_falsos_positivos", "Precisión y falsos positivos de cada línea base.", FUENTE_CORRIDA),
            ("b13_precision_ajustada", "Precisión ajustada por adjudicación, con su intervalo y el acuerdo entre adjudicadores.", FUENTE_PROPIA),
            ("e01_predicciones_del_preregistro", "Predicciones del preregistro y su veredicto.", FUENTE_PROPIA),
            ("e02_estado_de_los_objetivos", "Estado de los cuatro objetivos específicos.", FUENTE_PROPIA),
            ("e03_pruebas_automaticas", "Pruebas automáticas que sostienen el artefacto, por familia de módulos.", FUENTE_PROPIA),
            ("e04_verificacion_de_la_paleta", "Verificación de accesibilidad de la paleta de las figuras.", FUENTE_PROPIA),
            ("e05_trazabilidad", "Artefactos congelados y su huella.", FUENTE_PROPIA),
            ("e06_estudio_de_adopcion", "Estudio de adopción: el proceso sobre tres fuentes ajenas.", FUENTE_PROPIA),
        ],
   ),
    (
        "7b",  # cierra 7.1.3, tras el estudio de adopcion: el artefacto en manos de un usuario
        "Figuras del artefacto en uso",
        "Las figuras que siguen son capturas de pantalla del artefacto en manos de un usuario, y no "
        "figuras construidas desde los datos: el taller del portal con una fuente cargada, paso a paso; la "
        "compuerta de citas rechazando una regla; la mesa de gobierno sobre la cuarentena de una carga; y "
        "el tablero publicado en el espacio de trabajo de Databricks sobre las tablas que dejó la corrida "
        "real del paso de Bronze a Silver.",
        [
            ("portal/capturas/taller_1_datos", "El taller del portal, paso 1: los datos cargados y su perfil.", FUENTE_CAPTURA),
            ("portal/capturas/taller_2_documento", "El taller del portal, paso 2: el documento con sus localizadores.", FUENTE_CAPTURA),
            ("portal/capturas/taller_3_reglas", "El taller del portal, paso 3: reglas admitidas y reglas devueltas por el censo.", FUENTE_CAPTURA),
            ("portal/capturas/taller_3b_compuerta", "La compuerta de citas rechaza una regla con un localizador que el documento no tiene.", FUENTE_CAPTURA),
            ("portal/capturas/taller_4_contrato", "El taller del portal, paso 4: el contrato ODCS que sale del proceso.", FUENTE_CAPTURA),
            ("portal/capturas/gobierno", "La mesa de gobierno sobre la cuarentena exportada de una carga.", FUENTE_CAPTURA),
            ("tablero/capturas/databricks-resultados", "El tablero en el espacio de trabajo de Databricks: los resultados del experimento.", FUENTE_CAPTURA),
            ("tablero/capturas/databricks-operacion", "El tablero en el espacio de trabajo de Databricks: la frontera en operación.", FUENTE_CAPTURA),
            ("tablero/capturas/databricks-reglas", "El tablero en el espacio de trabajo de Databricks: las reglas más incumplidas con el localizador de su documento.", FUENTE_CAPTURA),
        ],
   ),
    (
        "7c",  # cierra 7.1.3: la medicion del segundo caso de estudio
        "Figuras del segundo caso de estudio",
        "Las dos figuras que siguen presentan la medición de las cinco líneas sobre el corpus corrompido de "
        "defunciones, con las cuarenta y tres instancias de su registro; se leen con las Figuras 25 y 27 del "
        "primer caso al lado.",
        [
            ("resultados/defunciones/figuras/cobertura_por_instancia", "Cobertura por instancia y línea base en el segundo caso de estudio, agrupada por las dos facetas.", FUENTE_SEGUNDO),
            ("resultados/defunciones/figuras/cobertura_por_alcance", "Cobertura según cuántos campos mira la regla, en el segundo caso de estudio.", FUENTE_SEGUNDO),
        ],
    ),
]


# Lo que hay que ver en cada figura, en una o dos frases. Va debajo de la nota de
# fuente. Sin esto, una figura es un adorno entre dos parrafos; con esto, el
# lector sabe que buscar antes de pasar la pagina.
LECTURAS = {
    "resultados/defunciones/figuras/cobertura_por_instancia": "Cada fila es una instancia del registro de defunciones y cada columna una línea; una celda llena es una instancia cubierta. Las tres primeras columnas se vacían donde empiezan las instancias entre campos, salvo tres celdas que una regla de una sola columna acredita por atribución; la cuarta cubre once de las diecinueve de presencia condicional y rango condicionado, y la quinta ninguna. Las cuatro de régimen frente a administradora y las dos de doble codificación quedan vacías en las cinco columnas.",
    "resultados/defunciones/figuras/cobertura_por_alcance": "En las instancias de un campo las cinco líneas compiten y L3 las alcanza casi todas, a costa de marcar todas las filas; en las de varios campos tres líneas están en cero o cerca, y la distancia entre L4 y L5, once frente a cero, es la del proceso.",
    "portal/capturas/taller_1_datos": "El usuario arrastra un CSV y el taller lo perfila sin consultar la documentación: tipo observado, vacíos, distintos y valores de muestra por columna. Es todo lo que un perfilador puede decir de los datos, y ninguna de esas columnas es todavía una regla.",
    "portal/capturas/taller_2_documento": "El documento que define las variables, leído y partido en localizadores (aquí los identificadores de variable del manual). De este texto salen las citas, y contra él se verifica cada una carácter por carácter.",
    "portal/capturas/taller_3_reglas": "Las reglas admitidas, con su dimensión, su cita, cuántas filas evaluó el censo y cuántas violan la regla; debajo, lo que no entró y por qué: dos reglas bien citadas que los datos refutan vuelven con su tasa en vez de entrar al contrato.",
    "portal/capturas/taller_3b_compuerta": "Una regla escrita a mano con una cita a un localizador que el documento no tiene. La compuerta de forma la devuelve con el motivo exacto, antes de que el censo la ejecute: una cita bien formada a algo ausente no entra.",
    "portal/capturas/taller_4_contrato": "El contrato ODCS v3.1.0 con el perfil de procedencia, listo para descargar: cada regla lleva su cita en authoritativeDefinitions y su censo en customProperties, y pasa la misma orden de validación del artefacto.",
    "portal/capturas/gobierno": "La cuarentena de una carga, regla por regla a la izquierda y fila por fila a la derecha, con las columnas que la regla relaciona marcadas y el mensaje del motor. El responsable decide con cinco motivos y la decisión sale con quién y cuándo para que dcgov remediar la escriba en la tabla.",
    "tablero/capturas/databricks-resultados": "La primera página del tablero AI/BI publicado en el espacio de trabajo, sobre las tablas Delta que dejó la publicación de las corridas: la tabla de la sustentación por verdad-terreno, la cobertura por aridad, quién cubre qué y la serie por corrida.",
    "tablero/capturas/databricks-operacion": "La segunda página, sobre la carga real del paso de Bronze a Silver con el contrato de L4: cómo salió la última carga de cada fuente, la tasa de cuarentena por versión del contrato, las reglas más incumplidas con su localizador y las columnas que el contrato gobierna.",
    "tablero/capturas/databricks-reglas": "El detalle de la misma página: cada regla incumplida con la dimensión, el localizador del documento que la justifica y cuántas filas de la carga la violan. Es la trazabilidad del contrato puesta donde el responsable mira cuando algo sale mal: de la fila en cuarentena a la frase del manual.",
    "a01_inventario_de_formas": "Las quince formas van ordenadas por número de instancias. Una sola, el valor fuera del dominio declarado por el instrumento, reúne catorce de las treinta y seis; once formas tienen una instancia cada una, y entre ellas están casi todas las que relacionan campos.",
    "a02_instancias_por_procedencia": "Veintinueve de las treinta y seis instancias necesitan la definición de la variable en prosa, y solo cuatro salen de la distribución observada. Esa proporción es la que fija qué puede alcanzar un perfilador y qué no, antes de medir nada.",
    "a03_instancias_por_alcance": "Dieciséis instancias relacionan campos de la misma fila, una relaciona filas y una se contrasta con un catálogo, frente a dieciocho de un solo campo. La mitad de lo que la taxonomía declara no se puede expresar columna por columna.",
    "a04_matriz_de_cierre": "Cada celda del plano cruza una procedencia con un alcance, y cada una lleva su estado: poblada, declarada vacía con justificación o imposible por construcción. No hay celdas sin declarar, que es lo que hace a la taxonomía cerrada y no una lista.",
    "a05_instancias_por_numero_de_campos": "Catorce instancias relacionan exactamente dos campos y tres relacionan tres. Las reglas que las cubren tienen que tener esa aridad, y la aridad es la cota que el capítulo 7 usa para no acreditar de más.",
    "a06_campos_mas_implicados": "El régimen de seguridad social, el tipo de administradora y el número de hijos nacidos vivos aparecen en cuatro instancias cada uno; treinta de las treinta y nueve variables aparecen en al menos una. Un campo que aparece en varias es un campo que una regla aislada no basta para gobernar.",
    "a07_bloque_de_control": "Las doce configuraciones legítimas pero poco frecuentes que forman el bloque de control, con la razón por la que cada una es válida. Una regla que las acuse falla en lo que más cuesta: no destruir información válida.",
    "a08_alcance_del_perfilador": "Lo que un perfilador puede alcanzar por construcción frente a lo que exige leer la documentación. Es la predicción que el capítulo 7 contrasta, y se escribió antes de correr ninguna línea.",
    "c01_embudo_de_autoria": "Las cuatro etapas del proceso sobre la corrida de demostración, con dos propuestas sobre un corpus sintético: la compuerta de forma descarta lo que no tiene procedencia verificable o no compila, el censo devuelve lo que los datos refutan y la revisión acepta el resto. Cada etapa descarta y ninguna corrige. Las cifras de la corrida real están en el capítulo 7.",
    "c02_censo_de_propuestas": "Cada propuesta de la demostración con su tasa de violaciones nativas sobre el corpus limpio frente al umbral del 1 %. La que lo supera no entra al contrato: una regla que ya falla en demasiados registros describe mal el dominio, y es la misma situación de la regla n_emb ≥ n_hijosv en la corrida real.",
    "c03_caso_del_hallazgo": "La regla tal como la escribió el proponente la violan 116 registros oficiales de la muestra de demostración, ninguno corrompido; la reformulada con la multiplicidad del parto, ninguno. Las dos citan el documento y las dos son plausibles: la diferencia la vieron los datos y no la cita.",
    "c04_compuerta_por_familia": "Las ocho familias de propuesta inadmisible que la compuerta rechaza antes de ejecutar nada, con los casos del banco adversario que las prueban: expresión no admisible, procedencia falsa, ausente o incompleta, regla mal formada o no ejecutable, y alcance oculto o inválido.",
    "c05_banco_adversario": "Los dieciséis casos del banco adversario, dos admisibles y catorce que deben rechazarse, con el motivo exacto que la compuerta devolvió. El banco existe para que la compuerta se pruebe contra propuestas construidas para engañarla, y no solo contra las que el modelo produce.",
    "c06_cola_de_revision": "Lo que recibe el responsable de gobierno de datos en la demostración: cada propuesta con sus localizadores, sus violaciones y su tasa, y el veredicto del censo al lado, para decidir con la cifra a la vista y no con la cita sola.",
    "d01_metricas_de_ejecucion": "Una ejecución real del paso de Bronze a Silver con el contrato de ejemplo: de 50.000 filas que entraron por Bronze, 49.485 siguieron a Silver y 515 fueron a la cuarentena de la fuente, cada una con su regla. Nada se descarta en silencio.",
    "d02_reparto_de_la_carga": "Los dos caminos de la carga: la criticidad de la regla decide si una fila se desvía o pasa con advertencia. Las filas sobre las que una regla no decide nada, porque la expresión da nulo, pasan a Silver y se cuentan aparte.",
    "d03_incumplimientos_por_regla": "Los incumplimientos de cada una de las tres reglas del contrato de ejemplo, con los localizadores del documento que las sustentan en la misma fila que el conteo. Es la consulta que alimenta el tablero y la que convierte un pico en un párrafo al que ir.",
    "d04_verificacion_del_enrutamiento": "El enrutamiento verificado contra el ledger: 555 incumplimientos anotados y 555 en la cuarentena, con cero no detectados y cero desviados sin estar en el ledger. Lo que se verifica no es la calidad de las reglas sino la del motor que las aplica.",
    "d05_procedencia_en_la_cuarentena": "Lo que lleva consigo una fila desviada: la regla incumplida, sus columnas, sus localizadores en el documento y el mensaje del motor. La procedencia viaja en los metadatos que DQX propaga a cada fila marcada, y quien recibe la fila puede ir al párrafo que explica por qué sin salir de la tabla.",
    "d06_columnas_gobernadas": "El contrato de ejemplo gobierna siete de las treinta y nueve columnas del esquema. Una columna sin regla no es un error, pero el catálogo la etiqueta igual, para que la ausencia sea visible y deliberada y no un olvido.",
    "b01_cifras_del_experimento": "El corpus, las instancias medidas, cuántas relacionan campos y cuántas de esas alcanza alguna línea. La última cifra es la del resultado central en la corrida cortada de la tercera iteración: siete de doce, seis por el contrato de dcgov (cinco con una regla sobre sus propias columnas y una por atribución) y una por el modelo sin proceso a costa del bloque de control; en la corrida corregida son cuatro por el contrato.",
    "b02_cobertura_por_instancia": "Cada fila es una instancia y cada columna una línea; una celda llena es una instancia cubierta. Las tres primeras columnas se vacían exactamente donde empiezan las instancias entre campos; la cuarta no, y la quinta solo en B8, a costa de los casos legítimos. La cuarta columna es la corrida cortada de la tercera iteración (24 de 31); la corregida cubre 21: pierde B21 y tres relaciones (B9, B26 y B32) y gana una (B29).",
    "b03_cobertura_por_procedencia": "La cobertura de cada línea según el artefacto del que debe salir la regla. Las instancias de la distribución observada las cubren casi todas las líneas; las que exigen la definición en prosa separan a las que leen el documento de las que no.",
    "b04_cobertura_por_alcance": "La cobertura según cuántos campos mira la regla. En las de un campo las cinco líneas compiten; en las de varios, tres líneas están en cero y la diferencia entre L4 y L5 es la del proceso.",
    "b05_perfil_de_lineas": "Cobertura y precisión de cada línea, una debajo de la otra. L3 tiene precisión perfecta y cobertura media; L4 tiene la cobertura más alta con una precisión que la adjudicación sube hasta el techo; L5 paga su cobertura con la mitad de la precisión. L4 es la corrida cortada de la tercera iteración; la corregida da 0,694 de recall y 0,759 de precisión cruda.",
    "b06_tabla_comparativa": "Las cinco líneas con sus cifras, L4 y L5 con sus tres iteraciones y la tercera de L4 con sus dos corridas sobre la misma entrada, cuya diferencia es varianza del modelo. Léase con la precisión y los falsos positivos al lado de la cobertura: la segunda iteración de L5 cubre más que la primera y no vale nada.",
    "b07_recall_por_instancia": "Lo que el perfilador detecta en cada instancia, una por una. Donde llega, llega entero; donde no llega, es cero, y la frontera coincide con la que la taxonomía trazó.",
    "b08_detecciones_por_linea": "El número de detecciones de cada línea. Una cifra alta no es buena por sí sola: la L5 de la segunda iteración emitió trescientas noventa mil y marcó todas las filas limpias.",
    "b09_relaciones_entre_campos": "Las doce instancias que relacionan dos o más campos, una por una y por línea. Las tres primeras columnas no tienen una sola celda cubierta; L4, en la corrida cortada, cubre seis, de las que B9 está acreditada por atribución y así se reporta en el texto, y en la corregida cuatro; L5 cubre B8 a costa del bloque de control.",
    "b10_brecha_multicampo": "La brecha entre las instancias de un solo campo, cubiertas casi todas por alguna línea, y las que relacionan campos, cubiertas poco más de la mitad y solo por las líneas que leen el documento.",
    "b11_reparto_de_instancias": "Qué proporción de cada procedencia queda cubierta por alguna línea. Lo que sigue descubierto son el duplicado exacto, que esta fuente no instrumenta, y las relaciones entre campos sin sustento en ningún documento del productor.",
    "b13_precision_ajustada": "La corrección, hecha por dos adjudicadores automáticos sobre la corrida cortada de la tercera iteración y pendiente de una adjudicación humana externa, sube a L4 hasta el techo y a L5 cinco puntos, y deja a L1 y L2 donde estaban. Treinta de las 31 detecciones inválidas muestreadas de L4 son la columna gemela de una regla de dos columnas que acertó el fallo inyectado, y la restante un fallo real del fichero oficial que nadie inyectó: el criterio por celda las cobra y la adjudicación las devuelve. En L5 lo que se rescata es lo mismo, y lo que no se rescata son los partos múltiples que sus dos reglas sobre hijos y embarazos no contemplan.",
    "b12_precision_y_falsos_positivos": "Precisión y falsos positivos de cada línea, sobre las filas limpias y sobre el bloque de control. Es la figura que impide leer la cobertura sola: L5 compra su única relación entre campos con el 7,7 % del control.",
    "e06_estudio_de_adopcion": "Tres fuentes de dos países y dos sectores, documentadas de tres maneras distintas (descripciones de un portal Socrata, un diccionario en hoja de cálculo, un diccionario en PDF). En las tres el proceso corrió de principio a fin y produjo un contrato válido con reglas entre campos; lo que la compuerta descartó cambia con la fuente y dice más del modelo que del proceso.",
    "e01_predicciones_del_preregistro": "Las dieciocho predicciones con su veredicto. Las cinco refutadas van con su cifra, y ninguna toca la central: P4 se corroboró en las tres iteraciones.",
    "e02_estado_de_los_objetivos": "Los cuatro objetivos específicos y el artefacto versionado que cierra cada uno. El cuarto, cumplido sobre los dos casos de estudio que compromete, nacimientos y defunciones no fetales de 2023, con un preregistro por caso.",
    "e03_pruebas_automaticas": "Las pruebas de la suite, agrupadas por familia de módulos; el Anexo C las detalla con su cobertura. Las del paso de Bronze a Silver levantan Spark y aplican DQX de verdad, y son las que sostienen que la operación funciona y no solo que compila.",
    "e04_verificacion_de_la_paleta": "La paleta de las figuras medida en OKLab contra los umbrales de separación para visión normal y para las tres deficiencias de color comunes. La tercera columna es la paleta que esta verificación retiró.",
    "e05_trazabilidad": "Los artefactos congelados con su huella: corpus, taxonomía, los dos documentos del productor, el contrato, el preregistro y las decisiones de diseño. Un resultado que no se puede volver a producir no es un resultado.",
}

# Donde entra cada bloque: el parrafo tras el cual se inserta.
ANCLAS = {
    "4": "La contribución de este trabajo no es ese proceso, que converge",
    "6": "A la fecha de esta versión del informe",
    "7": "La primera medición sobre el caso de EEVV Nacimientos 2023",
    "7b": "Antes de interpretar las cifras hay que reportar los controles",
    "7c": "El detalle de la misma página: cada regla incumplida con la dimensión",
}

x = DOC.read_text(encoding="utf8")
rels = RELS.read_text(encoding="utf8")


def txt(p):
    return "".join(re.findall(r"<w:t[^>]*>([^<]*)", p))


def parrafo(texto, estilo="Normal", tam=22, italica=False, negrita=False, centrado=False, sangria=False, after=120, keep=False):
    jc = "center" if centrado else "both"
    ind = '<w:ind w:firstLine="720"/>' if sangria else '<w:ind w:left="0" w:right="0" w:firstLine="0"/>'
    return (
        f'<w:p><w:pPr><w:pStyle w:val="{estilo}"/>{"<w:keepNext/>" if keep else ""}'
        f'<w:spacing w:lineRule="auto" w:line="360" w:before="0" w:after="{after}"/>'
        f'{ind}<w:jc w:val="{jc}"/><w:rPr/></w:pPr>'
        f'<w:r><w:rPr><w:rFonts w:cs="Arial" w:ascii="Arial" w:hAnsi="Arial"/>'
        f'<w:b w:val="{str(negrita).lower()}"/><w:i w:val="{str(italica).lower()}"/>'
        f'<w:sz w:val="{tam}"/></w:rPr><w:t xml:space="preserve">{esc(texto)}</w:t></w:r></w:p>'
   )


def encabezado(texto, nivel=2):
    """El rotulo de un bloque de figuras: en negrita, pero sin nivel de titulo.

    Con estilo de titulo entraba en la tabla de contenido, y un bloque de figuras
    no es un apartado del trabajo: ya esta anunciado en la lista de figuras, y
    puesto ahi dejaba la tabla con tres entradas sin numero en medio de capitulos
    numerados.
    """
    del nivel
    negrita = '<w:rPr><w:rFonts w:ascii="Arial" w:hAnsi="Arial" w:cs="Arial"/><w:b/><w:sz w:val="24"/></w:rPr>'
    return (
        f'<w:p><w:pPr><w:keepNext/><w:spacing w:before="240" w:after="120"/>{negrita}</w:pPr>'
        f"<w:r>{negrita}<w:t>{esc(texto)}</w:t></w:r></w:p>"
   )


def _id_dibujo(nombre):
    """Identificador estable del dibujo, derivado del nombre con BLAKE2b.

    No con `hash()`: esta aleatorizado por proceso y ADR-000 lo prohibe en todo el
    proyecto por esa razon. Aqui hacia que dos construcciones del mismo documento
    produjeran identificadores distintos, de modo que el.docx no era reproducible
    byte a byte y su huella no significaba nada.
    """
    return int.from_bytes(hashlib.blake2b(nombre.encode("utf8"), digest_size=4).digest(), "big") % 90000 + 1000


def imagen(rid, cx, cy, nombre):
    return (
        '<w:p><w:pPr><w:pStyle w:val="Normal"/><w:keepNext/><w:spacing w:before="0" w:after="60"/>'
        '<w:ind w:left="0" w:right="0" w:firstLine="0"/><w:jc w:val="center"/><w:rPr/></w:pPr>'
        '<w:r><w:rPr/><w:drawing><wp:inline distT="0" distB="0" distL="0" distR="0">'
        f'<wp:extent cx="{cx}" cy="{cy}"/><wp:docPr id="{_id_dibujo(nombre)}" name="{esc(nombre)}" '
        f'descr="{esc(nombre)}"/>'
        '<a:graphic xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main">'
        '<a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture">'
        '<pic:pic xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture">'
        f'<pic:nvPicPr><pic:cNvPr id="0" name="{esc(nombre)}"/><pic:cNvPicPr/></pic:nvPicPr>'
        '<pic:blipFill><a:blip xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" '
        f'r:embed="{rid}"/><a:stretch><a:fillRect/></a:stretch></pic:blipFill>'
        f'<pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm>'
        '<a:prstGeom prst="rect"><a:avLst/></a:prstGeom></pic:spPr></pic:pic>'
        "</a:graphicData></a:graphic></wp:inline></w:drawing></w:r></w:p>"
   )


# --- una figura por pagina, y ninguna seccion nueva --------------------------------
#
# La version anterior abria una seccion horizontal por figura y la cerraba con una
# vertical, de modo que el documento alternaba orientacion cuarenta y ocho veces y
# leerlo obligaba a girarlo cuarenta. Un salto de pagina hace el mismo trabajo
# -que la figura no quede partida entre dos paginas- sin tocar la orientacion, los
# margenes ni la numeracion de nadie: cada seccion nueva reiniciaba ademas el
# numero de pagina, y por eso la pagina 131 del PDF se imprimia como la 59.
def salto():
    return (
        '<w:p><w:pPr><w:pStyle w:val="Normal"/><w:spacing w:before="0" w:after="0"/>'
        '<w:rPr><w:sz w:val="2"/></w:rPr></w:pPr>'
        '<w:r><w:rPr><w:sz w:val="2"/></w:rPr><w:br w:type="page"/></w:r></w:p>'
   )


# --- numeracion continua, en orden de aparicion ---------------------------------
# Las tres figuras de arquitectura del capitulo 6 ocupaban la 1, la 2 y la 3 y
# aparecian despues de las ocho del capitulo 4: numeradas antes de donde salen.
# Ahora el bloque del capitulo 4 va del 1 al 8, las de arquitectura pasan a ser
# 9, 10 y 11 (se renumeran abajo), y el capitulo 6 sigue en la 12.
FIGURAS_DE_ARQUITECTURA = 3
siguiente = 1
lista_por_bloque = {}
nuevos_rels = []
rid_actual = max(int(m) for m in re.findall(r'Id="rId(\d+)"', rels))
lista_figuras = []
inserciones = {}

# Las figuras se citan por su numero en el texto que las introduce. Sin esa
# llamada, una figura esta puesta para cumplir y no donde sirve, que es lo que el
# jurado senalo en la ronda 3 (J-08).
LLAMADAS = {
    "4": "La Figura {primera} inventaria las formas y la Figura {cierre} muestra el plano de las dos "
         "facetas cerrado, sin celdas sin declarar; la Figura {ultima} registra lo que un perfilador "
         "puede alcanzar por construcción, que es la predicción que el capítulo 7 contrasta.",
    "6": "Las Figuras {primera} a {medio} corresponden a la superficie de autoría (la {hallazgo} es la del "
         "caso que dio forma al artefacto) y las Figuras {siguiente} a {ultima} a una ejecución del paso "
         "de Bronze a Silver, cuya verificación contra el registro de corrupciones recoge la Figura "
         "{verificacion}.",
    "7": "La Figura {matriz} es la central del capítulo: lo que muestra no es cuánto detecta cada línea "
         "sino dónde deja de detectar. Las Figuras {primera} a {ultima_b} presentan la medición, y las "
         "Figuras {rigor} a {ultima} documentan el rigor del procedimiento.",
    "7b": "Las Figuras {primera} a {contrato} recorren los cuatro pasos del taller (la {cierre} es la "
          "compuerta devolviendo una regla); la Figura {medio} es la mesa de gobierno; las Figuras "
          "{siguiente} a {ultima} son el tablero publicado en el espacio de trabajo.",
    "7c": "La Figura {primera} muestra dónde deja de detectar cada línea y la Figura {ultima} la cobertura "
          "según cuántos campos mira la regla.",
}

for clave, titulo, lead, figuras in BLOQUES:
    primera = siguiente
    numeros = {
        "primera": primera,
        "ultima": primera + len(figuras) - 1,
        "cierre": primera + 3,
        "contrato": primera + 4,
        "medio": primera + 5,
        "siguiente": primera + 6,
        "hallazgo": primera + 2,
        "verificacion": primera + 9,
        "matriz": primera + 1,
        "ultima_b": primera + 12,
        "rigor": primera + 13,
    }
    lead = lead + " " + LLAMADAS[clave].format(**numeros)
    piezas = [encabezado(titulo, 2), parrafo(lead, sangria=True)]
    for archivo, pie, fuente in figuras:
        # Las figuras del catalogo viven en CAT; las capturas de pantalla, en docs/.
        origen = (DOCS / f"{archivo}.png") if "/" in archivo else (CAT / f"{archivo}.png")
        if not origen.exists():
            raise SystemExit(f"falta la figura {origen}")
        destino = f"fig_{archivo.replace('/', '_')}.png"
        (MEDIA / destino).write_bytes(origen.read_bytes())
        w, h = Image.open(origen).size
        ancho = min(ANCHO_CM, ALTO_MAX_CM * w / h)
        cx = int(ancho * 360000)
        cy = int(cx * h / w)

        rid_actual += 1
        rid = f"rId{rid_actual}"
        nuevos_rels.append(
            f'<Relationship Id="{rid}" '
            'Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" '
            f'Target="media/{destino}"/>'
       )

        texto_pie = f"Figura {siguiente}. {pie}"
        lista_figuras.append(texto_pie)
        lista_por_bloque.setdefault(clave, []).append(texto_pie)
        # El salto va antes del pie y no despues de la nota de fuente: asi la
        # figura, su pie y su fuente viajan juntos y nunca se parten.
        # Sin salto de pagina: el pie y la imagen llevan keepNext, de modo que la
        # figura, su pie y su fuente viajan juntos y nunca se parten, y dos figuras
        # cortas comparten pagina en vez de dejar media hoja en blanco cada una
        # (defecto de la V1.4, paginas 45 a 49 y 81 a 88). Debajo de cada figura va
        # una lectura: lo que el lector tiene que ver en ella.
        piezas += [
            parrafo(texto_pie, tam=20, centrado=True, after=60, keep=True),
            imagen(rid, cx, cy, texto_pie),
            parrafo(fuente, tam=20, italica=True, after=60),
            parrafo(LECTURAS[archivo], sangria=True, after=240),
        ]
        siguiente += 1
    inserciones[clave] = "".join(piezas)
    if clave == "4":
        siguiente += FIGURAS_DE_ARQUITECTURA

# --- insertar cada bloque tras su ancla ---------------------------------------------
for clave, inicio in ANCLAS.items():
    destino = None
    for m in re.finditer(r"<w:p[ >].*?</w:p>", x, flags=re.S):
        if txt(m.group(0)).strip().startswith(inicio):
            destino = m
    if destino is None:
        raise SystemExit("ancla no encontrada: " + inicio)
    x = x[: destino.end()] + inserciones[clave] + x[destino.end():]

# --- las tres figuras de arquitectura, al dia y a lo alto ---------------------------
#
# Vienen dentro de la plantilla, con su pie ya escrito, y eran lo ultimo que
# obligaba a girar el documento: cada una abria su propia seccion horizontal. Se
# sustituyen por la version vertical regenerada, se redimensionan a la caja de la
# pagina y se retiran las tres secciones, que ademas eran las que partian la
# numeracion de paginas en dos.
ARQUITECTURA = pathlib.Path("/home/claude/dcgov/docs/arquitectura")
DIAGRAMAS = {
    "image3.png": "contexto_dcgov.png",
    "image4.png": "arquitectura_dcgov.png",
    "image5.png": "ciclo_vida_contrato.png",
}

for destino, origen in DIAGRAMAS.items():
    fuente = ARQUITECTURA / origen
    if not fuente.exists():
        raise SystemExit(f"falta el diagrama {fuente}")
    (MEDIA / destino).write_bytes(fuente.read_bytes())
    w, h = Image.open(fuente).size
    ancho_cm = min(ANCHO_CM, ALTO_MAX_CM * w / h)
    cx = int(ancho_cm * 360000)
    cy = int(cx * h / w)
    # El rId que apunta a este archivo, y el dibujo que lo usa.
    rid = re.search(rf'Id="(rId\d+)"[^>]*Target="media/{destino}"', rels).group(1)
    patron = re.compile(
        r'(<wp:extent cx=")\d+(" cy=")\d+("/>(?:(?!</w:drawing>).)*?r:embed="' + rid + r'")',
        flags=re.S,
   )
    x, n = patron.subn(rf"\g<1>{cx}\g<2>{cy}\g<3>", x)
    if not n:
        raise SystemExit(f"no se encontro el dibujo de {destino}")
    # Y la medida que lleva el propio dibujo, que es la que manda al imprimir.
    x = re.sub(
        r'(r:embed="' + rid + r'"(?:(?!</w:drawing>).)*?<a:ext cx=")\d+(" cy=")\d+(")',
        rf"\g<1>{cx}\g<2>{cy}\g<3>",
        x,
        flags=re.S,
   )

# Las secciones horizontales que quedaban, a vertical. No se borran: una seccion
# lleva ademas sus encabezados y su numeracion, y quitarla de en medio tiene mas
# efectos de los que se ven. Basta con que no gire la hoja.
horizontales = x.count("landscape")
x = x.replace(
    '<w:pgSz w:w="15840" w:h="12240" w:orient="landscape"/>', '<w:pgSz w:w="12240" w:h="15840"/>'
)
print(f"diagramas de arquitectura: {len(DIAGRAMAS)} · secciones horizontales enderezadas: {horizontales}")


# --- la lista de figuras del documento ---------------------------------------------
def entrada_lista(texto):
    return (
        '<w:p><w:pPr><w:spacing w:after="0" w:line="360" w:lineRule="auto"/><w:jc w:val="left"/>'
        '<w:rPr><w:rFonts w:ascii="Arial" w:hAnsi="Arial" w:cs="Arial"/></w:rPr></w:pPr>'
        '<w:r><w:rPr><w:rFonts w:ascii="Arial" w:hAnsi="Arial" w:cs="Arial"/></w:rPr>'
        f'<w:t xml:space="preserve">{esc(texto)}</w:t></w:r></w:p>'
   )


# Las entradas van bajo LISTA DE FIGURAS de los preliminares, no donde aparezca
# un pie que empiece igual: buscar por el texto del pie metia las 37 entradas en
# medio del capitulo 6, que es lo que el jurado encontro en la ronda 3 (J-08).
encabezados = [
    m
    for m in re.finditer(r"<w:p[ >].*?</w:p>", x, flags=re.S)
    if txt(m.group(0)).strip() == "LISTA DE FIGURAS"
]
if not encabezados:
    raise SystemExit("no encontre el encabezado LISTA DE FIGURAS")
inicio_lista = encabezados[0].end()
corte_tablas = re.search(
    r"<w:p[ >](?:(?!</w:p>).)*?LISTA DE TABLAS(?:(?!</w:p>).)*?</w:p>", x[inicio_lista:], flags=re.S
)
if not corte_tablas:
    raise SystemExit("no encontre LISTA DE TABLAS para acotar la lista de figuras")

# La nota de la plantilla, que explicaba al autor como se hace un indice en Word.
# Llevaba ciento cuarenta y ocho paginas en los preliminares del documento, debajo
# de la lista de figuras, y es la clase de resto que un jurado ve antes de leer
# nada (ronda 7, al medir las paginas).
# Sin el «Nota:» del principio: va en un run aparte, de modo que la cadena
# completa no existe en ninguna parte del XML aunque se lea seguida.
PIE_ARQ_PPR = (
    '<w:pPr><w:pStyle w:val="Normal"/><w:keepNext/>'
    '<w:spacing w:lineRule="auto" w:line="360" w:before="0" w:after="60"/>'
    '<w:ind w:left="0" w:right="0" w:firstLine="0"/><w:jc w:val="center"/><w:rPr/></w:pPr>'
)
PIE_ARQ_RPR = (
    '<w:rPr><w:rFonts w:cs="Arial" w:ascii="Arial" w:hAnsi="Arial"/>'
    '<w:b w:val="false"/><w:i w:val="false"/><w:sz w:val="20"/></w:rPr>'
)
LECTURAS_ARQ = {
    "9": "Cinco actores alrededor de un solo sistema, y una sola interfaz que cruza la frontera: el contrato. El productor entrega datos y documentación; el modelo de lenguaje propone reglas con cita; el gobierno de datos acepta o rechaza y revisa la cuarentena; Airflow dispara la validación de cada carga; y los consumidores reciben únicamente lo conforme. Lo que el diagrama deja fuera a propósito es quién decide, que el capítulo 7 declara como límite.",
    "10": "Los siete contenedores en el orden en que una carga los recorre: orquestación, autoría del contrato (contexto, propuesta, censo y revisión), el contrato versionado, la validación en la frontera que DQX ejecuta, los dos destinos de cada fila (Silver o cuarentena con su regla y su localizador), la observabilidad y el catálogo. La regla de diseño que atraviesa el recorrido es que la procedencia no se pierde en ningún paso.",
    "11": "El contrato como objeto con ciclo de vida y no como fichero: propuesta, censo, decisión, publicación con versión y huella, operación en cada carga y retroalimentación. Las dos flechas de vuelta son las que importan: una regla refutada por el censo se reformula, y lo que la cuarentena y las métricas enseñan vuelve como propuesta nueva o como regla a retirar.",
}


def renumerar_pie_de_arquitectura(x, viejo, nuevo, rotulo):
    """Renumera el pie de una figura de arquitectura en el cuerpo, lo pone con el
    estilo de los demas pies (centrado, redonda, diez puntos) y le anade su
    lectura detras de la nota de fuente."""
    for m in re.finditer(r"<w:p[ >].*?</w:p>", x, flags=re.S):
        p = m.group(0)
        # Por el texto entero del rotulo y no solo por el numero: el bloque del
        # capitulo 4 ya ocupa «Figura 1.» a «Figura 8.» cuando esto corre.
        if txt(p).strip()[:60] == rotulo[:60] and "keepNext" in p and "<w:hyperlink" not in p:
            texto = txt(p).strip().replace(f"Figura {viejo}. ", f"Figura {nuevo}. ", 1)
            nuevo_p = f'<w:p>{PIE_ARQ_PPR}<w:r>{PIE_ARQ_RPR}<w:t xml:space="preserve">{esc(texto)}</w:t></w:r></w:p>'
            x = x[: m.start()] + nuevo_p + x[m.end():]
            break
    else:
        raise SystemExit(f"no se encontro el pie de la Figura {viejo} en el cuerpo")
    # la lectura va tras la nota de fuente que sigue al pie
    despues = x.index(nuevo_p) + len(nuevo_p)
    fuente = re.compile(r"<w:p[ >](?:(?!</w:p>).)*?Fuente: elaboraci(?:(?!</w:p>).)*?</w:p>", re.S).search(x, despues)
    x = x[: fuente.end()] + parrafo(LECTURAS_ARQ[nuevo], sangria=True, after=240) + x[fuente.end():]
    return x


NOTA_DE_PLANTILLA = "Usted puede crear tablas de contenido autom"
_aguja = x.find(NOTA_DE_PLANTILLA)
if _aguja > 0:
    # Se busca el parrafo MAS INTERNO que la contiene, no el primero que empiece
    # antes: esta dentro de un cuadro de texto VML, y el regex de parrafo abarca
    # entonces desde el `<w:p>` que envuelve el cuadro hasta el `</w:p>` de dentro.
    # Cortar por ahi deja el documento sin cerrar y Word se niega a abrirlo.
    _ini = x.rfind("<w:p ", 0, _aguja)
    _fin = x.find("</w:p>", _aguja) + len("</w:p>")
    if _ini < 0 or x.count("<w:p ", _ini, _fin) != 1:
        raise SystemExit("la nota de la plantilla no esta en un parrafo que se pueda retirar entero")
    x = x[:_ini] + x[_fin:]
    print("retirada la nota de la plantilla de los preliminares")
corte_tablas = re.search(
    r"<w:p[ >](?:(?!</w:p>).)*?LISTA DE TABLAS(?:(?!</w:p>).)*?</w:p>", x[inicio_lista:], flags=re.S
)
fin_lista = inicio_lista + corte_tablas.start()
bloque = x[inicio_lista:fin_lista]
entradas_previas = [
    m.group(0)
    for m in re.finditer(r"<w:p[ >].*?</w:p>", bloque, flags=re.S)
    if re.match(r"Figura \d+\. ", txt(m.group(0)).strip())
]
if not entradas_previas:
    raise SystemExit("la lista de figuras no tiene entradas previas donde continuar")
# Las entradas previas son las tres de arquitectura: se renumeran (y sus pies en
# el cuerpo con ellas), el bloque del capitulo 4 entra delante y el resto detras.
primera_arq = len(lista_por_bloque.get("4", [])) + 1
for k, entrada in enumerate(entradas_previas):
    viejo = re.match(r"Figura (\d+)\. ", txt(entrada).strip()).group(1)
    nuevo = str(primera_arq + k)
    x = x.replace(entrada, entrada.replace(f"Figura {viejo}. ", f"Figura {nuevo}. ", 1), 1)
    x = renumerar_pie_de_arquitectura(x, viejo, nuevo, txt(entrada).strip())
bloque = x[inicio_lista:fin_lista]
entradas_previas = [
    m.group(0)
    for m in re.finditer(r"<w:p[ >].*?</w:p>", bloque, flags=re.S)
    if re.match(r"Figura \d+\. ", txt(m.group(0)).strip())
]
delante = inicio_lista + bloque.index(entradas_previas[0])
x = x[:delante] + "".join(entrada_lista(f) for f in lista_por_bloque.get("4", [])) + x[delante:]
bloque = x[inicio_lista:]
ultima = entradas_previas[-1]
final = inicio_lista + bloque.index(ultima) + len(ultima)
resto = [f for c, fs in lista_por_bloque.items() if c != "4" for f in fs]
x = x[:final] + "".join(entrada_lista(f) for f in resto) + x[final:]

RELS.write_text(rels.replace("</Relationships>", "".join(nuevos_rels) + "</Relationships>"), encoding="utf8")
DOC.write_text(x, encoding="utf8")
print(f"figuras insertadas: {len(lista_figuras)} (hasta la {siguiente - 1}; las de arquitectura son {primera_arq} a {primera_arq + FIGURAS_DE_ARQUITECTURA - 1})")
print(f"bloques: {', '.join(f'cap. {k}' for k in inserciones)}")
