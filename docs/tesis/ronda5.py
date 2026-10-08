"""Las correcciones de las rondas 5 y 6 sobre el cuerpo del informe.

La ronda 6 fue la cuarta iteracion del comite y la primera en que los tres
revisores aprobaron el documento. Lo que queda aqui son los defectos que esa
ronda encontro, y casi todos los introdujeron las correcciones de la ronda
anterior. El revisor de autoria nombro el mas urgente sin dudar:

    «Arreglar la lista de referencias. Diez minutos. Es el unico que queda de la
    misma especie que el que casi llego a la imprenta: usted construyo una
    compuerta que verifica localizadores y su propia bibliografia no la pasa.»

Tenia razon y el defecto era peor de lo que el reviso. Al abrir la lista para
unificarla aparecio una segunda cita mal formada -la del unico trabajo arbitrado
sobre contratos de datos que el informe invoca-, con el apellido del primer autor
equivocado, dos coautores que no son los suyos, el ano, el titulo y la coleccion
cambiados, y un «[DOI por confirmar]» que es justo lo que la dejo pasar. El DOI
existe. Queda verificada contra la pagina del editor, como las tres de la ronda 5.

Lo que este guion corrige:

- **La bibliografia** (N-10, D-1, D-2). Una sola secuencia alfabetica en vez de
  dos; las entradas de Databricks y de Databricks Labs reletradas por grupo de
  autor, de modo que `(Databricks, 2026e)` deje de citar una entrada que no
  existia; `(Zio et al., 2015)` por `(Di Zio et al., 2015)`; la entrada de Wasser
  et al. rehecha; y las tres entradas que la lista traia sin citar, citadas donde
  la afirmacion ya estaba.
- **La frase de contribucion de 4.2.7** (N-08). La correccion de la ronda 5 se
  injerto sobre la frase vieja y dejo «materializarla, materializarlo»: verbo
  duplicado, genero discordante, una cadena de infinitivos que volvia a hacer del
  proceso la contribucion y «observabilidad activa» reaparecida donde el propio
  capitulo 6 la acota. Se rehace entera.
- **Los «demuestra»** (N-09). J-14 se reporto cerrado y no lo estaba. Pero no los
  cinco eran sobreafirmacion: dos son negaciones -«no demuestra todavia»- y son el
  matiz correcto, y dos son refutaciones por contraejemplo, que es el unico caso
  en que la palabra se sostiene. Esos dos se reescriben de todas formas, porque la
  palabra ya no es legible como precisa en un documento donde se discutio.
- **El orden del apartado de principios** (D-3) y **el anexo de decisiones de
  arquitectura** (D-4), que el cuerpo nombra seis veces y no existia.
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
    hallados = [
        m for m in re.finditer(r"<w:p[ >].*?</w:p>", x, flags=re.S) if txt(m.group(0)).strip().startswith(inicio)
    ]
    if not hallados:
        raise SystemExit("no encontrado: " + inicio[:90])
    return hallados[ocurrencia]


def reemplazar(inicio, bloques, ocurrencia=0):
    global x
    m = buscar(inicio, ocurrencia)
    x = x[: m.start()] + "".join(bloques) + x[m.end():]


def insertar_antes(inicio, bloques, ocurrencia=0):
    global x
    m = buscar(inicio, ocurrencia)
    x = x[: m.start()] + "".join(bloques) + x[m.start():]


def mover_antes(inicio_origen, inicio_destino):
    """Saca un parrafo de donde esta y lo pone delante de otro, intacto.

    Es lo que hace falta para unificar la bibliografia sin volver a teclear sus
    entradas: reescribirlas era arriesgar una tercera cita mal copiada.
    """
    global x
    m = buscar(inicio_origen)
    parrafo = m.group(0)
    x = x[: m.start()] + x[m.end():]
    insertar_antes(inicio_destino, [parrafo])


def sustituir_texto(viejo, nuevo, veces=0):
    global x
    if viejo not in x:
        raise SystemExit("no encontrado (texto): " + viejo[:80])
    x = x.replace(viejo, nuevo) if not veces else x.replace(viejo, nuevo, veces)


hechos = []


def paso(nombre, fn):
    fn()
    hechos.append(nombre)


# ======================= N-10 · D-1 · D-2 · la bibliografia =======================
#
# Las nueve entradas de la ronda 4 se pegaron detras del titulo REFERENCIAS en vez
# de ir en su lugar alfabetico, de modo que la lista tenia dos secuencias y la
# segunda empezaba otra vez por la A. Se mueven una por una, sin reescribirlas.
MUDANZAS = [
    ("Akella, A., Kaul, A.", "Armbrust, M., Das, T."),
    ("Di Zio, M., Fursova, N.", "Donoho, D. (2017)"),
    ("Fellegi, I. P. y Holt, D.", "Gama, J., Žliobaitė"),
    ("Glock, A.-C., Hütter, T.", "Goedegebuure, A., Kumara, I."),
    ("Van der Loo, M. y De Jonge, E.", "Venable, J., Pries-Heje, J."),
]

# Las entradas de Databricks llevaban letra (2026a-2026d) y las dos que ya estaban
# en la lista no, de modo que el cuerpo citaba `(Databricks, 2026e)`, que no
# existia en ninguna parte. La letra en APA se asigna por grupo de autor: hay
# cuatro de «Databricks» y dos de «Databricks Labs», y son dos series distintas.
DATABRICKS = [
    "Databricks. (2026a). Manage data quality with pipeline expectations. Documentación de Lakeflow "
    "Declarative Pipelines. https://docs.databricks.com/aws/en/ldp/expectations",
    "Databricks. (2026b). Data quality monitoring in Unity Catalog. "
    "https://docs.databricks.com/aws/en/data-governance/unity-catalog/data-quality-monitoring/",
    "Databricks. (2026c). Building an agent-native data quality manager with DQX. Databricks Technical "
    "Blog. https://community.databricks.com/t5/technical-blog/"
    "partner-blog-building-an-agent-native-data-quality-manager-with/ba-p/142935",
    "Databricks. (2026d). View data lineage using Unity Catalog [Documentación]. "
    "https://docs.databricks.com/data-governance/unity-catalog/data-lineage",
]
DATABRICKS_LABS = [
    "Databricks Labs. (2026a). DQX Studio. Documentación de DQX. "
    "https://databrickslabs.github.io/dqx/docs/guide/dqx_studio/",
    "Databricks Labs. (2026b). DQX: Data quality framework for PySpark [Software]. "
    "https://databrickslabs.github.io/dqx/",
]
# Las cuatro de «Databricks» y las dos de «Databricks Labs» se emiten juntas en el
# lugar que ya ocupaban las dos sin letra, y las pegadas arriba se retiran: una
# entrada reletrada no se puede mover intacta, hay que reescribirla.
RETIRAR = [
    "Databricks. (2026a). Manage data quality with pipeline expectations",
    "Databricks. (2026b). Data quality monitoring in Unity Catalog",
    "Databricks. (2026c). Building an agent-native data quality manager",
    "Databricks Labs. (2026d). DQX Studio",
]

# La segunda cita mal formada del documento, y la ultima. Verificada contra la
# pagina del editor: Wasser (no Wassenaar), J. (no T.), 2026 (no 2025), con
# Monsieur, Van Den Heuvel y Tamburri como coautores (no Di Nucci), en Lecture
# Notes in Business Information Processing (no Computer Science), y con DOI.
WASSER = (
    "Wasser, J., Kumara, I., Monsieur, G., Van Den Heuvel, W.-J. y Tamburri, D. A. (2026). Data "
    "Contracts in Data Mesh: A Systematic Gray Literature Review. En Business Modeling and Software "
    "Design (BMSD 2025), Lecture Notes in Business Information Processing, vol. 559 (pp. 21–38). "
    "Springer. https://doi.org/10.1007/978-3-031-98033-6_2"
)


def bibliografia():
    for origen, destino in MUDANZAS:
        mover_antes(origen, destino)
    for pegada in RETIRAR:
        reemplazar(pegada, [])
    reemplazar(
        "Databricks. (2026). View data lineage",
        [cuerpo(r, sangria=False) for r in DATABRICKS],
   )
    reemplazar(
        "Databricks Labs. (2026). DQX: Data quality framework",
        [cuerpo(r, sangria=False) for r in DATABRICKS_LABS],
   )
    reemplazar("Wassenaar, T., Kumara, I.", [cuerpo(WASSER, sangria=False)])
    # Y las citas del cuerpo que apuntaban a lo que ya no se llama asi.
    # «Di Zio» es el apellido completo, y la cita lo partia por la particula: la
    # entrada estaba alfabetizada bien y la cita del cuerpo no concordaba con
    # ella, de modo que ningun lector podia encontrarla en la lista.
    sustituir_texto("; Zio et al., 2015)", "; Di Zio et al., 2015)")
    sustituir_texto("(Databricks, 2026e)", "(Databricks, 2026d)")
    sustituir_texto(
        "conservando metadatos que trazan cada verificación hasta el contrato de origen (Databricks Labs, 2026d)",
        "conservando metadatos que trazan cada verificación hasta el contrato de origen (Databricks Labs, 2026b)",
   )
    sustituir_texto("roles diferenciados (Databricks Labs, 2026d)", "roles diferenciados (Databricks Labs, 2026a)")
    sustituir_texto("como el de Wassenaar et al. (2025)", "como el de Wasser et al. (2026)")


paso("N-10 · D-1 · D-2 · una sola secuencia alfabetica y las letras por autor", bibliografia)


# Tres entradas que la lista traia sin que ninguna cita del cuerpo las invocara.
# Se citan donde la afirmacion ya estaba, que es lo contrario de rellenar: las
# tres afirmaciones existian sin fuente y ahora la tienen.
def citas_que_faltaban():
    sustituir_texto(
        "Su técnica de organización por excelencia es el modelado dimensional, que estructura la "
        "información en tablas de hechos y dimensiones conforme a esquemas de tipo estrella o copo de "
        "nieve, con el fin de hacer el análisis de negocio intuitivo y eficiente.",
        "Su técnica de organización por excelencia es el modelado dimensional, que estructura la "
        "información en tablas de hechos y dimensiones conforme a esquemas de tipo estrella o copo de "
        "nieve, con el fin de hacer el análisis de negocio intuitivo y eficiente (Kimball y Ross, 2013).",
   )
    sustituir_texto(
        "Por analogía con los pilares de la observabilidad de software, la observabilidad de datos",
        "Por analogía con los pilares de la observabilidad de software, tal como los sistematiza la "
        "práctica de la ingeniería de fiabilidad de sitio (Beyer et al., 2016), la observabilidad de datos",
   )
    sustituir_texto(
        "Este procedimiento tiene precedente directo en la literatura de limpieza de datos.",
        "Este procedimiento tiene precedente directo en la literatura de limpieza de datos, que desde sus "
        "primeras sistematizaciones distingue la detección de la corrección de un dato sucio (Rahm y Do, 2000).",
   )


paso("J-18 · las tres entradas de la lista que ninguna cita invocaba", citas_que_faltaban)


# ====================== N-08 · la frase de contribucion de 4.2.7 ======================
#
# La correccion de la ronda 5 se injerto sobre la frase anterior en vez de
# sustituirla, con el resultado que el revisor cito literalmente: «la exigencia de
# procedencia verificable que lo atraviesa: materializarla, materializarlo en un
# artefacto...». Se rehace entera, y en el camino se arregla lo de fondo: la
# cadena de infinitivos hacia del proceso la contribucion otra vez, que es
# exactamente lo que el parrafo venia a negar.
CONTRIBUCION = (
    "La contribución de este trabajo no es ese proceso, que converge con lo que ya se ha publicado, "
    "sino la exigencia de procedencia verificable que lo atraviesa. Esa exigencia es lo que aquí se "
    "convierte en artefacto: cada regla ejecutable queda obligada a citar el párrafo del documento que "
    "la sustenta, una compuerta de forma verifica que el localizador exista antes de admitirla, y la "
    "cita viaja con la regla hasta la fila que se desvía a cuarentena, sobre la ejecución nativa de DQX "
    "en la frontera entre las capas Bronze y Silver. Y es lo que el diseño experimental pone a prueba: "
    "si derivar la regla del documento aporta por encima de las alternativas disponibles, incluida la de "
    "entregar esa misma documentación a un modelo de lenguaje sin el proceso que la gobierna. El "
    "resultado de esa prueba, favorable o no, es lo que el preregistro compromete a reportar."
)


def contribucion():
    reemplazar("La contribución del presente trabajo no es ese proceso", [cuerpo(CONTRIBUCION)])


paso("N-08 · la frase de contribucion, rehecha entera", contribucion)


# =========================== N-09 · J-14 · los «demuestra» ===========================
#
# Cinco apariciones, y no las cinco eran lo mismo. Dos son negaciones -«el
# resultado no demuestra todavia», «una tasa superior al umbral no demuestra que
# los datos esten mal»- y son el matiz exacto que el jurado pedia: se quedan. Dos
# son refutaciones por contraejemplo, el unico caso en que la palabra se sostiene
# en rigor, y se reescriben igual, porque en un documento donde la palabra ya se
# discutio ninguna de sus apariciones se lee como deliberada. Y una era
# sobreafirmacion de verdad: la del resumen, que atribuia a una medicion sobre un
# corpus la fuerza de una demostracion.
def demuestra():
    # El resumen se reescribio entero cuando se midieron L4 y L5 (V1.5) y el
    # parrafo que esto corregia ya no existe; se deja por si vuelve.
    for viejo, nuevo in (
        (
            "El resultado disponible no demuestra todavía que el proceso aporte: demuestra que el hueco "
            "existe,",
            "El resultado disponible no demuestra todavía que el proceso aporte: muestra que el hueco existe,",
        ),
        (
            "The available result does not yet demonstrate that the process contributes: it demonstrates "
            "that the gap exists,",
            "The available result does not yet demonstrate that the process contributes: it shows that the "
            "gap exists,",
        ),
    ):
        if viejo in x:
            sustituir_texto(viejo, nuevo)
    sustituir_texto(
        "el caso de los seiscientos quince registros demuestra lo contrario",
        "el caso de los seiscientos quince registros lo refuta",
   )
    sustituir_texto(
        "La instancia B8 demuestra que la independencia no es una formalidad en este dominio",
        "La instancia B8 es el contraejemplo que lo impide en este dominio",
   )


paso("N-09 · J-14 · los «demuestra», uno por uno", demuestra)


# ====================== D-3 · el orden del apartado de principios ======================
#
# La ronda 4 puso la reescritura delante del parrafo original (A-02) y la ronda 5
# la dejo ahi, de modo que el lector se enteraba del origen del segundo principio
# antes de saber cuales son los cinco. Y el parrafo de la enumeracion seguia
# glosando ese segundo principio en corto, que es la reenumeracion vaga que el
# revisor senalo: lo que el parrafo anterior cuenta con 615 registros y una fecha,
# el siguiente lo resumia como «leccion que dejaron las reglas».
#
# El orden correcto es el del lector: primero cuales son, despues de donde salio el
# que no vino del marco.
SEGUNDO = (
    "El segundo es que la documentación propone y los datos refutan: las reglas se derivan del contexto "
    "de la fuente y no de los datos observados, pero ninguna se acepta sin contrastarla con ellos. Es el "
    "único de los cinco que no salió del marco conceptual, y el párrafo que sigue cuenta de dónde salió."
)
ORIGEN = (
    "Cuatro de esos cinco principios son derivaciones del marco. El segundo no: salió de un error propio. "
    "En septiembre de 2026, al construir la taxonomía, escribí la instancia B8 (los hijos nacidos vivos no "
    "pueden superar el número de embarazos),  la fundamenté con el localizador del instrumento y pasó la "
    "compuerta de procedencia. Era falsa."
)


def principios():
    global x
    # 1. El parrafo del origen se saca de donde esta y se pone detras de la
    #    enumeracion. Se mueve intacto para no volver a teclear las cifras.
    m = buscar("Cuatro de los cinco principios de este diseño se siguen del estado del arte")
    original = m.group(0)
    x = x[: m.start()] + x[m.end():]
    # 2. La glosa corta del segundo principio, por el reenvio al apartado que lo cuenta.
    sustituir_texto(
        "El segundo es que la documentación propone y los datos refutan: las reglas se derivan del "
        "contexto de la fuente y no de los datos observados, pero ninguna se acepta sin contrastarla con "
        "ellos, lección que dejaron las reglas que, aun con fuente documental, resultaron falsas frente a "
        "los datos oficiales (apartado 4.2).",
        SEGUNDO,
   )
    # 3. Y el parrafo del origen detras de la enumeracion, con su primera frase
    #    rehecha para que enlace con lo que el lector acaba de leer.
    texto_original = txt(original)
    resto = texto_original.split("Era falsa.", 1)[1]
    # La frase final del parrafo decia lo que su nueva primera frase ya dice. Con
    # el parrafo en su sitio anterior cerraba el argumento; aqui lo repetia.
    resto = resto.replace(
        " Los otros cuatro son derivaciones del marco; este es el único que la literatura no me dio.", ""
   )
    m2 = buscar("El primero de los cinco principios de este diseño es la anticipación")
    x = x[: m2.end()] + cuerpo(ORIGEN + resto) + x[m2.end():]


paso("D-3 · los cinco principios antes del origen del segundo", principios)


# ============== D-4 · el anexo de decisiones de arquitectura, que no existia ==============
#
# El cuerpo nombra ADR-002, ADR-003, ADR-004 y ADR-005 por su identificador, la
# declaracion de uso de IA dice que «me nombran como decisor» y el capitulo 6 se
# apoya en ellos para contar las alternativas descartadas. No habia anexo, de modo
# que el jurado leia un identificador sin referente. Van los seis, con su fecha,
# lo que decidieron y lo que descartaron, que es la parte que un anexo de
# decisiones tiene que traer.
ADR_INTRO = (
    "El repositorio del proyecto registra sus decisiones de arquitectura en documentos fechados, cada uno "
    "con el contexto que lo motivó, la decisión, las alternativas consideradas y sus consecuencias. El "
    "cuerpo de este informe los cita por su identificador. Se resumen aquí porque la parte que un informe "
    "no suele conservar es la que más dice del diseño: lo que se descartó y por qué. Los seis documentos "
    "completos están en el directorio de decisiones del repositorio."
)
ADR = [
    (
        "ADR-000 · Stack tecnológico y régimen de reproducibilidad (2 de septiembre de 2026, enmendada el "
        "18 de septiembre)",
        "Fija el lenguaje y el empaquetado, con un núcleo de inyección y evaluación que no depende de "
        "Spark ni de Databricks para que corra en la máquina de cualquier evaluador. Toda la aleatoriedad "
        "se deriva de una semilla maestra única mediante una función de resumen criptográfico aplicada a "
        "la etiqueta de cada etapa, y se prohíbe el uso de las semillas globales de las bibliotecas y de "
        "la función de dispersión del lenguaje, que está aleatorizada por proceso. El registro de "
        "verdad-terreno se firma y se verifica al cargar: un registro alterado falla en vez de producir "
        "métricas silenciosamente incorrectas. Y la regla que gobierna este informe: si una cifra no sale "
        "de un objetivo del archivo de construcción, no es reproducible y no entra al documento."
   ),
    (
        "ADR-002 · Estrategia de inyección frente a instancia de la taxonomía (18 de septiembre de 2026)",
        "Separa en dos capas con dos identificadores lo que el arnés mezclaba en una sola noción: el "
        "mecanismo con que se corrompe un dato y la expectativa que la corrupción viola. Retira el puente "
        "que resolvía identificadores contra un registro global, que contradecía el diseño que venía a "
        "proteger, y una prueba impide que reaparezca. De la separación se sigue la decisión que más "
        "sostiene la validez interna del experimento: la instancia se evalúa dos veces por fila, antes y "
        "después de corromper, de modo que ninguna violación ya presente en los datos oficiales entre al "
        "registro como si hubiera sido inyectada. Alternativa descartada: conservar una sola noción y "
        "documentar la ambigüedad."
   ),
    (
        "ADR-003 · Compilación delegada a DQX y líneas base por origen de la especificación (18 de "
        "septiembre de 2026)",
        "Retira del alcance el compilador de contratos al verificar que esa capacidad ya existe en dos "
        "herramientas mantenidas, y concentra la contribución en lo que ninguna resuelve: la "
        "especificación con procedencia documental, la compuerta de censo y el instrumento de medición. "
        "Define además las líneas base por el origen de la especificación y no por la herramienta, de "
        "modo que el motor de ejecución quede constante y la única variable sea de dónde sale la regla. "
        "Alternativa descartada: presentar la compilación como aporte propio, que habría sido refutable de "
        "inmediato."
   ),
    (
        "ADR-004 · Lenguaje de contratos: ODCS v3.1.0 con perfil de procedencia (18 de septiembre de 2026)",
        "El lenguaje es el estándar abierto más un perfil, y no un dialecto propio: la procedencia se "
        "declara con campos que el estándar ya tiene. La validación queda en dos capas, la estructural con "
        "el esquema oficial y la semántica con lo que un esquema no puede verificar (los localizadores "
        "contra el documento, la coherencia aritmética del censo y la compuerta según la cual ninguna "
        "regla se acepta con un censo que la devuelve a revisión).  Alternativas descartadas: un lenguaje "
        "propio, que obligaba a escribir el compilador ya retirado; y declarar la procedencia en campos "
        "nuevos de primer nivel, que el estándar rechaza y habría sido una bifurcación de hecho."
   ),
    (
        "ADR-005 · Arquitectura de operación: cuarentena por fuente, catálogo con linaje y orquestación "
        "(18 de septiembre de 2026)",
        "Una tabla de cuarentena por fuente, que preserva el esquema de cada una y permite gobernar el "
        "acceso con los permisos de su tabla de origen; enrutamiento por criticidad; tablas leídas y "
        "escritas siempre por su nombre en el catálogo, porque el linaje de columna no se captura cuando "
        "la fuente o el destino se referencian por ruta; y un ciclo de vida con versionado semántico en el "
        "que las reglas agregadas a mano pasan el mismo censo que las propuestas. Alternativa descartada: "
        "una cuarentena común para todas las fuentes, que simplifica el tablero pero pierde el esquema de "
        "cada fuente y obliga a permisos más amplios."
   ),
    (
        "ADR-006 · Superficie de autoría: el proceso que produce el contrato (2 de octubre de 2026)",
        "Fija el recorrido de cuatro pasos y declara que ninguno es opcional. El proponente recibe como "
        "única entrada la documentación instrumental y el esquema de la tabla (ni la taxonomía, ni el "
        "registro de corrupciones, ni el corpus corrompido),  de modo que la independencia del contrato "
        "evaluado no descanse en una instrucción al modelo sino en lo que el código le entrega, con su "
        "huella registrada en cada corrida. El filtro de forma descarta y no enmienda, porque corregir "
        "allí la salida del modelo trasladaría al contrato el criterio de quien escribió el código del "
        "framework. Y el censo es compuerta y no informe, que es la decisión que los dos episodios de "
        "refutación empírica obligaron a tomar."
   ),
    (
        "ADR-007 · Adjudicación manual de las detecciones inválidas y precisión ajustada (2 de octubre de 2026)",
        "La función de evaluación es binaria: una detección es acierto si el registro estaba corrompido en "
        "esa instancia e inválida en cualquier otro caso, y entre las inválidas van tanto los falsos "
        "positivos como las detecciones de fallos reales no inyectados. Se decide adjudicar a mano una "
        "muestra estratificada de las detecciones inválidas contra la documentación de la fuente, con un "
        "vocabulario fijo de veredictos, y reportar la precisión ajustada con su intervalo; hasta que la "
        "adjudicación exista, la precisión se publica como cota inferior y así lo dice el informe. "
        "Alternativa descartada: ampliar la verdad-terreno con los fallos nativos, que convertiría el "
        "catálogo del autor en el límite de lo que cuenta como acierto."
        " Enmienda del 8 de octubre de 2026: la adjudicación se ejecutó con dos adjudicadores automáticos, agentes de modelo de lenguaje con encargo independiente, y no a mano; el capítulo 7 y la declaración de uso de herramientas de inteligencia artificial lo registran, y la adjudicación humana externa de las mismas fichas queda como trabajo pendiente."
   ),
    (
        "ADR-008 · Dimensionamiento y criterio de selección del bloque de control (2 de octubre de 2026)",
        "El bloque pasa de seis familias con cupo de 150 a doce familias con cupo de 300: con cero "
        "detecciones sobre una familia, 300 es el menor cupo que deja la cota superior de su tasa por "
        "debajo del 1 % que fija el preregistro, de modo que una familia limpia puede sostener P6 y una "
        "sucia refutarla. El criterio de selección es un patrón declarado y determinista, no un ejemplo; "
        "las familias que la fuente no llena hasta el cupo se admiten y su tasa se reporta con su "
        "intervalo más ancho. La integridad del bloque se verifica y se reporta en cada corrida, porque "
        "un defecto del inyector dejó sin protección 40 de los 900 casos del bloque anterior sin que "
        "nada lo dijera."
   ),
]


def anexo_adr():
    global x
    bloques = [cuerpo("ANEXO B · REGISTRO DE DECISIONES DE ARQUITECTURA", negrita=True, sangria=False)]
    bloques.append(cuerpo(ADR_INTRO, sangria=False))
    for titulo, detalle in ADR:
        bloques.append(cuerpo(titulo, negrita=True, sangria=False))
        bloques.append(cuerpo(detalle, sangria=False))
    # Al final del ANEXO A, que es el ultimo contenido del documento.
    m = [mm for mm in re.finditer(r"<w:p[ >].*?</w:p>", x, flags=re.S)]
    x = x[: m[-1].end()] + "".join(bloques) + x[m[-1].end():]


paso("D-4 Â· ANEXO B con las seis decisiones de arquitectura", anexo_adr)


# ========== A-10 Â· el apartado 6.6 afirmaba tres rondas y ya van seis ==========
#
# Es el mismo defecto que la ronda 4 cerro una vez: una pieza afirmada correcta
# cuyo registro no coincide. Y lo que las tres rondas nuevas encontraron es la
# parte del proceso que mas dice de el, de modo que contarla no es tramite.
#
# Incluido lo peor. En la ronda 5 el revisor de autoria encontro que la referencia
# del trabajo mas proximo llevaba una lista de autores inventada, y al abrir la
# lista para la ronda 6 aparecio una segunda igual. En un trabajo cuya tesis es
# que una cita bien formada y falsa invalida el proceso que la produjo, omitirlo
# seria la unica omision que el documento no se puede permitir.
RONDAS = (
    " La cuarta verificó las correcciones de la tercera y encontró ocho defectos nuevos introducidos "
    "por ellas: el más repetido es el de corregir insertando el párrafo nuevo detrás del original en "
    "vez de sustituirlo, de modo que dos apartados decían lo mismo dos veces en dos voces. La quinta "
    "encontró el peor defecto de todo el documento, y no estaba en el código: la referencia del trabajo "
    "más próximo al mío llevaba una lista de autores que no era la suya, con iniciales y orden "
    "inventados. La verifiqué contra el repositorio del artículo y estaba mal. En un trabajo cuya tesis "
    "es que una cita bien formada pero falsa invalida el proceso que la produjo, ese era el defecto que "
    "no podía quedar. La sexta aprobó el documento y dejó un último hallazgo de la misma especie: al "
    "unificar la lista de referencias apareció una segunda cita mal copiada, la del único trabajo "
    "arbitrado sobre contratos de datos que el informe invoca, con el apellido del primer autor "
    "equivocado, dos coautores que no son los suyos y un marcador de pendiente en el lugar del "
    "identificador digital, que es justamente lo que la dejó pasar. De ahí salió la verificación "
    "automática de la bibliografía que el repositorio ejecuta hoy sobre el informe construido: toda "
    "cita con entrada, toda entrada citada, una sola secuencia alfabética y ningún pendiente abierto. "
    "La compuerta que el artefacto aplica a las reglas, aplicada al documento que la propone."
)


def rondas():
    sustituir_texto(
        "Ese inventario pasó por tres rondas de revisión",
        "Ese inventario pasó por seis rondas de revisión",
   )
    sustituir_texto(
        "la de un profesional de calidad de datos al día con el estado de la plataforma y la de un "
        "revisor de autoría del texto.",
        "la de un profesional de calidad de datos al día con el estado de la plataforma y la de un "
        "revisor de autoría del texto." + RONDAS,
   )
    # Y el identificador de decision que el cuerpo nombraba sin referente.
    sustituir_texto(
        "ADR-002, del 18 de septiembre de 2026, lo retira",
        "ADR-002, del 18 de septiembre de 2026, lo retira (ANEXO B)",
   )


paso("A-10 · seis rondas y lo que las tres ultimas encontraron", rondas)


# ========== R9-1 · dos familias que faltaban en el estado del arte ==========
#
# El panel de la ronda 9 pidio anadir al estado del arte el descubrimiento de
# dependencias funcionales y denial constraints a partir de los datos, y la
# validacion dirigida por metadatos estadisticos. Son dos apartados nuevos de
# tercer nivel antes de la discusion; aqui se ponen los titulos (con su entrada
# en la tabla de contenido, que es un campo y no se puede anadir desde el
# markdown) y la prosa va en informe.md, que es la superficie editable.
FAMILIAS = (
    ("Descubrimiento de dependencias y restricciones a partir de los datos", "_Toc990000001", 9001),
    ("Validación dirigida por metadatos estadísticos", "_Toc990000002", 9002),
)


def familias_del_estado_del_arte():
    global x
    titulo = buscar("Discusión").group(0)
    entrada = [
        m.group(0)
        for m in re.finditer(r"<w:p[ >].*?</w:p>", x, flags=re.S)
        if "TDC3" in m.group(0) and "Discusión" in txt(m.group(0))
    ][0]
    numero = re.search(r"<w:t>(4\.2\.\d+)</w:t>", entrada).group(1)
    base = int(numero.rsplit(".", 1)[1])
    nuevos_titulos, nuevas_entradas = [], []
    for k, (nombre, ancla, bid) in enumerate(FAMILIAS):
        t = re.sub(r'w:name="_Toc\d+"', f'w:name="{ancla}"', titulo)
        t = re.sub(r'w:bookmarkStart w:id="\d+"', f'w:bookmarkStart w:id="{bid}"', t)
        t = re.sub(r'w:bookmarkEnd w:id="\d+"', f'w:bookmarkEnd w:id="{bid}"', t)
        t = t.replace("<w:t>Discusión</w:t>", f"<w:t>{esc(nombre)}</w:t>")
        t = re.sub(r' w14:paraId="[0-9A-F]+"', "", t)
        nuevos_titulos.append(t)
        vieja = "_Toc" + numero_ancla(entrada)
        e = entrada.replace(f'w:anchor="{vieja}"', f'w:anchor="{ancla}"').replace(f"PAGEREF {vieja}", f"PAGEREF {ancla}")
        e = e.replace(f"<w:t>{numero}</w:t>", f"<w:t>4.2.{base + k}</w:t>", 1)
        e = e.replace("<w:t>Discusión</w:t>", f"<w:t>{esc(nombre)}</w:t>")
        e = re.sub(r' w14:paraId="[0-9A-F]+"', "", e)
        nuevas_entradas.append(e)
    x = x.replace(titulo, "".join(nuevos_titulos) + titulo, 1)
    entrada_nueva = entrada.replace(f"<w:t>{numero}</w:t>", f"<w:t>4.2.{base + len(FAMILIAS)}</w:t>", 1)
    x = x.replace(entrada, "".join(nuevas_entradas) + entrada_nueva, 1)
    hechos.append(f"dos apartados nuevos en el estado del arte; la discusión pasa a 4.2.{base + len(FAMILIAS)}")


def numero_ancla(entrada):
    return re.search(r"_Toc(\d+)", entrada).group(1)


paso("R9-1 · dos familias que faltaban en el estado del arte", familias_del_estado_del_arte)


D.write_text(x, encoding="utf8")
for h in hechos:
    print("  ·", h)
