"""La aplicacion de correcciones del markdown al documento, y su cotejo.

`ronda6.py` reescribe, borra y anade parrafos de un `.docx` de ciento cincuenta
paginas a partir de un fichero de texto. Un error suyo no se nota: el documento
pesa lo que debe, abre, y le falta un apartado. De ahi que estas pruebas no
comprueben sobre todo lo que hace, sino **lo que se niega a hacer**: cada veto
tiene aqui un parrafo que lo dispara, porque una corrida real puede informar
«0 intocables» y dejar los vetos sin ejecutar nunca -la primera lo hizo-.

Tres de estas pruebas estan aqui porque una evaluacion adversaria demostro que
el guion destruia contenido por caminos que las pruebas anteriores no tocaban:
el `replace` asimetrico con mas parrafos en el markdown (perdio la compuerta
ejecutable del 4.1.9), el aplanado de formato contado como correccion, y el
cotejo que daba «todo igual» sobre un parrafo vaciado.
"""

from __future__ import annotations

import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "docs/tesis"))

import extraer  # noqa: E402
import ronda6  # noqa: E402


def p(*contenido: str) -> str:
    return "<w:p>" + "".join(contenido) + "</w:p>"


def run(texto: str, rpr: str = "") -> str:
    return f"<w:r>{rpr}<w:t>{texto}</w:t></w:r>"


_CABECERA = (
    '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\r\n'
    '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"'
    ' xmlns:wp="http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing">'
)
"""La cabecera real de un `document.xml`, con declaracion y espacios de nombres.

El ayudante no la llevaba, y eso hizo pasar la prueba del alta al principio del
cuerpo con el documento destruido: sin declaracion no habia preambulo delante del
cual colar el parrafo, y sin espacios de nombres `ET.fromstring` no se podia usar
para comprobarlo. La prueba afirmaba el orden de los textos con la misma
expresion regular que ignora la anidacion, y salia en verde."""


def cuerpo(*parrafos: str) -> str:
    return _CABECERA + "<w:body>" + "".join(parrafos) + "</w:body></w:document>"


def bien_formado(xml: str) -> ET.Element:
    """El XML analizado de verdad. Revienta si el guion lo partio."""
    return ET.fromstring(xml)


W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"


def parrafos_del_cuerpo(xml: str) -> list[str]:
    """Los parrafos que de verdad cuelgan de `<w:body>`, por el arbol y no por regex."""
    raiz = bien_formado(xml)
    return [
        " ".join("".join(t.itertext()) for t in par.iter(W + "t")).strip()
        for par in raiz.find(W + "body").findall(W + "p")
    ]


def md(*parrafos: str) -> list[str]:
    return list(parrafos)


CURSIVA = "<w:rPr><w:i/></w:rPr>"
NEGRITA = "<w:rPr><w:b/></w:rPr>"


# --- lo que hace -----------------------------------------------------------


def test_reescribe_conservando_el_formato():
    xml = cuerpo(p(run("texto viejo", NEGRITA)))
    nuevo, cuenta = ronda6.aplicar(xml, md("texto nuevo"))
    assert cuenta["cambiados"] == 1
    assert ronda6.texto_de(nuevo) == "texto nuevo"
    assert "<w:b/>" in nuevo, "el formato del run portador debe sobrevivir a la reescritura"


def test_une_los_runs_en_uno_sin_partir_palabras():
    """Word parte una palabra en varios runs al corregir ortografia.

    Repartir el texto nuevo entre los runs viejos por posicion es lo que produce
    una palabra en dos tipografias; se funden a proposito.
    """
    xml = cuerpo(p(run("pro"), run("ceden"), run("cia")))
    assert ronda6.texto_de(xml) == "procedencia", "los tres runs ya leen una sola palabra"
    nuevo, cuenta = ronda6.aplicar(xml, md("procedencia documental"))
    assert cuenta["cambiados"] == 1
    assert ronda6.texto_de(nuevo) == "procedencia documental"
    assert len(re.findall(r"<w:r[ >]", nuevo)) == 1


def test_conserva_el_salto_y_el_tabulador():
    """Viven en runs sin `<w:t>` y no se barren al reescribir.

    El tabulador estuvo roto y la prueba no lo veia: `_TEXTO` era `<w:t[^>]*>`,
    que casa con `<w:tab/>`, de modo que el run del tabulador pasaba por run de
    texto y se eliminaba. La prueba solo ejercitaba `<w:br/>`, que sobrevivia.
    """
    for vacio in ("<w:br/>", "<w:tab/>", "<w:noBreakHyphen/>"):
        xml = cuerpo(p(run("antes"), f"<w:r>{vacio}</w:r>", run("despues")))
        nuevo, cuenta = ronda6.aplicar(xml, md("una sola linea"))
        assert cuenta["cambiados"] == 1
        assert vacio in nuevo, f"{vacio} no sobrevivio a la reescritura"


@pytest.mark.parametrize("etiqueta", ["<w:tab/>", "<w:tbl>", "<w:tc>", "<w:tblGrid>"])
def test_la_expresion_del_texto_no_casa_con_lo_que_no_es_texto(etiqueta):
    assert not ronda6._TEXTO.search(etiqueta), f"{etiqueta} no es un `<w:t>`"


