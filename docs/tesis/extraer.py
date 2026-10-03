#!/usr/bin/env python3
"""El texto del documento construido, como markdown, y su cotejo.

    python docs/tesis/extraer.py <docx|document.xml> escribir docs/tesis/informe.md
    python docs/tesis/extraer.py <docx|document.xml> comparar docs/tesis/informe.md

`escribir` arranca la superficie editable desde el documento que los guiones de
ronda construyen, y **la sella**: deja al lado un `informe.sello` con la huella
de la lista de parrafos de la que salio. `ronda6.py` lo comprueba antes de tocar
nada, de modo que un markdown de otra version no se puede aplicar por error. Hay
que volver a sellar cada vez que un guion de ronda cambie lo que escribe -y
entonces las correcciones se rehacen sobre la base nueva-, porque si no el
markdown borraria lo que ese guion acaba de anadir. Paso justamente eso: `ronda3.py`
aprendio a emitir las tablas del preregistro despues de que el markdown se
extrajera, y los diecinueve items se borraban en cada construccion.

`comparar` es el que corre al final de cada construccion, y existe por un defecto
que costo media jornada a tres editores. La construccion terminaba **volcando** el
texto del `.docx` sobre el markdown. Mientras el markdown fue un derivado eso era
inocuo; desde que es la superficie editable, es destruccion de trabajo: una
correccion que `ronda6.py` no supo aplicar se sobrescribia con la version vieja
del documento, sin aviso, y el editor solo lo notaba al releer el capitulo dos
dias despues.

De modo que ya no vuelca. Coteja, y si el documento no dice lo que dice el
markdown, informa la diferencia y falla. La diferencia es exactamente la lista de
correcciones que no entraron: lo que hay que poner a mano.

LO QUE EL COTEJO NO CUENTA: los parrafos que llevan un campo. Sus numeros de
pagina los mide `tabla_de_contenido.py` sobre el PDF y los escribe en el
documento, de modo que son **derivados por necesidad** y el markdown los trae
siempre viejos. Contarlos ponia 54 entradas del indice en una lista titulada
«correcciones que van a mano», que es lo unico que el editor no puede hacer con
ellas, y dejaba la compuerta en rojo para siempre.
"""

from __future__ import annotations

import html
import re
import sys
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from ronda6 import intocable, ruta_del_sello, sello_de, sin_marcas  # noqa: E402

MUESTRA = 12
"""Cuantas diferencias se imprimen. Las demas se cuentan.

Un cotejo que escupe trescientas lineas no se lee, y el residuo que importa
-el que deja un apartado a medias- esta siempre entre los primeros."""

_PARRAFO = re.compile(r"<w:p[ >].*?</w:p>", re.S)
_TEXTO = re.compile(r"<w:t(?:>|\s[^>]*>)([^<]*)")


def _xml_de(ruta: Path) -> str:
    if ruta.suffix == ".xml":
        return ruta.read_text(encoding="utf8")
    return zipfile.ZipFile(ruta).read("word/document.xml").decode("utf8")


def parrafos_de(ruta: Path) -> list[tuple[str, bool]]:
    """Cada parrafo del documento con su texto y si lleva un campo."""
    return [
        (
            html.unescape("".join(_TEXTO.findall(m.group(0)))).strip(),
            bool(intocable(m.group(0))),
        )
        for m in _PARRAFO.finditer(_xml_de(ruta))
    ]


def _normalizar(texto: str) -> str:
    return " ".join(texto.split())


def diferencias(
    documento: list[tuple[str, bool]], markdown: list[str]
) -> tuple[list[str], int]:
    """Las correcciones del markdown que el documento no recogio, y las eximidas.

    Se compara con los espacios normalizados: el documento parte el texto en runs
    y la extraccion los une, de modo que un espacio doble en el markdown no es una
    correccion sin aplicar, es una diferencia de transcripcion.

    Una diferencia cuyo lado del markdown esta **vacio** se informa como las
    demas. La primera version la silenciaba con un `if`, y eso dejaba pasar en
    verde justamente el caso que la inversion existe para acabar: el editor borra
    el texto de un parrafo que `ronda6` no puede tocar, el documento lo conserva,
    y el cotejo decia «todo igual».
    """
    import difflib

    a = [_normalizar(t) for t, _ in documento]
    campo = [c for _, c in documento]
    b = [_normalizar(sin_marcas(p)) for p in markdown]
    salida, eximidos = [], 0
    for etiqueta, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if etiqueta == "equal":
            continue
        comunes = min(i2 - i1, j2 - j1)
        for k in range(comunes):
            if campo[i1 + k]:
                eximidos += 1
                continue
            salida.append(
                f"el markdown pide «{b[j1 + k][:110]}» y el documento dice «{a[i1 + k][:110]}»"
            )
        for k in range(i1 + comunes, i2):
            if campo[k]:
                eximidos += 1
                continue
            salida.append(f"el documento conserva, y el markdown ya no lo trae: {a[k][:140]}")
        for k in range(j1 + comunes, j2):
            salida.append(f"el markdown pide, y el documento no lo dice: {b[k][:140]}")
    return salida, eximidos


def main(argv: list[str] | None = None) -> int:
    argv = argv if argv is not None else sys.argv[1:]
    if len(argv) != 3 or argv[1] not in ("escribir", "comparar"):
        print("uso: extraer.py <docx|document.xml> escribir|comparar <informe.md>", file=sys.stderr)
        return 2
    origen, modo, ruta_md = Path(argv[0]), argv[1], Path(argv[2])
    parrafos = parrafos_de(origen)
    textos = [t for t, _ in parrafos]

    if modo == "escribir":
        ruta_md.write_text("\n\n".join(textos), encoding="utf8")
        sello = sello_de(textos)
        ruta_del_sello(ruta_md).write_text(sello + "\n", encoding="utf8")
        print(f"{len(textos)} parrafos -> {ruta_md.name} · sello {sello}")
        return 0

    if not ruta_md.exists():
        print(f"sin {ruta_md}: nada que cotejar. Arranquelo con «escribir».", file=sys.stderr)
        return 1

    faltan, eximidos = diferencias(parrafos, ruta_md.read_text(encoding="utf8").split("\n\n"))
    eximidas = f" ({eximidos} entradas de indice eximidas: sus paginas las mide el PDF)"
    if not faltan:
        print(f"cotejo: el documento dice lo mismo que {ruta_md.name}{eximidas}")
        return 0

    print(
        f"cotejo: {len(faltan)} correcciones de {ruta_md.name} no estan en el documento"
        f"{eximidas}.\n"
        "No se sobrescribe el markdown: eso borraria justamente estas. ronda6.py reescribe,\n"
        "borra y anade parrafos, y no toca campos, figuras, fines de seccion, marcadores del\n"
        "indice, notas al pie ni formato mixto que el markdown no declare; lo que quede aqui\n"
        "va a mano en base.docx o en un guion de ronda.",
        file=sys.stderr,
    )
    for linea in faltan[:MUESTRA]:
        print(f"  - {linea}", file=sys.stderr)
    if len(faltan) > MUESTRA:
        print(f"  ... y {len(faltan) - MUESTRA} mas", file=sys.stderr)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
