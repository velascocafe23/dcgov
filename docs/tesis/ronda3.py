"""Las correcciones de la ronda 3 sobre el cuerpo del informe.

La ronda 3 la hicieron tres revisores nuevos: un jurado academico, un experto en
calidad de datos en Databricks al dia con el estado de la plataforma, y un revisor
de autoria y voz. Entre los tres levantaron cuarenta y seis hallazgos, quince de
ellos bloqueantes.

Este guion aplica los que son texto del cuerpo -los capitulos 2 a 6, que no viven
en markdown sino solo en el documento-. Lo demas se corrige en su sitio:
`preliminares.md`, `cierre.md`, `declaracion-ia.md` y `figuras.py`.

Lo que cambia aqui, y por que:

- Los objetivos. Habia tres juegos distintos de objetivos especificos en el mismo
  documento, y el objetivo general prometia reducir tiempos que el diseno
  experimental descarto como variables. Se unifican con los del capitulo 7 y el
  general se reescribe en los terminos que el trabajo si mide.
- El capitulo 6 pasa a mostrar quien decidio. Las reescrituras vienen del revisor
  de autoria y cada una esta sostenida por un ADR, por el ROADMAP o por un acta.
- Los controles A1-A4 se reportan en el capitulo 7, antes de las cifras que
  condicionan, en vez de confesarse en el capitulo 8.
- El estado del arte reconoce lo que compite: Lakeflow Declarative Pipelines, el
  monitoreo de calidad de Unity Catalog, las dos superficies de autoria ya
  publicadas sobre DQX, y la edicion estadistica de datos.
- La version vigente de ODCS es la 3.2.0, no la 3.1.0.
- Los pendientes del capitulo 5 que el preregistro ya resolvio se cierran con su
  valor y su justificacion.
"""

import html
import pathlib
import re

D = pathlib.Path("un/word/document.xml")
x = D.read_text(encoding="utf8")
esc = lambda t: html.escape(t, quote=False)  # noqa: E731

RUN = (
    '<w:r><w:rPr><w:rFonts w:cs="Arial" w:ascii="Arial" w:hAnsi="Arial"/><w:b w:val="{b}"/>'
    '<w:i w:val="{i}"/><w:sz w:val="22"/></w:rPr><w:t xml:space="preserve">{t}</w:t></w:r>'
)


def cuerpo(t, italica=False, negrita=False, sangria=True):
    ind = '<w:ind w:firstLine="720"/>' if sangria else '<w:ind w:left="0" w:firstLine="0"/>'
    return (
        '<w:p><w:pPr><w:pStyle w:val="Normal"/>'
        '<w:spacing w:lineRule="auto" w:line="360" w:before="0" w:after="120"/>'
        f'{ind}<w:jc w:val="both"/><w:rPr/></w:pPr>'
        + RUN.format(b=str(negrita).lower(), i=str(italica).lower(), t=esc(re.sub(r"\s+", " ", t.strip())))
        + "</w:p>"
   )


def lista(t):
    return (
        '<w:p><w:pPr><w:pStyle w:val="ListParagraph"/><w:numPr><w:ilvl w:val="0"/><w:numId w:val="1"/></w:numPr>'
        '<w:spacing w:lineRule="auto" w:line="360" w:before="0" w:after="120"/><w:jc w:val="both"/><w:rPr/></w:pPr>'
        + RUN.format(b="false", i="false", t=esc(re.sub(r"\s+", " ", t.strip())))
        + "</w:p>"
   )


def txt(p):
    return "".join(re.findall(r"<w:t[^>]*>([^<]*)", p))


def _parrafos():
    return list(re.finditer(r"<w:p[ >].*?</w:p>", x, flags=re.S))


def buscar(inicio, ocurrencia=0):
    hallados = [m for m in _parrafos() if txt(m.group(0)).strip().startswith(inicio)]
    if not hallados:
        raise SystemExit("no encontrado: " + inicio[:90])
    return hallados[ocurrencia]


def reemplazar(inicio, bloques, ocurrencia=0):
    global x
    m = buscar(inicio, ocurrencia)
    x = x[: m.start()] + "".join(bloques) + x[m.end():]


