#!/usr/bin/env python3
"""Los datos de la portada, desde un fichero de texto y no desde el binario.

    python docs/tesis/portada.py un/word/document.xml [docs/tesis/portada.yaml]

POR QUE EXISTE. Los cinco datos del director viven en `base.docx`, que es un
`.docx`: para rellenarlos hay que abrir Word, escribir dentro de una tabla y
volver a guardar. Eso tiene tres consecuencias y ninguna buena. La primera, que
el cambio no deja rastro: `git` ve un binario distinto y no puede decir que
cambio. La segunda, que se pierde en la siguiente construccion si alguien
regenera la base. La tercera, que es el unico dato del trabajo que no esta en un
fichero de texto, de modo que el autor tiene que acordarse de ese caso especial.

Con esto, rellenar la portada es editar cinco lineas de `portada.yaml`.

LO QUE NO HACE, Y A PROPOSITO: no inventa nada ni pone un marcador de relleno.
Un campo vacio se queda como `[Completar]`, la compuerta de higiene sigue
rechazando el documento, y el mensaje de abajo dice cuales faltan. El director de
un trabajo de grado es una persona con nombre y cedula, y un nombre inventado en
una portada es peor que un hueco declarado.
"""

from __future__ import annotations

import html
import re
import sys
from pathlib import Path

import yaml

CAMPOS = (
    ("Nombre", "nombre"),
    ("Correo electrónico", "correo"),
    ("Formación máxima del director", "formacion"),
    ("Cédula", "cedula"),
    ("ID UPB", "id_upb"),
)
"""La etiqueta que precede a cada hueco, y la clave que lo rellena.

Se empareja por la etiqueta de delante y no por el orden de aparicion de los
`[Completar]`: si manana la plantilla anade un campo o los reordena, emparejar
por posicion pondria el correo donde va la cedula, y nadie lo notaria hasta
tenerlo impreso."""

HUECO = "[Completar]"
_PARRAFO = re.compile(r"<w:p[ >].*?</w:p>", re.S)
_TEXTO = re.compile(r"<w:t(?:>|\s[^>]*>)([^<]*)")
_RUN = re.compile(r"<w:r[ >].*?</w:r>", re.S)
_RPR = re.compile(r"<w:rPr>.*?</w:rPr>", re.S)
_OPCIONAL = re.compile(r"^\[.{0,60}\]$")


def texto_de(parrafo: str) -> str:
    return " ".join(html.unescape("".join(_TEXTO.findall(parrafo))).split())


def _escapar(texto: str) -> str:
    return texto.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def poner_texto(parrafo: str, nuevo: str) -> str:
    """El parrafo con otro texto y el mismo formato.

    Se conserva el `rPr` del primer run con texto, que es donde la plantilla
    guarda la tipografia de la celda."""
    runs = _RUN.findall(parrafo)
    con_texto = [r for r in runs if _TEXTO.search(r)]
    if not con_texto:
        return parrafo
    rpr = _RPR.search(con_texto[0])
    puesto = (
        "<w:r>"
        + (rpr.group(0) if rpr else "")
        + f'<w:t xml:space="preserve">{_escapar(nuevo)}</w:t></w:r>'
    )
    salida, hecho, resto = [], False, parrafo
    for run in runs:
        antes, _, resto = resto.partition(run)
        salida.append(antes)
        if run not in con_texto:
            salida.append(run)
        elif not hecho:
            salida.append(puesto)
            hecho = True
    salida.append(resto)
    return "".join(salida)


def rellenar(xml: str, datos: dict) -> tuple[str, list[str], list[str]]:
    """El XML con la portada rellena, los campos puestos y los que faltan."""
    director = {k: str(v or "").strip() for k, v in (datos.get("director") or {}).items()}
    etiquetas = {etiqueta: clave for etiqueta, clave in CAMPOS}

    piezas = list(_PARRAFO.finditer(xml))
    puestos: list[str] = []
    faltan: list[str] = []
    fuera: set[int] = set()
    esperando: str | None = None

    nuevos: dict[int, str] = {}
    for n, m in enumerate(piezas):
        q = texto_de(m.group(0))
        if q in etiquetas:
            esperando = etiquetas[q]
            continue
        if q == HUECO and esperando:
            valor = director.get(esperando, "")
            if valor:
                nuevos[n] = valor
                puestos.append(esperando)
            else:
                faltan.append(esperando)
            esperando = None
        elif q:
            # Un parrafo con texto entre la etiqueta y su hueco rompe la pareja:
            # mas vale no rellenar que rellenar el hueco equivocado.
            if q == "[PÁGINA OPCIONAL]" or (_OPCIONAL.match(q) and "Completar" not in q):
                fuera.add(n)
            esperando = None

    fecha = str(datos.get("fecha") or "").strip()
    if fecha:
        for n, m in enumerate(piezas):
            if texto_de(m.group(0)).startswith("Medellín,"):
                nuevos[n] = fecha
                break

    salida, pendientes = [], 0
    for n, m in enumerate(piezas):
        salida.append(xml[pendientes : m.start()])
        pendientes = m.end()
        if n in fuera:
            continue
        salida.append(poner_texto(m.group(0), nuevos[n]) if n in nuevos else m.group(0))
    salida.append(xml[pendientes:])
    return "".join(salida), puestos, faltan


def main(argv: list[str] | None = None) -> int:
    argv = argv if argv is not None else sys.argv[1:]
    if not argv:
        print("uso: portada.py <document.xml> [portada.yaml]", file=sys.stderr)
        return 2
    documento = Path(argv[0])
    config = Path(argv[1]) if len(argv) > 1 else Path(__file__).resolve().parent / "portada.yaml"
    if not config.exists():
        print(f"sin {config}: la portada se queda como esta", file=sys.stderr)
        return 0

    datos = yaml.safe_load(config.read_text(encoding="utf8")) or {}
    nuevo, puestos, faltan = rellenar(documento.read_text(encoding="utf8"), datos)
    documento.write_text(nuevo, encoding="utf8")

    print(f"portada: {len(puestos)} de {len(CAMPOS)} datos del director puestos")
    if faltan:
        print(
            "  faltan, y la higiene va a rechazar el documento por ellos: "
            + ", ".join(faltan)
            + f"\n  se rellenan en {config.name}, sin abrir Word."
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
