#!/usr/bin/env python3
"""Aplica al documento las correcciones hechas sobre el markdown.

    python docs/tesis/ronda6.py un/word/document.xml docs/tesis/informe.md

EL PROBLEMA QUE CIERRA. `construir.sh` termina volcando los parrafos del `.docx`
a un markdown versionado, de modo que el markdown era un **derivado**: quien corregia
el texto ahi -y es lo que hace cualquiera, porque es el unico sitio donde el
documento se puede leer y buscar- veia su trabajo desaparecer en la construccion
siguiente sin un aviso. Tres editores perdieron asi media jornada antes de que
alguien se diera cuenta.

La prosa seguia viviendo en `base.docx`, un binario, mas una pila de guiones de
busqueda y reemplazo. Eso funciona para corregir una frase y no para reescribir
un capitulo: recortar cuatro mil palabras del marco conceptual no se expresa
como un reemplazo.

Este guion invierte la direccion. El markdown pasa a ser la superficie editable
y el `.docx` el producto. La correspondencia es uno a uno -la extraccion escribe
un parrafo de markdown por cada `<w:p>` del documento- de modo que alinear las
dos listas y aplicar las diferencias es exacto, no aproximado.

QUE SABE HACER, Y POR QUE SOLO ESO:

- **reescribir** el texto de un parrafo conservando su formato;
- **borrar** un parrafo que ya no esta en el markdown. Un recorte de capitulo es
  esto y no otra cosa, y borrar no exige decidir nada: el parrafo entero sale.
- **no** anade parrafos. Un parrafo nuevo necesita un estilo, y elegirlo a ciegas
  produce un cuerpo donde iba un titulo. Se cuentan y se informan para que
  alguien los ponga a mano.

LO QUE NO TOCA, y es lo que lo hace seguro. Un parrafo con un campo (`fldChar`,
`instrText`) gobierna la tabla de contenido y sus referencias de pagina; uno con
un dibujo lleva una figura cuyo texto no esta en el markdown. Esos no se
reescriben ni se borran. Y para borrar hay tres vetos mas, porque borrar destruye
y reescribir no:

- un parrafo que lleva un `sectPr`: ahi vive la orientacion y el margen de todo
  lo que viene antes, y borrarlo reflota el bloque entero a la seccion siguiente;
- un parrafo con un `bookmarkStart`: es el ancla a la que apunta un `PAGEREF` de
  la tabla de contenido, y borrarla deja el indice apuntando a la nada;
- un parrafo dentro de una tabla: Word exige al menos un `<w:p>` por celda, y
  vaciarla produce un archivo que no abre.

Y se niega a correr si la alineacion no es clara: con mas de un tercio de los
parrafos movidos, lo mas probable es que el markdown no corresponda a este
documento, y aplicarlo lo destruiria en silencio.
"""

from __future__ import annotations

import difflib
import html
import re
import sys
from pathlib import Path

LIMITE_DE_CAMBIO = 0.34
"""Fraccion de parrafos que pueden moverse antes de que esto se niegue a correr.

No es una tolerancia: es una comprobacion de que el markdown describe **este**
documento. Una correccion de estilo toca decenas de parrafos; un markdown de
otra version los toca casi todos."""

_PARRAFO = re.compile(r"<w:p[ >].*?</w:p>", re.S)
_TEXTO = re.compile(r"<w:t[^>]*>([^<]*)")
_RUN = re.compile(r"<w:r[ >].*?</w:r>", re.S)
_CAMPO = re.compile(r"<w:(fldChar|instrText)")
_DIBUJO = re.compile(r"<w:(drawing|pict|object)")
_SECCION = re.compile(r"<w:sectPr[ >/]")
_MARCADOR = re.compile(r"<w:bookmarkStart[ >/]")
_TABLA = re.compile(r"<(/?)w:tbl[ >]")


def texto_de(parrafo: str) -> str:
    return " ".join(html.unescape("".join(_TEXTO.findall(parrafo))).split())


def _normalizar(texto: str) -> str:
    return " ".join(texto.split())