def test_borra_el_parrafo_que_el_markdown_ya_no_trae():
    xml = cuerpo(p(run("uno")), p(run("dos")), p(run("tres")))
    nuevo, cuenta = ronda6.aplicar(xml, md("uno", "tres"))
    assert cuenta["borrados"] == 1
    assert cuenta["cambiados"] == 0, "no debe reescribir lo que solo habia que borrar"
    assert len(re.findall(r"<w:p[ >]", nuevo)) == 2
    assert "dos" not in nuevo


def test_un_bloque_que_se_acorta_se_reescribe_y_se_recorta():
    """El caso de la cirugia de un capitulo: ocho parrafos pasan a tres."""
    xml = cuerpo(*[p(run(f"viejo {n}")) for n in range(8)])
    nuevo, cuenta = ronda6.aplicar(xml, md("nuevo a", "nuevo b", "nuevo c"))
    assert (cuenta["cambiados"], cuenta["borrados"], cuenta["sin_aplicar"]) == (3, 5, 0)
    assert len(re.findall(r"<w:p[ >]", nuevo)) == 3


def test_el_documento_sin_cambios_sale_identico():
    xml = cuerpo(p(run("uno")), p(run("dos")))
    nuevo, cuenta = ronda6.aplicar(xml, md("uno", "dos"))
    assert nuevo == xml
    assert cuenta["cambiados"] == cuenta["borrados"] == cuenta["anadidos"] == 0
    assert cuenta["iguales"] == 2 and not cuenta["residuo"]


# --- las altas: el camino que perdia un parrafo ----------------------------


def test_un_bloque_que_crece_no_pierde_el_ultimo_parrafo():
    """El defecto que destruyo la compuerta ejecutable del 4.1.9.

    `difflib` entrega dos parrafos del documento contra tres del markdown como un
    `replace` asimetrico. La primera version emparejaba los dos primeros por
    posicion y dejaba el tercero «sin aplicar»: el parrafo que el documento tenia
    en segundo lugar se sobrescribia con el texto del segundo del markdown, y el
    tercero -el que de verdad habia que conservar- no entraba nunca.
    """
    xml = cuerpo(p(run("intro")), p(run("viejo a")), p(run("viejo b")), p(run("cierre")))
    nuevo, cuenta = ronda6.aplicar(xml, md("intro", "nuevo a", "nuevo b", "nuevo c", "cierre"))
    assert cuenta["anadidos"] == 1
    assert cuenta["sin_aplicar"] == 0
    textos = [ronda6.texto_de(m.group(0)) for m in ronda6._PARRAFO.finditer(nuevo)]
    assert textos == ["intro", "nuevo a", "nuevo b", "nuevo c", "cierre"]


def test_el_parrafo_anadido_hereda_el_estilo_del_vecino():
    """El estilo no se adivina: el parrafo de al lado lo tiene."""
    vineta = "<w:pPr><w:pStyle w:val=\"ListParagraph\"/><w:numPr><w:numId w:val=\"1\"/></w:numPr></w:pPr>"
    xml = cuerpo(p(vineta, run("P1 · prediccion")), p(run("cierre")))
    nuevo, cuenta = ronda6.aplicar(xml, md("P1 · prediccion", "P2 · prediccion", "cierre"))
    assert cuenta["anadidos"] == 1
    puesto = [m.group(0) for m in ronda6._PARRAFO.finditer(nuevo)][1]
    assert "P2" in puesto and 'w:numId w:val="1"' in puesto


def test_el_parrafo_anadido_no_hereda_el_fin_de_seccion():
    """Duplicar un `sectPr` parte el documento en dos secciones donde habia una."""
    fin = "<w:pPr><w:sectPr><w:pgSz w:orient=\"landscape\"/></w:sectPr></w:pPr>"
    xml = cuerpo(p(fin, run("fin de bloque")))
    nuevo, cuenta = ronda6.aplicar(xml, md("fin de bloque", "parrafo nuevo"))
    assert cuenta["anadidos"] == 1
    assert len(re.findall(r"<w:sectPr", nuevo)) == 1


def test_el_alta_detras_de_un_intocable_se_informa_en_vez_de_colarse():
    fig = p("<w:r><w:drawing><wp:inline/></w:drawing></w:r>")
    xml = cuerpo(fig)
    nuevo, cuenta = ronda6.aplicar(xml, md("", "pie de figura nuevo"))
    assert cuenta["anadidos"] == 1, "hereda del propio vecino, que es el unico que hay"
    assert "pie de figura nuevo" in nuevo


def test_el_alta_al_principio_del_cuerpo_cae_dentro_del_cuerpo():
    """El alta de clave -1 se emitia antes del preambulo del XML.

    El parrafo quedaba delante de `<?xml?>` y de `<w:document>`, el fichero no
    abria -«unbound prefix»- y `ronda6` informaba exito y devolvia 0. Lo contenia
    la compuerta siguiente; ejecutado solo, como su propia linea de uso invita,
    destruia el documento en silencio.
    """
    xml = cuerpo(p(run("primero")))
    nuevo, cuenta = ronda6.aplicar(xml, md("titulo nuevo", "primero"))
    assert cuenta["anadidos"] == 1
    assert nuevo.startswith("<?xml"), "el preambulo va primero"
    assert parrafos_del_cuerpo(nuevo) == ["titulo nuevo", "primero"]