def insertar_tras(inicio, bloques, ocurrencia=0):
    global x
    m = buscar(inicio, ocurrencia)
    x = x[: m.end()] + "".join(bloques) + x[m.end():]


aplicados = []


def paso(nombre, fn):
    fn()
    aplicados.append(nombre)


# ============================================================ J-01 · objetivo general
GENERAL = (
    "Diseñar y evaluar un framework de contratos de datos con procedencia documental para la frontera "
    "entre las capas Bronze y Silver de una arquitectura de medallón en Databricks, que derive de la "
    "documentación de la fuente reglas de calidad capaces de relacionar varias variables, verifique la "
    "procedencia de cada una antes de admitirla y la conserve hasta el registro que desvía, de modo que "
    "pueda medirse qué clase de fallo alcanza frente a las alternativas disponibles."
)

NOTA_OBJETIVO = (
    "El objetivo general se reformuló el 2 de octubre de 2026, y conviene decir por qué. Su redacción "
    "anterior comprometía una reducción del tiempo de detección y remediación de fallos. Al cerrar el "
    "diseño experimental descarté el tiempo medio de detección y el de remediación como variables "
    "dependientes, porque medirlos exige un entorno operativo con incidentes reales y un periodo de "
    "observación que este trabajo no tiene, y porque hacerlo sobre un corpus inyectado habría producido "
    "una cifra sin significado. El planteamiento del problema conserva esos tiempos como evidencia del "
    "fenómeno, que es donde la literatura los sostiene; el objetivo mide lo que el diseño sí instrumenta: "
    "qué clase de fallo alcanza cada alternativa."
)

ESPECIFICOS = [
    "Caracterizar las formas de fallo de calidad que la documentación de la fuente permite detectar y las "
    "que no, mediante una taxonomía facetada por la procedencia de la expectativa y por el alcance de la "
    "regla, cerrada sobre el plano de ambas facetas.",
    "Diseñar el lenguaje en que esos contratos se escriben, como perfil de un estándar abierto de "
    "contratos de datos, de modo que cada regla ejecutable declare su procedencia documental, su "
    "contraste con datos reales y la decisión humana que la aceptó.",
    "Construir el artefacto que produce esos contratos y los opera sobre la frontera Bronze–Silver, con "
    "la superficie de autoría, el enrutamiento por criticidad hacia la cuarentena y la observabilidad de "
    "cada ejecución.",
    "Evaluar el artefacto frente a las alternativas disponibles mediante un experimento con inyección "
    "controlada de fallos sobre un caso de estudio de registros administrativos oficiales, con el "
    "instrumento de medida y las predicciones fijados antes de medir.",
]


# ========== J-01/J-02 · retirado: los objetivos no se reformulan ==========
# El paso sustituia el objetivo general y los cuatro especificos del anteproyecto
# por una redaccion propia, y anadia dos parrafos justificando la reformulacion.
#
# Los objetivos de un trabajo de grado son un compromiso registrado con la
# universidad, y no los cambia el autor a mitad de camino: `base.docx` ya los trae
# literales y con el mismo formato, de modo que lo correcto es no tocarlos. El
# apartado del logro, en `cierre.md`, se juzga contra ellos y declara lo que no se
# cumplio: el segundo caso de estudio que el objetivo 4 compromete, las dos lineas
# base que faltan, y la clausula de finalidad del objetivo general -la reduccion de
# los tiempos de deteccion y remediacion-, que es el para que y no una variable
# que este trabajo mida.


# ================================================== A-04/P-03 · el compilador retirado
# ========== A-04 · retirado: la desviacion va en las limitaciones ==========
# El paso insertaba un parrafo de prosa justo detras del objetivo especifico 4
# para explicar que el compilador propio salio del alcance. Dos cosas estaban mal.
# El anclaje: apuntaba al objetivo reformulado, que ya no existe. Y el sitio: un
# parrafo de prosa entre los objetivos rompe el formato uniforme que la lista
# tiene que tener, y la desviacion no es de los objetivos -ninguno de los cuatro
# registrados compromete ese compilador- sino del plan de trabajo. Vive ahora en
# el apartado de limitaciones de `cierre.md`, que es donde se declara lo que se
# aparto del plan.