def intocable(parrafo: str) -> str:
    """Por que este parrafo no se puede reescribir, o cadena vacia si se puede."""
    if _CAMPO.search(parrafo):
        return "lleva un campo (tabla de contenido o referencia de pagina)"
    if _DIBUJO.search(parrafo):
        return "lleva una imagen o un objeto"
    return ""


def inborrable(parrafo: str, en_tabla: bool) -> str:
    """Por que este parrafo no se puede borrar, o cadena vacia si se puede.

    Borrar es destructivo de un modo que reescribir no es: el parrafo deja de
    existir y con el todo lo que colgaba de su estructura. De ahi que los vetos
    sean mas que los de la reescritura.
    """
    motivo = intocable(parrafo)
    if motivo:
        return motivo
    if _SECCION.search(parrafo):
        return "lleva el fin de seccion (orientacion y margenes del bloque anterior)"
    if _MARCADOR.search(parrafo):
        return "lleva un marcador al que apunta la tabla de contenido"
    if en_tabla:
        return "esta dentro de una tabla (Word exige un parrafo por celda)"
    return ""


def _dentro_de_tabla(xml: str, piezas: list[re.Match[str]]) -> list[bool]:
    """Para cada parrafo, si cae dentro de un `<w:tbl>`.

    Se cuenta la anidacion de aperturas y cierres de tabla que lo preceden; un
    numero impar de aperturas sin cerrar lo pone dentro.
    """
    cortes = [(m.start(), m.group(1) == "/") for m in _TABLA.finditer(xml)]
    dentro, nivel, i = [], 0, 0
    for m in piezas:
        while i < len(cortes) and cortes[i][0] < m.start():
            nivel += -1 if cortes[i][1] else 1
            i += 1
        dentro.append(nivel > 0)
    return dentro


def _escapar(texto: str) -> str:
    return texto.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def reemplazar_texto(parrafo: str, nuevo: str) -> str:
    """El parrafo con su texto cambiado y su formato intacto.

    Se conserva el **primer** run con texto, con su `rPr`, y se eliminan los
    demas que llevaban texto: el formato de un parrafo de cuerpo vive ahi, y
    conservar los otros obligaria a repartir el texto nuevo entre ellos, que es
    donde una division por posicion parte una palabra en dos tipografias. Los
    runs sin texto se quedan: llevan saltos, tabulaciones o marcadores.
    """
    runs = _RUN.findall(parrafo)
    con_texto = [r for r in runs if _TEXTO.search(r)]
    if not con_texto:
        return parrafo
    portador = con_texto[0]
    rpr = re.search(r"<w:rPr>.*?</w:rPr>", portador, re.S)
    run_nuevo = (
        "<w:r>"
        + (rpr.group(0) if rpr else "")
        + f'<w:t xml:space="preserve">{_escapar(nuevo)}</w:t>'
        + "</w:r>"
    )
    salida, hecho = [], False
    resto = parrafo
    for run in runs:
        antes, _, resto = resto.partition(run)
        salida.append(antes)
        if not _TEXTO.search(run):
            salida.append(run)
        elif not hecho:
            salida.append(run_nuevo)
            hecho = True
    salida.append(resto)
    return "".join(salida)


def _plan(actuales: list[str], deseados: list[str]) -> tuple[dict[int, str], set[int], int]:
    """Que parrafo se reescribe, cual se borra y cuantas altas quedan sin poner.

    Un `replace` de distinta longitud se descompone: los primeros parrafos se
    emparejan uno a uno y el excedente es un borrado o un alta, segun de que
    lado sobre. Tratarlo entero como «sin aplicar» -lo que hacia la version
    anterior- dejaba sin aplicar el caso mas comun de una reescritura de
    capitulo: un bloque de ocho parrafos que se convierte en tres.
    """
    reescrituras: dict[int, str] = {}
    borrados: set[int] = set()
    altas = 0
    cotejo = difflib.SequenceMatcher(None, actuales, deseados, autojunk=False)
    for etiqueta, i1, i2, j1, j2 in cotejo.get_opcodes():
        if etiqueta == "equal":
            continue
        comunes = min(i2 - i1, j2 - j1)
        for k in range(comunes):
            reescrituras[i1 + k] = deseados[j1 + k]
        borrados.update(range(i1 + comunes, i2))
        altas += (j2 - j1) - comunes
    return reescrituras, borrados, altas