def test_un_parrafo_vacio_del_markdown_no_crea_un_parrafo():
    xml = cuerpo(p(run("uno")))
    nuevo, cuenta = ronda6.aplicar(xml, md("uno", "", ""))
    assert cuenta["anadidos"] == 0
    assert len(re.findall(r"<w:p[ >]", nuevo)) == 1


# --- el formato que no se aplana en silencio -------------------------------


def test_se_niega_a_aplanar_el_formato_mixto():
    """El caso real: una cita en cursiva al final de un parrafo en redonda.

    Fundir los runs en uno habria entregado al jurado el parrafo entero en
    redonda, y el recuento habria dicho «corregido».
    """
    xml = cuerpo(p(run("Las metricas son las siguientes. "), run("No se instrumenta.", CURSIVA)))
    nuevo, cuenta = ronda6.aplicar(xml, md("Las metricas cambian. No se instrumenta."))
    assert cuenta["cambiados"] == 0
    assert cuenta["sin_aplicar"] == 1
    assert nuevo == xml
    assert any("formato mixto" in r for r in cuenta["residuo"])


def test_con_el_formato_declarado_si_reescribe():
    xml = cuerpo(p(run("Las metricas son las siguientes. "), run("No se instrumenta.", CURSIVA)))
    nuevo, cuenta = ronda6.aplicar(xml, md("Las metricas cambian. *No se instrumenta.*"))
    assert cuenta["cambiados"] == 1
    assert "<w:i/>" in nuevo
    assert ronda6.texto_de(nuevo) == "Las metricas cambian. No se instrumenta."


def test_el_enfasis_del_markdown_no_llega_como_asteriscos():
    """Sin traducirlo, el jurado lee los asteriscos."""
    xml = cuerpo(p(run("algo")))
    nuevo, cuenta = ronda6.aplicar(xml, md("la afirmacion **central** del trabajo"))
    assert cuenta["cambiados"] == 1
    assert "*" not in ronda6.texto_de(nuevo)
    assert "<w:b/>" in nuevo
    assert ronda6.texto_de(nuevo) == "la afirmacion central del trabajo"


def test_el_enfasis_no_contagia_al_resto_del_parrafo():
    xml = cuerpo(p(run("algo")))
    nuevo, _ = ronda6.aplicar(xml, md("normal **fuerte** normal"))
    runs = re.findall(r"<w:r>.*?</w:r>", nuevo, re.S)
    assert len(runs) == 3
    assert [("<w:b/>" in r) for r in runs] == [False, True, False]


def test_un_titulo_en_negrita_no_pierde_la_negrita_al_corregirlo():
    """El formato predominante no se le quita.

    Quitarlo -lo que hacia la primera version- entregaba el documento con los
    titulos en redonda: en un titulo la negrita es el formato del parrafo, no un
    enfasis dentro de el. El `**` del markdown no anade una segunda etiqueta.
    """
    xml = cuerpo(p(run("4.1 Marco conceptual", NEGRITA)))
    nuevo, cuenta = ronda6.aplicar(xml, md("4.1 **Marco** conceptual"))
    assert cuenta["cambiados"] == 1
    assert ronda6.texto_de(nuevo) == "4.1 Marco conceptual"
    for r in re.findall(r"<w:r>.*?</w:r>", nuevo, re.S):
        assert r.count("<w:b/>") == 1, "ni se pierde la negrita ni se duplica la etiqueta"


def test_un_asterisco_sin_pareja_se_queda_como_esta():
    xml = cuerpo(p(run("algo")))
    nuevo, cuenta = ronda6.aplicar(xml, md("el producto 3 * 4 y nada mas"))
    assert cuenta["cambiados"] == 1
    assert ronda6.texto_de(nuevo) == "el producto 3 * 4 y nada mas"


# --- los vetos -------------------------------------------------------------

CAMPO = p("<w:r><w:fldChar w:fldCharType=\"begin\"/></w:r>", run("1. Introduccion\t7"))
DIBUJO = p("<w:r><w:drawing><wp:inline/></w:drawing></w:r>")
SECCION = p("<w:pPr><w:sectPr><w:pgSz w:orient=\"landscape\"/></w:sectPr></w:pPr>", run("fin"))
MARCADOR = p("<w:bookmarkStart w:id=\"3\" w:name=\"_Toc1\"/>", run("4.1 Marco conceptual"))
NOTA = p(run("con nota"), "<w:r><w:footnoteReference w:id=\"4\"/></w:r>")
COMENTARIO = p("<w:commentRangeStart w:id=\"1\"/>", run("comentado"))