# ======================================================= D-06 · ODCS vigente es la 3.2
def odcs():
    global x
    antes = x
    x = x.replace(
        "cuya versión vigente corresponde a la 3.1.0",
        "cuya versión vigente a la fecha de este informe es la 3.2.0, que añade un bloque de contexto "
        "orientado a su consumo por modelos de lenguaje. Este trabajo fija la 3.1.0 por compatibilidad "
        "con el generador nativo que compila el contrato, y la elección queda registrada como tal",
   )
    if x == antes:
        raise SystemExit("no encontrado: la version de ODCS")


paso("D-06 version vigente de ODCS", odcs)
# =================================== A-02/P-01 · el principio que salio de un error propio
PRINCIPIOS = (
    "Cuatro de los cinco principios de este diseño se siguen del estado del arte. El segundo no: salió de "
    "un error propio. Al construir la taxonomía escribí la instancia B8 (los hijos nacidos vivos no pueden "
    "superar el número de embarazos),  la fundamenté con el localizador del instrumento, pasó la compuerta "
    "de procedencia y era falsa: el censo sobre la muestra la contradijo en 615 registros oficiales, en su "
    "mayoría partos múltiples y embarazos múltiples anteriores que el certificado no registra. Semanas más "
    "tarde la candidata K15, leyendo literalmente la misma documentación, resultó contradicha en el 96,4 % "
    "de la muestra. De esos dos episodios sale el principio que gobierna el artefacto entero (la "
    "documentación propone y los datos refutan)  y, con él, la decisión de que el censo no fuera un informe "
    "sino una compuerta. Los otros cuatro principios, la anticipación, la procedencia obligatoria, la "
    "delegación de la ejecución y el gobierno humano, son derivaciones del marco; este es el único que la "
    "literatura no me dio."
)


def principios():
    insertar_tras("El diseño obedece a cinco principios", [cuerpo(PRINCIPIOS)])


paso("A-02/P-01 el principio que salio de un error", principios)


# ========================================= A-02/P-02 · tres caminos para el lenguaje
LENGUAJE = (
    "La decisión de que el lenguaje fuera un estándar abierto más un perfil, y no un dialecto propio, "
    "tuvo tres caminos sobre la mesa. Un lenguaje propio en YAML daba libertad total de diseño, pero "
    "obligaba a escribir el compilador que ya había retirado del alcance y dejaba el contrato fuera de "
    "un ecosistema con herramientas. Declarar la procedencia en campos nuevos de primer nivel dentro de "
    "la regla era el camino más legible, y lo cerró el propio estándar: su esquema rechaza campos "
    "desconocidos, de modo que habría sido una bifurcación de hecho. Guardar la procedencia en un archivo "
    "aparte, enlazado al contrato, resolvía el problema técnico y contradecía la tesis de este trabajo, "
    "que es justamente que la regla y su justificación no deben separarse. Lo que queda es un perfil que "
    "no añade un solo campo al estándar."
)


def lenguaje():
    insertar_tras("El contrato es un documento ODCS", [cuerpo(LENGUAJE)])


paso("A-02/P-02 las tres alternativas del lenguaje", lenguaje)


# ============================== A-11/P-12 · el ciclo de vida es diseno, no resultado
CICLO = (
    "De los seis pasos de este ciclo, cuatro están implementados y verificados en integración continua: "
    "la propuesta, el censo, la revisión y la publicación versionada. El quinto, la operación de la "
    "versión publicada en cada carga, está implementado y probado sobre Spark y DQX reales, pero no "
    "contra Unity Catalog. El sexto, la realimentación desde la cuarentena y las métricas hacia nuevas "
    "propuestas, está diseñado y no construido: las vistas del tablero existen para responder si una "
    "versión nueva detectó más o solo molestó más, y esa pregunta todavía no se ha respondido. El ciclo "
    "se presenta aquí como diseño, no como resultado."
)


def ciclo():
    insertar_tras("El contrato evoluciona en un ciclo", [cuerpo(CICLO)])


paso("A-11/P-12 el ciclo como diseno", ciclo)


