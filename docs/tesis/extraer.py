#!/usr/bin/env python3
"""El texto del documento construido, como markdown, y su cotejo.

    python docs/tesis/extraer.py <docx> escribir docs/tesis/informe.md
    python docs/tesis/extraer.py <docx> comparar docs/tesis/informe.md

`escribir` arranca la superficie editable desde un documento que todavia no la
tiene. Se usa una vez.

`comparar` es el que corre en cada construccion, y existe por un defecto que
costo media jornada a tres editores. La construccion terminaba **volcando** el
texto del `.docx` sobre el markdown. Mientras el markdown fue un derivado eso era
inocuo; desde que es la superficie editable, es destruccion de trabajo: una
correccion que `ronda6.py` no supo aplicar -un parrafo nuevo, uno intocable- se
sobrescribia con la version vieja del documento, sin aviso, y el editor solo lo
notaba al releer el capitulo dos dias despues.

De modo que ya no vuelca. Coteja, y si el documento no dice lo que dice el
markdown, **informa la diferencia y falla**. La diferencia es exactamente la
lista de correcciones que no entraron: lo que hay que poner a mano. Un residuo
sin aplicar es un defecto del documento, no una nota al pie de la construccion,
y por eso corta.
"""

from __future__ import annotations

import html
import re
import sys
import zipfile
from pathlib import Path

MUESTRA = 12
"""Cuantas diferencias se imprimen. Las demas se cuentan.

Un cotejo que escupe trescientas lineas no se lee, y el residuo que importa
-el que deja un apartado a medias- esta siempre entre los primeros."""

_PARRAFO = re.compile(r"<w:p[ >].*?</w:p>", re.S)
_TEXTO = re.compile(r"<w:t[^>]*>([^<]*)")


def parrafos_de(docx: Path) -> list[str]:
    xml = zipfile.ZipFile(docx).read("word/document.xml").decode("utf8")
    return [
        html.unescape("".join(_TEXTO.findall(m.group(0)))).strip()
        for m in _PARRAFO.finditer(xml)
    ]


def como_markdown(parrafos: list[str]) -> str:
    return "\n\n".join(parrafos)


def _normalizar(texto: str) -> str:
    return " ".join(texto.split())


def diferencias(documento: list[str], markdown: list[str]) -> list[str]:
    """Las correcciones del markdown que el documento no recogio.

    Se compara con los espacios normalizados: el documento parte el texto en runs
    y la extraccion los une, de modo que un espacio doble en el markdown no es una
    correccion sin aplicar, es una diferencia de transcripcion.
    """
    import difflib

    a = [_normalizar(p) for p in documento]
    b = [_normalizar(p) for p in markdown]
    salida = []
    for etiqueta, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if etiqueta == "equal":
            continue
        for k in range(j1, j2):
            if b[k]:
                salida.append(f"el markdown pide, y el documento no lo dice: {b[k][:140]}")
        for k in range(i1 + (j2 - j1), i2):
            if a[k]:
                salida.append(f"el documento conserva, y el markdown ya no lo trae: {a[k][:140]}")
    return salida


def main(argv: list[str] | None = None) -> int:
    argv = argv if argv is not None else sys.argv[1:]
    if len(argv) != 3 or argv[1] not in ("escribir", "comparar"):
        print("uso: extraer.py <docx> escribir|comparar <informe.md>", file=sys.stderr)
        return 2
    docx, modo, ruta_md = Path(argv[0]), argv[1], Path(argv[2])
    parrafos = parrafos_de(docx)

    if modo == "escribir":
        ruta_md.write_text(como_markdown(parrafos), encoding="utf8")
        print(f"{len(parrafos)} parrafos -> {ruta_md.name}")
        return 0

    if not ruta_md.exists():
        print(f"sin {ruta_md}: nada que cotejar. Arranquelo con «escribir».", file=sys.stderr)
        return 1

    faltan = diferencias(parrafos, ruta_md.read_text(encoding="utf8").split("\n\n"))
    if not faltan:
        print(f"cotejo: el documento dice lo mismo que {ruta_md.name} ({len(parrafos)} parrafos)")
        return 0

    print(
        f"cotejo: {len(faltan)} correcciones de {ruta_md.name} no estan en el documento.\n"
        "No se sobrescribe el markdown: eso borraria justamente estas. ronda6.py reescribe\n"
        "y borra parrafos, y no anade ni toca campos, figuras, fines de seccion ni\n"
        "marcadores del indice; lo que quede aqui va a mano en base.docx o en un guion\n"
        "de ronda.",
        file=sys.stderr,
    )
    for linea in faltan[:MUESTRA]:
        print(f"  - {linea}", file=sys.stderr)
    if len(faltan) > MUESTRA:
        print(f"  ... y {len(faltan) - MUESTRA} mas", file=sys.stderr)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