@pytest.mark.parametrize(
    "parrafo,veto",
    [
        (CAMPO, "campo"),
        (DIBUJO, "imagen"),
        (SECCION, "fin de seccion"),
        (MARCADOR, "marcador"),
        (NOTA, "nota al pie"),
        (COMENTARIO, "comentario"),
    ],
    ids=["campo", "dibujo", "fin-de-seccion", "marcador", "nota-al-pie", "comentario"],
)
def test_no_borra_lo_que_sostiene_la_estructura(parrafo, veto):
    xml = cuerpo(p(run("antes")), parrafo, p(run("despues")))
    antes = len(re.findall(r"<w:p[ >]", xml))
    nuevo, cuenta = ronda6.aplicar(xml, md("antes", "despues"))
    assert cuenta["borrados"] == 0, f"borro un parrafo con {veto}"
    assert cuenta["saltados"] == 1
    assert len(re.findall(r"<w:p[ >]", nuevo)) == antes
    assert any(veto.split()[0] in r for r in cuenta["residuo"]), "un veto callado no sirve"


@pytest.mark.parametrize("parrafo", [CAMPO, DIBUJO], ids=["campo", "dibujo"])
def test_no_reescribe_el_campo_ni_la_figura(parrafo):
    """La tabla de contenido la gobierna `tabla_de_contenido.py`.

    Reescribirle el texto a mano romperia la compuerta que compara cada entrada
    con la pagina en que ese apartado cae de verdad.
    """
    xml = cuerpo(parrafo)
    nuevo, cuenta = ronda6.aplicar(xml, md("otra cosa por completo"))
    assert (cuenta["cambiados"], cuenta["saltados"]) == (0, 1)
    assert nuevo == xml


def test_no_borra_un_parrafo_de_tabla_aunque_la_celda_tenga_otro():
    """El veto es a todo parrafo en tabla, no solo al que vaciaria la celda.

    Es mas restrictivo de lo que Word exige, y a proposito: distinguir cuantos
    parrafos quedan en la celda pide seguir la anidacion de `w:tc`, y el error
    produce un fichero que no abre.
    """
    celda = "<w:tbl><w:tr><w:tc>" + p(run("celda uno")) + p(run("celda dos")) + "</w:tc></w:tr></w:tbl>"
    xml = cuerpo(p(run("antes")), celda, p(run("despues")))
    nuevo, cuenta = ronda6.aplicar(xml, md("antes", "celda uno", "despues"))
    assert cuenta["borrados"] == 0
    assert cuenta["saltados"] == 1
    assert "celda dos" in nuevo


def test_el_parrafo_de_tabla_si_se_puede_reescribir():
    """El veto es al borrado, no a la correccion: una errata en una celda se corrige."""
    xml = cuerpo("<w:tbl><w:tr><w:tc>" + p(run("Precision")) + "</w:tc></w:tr></w:tbl>")
    nuevo, cuenta = ronda6.aplicar(xml, md("Precision (%)"))
    assert cuenta["cambiados"] == 1
    assert "Precision (%)" in nuevo


def test_la_tabla_cerrada_no_contagia_a_lo_que_sigue():
    xml = cuerpo(
        "<w:tbl><w:tr><w:tc>" + p(run("celda")) + "</w:tc></w:tr></w:tbl>",
        p(run("fuera uno")),
        p(run("fuera dos")),
    )
    _, cuenta = ronda6.aplicar(xml, md("celda", "fuera dos"))
    assert cuenta["borrados"] == 1


def test_la_tabla_anidada_se_cuenta_por_profundidad():
    """Con paridad, cerrar la interior dejaria fuera lo que sigue dentro."""
    interior = "<w:tbl><w:tr><w:tc>" + p(run("interior")) + "</w:tc></w:tr></w:tbl>"
    xml = cuerpo(
        "<w:tbl><w:tr><w:tc>" + interior + p(run("exterior")) + "</w:tc></w:tr></w:tbl>",
        p(run("fuera")),
    )
    _, cuenta = ronda6.aplicar(xml, md("interior", "fuera"))
    assert cuenta["borrados"] == 0, "«exterior» sigue dentro de la tabla de fuera"
    assert cuenta["saltados"] == 1


def test_la_tabla_autocerrada_no_abre_anidacion():
    xml = cuerpo("<w:tbl/>", p(run("uno")), p(run("dos")))
    _, cuenta = ronda6.aplicar(xml, md("uno"))
    assert cuenta["borrados"] == 1, "una `<w:tbl/>` vacia no mete a nadie en una tabla"


# --- el sello: lo que sustituyo a la cota del 34 % --------------------------


def _sellar(tmp_path: Path, xml: str) -> tuple[Path, Path]:
    ruta_xml = tmp_path / "document.xml"
    ruta_xml.write_text(xml, encoding="utf8")
    ruta_md = tmp_path / "informe.md"
    assert extraer.main([str(ruta_xml), "escribir", str(ruta_md)]) == 0
    return ruta_xml, ruta_md


def test_el_sello_deja_pasar_el_markdown_que_salio_de_este_documento(tmp_path):
    ruta_xml, ruta_md = _sellar(tmp_path, cuerpo(p(run("uno")), p(run("dos"))))
    ruta_md.write_text("uno corregido\n\ndos", encoding="utf8")
    assert ronda6.main([str(ruta_xml), str(ruta_md)]) == 0
    assert "uno corregido" in ruta_xml.read_text(encoding="utf8")


