"""La aplicacion de correcciones del markdown al documento.

`ronda6.py` reescribe y borra parrafos de un `.docx` de ciento cincuenta
paginas a partir de un fichero de texto. Un error suyo no se nota: el documento
pesa lo que debe, abre, y le falta un apartado. De ahi que estas pruebas no
comprueben sobre todo lo que hace, sino **lo que se niega a hacer**: cada veto
tiene aqui un parrafo que lo dispara, porque una corrida real puede informar
«0 intocables» y dejar los cuatro vetos sin ejecutar nunca.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "docs/tesis"))

import ronda6  # noqa: E402


def p(*contenido: str) -> str:
    return "<w:p>" + "".join(contenido) + "</w:p>"


def run(texto: str, rpr: str = "") -> str:
    return f"<w:r>{rpr}<w:t>{texto}</w:t></w:r>"


def cuerpo(*parrafos: str) -> str:
    return "<w:document><w:body>" + "".join(parrafos) + "</w:body></w:document>"


def md(*parrafos: str) -> list[str]:
    return list(parrafos)


# --- lo que hace -----------------------------------------------------------


def test_reescribe_conservando_el_formato():
    rpr = "<w:rPr><w:b/><w:sz w:val=\"24\"/></w:rPr>"
    xml = cuerpo(p(run("texto viejo", rpr)))
    nuevo, cuenta = ronda6.aplicar(xml, md("texto nuevo"))
    assert cuenta["cambiados"] == 1
    assert ronda6.texto_de(nuevo) == "texto nuevo"
    assert rpr in nuevo, "el formato del run portador debe sobrevivir a la reescritura"


def test_une_los_runs_en_uno_sin_partir_palabras():
    """Word parte una palabra en varios runs al corregir ortografia.

    Reparar el texto nuevo entre los runs viejos por posicion es lo que produce
    una palabra en dos tipografias; se funden en el primero a proposito.
    """
    xml = cuerpo(p(run("pro"), run("ceden"), run("cia")))
    assert ronda6.texto_de(xml) == "procedencia", "los tres runs ya leen una sola palabra"
    nuevo, cuenta = ronda6.aplicar(xml, md("procedencia documental"))
    assert cuenta["cambiados"] == 1
    assert ronda6.texto_de(nuevo) == "procedencia documental"
    assert len(re.findall(r"<w:r[ >]", nuevo)) == 1


def test_conserva_los_runs_sin_texto():
    """Un `<w:br/>` o un `<w:tab/>` vive en un run sin `<w:t>`: no se barre."""
    xml = cuerpo(p(run("antes"), "<w:r><w:br/></w:r>", run("despues")))
    nuevo, _ = ronda6.aplicar(xml, md("una sola linea"))
    assert "<w:br/>" in nuevo


def test_borra_el_parrafo_que_el_markdown_ya_no_trae():
    xml = cuerpo(p(run("uno")), p(run("dos")), p(run("tres")))
    nuevo, cuenta = ronda6.aplicar(xml, md("uno", "tres"))
    assert cuenta["borrados"] == 1
    assert cuenta["cambiados"] == 0, "no debe reescribir lo que solo habia que borrar"
    assert len(re.findall(r"<w:p[ >]", nuevo)) == 2
    assert "dos" not in nuevo


def test_un_bloque_que_se_acorta_se_reescribe_y_se_recorta():
    """El caso de la cirugia de un capitulo: ocho parrafos pasan a tres.

    `difflib` lo entrega como un `replace` de distinta longitud. Descartarlo
    entero -lo que hacia la primera version- dejaba sin aplicar justamente la
    edicion para la que existe este guion.
    """
    xml = cuerpo(*[p(run(f"viejo {n}")) for n in range(8)])
    nuevo, cuenta = ronda6.aplicar(xml, md("nuevo a", "nuevo b", "nuevo c"))
    assert (cuenta["cambiados"], cuenta["borrados"], cuenta["sin_aplicar"]) == (3, 5, 0)
    assert len(re.findall(r"<w:p[ >]", nuevo)) == 3


def test_no_anade_parrafos_pero_los_cuenta():
    """Un alta exige decidir un estilo; se informa en vez de inventarlo."""
    xml = cuerpo(p(run("uno")), p(run("dos")))
    nuevo, cuenta = ronda6.aplicar(xml, md("uno", "intercalado", "dos"))
    assert cuenta["sin_aplicar"] == 1
    assert len(re.findall(r"<w:p[ >]", nuevo)) == 2
    assert "intercalado" not in nuevo


def test_el_documento_sin_cambios_sale_identico():
    xml = cuerpo(p(run("uno")), p(run("dos")))
    nuevo, cuenta = ronda6.aplicar(xml, md("uno", "dos"))
    assert nuevo == xml
    assert cuenta == {"iguales": 2, "cambiados": 0, "borrados": 0, "saltados": 0, "sin_aplicar": 0}


# --- los cuatro vetos ------------------------------------------------------

CAMPO = p("<w:r><w:fldChar w:fldCharType=\"begin\"/></w:r>", run("1. Introduccion\t7"))
DIBUJO = p("<w:r><w:drawing><wp:inline/></w:drawing></w:r>")
SECCION = p("<w:pPr><w:sectPr><w:pgSz w:orient=\"landscape\"/></w:sectPr></w:pPr>", run("fin de bloque"))
MARCADOR = p("<w:bookmarkStart w:id=\"3\" w:name=\"_Toc1\"/>", run("4.1 Marco conceptual"))


@pytest.mark.parametrize(
    "parrafo,veto",
    [(CAMPO, "campo"), (DIBUJO, "imagen"), (SECCION, "seccion"), (MARCADOR, "marcador")],
    ids=["campo", "dibujo", "fin-de-seccion", "marcador"],
)
def test_no_borra_lo_que_sostiene_la_estructura(parrafo, veto):
    xml = cuerpo(p(run("antes")), parrafo, p(run("despues")))
    antes = len(re.findall(r"<w:p[ >]", xml))
    nuevo, cuenta = ronda6.aplicar(xml, md("antes", "despues"))
    assert cuenta["borrados"] == 0, f"borro un parrafo con {veto}"
    assert cuenta["saltados"] == 1
    assert len(re.findall(r"<w:p[ >]", nuevo)) == antes


@pytest.mark.parametrize("parrafo", [CAMPO, DIBUJO], ids=["campo", "dibujo"])
def test_no_reescribe_el_campo_ni_la_figura(parrafo):
    """La tabla de contenido la gobierna `tabla_de_contenido.py`.

    Reescribirle el texto a mano romperia la compuerta que compara cada entrada
    con la pagina en que ese apartado cae de verdad.
    """
    xml = cuerpo(parrafo)
    nuevo, cuenta = ronda6.aplicar(xml, md("otra cosa por completo"))
    assert cuenta == {"iguales": 0, "cambiados": 0, "borrados": 0, "saltados": 1, "sin_aplicar": 0}
    assert nuevo == xml


def test_no_vacia_una_celda_de_tabla():
    """Word exige al menos un `<w:p>` por celda; una celda vacia no abre."""
    xml = cuerpo(
        p(run("antes")),
        "<w:tbl><w:tr><w:tc>" + p(run("celda")) + "</w:tc></w:tr></w:tbl>",
        p(run("despues")),
    )
    nuevo, cuenta = ronda6.aplicar(xml, md("antes", "despues"))
    assert cuenta["borrados"] == 0
    assert cuenta["saltados"] == 1
    assert "celda" in nuevo


def test_el_parrafo_de_tabla_si_se_puede_reescribir():
    """El veto es al borrado, no a la correccion: una errata en una celda se corrige."""
    xml = cuerpo("<w:tbl><w:tr><w:tc>" + p(run("Precision")) + "</w:tc></w:tr></w:tbl>")
    nuevo, cuenta = ronda6.aplicar(xml, md("Precision (%)"))
    assert cuenta["cambiados"] == 1
    assert "Precision (%)" in nuevo


def test_la_tabla_cerrada_no_contagia_a_lo_que_sigue():
    """El recuento de anidacion tiene que bajar al cerrar; si no, nada se borra."""
    xml = cuerpo(
        "<w:tbl><w:tr><w:tc>" + p(run("celda")) + "</w:tc></w:tr></w:tbl>",
        p(run("fuera uno")),
        p(run("fuera dos")),
    )
    _, cuenta = ronda6.aplicar(xml, md("celda", "fuera dos"))
    assert cuenta["borrados"] == 1


# --- la compuerta de desalineacion -----------------------------------------


def test_se_niega_si_el_markdown_es_de_otra_version(tmp_path):
    xml = tmp_path / "document.xml"
    xml.write_text(cuerpo(*[p(run(f"parrafo {n}")) for n in range(10)]), encoding="utf8")
    original = xml.read_text(encoding="utf8")
    otro = tmp_path / "otro.md"
    otro.write_text("\n\n".join(f"texto ajeno {n}" for n in range(10)), encoding="utf8")

    assert ronda6.main([str(xml), str(otro)]) == 1
    assert xml.read_text(encoding="utf8") == original, "un rechazo no debe dejar el XML a medias"


def test_sin_markdown_no_hace_nada(tmp_path):
    xml = tmp_path / "document.xml"
    xml.write_text(cuerpo(p(run("uno"))), encoding="utf8")
    assert ronda6.main([str(xml), str(tmp_path / "no_existe.md")]) == 0


def test_el_escapado_sobrevive_al_viaje():
    """`&`, `<` y `>` en el markdown no pueden entrar crudos en el XML."""
    xml = cuerpo(p(run("algo")))
    nuevo, cuenta = ronda6.aplicar(xml, md("Bronze & Silver <no es una etiqueta>"))
    assert cuenta["cambiados"] == 1
    assert "&amp;" in nuevo and "&lt;no" in nuevo
    assert ronda6.texto_de(nuevo) == "Bronze & Silver <no es una etiqueta>"