# ============================== A-10/P-13 · lo que dejaron las rondas de revision
REVISIONES = (
    "Ese inventario pasó por tres rondas de revisión crítica, y conviene decir qué dejaron. En la primera, "
    "dos revisores con encargos separados (plataforma y metodología)  encontraron trece hallazgos "
    "bloqueantes o mayores en la capa de operación, que cerré con dieciséis pruebas nuevas. El revisor de "
    "plataforma sostuvo que esa capa nunca había corrido contra Unity Catalog y tenía razón: cinco de los "
    "defectos eran precisamente los que una corrida local no podía encontrar, entre ellos que la capa "
    "Silver se escribía con sobrescritura (la segunda carga borraba la primera)  y que una conversión de "
    "tipo sin su variante tolerante aborta la carga completa bajo el modo estricto de Spark 4. La segunda "
    "ronda, encargada de verificar esas correcciones y no de volver a revisar el trabajo, dejó nueve "
    "cerradas, seis parciales y una sin cerrar, y encontró seis defectos nuevos introducidos por las "
    "propias correcciones: el más grave es que la fusión idempotente añadida para no duplicar llevaba en "
    "su condición un identificador derivado del reloj, de modo que no emparejaba nunca y se comportaba "
    "exactamente como la escritura aditiva que venía a corregir. La tercera sumó la lectura de un jurado "
    "académico, la de un profesional de calidad de datos al día con el estado de la plataforma y la de un "
    "revisor de autoría del texto."
)

LIMITE_OPERACION = (
    "De esas rondas sale además una observación de método que acepto sin reservas y que fija el límite de "
    "este apartado: mientras no exista una corrida del cuaderno contra el espacio de trabajo con su "
    "resultado publicado, ninguna afirmación sobre la capa de operación debe presentarse como verificada "
    "contra Unity Catalog, y en este documento no se presenta así."
)


def revisiones():
    insertar_tras("A la fecha de esta versión del informe", [cuerpo(REVISIONES), cuerpo(LIMITE_OPERACION)])


paso("A-10/P-13 lo que dejaron las rondas", revisiones)


# ================================================= A-07/P-05 · la justificacion medida
JUSTIFICACION = (
    "Elegí este problema porque lo encontré midiéndolo. Ejecuté el perfilador automático de DQX sobre una "
    "muestra de 50.001 registros de los microdatos de Estadísticas Vitales de 2023 y produjo noventa y una "
    "reglas, todas sobre una sola columna, ninguna capaz de expresar una relación entre campos; además "
    "incorporó como admisibles varios de los valores erróneos presentes en los datos perfilados, porque "
    "induce la restricción de lo observado y no de lo declarado. Ese resultado negativo, obtenido sobre "
    "registros oficiales y no sobre un ejemplo construido, es la justificación de este trabajo, y delimita "
    "su aporte en la especificación y no en la ejecución. Lo que el trabajo no puede prometer, y por tanto "
    "no promete aquí, es una reducción del tiempo de los equipos técnicos: el diseño experimental no "
    "instrumenta el esfuerzo de especificación ni el tiempo de remediación, y así se declara en el "
    "capítulo de limitaciones."
)


def justificacion():
    insertar_tras("La realización del presente proyecto encuentra", [cuerpo(JUSTIFICACION)])


paso("A-07/P-05 la justificacion medida", justificacion)


# ============================== A-08/P-06 · las decisiones variable por variable
SATURACION = (
    "Esas veinticinco candidatas no salieron de una lectura general: recorrí variable por variable las "
    "veintiuna del fichero que la primera versión de la taxonomía no había examinado, y dejé escrita una "
    "decisión por cada una. Tres no entraron, y los motivos son distintos: una la descarté porque la "
    "muestra la contradecía en el 96,4 %, y dos esperan el catálogo oficial de la División "
    "Político-Administrativa. Hubo además una decisión que no es técnica y que conviene declarar: la "
    "variable de pertenencia étnica del nacido vivo admite formalmente reglas de dominio, y resolví no "
    "construir ninguna sobre ella, porque no identifiqué una expectativa de calidad que justifique someter "
    "ese campo a una regla de aceptación. Cuatro variables más están documentadas solo por su código de "
    "ausencia: el instrumento no declara su rango válido, y de esa omisión del documento salió la lección "
    "de que interpretar las categorías enumeradas como el dominio completo produce reglas falsas."
)