def test_el_sello_detiene_el_markdown_de_otra_version(tmp_path):
    """Lo que la cota del 34 % no hacia.

    Se midio: `informe_v13.md`, de la version anterior del informe, movia el
    4,5 % de los parrafos -las versiones consecutivas de una tesis son casi
    identicas- y la cota lo habria aplicado sobre el documento equivocado.
    """
    ruta_xml, ruta_md = _sellar(tmp_path, cuerpo(*[p(run(f"parrafo {n}")) for n in range(40)]))
    original = ruta_xml.read_text(encoding="utf8")
    ruta_xml.write_text(original.replace("parrafo 7", "parrafo siete"), encoding="utf8")
    tocado = ruta_xml.read_text(encoding="utf8")

    assert ronda6.main([str(ruta_xml), str(ruta_md)]) == 1
    assert ruta_xml.read_text(encoding="utf8") == tocado, "un rechazo no deja el XML a medias"


def test_sin_sello_no_corre(tmp_path):
    ruta_xml = tmp_path / "document.xml"
    ruta_xml.write_text(cuerpo(p(run("uno"))), encoding="utf8")
    ruta_md = tmp_path / "informe.md"
    ruta_md.write_text("otra cosa", encoding="utf8")
    assert ronda6.main([str(ruta_xml), str(ruta_md)]) == 1
    assert "otra cosa" not in ruta_xml.read_text(encoding="utf8")


def test_sin_markdown_no_hace_nada(tmp_path):
    ruta_xml = tmp_path / "document.xml"
    ruta_xml.write_text(cuerpo(p(run("uno"))), encoding="utf8")
    assert ronda6.main([str(ruta_xml), str(tmp_path / "no_existe.md")]) == 0


def test_el_escapado_sobrevive_al_viaje():
    """`&`, `<` y `>` en el markdown no pueden entrar crudos en el XML."""
    xml = cuerpo(p(run("algo")))
    nuevo, cuenta = ronda6.aplicar(xml, md("Bronze & Silver <no es una etiqueta>"))
    assert cuenta["cambiados"] == 1
    assert "&amp;" in nuevo and "&lt;no" in nuevo
    assert ronda6.texto_de(nuevo) == "Bronze & Silver <no es una etiqueta>"


# --- lo que la segunda pasada de evaluacion encontro -----------------------


def test_todo_lo_que_sale_de_aplicar_es_xml_valido():
    """La red de seguridad que faltaba.

    Las pruebas afirmaban el orden de los textos con la misma expresion regular
    que el guion usa, de modo que un documento partido pasaba: la expresion no
    mira la anidacion. Aqui se analiza el arbol.
    """
    casos = [
        (cuerpo(p(run("uno")), p(run("dos"))), md("cero", "uno", "dos")),          # alta al principio
        (cuerpo(p(run("uno")), p(run("dos"))), md("uno", "medio", "dos")),         # alta en medio
        (cuerpo(p(run("uno")), p(run("dos"))), md("uno", "dos", "final")),         # alta al final
        (cuerpo(p(run("uno")), p(run("dos")), p(run("tres"))), md("uno")),         # dos bajas
        (cuerpo(p(run("uno"))), md("uno **fuerte** y *suave*")),                   # enfasis
        (cuerpo(SECCION, p(run("tras la seccion"))), md("fin", "nuevo", "tras la seccion")),
    ]
    for xml, parrafos in casos:
        nuevo, _ = ronda6.aplicar(xml, parrafos)
        bien_formado(nuevo)


def test_no_pone_un_alta_dentro_del_campo_del_indice():
    """La tabla de contenido del documento real es UN campo del parrafo 70 al 137.

    Un parrafo colado ahi dentro lo descarta Word al refrescar el campo, y el
    editor no sabria por que su correccion no aparece.
    """
    abre = p("<w:r><w:fldChar w:fldCharType=\"begin\"/></w:r>", run("TOC"))
    medio = p(run("1. Introduccion\t7"))
    cierra = p("<w:r><w:fldChar w:fldCharType=\"end\"/></w:r>", run("fin"))
    xml = cuerpo(abre, medio, cierra, p(run("cuerpo")))
    nuevo, cuenta = ronda6.aplicar(xml, md("TOC", "1. Introduccion\t7", "colado", "fin", "cuerpo"))
    assert cuenta["anadidos"] == 0
    assert cuenta["sin_aplicar"] == 1
    assert "colado" not in nuevo
    assert any("dentro de un campo" in r for r in cuenta["residuo"])
    bien_formado(nuevo)


def test_el_alta_tras_el_campo_cerrado_si_entra():
    """El veto es al interior del campo, no a todo lo que venga despues."""
    cierra = p("<w:r><w:fldChar w:fldCharType=\"begin\"/></w:r>",
               "<w:r><w:fldChar w:fldCharType=\"end\"/></w:r>", run("indice"))
    xml = cuerpo(cierra, p(run("cuerpo")))
    nuevo, cuenta = ronda6.aplicar(xml, md("indice", "nuevo", "cuerpo"))
    assert cuenta["anadidos"] == 1
    assert "nuevo" in nuevo
    bien_formado(nuevo)


