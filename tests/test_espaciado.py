"""Las paginas en blanco, y las tres reglas que las producian.

La V1.5 salio con seis, y las seis estaban justo antes de un titulo de capitulo.
Un jurado las cuenta. Estas pruebas fijan las tres reglas y, sobre todo, lo que
NO se toca: el espacio vertical de la portada y de la hoja de firmas, donde una
racha de parrafos vacios es la composicion y no un residuo.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "docs/tesis"))

import espaciado  # noqa: E402

CABECERA = (
    '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\r\n'
    '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
)
ESTILOS = (
    '<w:styles xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
    '<w:style w:type="paragraph" w:styleId="Ttulo1"><w:pPr><w:pageBreakBefore/></w:pPr></w:style>'
    '<w:style w:type="paragraph" w:styleId="Ttulo2"><w:pPr><w:keepNext/></w:pPr></w:style>'
    "</w:styles>"
)
ROMPEN = espaciado.estilos_que_rompen_pagina(ESTILOS)


def p(texto="", estilo=None, salto=False, seccion=False, figura=False):
    ppr = ""
    if estilo:
        ppr += f'<w:pStyle w:val="{estilo}"/>'
    if seccion:
        ppr += "<w:sectPr><w:pgSz w:w=\"12240\"/></w:sectPr>"
    cuerpo = f'<w:pPr>{ppr}</w:pPr>' if ppr else ""
    if salto:
        cuerpo += '<w:r><w:br w:type="page"/></w:r>'
    if figura:
        cuerpo += "<w:r><w:drawing/></w:r>"
    if texto:
        cuerpo += f"<w:r><w:t>{texto}</w:t></w:r>"
    return f"<w:p>{cuerpo}</w:p>"


def doc(*parrafos):
    return CABECERA + "<w:body>" + "".join(parrafos) + "</w:body></w:document>"


def textos(xml):
    return [
        " ".join(re.findall(r"<w:t[^>]*>([^<]*)", m.group(0)))
        for m in re.finditer(r"<w:p[ >].*?</w:p>", xml, re.S)
    ]


def test_lee_del_styles_que_estilos_rompen_pagina():
    """Fijar «Ttulo1» en el codigo haria que la regla dejara de aplicarse en
    silencio el dia que la plantilla renombre el estilo."""
    assert ROMPEN == {"Ttulo1"}


# --- regla 1 ---------------------------------------------------------------


def test_retira_los_vacios_que_preceden_a_un_salto():
    """Cinco vacios al final de los agradecimientos desbordaban la pagina, y el
    salto del parrafo siguiente avanzaba otra vez: en medio quedaba una pagina
    con solo su numero."""
    xml = doc(p("ultimo parrafo"), p(), p(), p(), p(), p(), p(salto=True), p("TABLA DE CONTENIDO"))
    nuevo, cuenta = espaciado.limpiar(xml, ROMPEN)
    assert cuenta["antes_del_salto"] == 5
    assert textos(nuevo) == ["ultimo parrafo", "", "TABLA DE CONTENIDO"]


def test_no_retira_un_vacio_seguido_de_texto():
    """La mitad del valor de la regla. La portada y la hoja de firmas colocan
    «FIRMA AUTOR» y «Ciudad y fecha» a cierta altura con rachas de vacios: ahi el
    espacio es la composicion, y borrarlo subiria las firmas al medio de la hoja.
    """
    xml = doc(p("titulo de la portada"), p(), p(), p(), p(), p("Ciudad y fecha"), p(salto=True))
    nuevo, cuenta = espaciado.limpiar(xml, ROMPEN)
    assert cuenta["antes_del_salto"] == 0
    hasta_la_fecha = textos(nuevo)[: textos(nuevo).index("Ciudad y fecha")]
    assert hasta_la_fecha.count("") == 4, "los cuatro vacios de la composicion se quedan"


# --- regla 2 ---------------------------------------------------------------


def test_retira_el_salto_que_el_estilo_ya_hace():
    """`Ttulo1` lleva `pageBreakBefore`, de modo que el salto de delante es una
    segunda ruptura: avanza a una pagina, deja ahi el parrafo vacio del salto, y
    el titulo avanza otra vez."""
    xml = doc(p("fin del capitulo"), p(salto=True), p("PLANTEAMIENTO", estilo="Ttulo1"))
    nuevo, cuenta = espaciado.limpiar(xml, ROMPEN)
    assert cuenta["salto_redundante"] == 1
    assert 'w:type="page"' not in nuevo
    assert textos(nuevo) == ["fin del capitulo", "PLANTEAMIENTO"]


def test_conserva_el_salto_cuando_lo_que_sigue_no_rompe_pagina():
    """El veto es a la redundancia. Un salto antes de un apartado de nivel 2 es
    la unica cosa que lo empieza en pagina nueva."""
    xml = doc(p("texto"), p(salto=True), p("UN APARTADO", estilo="Ttulo2"))
    nuevo, cuenta = espaciado.limpiar(xml, ROMPEN)
    assert cuenta["salto_redundante"] == 0
    assert 'w:type="page"' in nuevo


def test_conserva_un_salto_que_lleva_texto():
    """Un salto dentro de un parrafo con texto no es un parrafo de relleno:
    borrarlo se llevaria el texto."""
    xml = doc(p("con texto y salto", salto=True), p("CAPITULO", estilo="Ttulo1"))
    nuevo, cuenta = espaciado.limpiar(xml, ROMPEN)
    assert cuenta["salto_redundante"] == 0
    assert "con texto y salto" in nuevo


# --- regla 3 ---------------------------------------------------------------


def test_retira_los_vacios_entre_un_fin_de_seccion_y_un_titulo():
    """El paso de los preliminares al cuerpo, donde la seccion cambia la
    numeracion de romana a arabe y por tanto no se puede quitar. El fin de
    seccion ya avanzo la pagina; el vacio de delante del titulo hacia que su
    `pageBreakBefore` avanzara una segunda vez."""
    xml = doc(p("Keywords: ..."), p(seccion=True), p(), p("INTRODUCCIÓN", estilo="Ttulo1"))
    nuevo, cuenta = espaciado.limpiar(xml, ROMPEN)
    assert cuenta["tras_la_seccion"] == 1
    assert textos(nuevo) == ["Keywords: ...", "", "INTRODUCCIÓN"]
    assert "<w:sectPr" in nuevo, "el fin de seccion se queda: lleva la numeracion"


def test_el_fin_de_seccion_nunca_se_borra():
    """Lleva la orientacion y los margenes del bloque anterior."""
    assert not espaciado.esta_vacio(p(seccion=True))


def test_un_parrafo_con_figura_no_esta_vacio():
    assert not espaciado.esta_vacio(p(figura=True))
    xml = doc(p(figura=True), p(salto=True), p("CAPITULO", estilo="Ttulo1"))
    nuevo, _ = espaciado.limpiar(xml, ROMPEN)
    assert "<w:drawing/>" in nuevo


# --- la compuerta ----------------------------------------------------------


def test_el_umbral_de_pagina_vacia_deja_sitio_al_numero():
    """No es cero: una pagina en blanco lleva su numero y a veces el encabezado."""
    assert 1 < espaciado.CARACTERES_DE_PAGINA_VACIA < 80


def test_limpiar_dos_veces_no_cambia_nada_la_segunda():
    """La operacion es idempotente, que es lo que permite correrla en cada pasada."""
    xml = doc(p("texto"), p(), p(), p(salto=True), p("CAPITULO", estilo="Ttulo1"), p("mas texto"))
    una, _ = espaciado.limpiar(xml, ROMPEN)
    dos, cuenta = espaciado.limpiar(una, ROMPEN)
    assert una == dos and sum(cuenta.values()) == 0