def aplicar(xml: str, parrafos_md: list[str]) -> tuple[str, dict]:
    """El XML con el texto del markdown aplicado, y el recuento de lo hecho."""
    piezas = list(_PARRAFO.finditer(xml))
    en_tabla = _dentro_de_tabla(xml, piezas)
    actuales = [texto_de(m.group(0)) for m in piezas]
    deseados = [_normalizar(p) for p in parrafos_md]

    reescrituras, borrados, altas = _plan(actuales, deseados)
    cuenta = {
        "iguales": len(actuales) - len(reescrituras) - len(borrados),
        "cambiados": 0,
        "borrados": 0,
        "saltados": 0,
        "sin_aplicar": altas,
    }

    salida, pendientes = [], 0
    for n, m in enumerate(piezas):
        salida.append(xml[pendientes : m.start()])
        pendientes = m.end()
        parrafo = m.group(0)
        if n in borrados:
            motivo = inborrable(parrafo, en_tabla[n])
            if motivo:
                cuenta["saltados"] += 1
            else:
                cuenta["borrados"] += 1
                continue  # el parrafo entero sale del XML
        elif n in reescrituras:
            motivo = intocable(parrafo)
            if motivo:
                cuenta["saltados"] += 1
            else:
                deseado = reescrituras[n]
                candidato = reemplazar_texto(parrafo, deseado)
                # Que el reemplazo haya devuelto el texto pedido no se da por
                # supuesto: un parrafo cuyos runs no admiten reescritura volveria
                # igual, y contarlo como corregido mentiria en el recuento y en
                # la razon de cambio que decide si esto se niega a correr.
                if texto_de(candidato) == deseado:
                    parrafo = candidato
                    cuenta["cambiados"] += 1
                else:
                    cuenta["sin_aplicar"] += 1
        salida.append(parrafo)
    salida.append(xml[pendientes:])
    return "".join(salida), cuenta


def main(argv: list[str] | None = None) -> int:
    argv = argv if argv is not None else sys.argv[1:]
    if len(argv) != 2:
        print("uso: ronda6.py <document.xml> <informe.md>", file=sys.stderr)
        return 2
    ruta_xml, ruta_md = Path(argv[0]), Path(argv[1])
    if not ruta_md.exists():
        print(f"sin {ruta_md}: no hay correcciones que aplicar")
        return 0

    xml = ruta_xml.read_text(encoding="utf8")
    parrafos_md = ruta_md.read_text(encoding="utf8").split("\n\n")
    total = len(_PARRAFO.findall(xml))

    nuevo, cuenta = aplicar(xml, parrafos_md)
    movidos = cuenta["cambiados"] + cuenta["borrados"] + cuenta["sin_aplicar"]
    if total and movidos / total > LIMITE_DE_CAMBIO:
        print(
            f"el markdown mueve {movidos} de {total} parrafos "
            f"({movidos / total:.0%}, por encima del {LIMITE_DE_CAMBIO:.0%}).\n"
            "Lo mas probable es que no corresponda a este documento, y aplicarlo lo\n"
            "destruiria en silencio. Compruebe que el markdown salio de la construccion\n"
            "anterior y no de otra version.",
            file=sys.stderr,
        )
        return 1

    ruta_xml.write_text(nuevo, encoding="utf8")
    print(
        f"ronda6: {cuenta['cambiados']} parrafos corregidos desde el markdown, "
        f"{cuenta['borrados']} borrados, {cuenta['iguales']} iguales, "
        f"{cuenta['saltados']} intocables, {cuenta['sin_aplicar']} sin aplicar"
    )
    if cuenta["sin_aplicar"]:
        print(
            "  Las altas de parrafo no se aplican solas: anadir un parrafo exige\n"
            "  decidir su estilo. Pongalas a mano en base.docx o en un guion de ronda."
        )
    if cuenta["saltados"]:
        print(
            "  Los intocables llevan un campo, una figura, un fin de seccion o un\n"
            "  marcador del indice. Su texto en el markdown se ignoro a proposito."
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