@pytest.mark.parametrize(
    "texto", ["la afirmacion ***central*** del trabajo", "**a *b* c**"],
    ids=["triple", "anidado"],
)
def test_se_niega_al_enfasis_que_no_sabe_traducir(texto):
    """`***x***` fugaba asteriscos al documento y el cotejo no podia verlo.

    La expresion lo casaba como negrita de `*x` y dejaba el cierre suelto, de modo
    que el jurado leia `*x*`; y como el cotejo compara el markdown ya desmarcado,
    los dos lados decian lo mismo y la compuerta salia en verde.
    """
    assert ronda6.marcas_dudosas(texto)
    xml = cuerpo(p(run("algo")))
    nuevo, cuenta = ronda6.aplicar(xml, md(texto))
    assert cuenta["cambiados"] == 0 and cuenta["sin_aplicar"] == 1
    assert "*" not in ronda6.texto_de(nuevo)
    assert nuevo == xml


def test_una_marca_ajena_no_levanta_el_veto_de_los_otros_formatos():
    """El veto comparaba «hay alguna marca», no «sobreviven los formatos».

    Con tres formatos y un `**` puesto en otro sitio, el parrafo perdia el
    subindice y la cursiva, se contaba como corregido y no dejaba residuo.
    """
    sub = "<w:rPr><w:vertAlign w:val=\"subscript\"/></w:rPr>"
    xml = cuerpo(p(run("H"), run("2", sub), run("O es agua", CURSIVA)))
    nuevo, cuenta = ronda6.aplicar(xml, md("**H** 2 O es agua"))
    assert cuenta["cambiados"] == 0
    assert cuenta["sin_aplicar"] == 1
    assert "subscript" in nuevo and "<w:i/>" in nuevo
    assert any("formato mixto" in r for r in cuenta["residuo"])


def test_el_sello_vacio_da_un_mensaje_y_no_una_traza(tmp_path, capsys):
    ruta_xml, ruta_md = _sellar(tmp_path, cuerpo(p(run("uno"))))
    ronda6.ruta_del_sello(ruta_md).write_text("   \n", encoding="utf8")
    ruta_md.write_text("uno corregido", encoding="utf8")
    assert ronda6.main([str(ruta_xml), str(ruta_md)]) == 1
    assert "esta vacio" in capsys.readouterr().err
    assert "uno corregido" not in ruta_xml.read_text(encoding="utf8")


def test_el_cotejo_no_exime_un_pie_de_figura(tmp_path):
    """La exencion preguntaba por `intocable()`, que cubre campos y figuras.

    Eran 42 parrafos de figura de mas, y con ellos una correccion sobre un pie de
    figura salia en verde, contada entre las «entradas de indice eximidas».
    """
    documento = [("uno", False), ("Figura 7. Censo de violaciones nativas.", False), ("tres", False)]
    faltan, eximidos = extraer.diferencias(
        documento, ["uno", "Figura 7. TEXTO QUE EL EDITOR CORRIGIO", "tres"]
    )
    assert eximidos == 0
    assert len(faltan) == 1 and "EDITOR CORRIGIO" in faltan[0]


def test_el_cotejo_si_exime_la_entrada_del_indice():
    documento = [("uno", False), ("4.1MARCO CONCEPTUAL13", True), ("tres", False)]
    faltan, eximidos = extraer.diferencias(documento, ["uno", "4.1MARCO CONCEPTUAL9", "tres"])
    assert (faltan, eximidos) == ([], 1)


def test_el_cotejo_ve_el_parrafo_que_el_editor_vacio():
    """El falso «todo igual» de la primera version, con la cabecera real."""
    documento = [("uno", False), ("TEXTO QUE EL EDITOR QUISO BORRAR", False), ("tres", False)]
    faltan, _ = extraer.diferencias(documento, ["uno", "", "tres"])
    assert len(faltan) == 1 and "QUISO BORRAR" in faltan[0]


# --- resellar: llevar las correcciones a una base nueva --------------------


def test_escribir_no_sobrescribe_un_markdown_con_correcciones(tmp_path, capsys):
    """«escribir» era la unica salida cuando un guion de ronda cambiaba, y borraba
    las correcciones: la misma destruccion de trabajo que esta tuberia dejo de hacer."""
    ruta_xml, ruta_md = _sellar(tmp_path, cuerpo(p(run("uno"))))
    ruta_md.write_text("uno corregido a mano", encoding="utf8")
    assert extraer.main([str(ruta_xml), "escribir", str(ruta_md)]) == 1
    assert ruta_md.read_text(encoding="utf8") == "uno corregido a mano"
    assert "resellar" in capsys.readouterr().err


def test_resellar_lleva_las_correcciones_a_la_base_nueva(tmp_path):
    """El caso real: `ronda3.py` aprendio a emitir una fila y el sello caduco."""
    ruta_xml, ruta_md = _sellar(tmp_path, cuerpo(p(run("uno")), p(run("dos"))))
    ruta_md.write_text("uno corregido\n\ndos", encoding="utf8")

    # El guion de ronda ahora emite un parrafo mas.
    ruta_xml.write_text(cuerpo(p(run("uno")), p(run("dos")), p(run("fila nueva"))), encoding="utf8")
    assert ronda6.main([str(ruta_xml), str(ruta_md)]) == 1, "el sello caducado detiene ronda6"

    assert extraer.main([str(ruta_xml), "resellar", str(ruta_md)]) == 0
    assert ruta_md.read_text(encoding="utf8").split("\n\n") == ["uno corregido", "dos", "fila nueva"]
    assert ronda6.main([str(ruta_xml), str(ruta_md)]) == 0
    assert "uno corregido" in ruta_xml.read_text(encoding="utf8")
    assert "fila nueva" in ruta_xml.read_text(encoding="utf8")