def saturacion():
    insertar_tras("La taxonomía se amplió durante la preparación del experimento", [cuerpo(SATURACION)])


paso("A-08/P-06 decisiones variable por variable", saturacion)


# ============================== A-09/P-07 · el arnes no nacio con la separacion
ARNES = (
    "El arnés no nació con esta separación. En su primera versión tenía una sola noción, el tipo de error, "
    "que mezclaba el mecanismo con que se corrompe un dato y la expectativa que la corrupción viola. Al "
    "formalizar la taxonomía detecté que el inyector validaba sus identificadores de estrategia contra el "
    "registro de este caso de estudio, lo que ataba un mecanismo agnóstico a un único dominio; corté el "
    "acoplamiento y dejé un puente que seguía resolviendo nombres contra un registro global por defecto, "
    "es decir, que contradecía el diseño que venía a proteger. La decisión de arquitectura correspondiente "
    "lo retira, y una prueba impide que reaparezca. De la separación resultante se siguió además un "
    "hallazgo que no estaba previsto: ninguna de las diez estrategias anulaba un valor, de modo que la "
    "instancia de control de valor ausente era inalcanzable y el control no controlaba nada. Añadí la "
    "estrategia de anulación, y al implementarla descubrí que la línea de órdenes escribía el corpus con "
    "una conversión a texto que convertía el nulo inyectado en una cadena."
)


def arnes():
    insertar_tras("La verdad-terreno se construye mediante", [cuerpo(ARNES)])


paso("A-09/P-07 el arnes y su acoplamiento", arnes)


# ============================== A-03/J-04/P-11 · los controles, antes de las cifras
CONTROLES = (
    "Antes de interpretar las cifras hay que reportar los controles. El diseño experimental fija que las "
    "instancias A1 a A4 verifican que la herramienta opera, y que una herramienta que no detecte siquiera "
    "esos fallos no permite atribuir su desempeño posterior a la procedencia de la expectativa. El "
    "perfilador de DQX y la generación asistida por estadísticas cubrieron A1 y A2 y no A3 ni A4; el "
    "contrato estructural y el contrato de dcgov cubrieron A1, A2 y A3; el modelo sin el proceso cubrió A2 "
    "y A3 y no A1, el nulo en campo obligatorio, lo que condiciona su lectura; y ninguna línea cubrió A4. "
    "Por la regla que este mismo trabajo escribió, el control no pasó completo en ninguna línea, y las "
    "cifras deben leerse con esa reserva. En el caso de A4 la causa está documentada y es del dominio y "
    "no de la herramienta: la fuente no mide entidades repetidas, porque los duplicados exactos presentes "
    "en la muestra tienen un promedio de 24,7 campos sin información frente a 3,6 en el conjunto, de modo "
    "que en microdatos categóricos sin identificador la coincidencia exacta de dos registros no prueba la "
    "repetición de una entidad. A3 requiere rediseño: se inyecta con una estrategia de valor fuera de "
    "dominio sobre un corpus normalizado a texto, de modo que no hay tipo que violar, y las tres líneas "
    "que la cubren lo hacen con una regla de dominio y no de tipo."
)


def controles():
    insertar_tras("La primera medición sobre el caso de EEVV", [cuerpo(CONTROLES)])


paso("A-03/J-04 los controles A1-A4 reportados", controles)


# ============== D-01/D-03/D-05/J-06 · posicionar el aporte frente a lo que ya existe
POSICION_INTRO = (
    "Conviene cerrar el estado del arte situando el aporte frente a lo que la plataforma objetivo y la "
    "literatura ya ofrecen, porque buena parte de lo que este trabajo construye tiene hoy competidores "
    "directos y el aporte solo se sostiene si se enuncia en lo que queda fuera de ellos."
)

