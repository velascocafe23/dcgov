"""Los textos que al informe le faltaban: agradecimientos, resumen, abstract,
introduccion, logro de objetivos, limitaciones, conclusiones y trabajos futuros.

Se sustituyen los marcadores de la plantilla por el texto redactado en
`docs/tesis/preliminares.md` y `docs/tesis/cierre.md`, y se corrige de paso lo
que la ronda 1 del comite encontro en el documento: que afirmaba que faltaba el
tablero de observabilidad cuando el repositorio lo tiene (T-13).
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
        f"{ind}<w:jc w:val=\"both\"/><w:rPr/></w:pPr>"
        + RUN.format(b=str(negrita).lower(), i=str(italica).lower(), t=esc(t))
        + "</w:p>"
    )


def txt(p):
    return "".join(re.findall(r"<w:t[^>]*>([^<]*)", p))


def buscar(inicio):
    for m in re.finditer(r"<w:p[ >].*?</w:p>", x, flags=re.S):
        if txt(m.group(0)).strip().startswith(inicio):
            return m
    raise SystemExit("no encontrado: " + inicio)


def reemplazar(inicio, bloques):
    global x
    m = buscar(inicio)
    x = x[: m.start()] + "".join(bloques) + x[m.end():]


def parrafos(texto):
    """Un parrafo del documento por cada parrafo del markdown."""
    sueltos = [p.strip().replace("\n", " ") for p in texto.strip().split("\n\n")]
    return [re.sub(r"\s+", " ", p) for p in sueltos if p]


def seccion(ruta, titulo, hasta=None):
    """El texto de un apartado del markdown, sin su encabezado."""
    md = pathlib.Path(ruta).read_text(encoding="utf8")
    i = md.index(titulo) + len(titulo)
    fin = md.index(hasta, i) if hasta else len(md)
    return md[i:fin].strip().strip("-").strip()


PRE = "/home/claude/dcgov/docs/tesis/preliminares.md"
CIE = "/home/claude/dcgov/docs/tesis/cierre.md"

AGRADECIMIENTOS = seccion(PRE, "## AGRADECIMIENTOS", "## RESUMEN")
RESUMEN = seccion(PRE, "## RESUMEN", "## ABSTRACT")
ABSTRACT = seccion(PRE, "## ABSTRACT", "## 1 INTRODUCCIÓN")
INTRO = seccion(PRE, "## 1 INTRODUCCIÓN")
LOGRO = seccion(CIE, "## 7.4 Logro de los objetivos", "## 8 LIMITACIONES")
LIMITES = seccion(CIE, "## 8 LIMITACIONES", "## 9 CONCLUSIONES")
CONCLUSIONES = seccion(CIE, "## 9 CONCLUSIONES", "## 10 TRABAJOS FUTUROS")
FUTUROS = seccion(CIE, "## 10 TRABAJOS FUTUROS")


def limpiar(texto):
    """Quita el marcado de markdown que el documento no usa."""
    texto = re.sub(r"\*\*(.+?)\*\*", r"\1", texto, flags=re.S)
    texto = re.sub(r"\*(.+?)\*", r"\1", texto, flags=re.S)
    return texto


def bloques(texto, clave_final=None):
    """Parrafos del documento; la linea de palabras clave va sin sangria."""
    salida = []
    for p in parrafos(limpiar(texto)):
        if clave_final and p.startswith(clave_final):
            salida.append(cuerpo(p, sangria=False))
        else:
            salida.append(cuerpo(p))
    return salida


DECLARACION = seccion(
    "/home/claude/dcgov/docs/tesis/declaracion-ia.md",
    "## DECLARACIÓN DE USO DE HERRAMIENTAS DE INTELIGENCIA ARTIFICIAL",
)


def preliminar(titulo, texto):
    """Un apartado preliminar sin numerar, como los agradecimientos: salto de
    pagina, titulo centrado en negrita y el cuerpo. La ronda 10 del comite
    encontro que el capitulo 7 remitia a esta declaracion y el documento no la
    traia: existia en el repositorio y ningun guion la insertaba."""
    centrado = '<w:pPr><w:jc w:val="center"/><w:rPr><w:rFonts w:ascii="Arial" w:hAnsi="Arial" w:cs="Arial"/><w:b/></w:rPr></w:pPr>'
    salto = '<w:p><w:pPr><w:jc w:val="center"/></w:pPr><w:r><w:br w:type="page"/></w:r></w:p>'
    vacio = "<w:p>" + centrado + "</w:p>"
    cabeza = (
        "<w:p>" + centrado
        + '<w:r><w:rPr><w:rFonts w:ascii="Arial" w:hAnsi="Arial" w:cs="Arial"/><w:b/></w:rPr>'
        + f"<w:t>{esc(titulo)}</w:t></w:r></w:p>"
    )
    return [salto, vacio, cabeza, vacio] + bloques(texto)


reemplazar(
    "Expresión de agradecimiento por parte del autor",
    bloques(AGRADECIMIENTOS)
    + preliminar("DECLARACIÓN DE USO DE HERRAMIENTAS DE INTELIGENCIA ARTIFICIAL", DECLARACION),
)
reemplazar("[PENDIENTE — RESUMEN", bloques(RESUMEN, "Palabras clave:"))
reemplazar("PALABRAS CLAVE: [PENDIENTE", [])
reemplazar("[PENDIENTE — ABSTRACT", bloques(ABSTRACT, "Keywords:"))
reemplazar("KEY WORDS: [PENDIENTE", [])
reemplazar("[PENDIENTE — INTRODUCCIÓN", bloques(INTRO))
reemplazar("[PENDIENTE — Descripción de cómo se alcanza", bloques(LOGRO))
reemplazar("[PENDIENTE — Limitaciones del proyecto", bloques(LIMITES))
reemplazar("[PENDIENTE — Conclusiones derivadas", bloques(CONCLUSIONES))
reemplazar("[PENDIENTE — Trabajos futuros", bloques(FUTUROS))

# --- lo que la ronda 1 del comite corrigio en el documento (T-13) ------------------
ESTADO = (
    "A la fecha de esta versión del informe se encuentran implementados el lenguaje de contratos con su "
    "validación, verificado frente al generador nativo de DQX en su versión 0.16 mediante una prueba que "
    "regenera la compilación en cada integración; la superficie de autoría descrita en el apartado 6.4.2, "
    "con su compuerta de forma, su censo y su registro de revisión; el enrutamiento por criticidad hacia la "
    "capa Silver y hacia la cuarentena de cada fuente, ejecutado de extremo a extremo sobre Spark con reglas "
    "aplicadas por DQX y verificado contra el registro de corrupciones; las métricas de cada ejecución y su "
    "detalle por regla; el reflejo del contrato en las propiedades y las etiquetas del catálogo; el grafo de "
    "orquestación en Apache Airflow; el tablero de observabilidad sobre las tablas de métricas, con sus "
    "siete vistas; y el instrumento de evaluación. Resta el segundo caso de estudio y la medición de las "
    "líneas base cuarta y quinta."
)
reemplazar("A la fecha de esta versión del informe", [cuerpo(ESTADO)])

D.write_text(x, encoding="utf8")
print("textos puestos: agradecimientos, resumen, abstract, introduccion, logro, limitaciones, conclusiones, futuros")