def test_resellar_con_conflicto_no_sella_y_deja_las_marcas(tmp_path, capsys):
    """Sellar con un conflicto sin resolver entregaria un documento con `<<<<<<<` dentro."""
    ruta_xml, ruta_md = _sellar(tmp_path, cuerpo(p(run("uno")), p(run("dos"))))
    sello_viejo = ronda6.ruta_del_sello(ruta_md).read_text(encoding="utf8")
    ruta_md.write_text("uno segun el editor\n\ndos", encoding="utf8")
    ruta_xml.write_text(cuerpo(p(run("uno segun el guion")), p(run("dos"))), encoding="utf8")

    assert extraer.main([str(ruta_xml), "resellar", str(ruta_md)]) == 1
    assert "<<<<<<<" in ruta_md.read_text(encoding="utf8")
    assert ronda6.ruta_del_sello(ruta_md).read_text(encoding="utf8") == sello_viejo
    assert "conflicto" in capsys.readouterr().err
    assert ronda6.main([str(ruta_xml), str(ruta_md)]) == 1, "sin resolver, la construccion no sigue"


def test_resellar_sin_base_lo_dice_en_vez_de_fusionar_a_ciegas(tmp_path, capsys):
    ruta_xml, ruta_md = _sellar(tmp_path, cuerpo(p(run("uno"))))
    extraer.ruta_de_la_base(ruta_md).unlink()
    assert extraer.main([str(ruta_xml), "resellar", str(ruta_md)]) == 1
    assert "no hay base" in capsys.readouterr().err


# --- lo que la tercera pasada de evaluacion encontro -----------------------


@pytest.mark.parametrize("control", ["\x00", "\x01", "\x08", "\x0e", "\x1b"])
def test_un_caracter_de_control_no_rompe_el_documento(control):
    """`_escapar` los dejaba pasar: no son `&`, `<` ni `>`.

    El `document.xml` resultante daba «not well-formed» con `sin_aplicar` en cero
    y el residuo vacio, en altas y en reescrituras. Entran por un copiar y pegar.

    Los de esta lista son los que sobreviven a la normalizacion. `\x0b`, `\x0c` y
    `\x1c`-`\x1f` los cuenta `str.split` como espacio en blanco y desaparecen antes
    de llegar al XML; el veto los nombra igual, porque depender de ese detalle de
    la biblioteca para que el documento abra no es una garantia.
    """
    xml = cuerpo(p(run("uno")), p(run("dos")))
    for parrafos in (md(f"uno{control}malo", "dos"), md("uno", f"alta{control}mala", "dos")):
        nuevo, cuenta = ronda6.aplicar(xml, parrafos)
        bien_formado(nuevo)
        assert cuenta["sin_aplicar"] == 1
        assert any("XML no admite" in r for r in cuenta["residuo"])


@pytest.mark.parametrize("vivo", ["\t", "\n", "\r"])
def test_el_tabulador_y_el_salto_de_linea_si_pasan(vivo):
    assert not ronda6.caracteres_prohibidos(f"antes{vivo}despues")


@pytest.mark.parametrize(
    "texto", ["a * b *c* d", "x *y* z * w", "el **fuerte** y un * suelto"],
    ids=["antes", "despues", "con-negrita"],
)
def test_se_niega_al_asterisco_impar_junto_a_un_enfasis(texto):
    """Se emparejaba con la marca real: la cursiva caia sobre el tramo equivocado
    y el asterisco sobrante llegaba al jurado. Y no lo veia nadie, porque
    `sin_marcas` se equivoca igual y el cotejo compara los dos lados desmarcados.
    """
    assert ronda6.marcas_dudosas(texto)
    nuevo, cuenta = ronda6.aplicar(cuerpo(p(run("algo"))), md(texto))
    assert cuenta["sin_aplicar"] == 1 and cuenta["cambiados"] == 0


def test_el_asterisco_solo_sin_enfasis_sigue_pasando():
    """El caso legitimo que el veto no debe tocar: una llamada, un producto."""
    assert not ronda6.marcas_dudosas("el producto 3 * 4 y nada mas")
    nuevo, cuenta = ronda6.aplicar(cuerpo(p(run("algo"))), md("el producto 3 * 4 y nada mas"))
    assert cuenta["cambiados"] == 1
    assert ronda6.texto_de(nuevo) == "el producto 3 * 4 y nada mas"


def test_la_negrita_apagada_no_es_el_mismo_adorno_que_la_encendida():
    """La base trae 290 `<w:b w:val="false"/>`; contarlas como negrita confundia
    «en negrita» con «negrita explicitamente quitada» y perdia el apagado."""
    apagada = '<w:rPr><w:b w:val="false"/></w:rPr>'
    xml = cuerpo(p(run("fuerte", NEGRITA), run(" y flojo", apagada)))
    nuevo, cuenta = ronda6.aplicar(xml, md("fuerte y flojo, corregido"))
    assert cuenta["cambiados"] == 0 and cuenta["sin_aplicar"] == 1
    assert 'w:val="false"' in nuevo
    for etiqueta, esperado in (('<w:b/>', True), ('<w:b w:val="false"/>', False),
                               ('<w:i w:val="0"/>', False), ('<w:b w:val="true"/>', True)):
        assert ronda6._encendido(etiqueta) is esperado, etiqueta