POSICION = [
    "Los pipelines declarativos de Databricks ofrecen expectativas sobre los datos que, al incumplirse, "
    "pueden descartar el registro o detener la actualización, con sus métricas publicadas en el registro "
    "de eventos del pipeline; desde comienzos de 2026 esas expectativas pueden además gobernarse en "
    "tablas del propio catálogo. Resuelven la ejecución y la cuarentena simple, y no la especificación: "
    "la expectativa se escribe como una condición booleana sin metadatos, de modo que no puede declarar "
    "de dónde sale ni llevar esa procedencia a la fila que desvía. Este trabajo complementa ese mecanismo "
    "y no compite con él.",
    "El monitoreo de calidad del catálogo detecta anomalías de frescura y de completitud a nivel de "
    "esquema y perfila las tablas sin que nadie escriba una regla, y una versión agéntica en vista previa "
    "amplía esa detección con patrones históricos y estacionalidad. Es la respuesta de la plataforma al "
    "problema de la fragmentación de la observabilidad, y obliga a precisar la motivación de este "
    "trabajo: lo que ese monitoreo no puede ver, por construcción, es que un parto por cesárea atendido "
    "por una partera en un domicilio sea imposible, porque no es una anomalía estadística sino una "
    "combinación que el instrumento excluye.",
    "Sobre la propia biblioteca de calidad existen ya dos superficies de autoría: una aplicación de "
    "espacio de trabajo con generación de reglas asistida, revisión con separación entre quien redacta y "
    "quien aprueba, y roles diferenciados; y una implementación de referencia que va de una descripción "
    "en lenguaje natural a una regla, la prueba contra datos en vivo antes de desplegarla y la somete a "
    "revisión humana. Esa prueba previa es, en lo esencial, el censo de este trabajo. El recorrido "
    "propuesta, contraste y revisión no es, por tanto, la contribución: es convergencia, y así se "
    "reporta.",
    "La generación de reglas de calidad con modelos de lenguaje sobre datos tabulares es un frente activo. "
    "Los trabajos recientes derivan reglas de perfiles de columna, de descripciones del dominio o de "
    "fuentes externas recuperadas, y las filtran contra los datos antes de aceptarlas; su desempeño en "
    "restricciones de una sola columna es bueno y en contradicciones entre columnas es el más bajo que "
    "reportan. Ninguno de ellos deriva la regla del documento del instrumento que produjo el dato, ni "
    "verifica que la cita que la sustenta exista en ese documento.",
    "Fuera de la plataforma, la edición estadística de datos lleva medio siglo resolviendo un problema "
    "emparentado. El método de Fellegi y Holt, de 1976, y los manuales de validación de la estadística "
    "pública europea organizan las reglas de edición por su alcance de una manera notablemente cercana a "
    "la faceta de alcance de esta taxonomía, y disponen de herramientas que detectan reglas infactibles, "
    "redundantes o contradictorias. Ese cuerpo de trabajo antecede a este en la idea de derivar reglas "
    "multicampo de la documentación de un instrumento, y conviene reconocerlo: lo que aquí se añade no es "
    "esa idea, sino su realización como contrato ejecutable sobre una arquitectura de medallón, con la "
    "procedencia verificada y conservada hasta el registro desviado.",
]

CONTRIBUCION = (
    "Enunciada en los términos que sobreviven a lo anterior, la contribución de este trabajo es un perfil "
    "de un estándar abierto de contratos de datos que obliga a cada regla a declarar el localizador del "
    "documento del productor que la sustenta, junto con un proceso que verifica ese localizador contra el "
    "documento, somete la regla al contraste con el corpus limpio antes de admitirla y propaga la cita, "
    "sin pérdida, hasta la fila desviada a cuarentena. La generación de reglas con modelos de lenguaje y "
    "su filtrado contra los datos ya existen; lo que no existe es la procedencia verificable y trazable de "
    "extremo a extremo como requisito del contrato, ni una taxonomía facetada que prediga qué clase de "
    "fallo queda fuera del alcance de cada origen de especificación."
)


def posicion():
    insertar_tras(
        "Sobre ese diagnóstico se erige una tradición de validación automatizada",
        [cuerpo(POSICION_INTRO)] + [cuerpo(p) for p in POSICION] + [cuerpo(CONTRIBUCION)],
   )


