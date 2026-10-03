"""Las correcciones de la ronda 4 sobre el cuerpo del informe.

La ronda 4 fue de verificacion: los tres revisores comprobaron lo que la ronda 3
decia haber corregido. Nueve hallazgos quedaron cerrados, siete parciales, y
aparecieron ocho defectos nuevos introducidos por las propias correcciones. Los
tres revisores coincidieron, por separado, en el peor de ellos: la seccion nueva
del estado del arte nombraba a cuatro competidores y no citaba ninguno.

Lo que este guion corrige, y por que:

- Las citas de la seccion de posicionamiento. Un estado del arte que nombra a sus
  competidores sin citarlos esta peor que uno que los omite: antes era una
  omision, despues eran afirmaciones impugnables una por una.
- La seccion se reescribe ademas con agente -es el autor quien verifico que parte
  de lo construido ya existia- y se corrigen tres imprecisiones sobre el
  competidor mas cercano que un profesional desmontaria.
- La causa del planteamiento que el propio estado del arte refutaba treinta
  paginas despues.
- Las reescrituras de la ronda 3 se habian insertado detras del parrafo original
  en vez de sustituirlo, de modo que dos apartados decian lo mismo dos veces en
  dos voces distintas.
- La razon declarada de que L4 y L5 no esten medidas era falsa.
- Una limitacion que declaraba no reportado algo que el capitulo anterior ya
  reporta.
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


def txt(p):
    return "".join(re.findall(r"<w:t[^>]*>([^<]*)", p))


def buscar(inicio, ocurrencia=0):
    hallados = [m for m in re.finditer(r"<w:p[ >].*?</w:p>", x, flags=re.S) if txt(m.group(0)).strip().startswith(inicio)]
    if not hallados:
        raise SystemExit("no encontrado: " + inicio[:90])
    return hallados[ocurrencia]


def reemplazar(inicio, bloques, ocurrencia=0):
    global x
    m = buscar(inicio, ocurrencia)
    x = x[: m.start()] + "".join(bloques) + x[m.end():]


def insertar_despues(inicio, bloques, ocurrencia=0):
    """Pone los bloques detras del parrafo, sin tocarlo.

    Hace falta cuando el parrafo de referencia es un encabezado: un encabezado no
    es solo texto en negrita, lleva su nivel, su numeracion de capitulo y su
    marcador, y sustituirlo por un parrafo normal se lleva las tres cosas por
    delante sin que nada falle.
    """
    global x
    m = buscar(inicio, ocurrencia)
    x = x[: m.end()] + "".join(bloques) + x[m.end():]


def sustituir_texto(viejo, nuevo):
    global x
    if viejo not in x:
        raise SystemExit("no encontrado (texto): " + viejo[:80])
    x = x.replace(viejo, nuevo)


hechos = []


def paso(nombre, fn):
    fn()
    hechos.append(nombre)


# ========== R4-03 · el posicionamiento, con agente y con citas ==========
POSICION = [
    "Al preparar esta versión verifiqué qué parte de lo que había construido existía ya, y la respuesta "
    "reduce el aporte y lo precisa. La expongo aquí porque es lo primero que un lector del oficio va a "
    "preguntar, y porque la contribución solo se sostiene enunciada en lo que queda fuera de estos cuatro "
    "frentes.",
    "Los pipelines declarativos de Databricks ofrecen expectativas sobre los datos que, al incumplirse, "
    "descartan el registro o detienen la actualización, y cuyo comportamiento por omisión es dejar pasar "
    "la fila y registrar la métrica; desde comienzos de 2026 esas expectativas pueden además gobernarse "
    "en tablas del propio catálogo (Databricks, 2026a). Resuelven la ejecución, y no enrutan: desviar la "
    "fila conservando el esquema de su fuente es un patrón que el ingeniero escribe aparte. Tampoco "
    "resuelven la especificación, porque la expectativa se expresa como una condición booleana sin "
    "metadatos y no puede declarar de dónde sale ni llevar esa procedencia a la fila que desvía. Este "
    "trabajo complementa ese mecanismo y no compite con él.",
    "El monitoreo de calidad del catálogo detecta anomalías de frescura y de completitud a nivel de "
    "esquema y perfila las tablas sin que nadie escriba una regla, y una versión agéntica en vista previa "
    "amplía esa detección con patrones históricos y estacionalidad (Databricks, 2026b). Es la respuesta "
    "de la plataforma a la dispersión de las métricas operativas, y obliga a precisar la motivación de "
    "este trabajo: lo que ese monitoreo no puede ver, por construcción, es que un parto por cesárea "
    "atendido por una partera en un domicilio sea imposible, porque no es una anomalía estadística sino "
    "una combinación que el instrumento excluye.",
    "Sobre la propia biblioteca de calidad existen ya dos superficies de autoría. Una es una aplicación "
    "de espacio de trabajo, marcada como experimental, con generación de reglas asistida, revisión con "
    "separación entre quien redacta y quien aprueba, y roles diferenciados (Databricks Labs, 2026). La "
    "otra es una implementación de referencia que va de una descripción en lenguaje natural a una regla, "
    "la prueba contra datos en vivo antes de desplegarla y la somete a revisión humana (Databricks, "
    "2026c). Esa prueba previa es, en lo esencial, el censo de este trabajo. El recorrido propuesta, "
    "contraste y revisión no es, por tanto, la contribución: es convergencia, y así se reporta.",
    "La generación de reglas de calidad con modelos de lenguaje sobre datos tabulares es un frente "
    "activo, y el trabajo más próximo mide exactamente la frontera en que este se sitúa. Glock et al. "
    "(2026) derivan reglas de perfiles de columna y de una descripción del dominio, y las filtran contra "
    "los datos antes de aceptarlas; su desempeño es bueno en restricciones de una sola columna y, en su "
    "propia evaluación desagregada por clase de regla, las contradicciones entre columnas son su "
    "debilidad declarada, con una medida F1 cercana a 0,4. Akella et al. (2025), arbitrado, recorre un "
    "camino emparentado desde requisitos en lenguaje natural y recuperación sobre fuentes externas. "
    "Ninguno de los dos deriva la regla del documento del instrumento que produjo el dato, ni verifica "
    "que la cita que la sustenta exista en ese documento. La coincidencia de ese número con la predicción "
    "de la taxonomía merece subrayarse: el hueco que este trabajo midió en tres líneas base sin "
    "documentación es el mismo que el estado del arte reporta como su propio techo.",
    "Fuera de la plataforma, la edición estadística de datos lleva medio siglo resolviendo un problema "
    "emparentado. El método de Fellegi y Holt (1976) y los manuales de validación de la estadística "
    "pública europea (Van der Loo y De Jonge, 2021; Zio et al., 2015) organizan las reglas de edición por "
    "su alcance de una manera notablemente cercana a la faceta de alcance de esta taxonomía, y disponen "
    "de herramientas que detectan reglas infactibles, redundantes o contradictorias. Ese cuerpo de "
    "trabajo antecede a este en la idea de derivar reglas multicampo de la documentación de un "
    "instrumento, y hay que reconocerlo sin matices: la faceta de alcance de esta taxonomía es "
    "convergente con esa tradición y no original frente a ella.",
]

CONTRIBUCION = (
    "Enunciada en los términos que sobreviven a lo anterior, la contribución de este trabajo es un perfil "
    "de un estándar abierto de contratos de datos que obliga a cada regla a declarar el localizador del "
    "documento del productor que la sustenta, junto con un proceso que verifica ese localizador contra el "
    "documento, somete la regla al contraste con el corpus limpio antes de admitirla y propaga la cita, "
    "sin pérdida, hasta la fila desviada a cuarentena. Lo nuevo no es la faceta de alcance, que la "
    "edición estadística ya organizaba, ni el recorrido de propuesta y contraste, que las superficies de "
    "autoría ya implementan: es la faceta de procedencia cruzada con la de alcance, que convierte a la "
    "taxonomía en un instrumento falsable sobre de dónde tiene que salir cada regla, y es la procedencia "
    "verificable y trazable de extremo a extremo como requisito del contrato."
)

REFERENCIAS = [
    "Akella, A., Kaul, A., Narayanam, K. y Mehta, S. (2025). Quality Assessment of Tabular Data using "
    "Large Language Models and Code Generation. En Proceedings of the 2025 Conference on Empirical "
    "Methods in Natural Language Processing: Industry Track. Association for Computational Linguistics.",
    "Databricks. (2026a). Manage data quality with pipeline expectations. Documentación de Lakeflow "
    "Declarative Pipelines. https://docs.databricks.com/aws/en/ldp/expectations",
    "Databricks. (2026b). Data quality monitoring in Unity Catalog. "
    "https://docs.databricks.com/aws/en/data-governance/unity-catalog/data-quality-monitoring/",
    "Databricks. (2026c). Building an agent-native data quality manager with DQX. Databricks Technical "
    "Blog. https://community.databricks.com/t5/technical-blog/"
    "partner-blog-building-an-agent-native-data-quality-manager-with/ba-p/142935",
    "Databricks Labs. (2026d). DQX Studio. Documentación de DQX. "
    "https://databrickslabs.github.io/dqx/docs/guide/dqx_studio/",
    "Fellegi, I. P. y Holt, D. (1976). A Systematic Approach to Automatic Edit and Imputation. Journal of "
    "the American Statistical Association, 71(353), 17–35.",
    "Glock, A.-C., Hütter, T., Fürnkranz, J., Wöß, W., Dominka-Kiss, C. y Ehrlinger, L. (2026). Data "
    "Quality Rule Generation with LLMs. arXiv:2609.06053. https://arxiv.org/abs/2609.06053",
    "Van der Loo, M. y De Jonge, E. (2021). Data Validation Infrastructure for R. Journal of Statistical "
    "Software, 97(10), 1–31.",
    "Di Zio, M., Fursova, N., Gelsema, T., Gießing, S., Guarnera, U., Petrauskienė, J., Quensel-von "
    "Kalben, L., Scanu, M., ten Bosch, K. O., van der Loo, M. y Walsdorfer, K. (2015). Methodology for "
    "data validation. ESSnet ValiDat Foundation.",
]


def posicion():
    # Primero se retiran los parrafos de la ronda 3 y despues se insertan los
    # nuevos: al reves, los nuevos quedan antes en el documento y el borrado por
    # prefijo se lleva el nuevo en vez del viejo.
    for viejo in [
        "Los pipelines declarativos de Databricks ofrecen expectativas sobre los datos que, al incumplirse, "
        "pueden descartar",
        "El monitoreo de calidad del catálogo detecta anomalías de frescura",
        "Sobre la propia biblioteca de calidad existen ya dos superficies de autoría: una aplicación",
        "La generación de reglas de calidad con modelos de lenguaje sobre datos tabulares es un frente activo. Los",
        "Fuera de la plataforma, la edición estadística de datos lleva medio siglo",
    ]:
        reemplazar(viejo, [])
    reemplazar("Conviene cerrar el estado del arte situando el aporte", [cuerpo(p) for p in POSICION])
    reemplazar("Enunciada en los términos que sobreviven a lo anterior", [cuerpo(CONTRIBUCION)])
    # las referencias nuevas, en orden alfabetico dentro de la lista existente
    # Las entradas nuevas van DETRAS del encabezado, y el encabezado se queda como
    # esta. Sustituirlo por un parrafo en negrita -que es lo que esta linea hacia-
    # le quitaba su nivel de titulo, y con el su numero de capitulo y su marcador:
    # el cuerpo pasaba de REFERENCIAS a ANEXOS numerando 9 y 10 mientras la tabla
    # de contenido seguia diciendo 10 y 11, y la entrada de REFERENCIAS apuntaba a
    # la pagina de los anexos. Lo encontro la ronda 7, al medir las paginas.
    insertar_despues("REFERENCIAS", [cuerpo(r, sangria=False) for r in REFERENCIAS])


paso("R4-03 posicionamiento con agente y con citas", posicion)


# ========== R4-01 · la causa que el propio estado del arte refutaba ==========
def causa():
    sustituir_texto(
        "Observabilidad fragmentada: las métricas operativas (freshness, volumen, drift, costo) viven en "
        "herramientas separadas",
        "Especificación y vigilancia en planos separados: la plataforma integró en el catálogo la "
        "vigilancia no supervisada de frescura, volumen y deriva, pero no el acuerdo que declara qué debe "
        "cumplirse ni de dónde sale esa exigencia, de modo que las métricas operativas siguen viviendo "
        "aparte",
   )


paso("R4-01 la causa de observabilidad, reformulada", causa)


# ========== R4-02 · la frase de ODCS que no cerraba ==========
ODCS_PARRAFO = (
    "La quinta y más próxima línea de trabajo aborda directamente los contratos de datos, objeto que se "
    "sitúa en la frontera del conocimiento de la disciplina. Jones (2023) publicó la primera obra de "
    "referencia sobre la materia, en la que articula los contratos como mecanismo para conducir la calidad "
    "de los datos y describe sus elementos constitutivos a partir de la experiencia profesional. En el "
    "plano de la estandarización, el Open Data Contract Standard, liberado por el proyecto Bitol de la "
    "Linux Foundation, constituye el esfuerzo más significativo por normalizar la especificación de los "
    "contratos en formato legible por máquina (Open Data Contract Standard, 2025). Su versión vigente a la "
    "fecha de este informe es la 3.2.0, que añade un bloque de contexto orientado a su consumo por modelos "
    "de lenguaje; este trabajo fija la 3.1.0 por compatibilidad con el generador nativo que compila el "
    "contrato, y la elección queda registrada como tal. Aportes académicos incipientes, como el de "
    "Wassenaar et al. (2025), comienzan a examinar los contratos de datos desde una perspectiva arbitrada, "
    "lo que evidencia el tránsito del concepto desde la literatura divulgativa hacia la investigación "
    "formal."
)


def gramatica():
    reemplazar("La quinta y más próxima línea de trabajo aborda directamente los contratos", [cuerpo(ODCS_PARRAFO)])


paso("R4-02 la frase de ODCS, rehecha", gramatica)


# ========== N-02 · una limitacion que ya no lo es ==========
def limitacion():
    reemplazar(
        "El informe no reporta que la primera línea base falló dos de los cuatro controles",
        [
            cuerpo(
                "El instrumento tiene un control que no discrimina. La instancia A3 se inyecta con una "
                "estrategia de valor fuera de dominio sobre un corpus normalizado a texto, de modo que no "
                "hay tipo que violar: el control existe y no mide lo que dice medir. La instancia A4 no es "
                "instrumentable en esta fuente, porque los duplicados exactos de la muestra se explican "
                "por ausencia masiva de información y no por repetición de una entidad. Ambos hechos se "
                "reportan en el capítulo de resultados, antes de las cifras que condicionan, y el rediseño "
                "de A3 queda para el segundo caso de estudio."
           )
        ],
   )


paso("N-02 la limitacion que el capitulo 7 ya cerro", limitacion)


# ========== J-03 · retirado ==========
# El paso sustituia «porque requieren el punto de servicio del modelo en Databricks»
# por la razon verdadera de que falten L4 y L5. Esa razon la dice ahora `cierre.md`
# en el apartado del logro de los objetivos, de modo que el paso se quedo sin texto
# que buscar y moria con «no encontrada la razon de L4/L5», arrastrando a ronda5 y a
# figuras, que corren despues sobre el mismo documento. Un reemplazo cuyo objetivo ya
# no existe no es una red de seguridad: es una construccion que no termina.
# ========== A-02 · las reescrituras sustituyen, no se suman ==========
def sin_duplicado():
    # El parrafo original abria anunciando cinco principios derivados del estado
    # del arte; la reescritura dice justo lo contrario del segundo. Se recorta el
    # anuncio y el apartado empieza por la reescritura.
    sustituir_texto(
        "El diseño obedece a cinco principios derivados del estado del arte y de la exploración empírica. "
        "El primero es la anticipación",
        "El primero de los cinco principios de este diseño es la anticipación",
   )


paso("A-02 el apartado de principios, sin decirlo dos veces", sin_duplicado)


# ========== A-07 · la justificacion que prometia lo que el diseno no mide ==========
def justificacion_limpia():
    sustituir_texto(
        "la optimización del tiempo de los equipos técnicos, que pueden orientar su labor hacia "
        "actividades de mayor valor agregado",
        "la trazabilidad de la expectativa que cada verificación comprueba, que hoy rara vez queda escrita "
        "en ninguna parte",
   )
    # El parrafo del cierre repetia el hallazgo de las 91 reglas, que ya abre el apartado.
    reemplazar("Conviene, finalmente, precisar el alcance de la contribución a la luz de las capacidades", [])


paso("A-07 la justificacion, sin la promesa que el diseno no mide", justificacion_limpia)


# ========== P-09 · por que L5 dejo de ser una linea humana ==========
L5 = [
    "L5 no fue siempre esta línea, y el motivo del cambio es parte del argumento. En su primera "
    "definición representaba reglas escritas a mano por un ingeniero experto con tiempo acotado: la línea "
    "base que cualquier lector pediría, porque es la que responde a la pregunta de si todo esto hacía "
    "falta. La redefiní como ablación el 18 de septiembre de 2026 al advertir que, en las condiciones de "
    "este trabajo, esa línea no podía existir. La única persona disponible para escribir esas reglas era "
    "el autor, y el autor es quien escribió los predicados de la taxonomía que definen la verdad-terreno "
    "contra la que se mide el contrato. Una línea humana redactada por el autor del oráculo no es una "
    "línea base: es el oráculo con otro nombre, y su cobertura mediría la memoria del redactor y no la "
    "capacidad del método. Sería además la comparación más favorable a la tesis y la menos informativa, "
    "porque su resultado estaría determinado antes de ejecutarla.",
    "Lo que se puso en su lugar es más exigente y no menos. L5 emplea el mismo modelo de lenguaje y el "
    "mismo documento del productor que L4, y comparte con ella el enunciado del problema palabra por "
    "palabra, extremo que una prueba automática verifica en cada integración; lo único que L4 añade es la "
    "exigencia de procedencia y el recorrido de la superficie de autoría. La comparación deja así de "
    "preguntar si el método vence a un humano y pregunta si el proceso aporta sobre la mera "
    "disponibilidad del documento, que es la objeción más fuerte que este trabajo puede recibir: "
    "entréguele el documento a un modelo y ya está. Si L5 iguala o supera a L4, la contribución no es el "
    "proceso sino la documentación, y el preregistro compromete a reportarlo así.",
    "La línea humana no se abandona, se aplaza con una condición explícita: si se consigue un ingeniero "
    "de datos sin conocimiento de este proyecto, entra como sexta línea con su propio preregistro, y la "
    "función que aplica la herramienta de validación manual se conserva en el código para ese día. "
    "Mientras no exista esa persona, el trabajo prefiere declarar la ausencia de la línea humana entre "
    "sus limitaciones antes que fabricar una con el único participante que no puede ser imparcial.",
]


def ablacion():
    insertar = buscar("Cada herramienta evaluada constituye un tratamiento")
    global x
    x = x[: insertar.end()] + "".join(cuerpo(p) for p in L5) + x[insertar.end():]


paso("P-09 por que L5 dejo de ser una linea humana", ablacion)


# ========== P-10 · los cuatro defectos del instrumento, con nombre ==========
DEFECTOS = (
    "Los nombro porque cada uno habría sesgado una cifra distinta del capítulo de resultados. El de mayor "
    "efecto comparaba el identificador de fila como texto contra su versión numérica, de modo que 40 de "
    "los 900 casos de control quedaron sin protección, recibieron corrupciones e inflaron la tasa de "
    "falsos positivos medida sobre ese bloque. El segundo heredaba el identificador de fila en los "
    "registros que la estrategia de duplicación generaba. El tercero dejaba el identificador fuera del "
    "contrato de la tercera línea base. El cuarto calculaba la tasa de falsos positivos dividiendo celdas "
    "entre filas, lo que la hacía incomparable con la tasa del bloque de control. Cada corrección cuenta "
    "con una prueba de regresión que falla sin ella."
)


def defectos():
    insertar = buscar("La principal amenaza a la validez interna es la circularidad")
    global x
    x = x[: insertar.end()] + cuerpo(DEFECTOS) + x[insertar.end():]


paso("P-10 los cuatro defectos del instrumento, con nombre", defectos)


# ========== P-04 · la sintesis que reivindicaba lo que ADR-003 retiro ==========
def sintesis():
    sustituir_texto(
        ", al que añade la integración con los contratos, la gobernanza y la observabilidad que las "
        "herramientas consideradas de forma aislada no proporcionan",
        ". Lo que esa tradición no resuelve, y lo que este trabajo aborda, es de dónde salen las "
        "restricciones que se declaran: todas ellas admiten expresar una condición entre varias columnas, "
        "y ninguna sabe proponerla a partir del documento que define las variables",
   )


paso("P-04 la sintesis del marco, sin reivindicar lo retirado", sintesis)


# ========== J-11 · el segundo caso de estudio, que el objetivo 4 ya retiro ==========
def segundo_caso():
    global x
    antes = x
    x = x.replace(
        "con el episodio naturalista y con el segundo caso de estudio",
        "con el episodio naturalista, y la validez externa se limita en consecuencia a una sola fuente "
        "documental",
   )
    x = x.replace("a una fuente y a un segundo dominio", "a una sola fuente con instrumento publicado")
    if x == antes:
        raise SystemExit("no encontrado el segundo caso de estudio en 5.1.9")


paso("J-11 el segundo caso retirado tambien de las amenazas", segundo_caso)


# ========== A-06 · el tic de redaccion ==========
RELEVOS = [
    ("Conviene cerrar el estado del arte situando", "Cierro el estado del arte situando"),
    ("conviene reconocerlo sin matices", "hay que reconocerlo sin matices"),
    ("Conviene acotar qué significa aquí observabilidad activa", "Hace falta acotar qué significa aquí observabilidad activa"),
    ("y conviene declarar", "y dejo constancia de ella"),
    ("y conviene decir por qué", "y digo por qué"),
    ("y esa distinción conviene conservarla", "y esa distinción hay que conservarla"),
    ("y conviene decir qué dejaron", "y vale la pena decir qué dejaron"),
    ("conviene no confundirlo con ella", "no hay que confundirlo con ella"),
    ("conviene decir con precisión qué parte", "hay que decir con precisión qué parte"),
    ("conviene no dejar muda", "no hay que dejar muda"),
]


def tic():
    """Aligera el tic de «conviene» en las diez formas que lo traia el texto.

    LA COMPUERTA COMPRUEBA EL RESULTADO Y NO EL NUMERO DE OPERACIONES. Antes
    exigia cuatro relevos aplicados, y eso confunde dos cosas: que el paso no
    haga nada por estar roto, que es el defecto que hay que cazar, y que no haga
    nada porque el texto ya no traiga esas formas, que es el exito. Al reescribir
    el apartado del logro de los objetivos quedaron tres, la construccion murio
    con «solo 3 relevos aplicados» y arrastro a ronda5 y a figuras. Lo que
    importa es que ninguna de las diez formas quede en el documento, y eso es
    mas fuerte que contar: pasa con tres aplicados y falla si uno sobrevive.
    """
    global x
    for viejo, nuevo in RELEVOS:
        x = x.replace(viejo, nuevo)
    quedan = [viejo for viejo, _ in RELEVOS if viejo in x]
    if quedan:
        raise SystemExit("el relevo no cuajo en: " + "; ".join(q[:40] for q in quedan))


paso("A-06 el tic de redaccion, aligerado", tic)


# ========== N-05 · la contribucion, enunciada una sola vez ==========
def contribucion_unica():
    """El capitulo decia dos cosas incompatibles sobre su propia contribucion.

    El posicionamiento nuevo concede que el recorrido propuesta-contraste-revision
    es convergencia; el parrafo de la Discusion seguia diciendo que la
    contribucion consiste en disenar ese proceso. Cuarenta y cuatro lineas
    separaban una afirmacion de su negacion, y es la pregunta que un jurado hace
    en cuanto lee las dos.
    """
    sustituir_texto(
        "La contribución del presente trabajo consiste en diseñar ese proceso",
        "La contribución del presente trabajo no es ese proceso, que converge con "
        "lo que ya se ha publicado, sino la exigencia de procedencia verificable que lo atraviesa: "
        "materializarla",
   )


paso("N-05 la contribucion, enunciada una sola vez", contribucion_unica)


# ========== N-06 · lo que el F1 de 0,4 sostiene de verdad ==========
def f1():
    sustituir_texto(
        "La coincidencia de ese número con la predicción de la taxonomía merece subrayarse: el hueco que "
        "este trabajo midió en tres líneas base sin documentación es el mismo que el estado del arte "
        "reporta como su propio techo.",
        "Ese número merece leerse con cuidado, porque dice algo más fino que una coincidencia. Un F1 "
        "cercano a 0,4 no es cobertura cero: significa que un modelo al que se le entrega una "
        "descripción del dominio sí alcanza parcialmente las reglas entre columnas, mientras que las "
        "tres líneas base sin documentación de este trabajo no alcanzan ninguna. La diferencia entre "
        "ambos resultados no está en el mecanismo sino en lo que cada uno recibe como entrada, que es "
        "exactamente lo que la faceta de procedencia aísla; y el frente más próximo reporta su peor "
        "desempeño justo en la clase de regla que esa faceta señala como la más dependiente del "
        "documento.",
   )


paso("N-06 lo que el F1 sostiene de verdad", f1)


# ========== defecto 1 · el apartado de principios, en su orden ==========
def orden_principios():
    global x
    nuevo = buscar("Cuatro de los cinco principios de este diseño se siguen del estado del arte")
    bloque = x[nuevo.start(): nuevo.end()]
    x = x[: nuevo.start()] + x[nuevo.end():]
    viejo = buscar("El primero de los cinco principios de este diseño es la anticipación")
    x = x[: viejo.start()] + bloque + x[viejo.start():]
    sustituir_texto(
        " Los otros cuatro principios, la anticipación, la procedencia obligatoria, la delegación de la "
        "ejecución y el gobierno humano, son derivaciones del marco; este es el único que la literatura "
        "no me dio.",
        " Los otros cuatro son derivaciones del marco; este es el único que la literatura no me dio.",
   )


paso("defecto 1 el apartado de principios, en su orden", orden_principios)


# ========== defecto 2 · la validez externa, dicha una sola vez ==========
def validez():
    global x
    antes = x
    x = x.replace(
        " La validez externa se limita a una fuente estadística con documentación instrumental rica y a "
        "un segundo dominio",
        "",
   )
    x = x.replace(
        " La validez externa se limita a una sola fuente con instrumento publicado",
        "",
   )
    if x == antes:
        raise SystemExit("no encontrada la segunda frase de validez externa")


paso("defecto 2 la validez externa, dicha una sola vez", validez)


# ========== defecto 4 · las claves de referencia, sin colision ==========
def claves():
    global x
    x = x.replace("(Databricks Labs, 2026)", "(Databricks Labs, 2026d)")
    x = x.replace("(Databricks, 2026)", "(Databricks, 2026e)")
    x = x.replace(
        '"Databricks Labs. (2026d). DQX Studio.',
        '"Databricks Labs. (2026d). DQX Studio.',
   )


paso("defecto 4 claves de referencia sin colision", claves)


# ========== reescrituras finales del revisor de autoria ==========
P01 = (
    "Cuatro de los cinco principios de este diseño se siguen del estado del arte. El segundo no: salió de "
    "un error propio. En septiembre de 2026, al construir la taxonomía, escribí la instancia B8 (los hijos "
    "nacidos vivos no pueden superar el número de embarazos),  la fundamenté con el localizador del "
    "instrumento y pasó la compuerta de procedencia. Era falsa. El censo sobre la muestra de 50.001 "
    "registros la contradijo en 615 registros oficiales: 438 eran partos múltiples, en los que un único "
    "embarazo aporta dos o más nacidos vivos, y 177 partos simples compatibles con embarazos múltiples "
    "anteriores que el certificado no registra. Ninguno de los 615 era un error de los datos. La "
    "corrección no vino de los datos ni del modelo, sino de una tercera definición del mismo documento, la "
    "multiplicidad del embarazo: restringida a los primeros embarazos, la regla reformulada deja 37 "
    "violaciones sobre 20.674 registros evaluables, y esas sí contradicen al propio instrumento. Semanas "
    "más tarde la candidata K15, leyendo literalmente la misma documentación, resultó contradicha en el "
    "96,4 % de la muestra. De esos dos episodios sale el principio que gobierna el artefacto entero (la "
    "documentación propone y los datos refutan)  y, con él, la decisión de que el censo no fuera un informe "
    "sino una compuerta: lo que distingue a las dos versiones de B8 no es su procedencia, que es la misma, "
    "sino lo que los datos dicen de cada una. Los otros cuatro son derivaciones del marco; este es el "
    "único que la literatura no me dio."
)

P07 = (
    "El arnés no nació con esta separación. En su primera versión tenía una sola noción, el tipo de error, "
    "que mezclaba el mecanismo con que se corrompe un dato y la expectativa que la corrupción viola. Al "
    "formalizar la taxonomía detecté que el inyector validaba sus identificadores de estrategia contra el "
    "registro de este caso de estudio, lo que ataba un mecanismo agnóstico a un único dominio; corté el "
    "acoplamiento y dejé un puente que seguía resolviendo nombres contra un registro global por defecto, "
    "es decir, que contradecía el diseño que venía a proteger. ADR-002, del 18 de septiembre de 2026, lo "
    "retira, y una prueba impide que el registro global reaparezca. De la separación resultante se siguió "
    "además un hallazgo que no estaba previsto: ninguna de las diez estrategias de corrupción anulaba un "
    "valor, de modo que la instancia de control de valor ausente era inalcanzable y el control no "
    "controlaba nada. Añadí la estrategia de anulación (un control que no puede ejecutarse no controla "
    "nada)  y al implementarla descubrí que la línea de órdenes escribía el corpus convirtiendo todo a "
    "texto, lo que transformaba el nulo inyectado en la cadena «None»; sin esa corrección, la única "
    "estrategia que el control necesitaba habría quedado inoperante en silencio."
)


def reescrituras_finales():
    reemplazar("Cuatro de los cinco principios de este diseño se siguen del estado del arte", [cuerpo(P01)])
    reemplazar("El arnés no nació con esta separación", [cuerpo(P07)])
    sustituir_texto("y hay que reconocerlo sin matices", "y lo reconozco sin matices")


paso("reescrituras finales de autoria", reescrituras_finales)


D.write_text(x, encoding="utf8")
print("ronda 4 · cuerpo:", " · ".join(hechos))