def test_resellar_se_niega_si_la_base_no_es_la_del_sello(tmp_path, capsys):
    """El ultimo camino de destruccion silenciosa, y entraba por la puerta nueva.

    Con la base desincronizada, la fusion a tres bandas da por aplicada una
    correccion que no esta: sale sin conflicto, con codigo 0 y con un sello que
    valida, y la correccion del editor se pierde sin que nadie lo note.
    """
    ruta_xml, ruta_md = _sellar(tmp_path, cuerpo(p(run("uno")), p(run("dos"))))
    ruta_md.write_text("uno CORREGIDO\n\ndos", encoding="utf8")
    # Alguien toca la base -o la perturba una fusion de ramas- y ya trae la correccion.
    extraer.ruta_de_la_base(ruta_md).write_text("uno CORREGIDO\n\ndos", encoding="utf8")
    ruta_xml.write_text(cuerpo(p(run("uno")), p(run("dos")), p(run("tres"))), encoding="utf8")

    assert extraer.main([str(ruta_xml), "resellar", str(ruta_md)]) == 1
    assert "no es la base" in capsys.readouterr().err
    assert "uno CORREGIDO" in ruta_md.read_text(encoding="utf8"), "no se pierde la correccion"


# --- el estilo sigue al contenido ------------------------------------------

TITULO4 = '<w:pPr><w:pStyle w:val="Ttulo4"/></w:pPr>'


def test_un_titulo_cuyo_texto_pasa_a_prosa_deja_de_ser_titulo():
    """Ocho parrafos del 4.1 salieron en negrita con doscientas veinte palabras.

    La cirugia fusiono subapartados: donde `base.docx` tenia un titulo de nivel 4
    seguido de su prosa, el markdown pasa a traer prosa en la posicion del titulo.
    Se reescribia el texto y el estilo sobrevivia, de modo que el documento salia
    con parrafos de cien palabras numerados como 4.1.1.1, y la tuberia no se
    quejaba.
    """
    largo = " ".join(["palabra"] * 40) + "."
    xml = cuerpo("<w:p>" + TITULO4 + run("Definicion y alcance") + "</w:p>")
    nuevo, cuenta = ronda6.aplicar(xml, md(largo))
    assert cuenta["cambiados"] == 1 and cuenta["degradados"] == 1
    assert "Ttulo4" not in nuevo
    assert any("pasa a cuerpo" in r for r in cuenta["residuo"]), "un cambio callado no sirve"
    bien_formado(nuevo)


def test_un_titulo_que_sigue_siendo_titulo_conserva_su_estilo():
    """El veto es a la prosa, no a corregirle una errata a un titulo."""
    xml = cuerpo("<w:p>" + TITULO4 + run("Definicion y alcanze") + "</w:p>")
    nuevo, cuenta = ronda6.aplicar(xml, md("Definicion y alcance"))
    assert cuenta["cambiados"] == 1 and cuenta["degradados"] == 0
    assert '<w:pStyle w:val="Ttulo4"/>' in nuevo


def test_el_umbral_tiene_margen_sobre_el_titulo_mas_largo():
    """`base.docx` trae 46 titulos de nivel 4 y el mas largo tiene diez palabras."""
    assert ronda6.PALABRAS_DE_TITULO == 15
    diez = "Definicion el contrato como acuerdo formal entre productor y consumidor final"
    assert len(diez.split()) == 11
    xml = cuerpo("<w:p>" + TITULO4 + run("algo") + "</w:p>")
    _, cuenta = ronda6.aplicar(xml, md(diez))
    assert cuenta["degradados"] == 0, "un titulo de once palabras sigue siendo un titulo"


def test_un_alta_de_prosa_no_hereda_el_estilo_de_titulo_del_vecino():
    """El mismo defecto por la puerta del alta en vez de la reescritura."""
    largo = " ".join(["palabra"] * 40) + "."
    xml = cuerpo("<w:p>" + TITULO4 + run("Alcance del predicado") + "</w:p>")
    nuevo, cuenta = ronda6.aplicar(xml, md("Alcance del predicado", largo))
    assert cuenta["anadidos"] == 1
    puesto = [m.group(0) for m in ronda6._PARRAFO.finditer(nuevo)][1]
    assert "Ttulo4" not in puesto
    assert '<w:pStyle w:val="Ttulo4"/>' in nuevo, "el titulo original sigue siendo titulo"


def test_un_alta_corta_si_puede_heredar_el_titulo():
    """Un subtitulo nuevo junto a otro subtitulo es lo que se quiere heredar."""
    xml = cuerpo("<w:p>" + TITULO4 + run("Procedencia de la expectativa") + "</w:p>")
    nuevo, cuenta = ronda6.aplicar(xml, md("Procedencia de la expectativa", "Forma e instancia"))
    assert cuenta["anadidos"] == 1
    puesto = [m.group(0) for m in ronda6._PARRAFO.finditer(nuevo)][1]
    assert '<w:pStyle w:val="Ttulo4"/>' in puesto