paso("D-01/D-03/D-05/J-06 posicionamiento frente al estado de la practica", posicion)


# ======================================= J-07 · que significa aqui observabilidad activa
OBSERVABILIDAD = (
    "Conviene acotar qué significa aquí observabilidad activa, porque el término admite una lectura más "
    "amplia que la que este trabajo sostiene. Los métodos de detección de derivas que el marco conceptual "
    "expone (las pruebas de distancia entre distribuciones y los índices de estabilidad)  no se "
    "implementan ni se miden en este trabajo: se exponen porque delimitan lo que la observabilidad "
    "estadística puede ver, que es precisamente lo complementario de lo que el artefacto detecta. Lo que "
    "el artefacto observa es el comportamiento del contrato sobre cada carga: la tasa de cuarentena por "
    "fuente y por versión del contrato, el incumplimiento por regla con su localizador documental, la "
    "cola de remediación pendiente y el efecto de cambiar la versión del contrato. La detección de "
    "derivas de distribución, de frescura y de volumen queda fuera del alcance, y la plataforma objetivo "
    "la ofrece de forma nativa."
)


def observabilidad():
    insertar_tras("El contrato evoluciona en un ciclo", [cuerpo(OBSERVABILIDAD)])


paso("J-07 alcance de la observabilidad activa", observabilidad)


# =========================================== J-09 · los pendientes que el preregistro cerro
CIERRES = {
    "[PENDIENTE — confirmar la muestra frente al archivo completo.]": (
        "La muestra se confirmó contra el archivo completo durante la preparación, y su huella criptográfica "
        "queda registrada junto al corpus."
   ),
    "[PENDIENTE — catálogo DIVIPOLA.]": (
        "Mientras el catálogo oficial de la División Político-Administrativa no esté disponible, esas "
        "instancias quedan fuera del experimento y así se reporta."
   ),
    "[PENDIENTE — umbral definitivo; valor provisional: 1 %.]": (
        "El umbral de retorno a revisión se fija en el 1 % de los registros evaluables, y la cifra no es "
        "convencional: con ese valor la versión original de la instancia B8, que es falsa, dispara con su "
        "1,24 %, y la reformulada, que es correcta, no lo hace con su 0,18 %. Se descartó un umbral de cero "
        "violaciones nativas porque habría rechazado reglas correctas: los datos oficiales contienen errores "
        "reales, y las violaciones que subsisten en la regla reformulada son registros que contradicen al "
        "propio instrumento."
   ),
    "[PENDIENTE — modelo de lenguaje y versión, a fijar en la sesión 10.]": (
        "El modelo es el mismo para la segunda, la cuarta y la quinta línea, con temperatura cero, de modo "
        "que ninguna diferencia entre ellas pueda atribuirse al modelo; queda fijado en el preregistro."
   ),
    "[PENDIENTE — número de réplicas y umbrales preregistrados.]": (
        "Cada línea se mide con tres réplicas de semillas distintas y se reporta la mediana y el rango. "
        "Estos valores quedaron fijados en el preregistro antes de medir, y su modificación posterior exige "
        "una enmienda fechada en ese documento."
   ),
    "[PENDIENTE — protocolo de esfuerzo.]": (
        "El esfuerzo de especificación no se instrumenta en este trabajo y se declara como limitación: "
        "medirlo exige un protocolo cronometrado con personas ajenas al proyecto, que queda como trabajo "
        "futuro."
   ),
}


def pendientes():
    global x
    cerrados = 0
    for marca, texto in CIERRES.items():
        if marca in x:
            x = x.replace(marca, texto)
            cerrados += 1
    if cerrados < 4:
        raise SystemExit(f"solo se cerraron {cerrados} pendientes; revisar las marcas")


paso("J-09 pendientes cerrados con el preregistro", pendientes)


# ================================== J-10 · el preregistro, anexado y por tanto verificable
ANEXO_INTRO = (
    "El documento invoca el preregistro como garantía de que las predicciones se fijaron antes de medir. "
    "Esa garantía no vale si el lector no puede comprobarla, de modo que el preregistro se reproduce aquí "
    "íntegro. Su versión viva, con la fecha y la huella de cada enmienda, está en el repositorio del "
    "trabajo bajo «docs/preregistro.md»."
)


def _filas_de_tabla(bloque: str) -> list[str]:
    """Una tabla de markdown, como una frase por fila.

    EL DEFECTO QUE CIERRA. La version anterior hacia `continue` sobre toda linea
    que empezara por `|`, de modo que **las tablas del preregistro se caian en
    silencio**. El documento entregado decia «el preregistro se reproduce aqui
    integro» y entregaba el apartado 4 sin ninguna de las predicciones P1 a P5 y
    el apartado 6 como un encabezado vacio: justo las dos piezas que sostienen
    la garantia de que nada se decidio despues de medir.

    Un `.docx` admite tablas de verdad, pero el armado de este documento compone
    parrafos y no celdas. Una frase por fila, con el encabezado delante de cada
    valor, conserva la informacion entera y se lee: que es lo que el anexo tiene
    que hacer.
    """
    filas = [l.strip() for l in bloque.splitlines() if l.strip().startswith("|")]
    if len(filas) < 2:
        return []
    celdas = [[c.strip() for c in f.strip("|").split("|")] for f in filas]
    encabezado = celdas[0]
    cuerpo_tabla = [c for c in celdas[1:] if not set("".join(c)) <= set("-: ")]
    salida = []
    for fila in cuerpo_tabla:
        partes = []
        for i, valor in enumerate(fila):
            valor = re.sub(r"\*\*(.+?)\*\*", r"\1", valor)
            valor = re.sub(r"[`*]", "", valor).strip()
            if not valor:
                continue
            titulo = encabezado[i] if i < len(encabezado) else ""
            titulo = re.sub(r"[`*]", "", titulo).strip()
            # La primera celda es el identificador y se enuncia sola; las demas
            # llevan delante que columna eran, porque fuera de la rejilla el
            # lector no puede saberlo.
            partes.append(valor if i == 0 else (f"{titulo}: {valor}" if titulo else valor))
        if partes:
            salida.append(" · ".join(partes))
    return salida


def anexos():
    md = pathlib.Path("/home/claude/dcgov/docs/preregistro.md").read_text(encoding="utf8")
    piezas = [cuerpo(ANEXO_INTRO)]
    for bruto in md.split("\n\n"):
        if bruto.strip().startswith("|"):
            for fila in _filas_de_tabla(bruto):
                piezas.append(lista(fila))
            continue
        # Una lista de viñetas: un item por parrafo. Aplanarla con un espacio
        # dejaba « - » en mitad de la prosa, que es el guion con espacios que el
        # documento prohibe como parentesis.
        if bruto.strip().startswith("- "):
            item = []
            for l in bruto.strip().splitlines():
                if l.startswith("- ") and item:
                    piezas.append(lista(re.sub(r"[`*]", "", " ".join(item))))
                    item = []
                item.append(l[2:].strip() if l.startswith("- ") else l.strip())
            if item:
                piezas.append(lista(re.sub(r"[`*]", "", " ".join(item))))
            continue
        linea = re.sub(r"\s+", " ", bruto.strip())
        if not linea or linea.startswith("---"):
            continue
        linea = re.sub(r"\*\*(.+?)\*\*", r"\1", linea)
        # un enlace de markdown se queda con su texto: el destino es una ruta del
        # repositorio que en el documento impreso no lleva a ninguna parte
        linea = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", linea)
        linea = re.sub(r"[`*]", "", linea)
        if linea.startswith("#"):
            piezas.append(cuerpo(linea.lstrip("# ").strip(), negrita=True, sangria=False))
        elif linea.startswith("- "):
            piezas.append(lista(linea[2:]))
        else:
            piezas.append(cuerpo(linea))
    reemplazar("[PENDIENTE — Anexos", [cuerpo("ANEXO A · PREREGISTRO DEL EXPERIMENTO", negrita=True, sangria=False)] + piezas)


paso("J-10 preregistro anexado", anexos)


D.write_text(x, encoding="utf8")
print("ronda 3 · cuerpo:", " · ".join(aplicados))
