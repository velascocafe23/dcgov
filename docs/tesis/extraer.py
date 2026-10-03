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

LO QUE EL COTEJO NO CUENTA: los parrafos que llevan un campo, y **solo** esos.
Sus numeros de pagina los mide `tabla_de_contenido.py` sobre el PDF y los escribe
en el documento, de modo que son derivados por necesidad y el markdown los trae
siempre viejos. Contarlos ponia 54 entradas del indice en una lista titulada
«correcciones que van a mano», que es lo unico que el editor no puede hacer con
ellas, y dejaba la compuerta en rojo para siempre.

La exencion se preguntaba antes por `intocable()`, que cubre los campos **y las
figuras**. Eran 42 parrafos de figura de mas, y con ellos una correccion sobre un
pie de figura salia en verde, contada entre las «entradas de indice eximidas». El
pie de figura si es texto que el editor escribe y que alguien tiene que aplicar;
que `ronda6` no sepa reescribirlo es una razon para informarlo, no para callarlo.
"""

from __future__ import annotations

import html
import re
import sys
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from listas import entradas_de_las_listas  # noqa: E402
from ronda6 import _CAMPO, ruta_del_sello, sello_de, sin_marcas  # noqa: E402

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
    """Cada parrafo del documento con su texto y si su pagina la mide el PDF.

    Eximidos son los que llevan un campo (las entradas del indice) y las entradas
    de la lista de figuras y de tablas. Las segundas no llevan campo, de modo que
    el cotejo las contaba como treinta correcciones sin aplicar; y es la misma
    situacion que las primeras: su numero de pagina lo mide `listas.py` sobre el
    PDF compuesto, de modo que es derivado por necesidad y el markdown lo trae
    siempre de la composicion anterior."""
    piezas = list(_PARRAFO.finditer(_xml_de(ruta)))
    de_lista = set(entradas_de_las_listas(piezas))
    return [
        (
            html.unescape("".join(_TEXTO.findall(m.group(0)))).strip(),
            bool(_CAMPO.search(m.group(0))) or n in de_lista,
        )
        for n, m in enumerate(piezas)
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


def ruta_de_la_base(ruta_md: Path) -> Path:
    """Donde se guarda la extraccion pristina, que es la base de la fusion.

    Sin ella, volver a sellar exige rehacer a mano las correcciones sobre la base
    nueva: es lo que costo una fusion a tres bandas la primera vez que `ronda3.py`
    cambio lo que escribe. Con ella, `resellar` la hace solo."""
    return ruta_md.with_suffix(".base.md")


def _sellar(textos: list[str], ruta_md: Path) -> str:
    sello = sello_de(textos)
    ruta_del_sello(ruta_md).write_text(sello + "\n", encoding="utf8")
    ruta_de_la_base(ruta_md).write_text("\n\n".join(textos), encoding="utf8")
    return sello


def _resellar(textos: list[str], ruta_md: Path) -> int:
    """Lleva las correcciones del markdown a la base nueva, y vuelve a sellar.

    Un guion de ronda que cambie lo que escribe invalida el sello, y hasta aqui la
    unica salida era volver a extraer -lo que borra las correcciones- o fusionar a
    mano. La fusion es a tres bandas y mecanica: base, la extraccion pristina de
    la ultima vez que se sello; nuestro, el markdown con las correcciones; suyo,
    la extraccion de ahora.

    Con un conflicto no se sella. Las marcas se dejan en el fichero para que
    alguien decida, y mientras el sello siga siendo el viejo `ronda6` no corre:
    mas vale una construccion detenida que un documento con `<<<<<<<` dentro.
    """
    import subprocess

    ruta_base = ruta_de_la_base(ruta_md)
    if not ruta_base.exists():
        print(
            f"sin {ruta_base.name}: no hay base con la que fusionar. Este markdown se sello\n"
            "antes de que la base se guardara; fusionelo a mano esta vez.",
            file=sys.stderr,
        )
        return 1

    # La base tiene que ser la del sello, y se comprueba. Sin esto, una base
    # desincronizada -la toca una fusion de ramas, o alguien la edita- hace que la
    # fusion a tres bandas dé por aplicada una correccion que no esta: sale sin
    # conflicto, con codigo 0 y con un sello que valida, y la correccion del editor
    # se pierde en silencio. Era el ultimo camino de esa clase que quedaba abierto,
    # y entraba justamente por la puerta nueva.
    sello_guardado = ruta_del_sello(ruta_md).read_text(encoding="utf8").split()
    sello_de_la_base = sello_de(ruta_base.read_text(encoding="utf8").split("\n\n"))
    if not sello_guardado or sello_guardado[0] != sello_de_la_base:
        print(
            f"{ruta_base.name} no es la base que {ruta_del_sello(ruta_md).name} dice.\n"
            f"  sello guardado:        {sello_guardado[0] if sello_guardado else '(vacio)'}\n"
            f"  sello de la base:      {sello_de_la_base}\n"
            "Fusionar contra una base equivocada pierde correcciones sin dar un conflicto.\n"
            "Recupere la base del historial (git checkout) y repita la orden.",
            file=sys.stderr,
        )
        return 1
    nueva = ruta_md.parent / (ruta_md.stem + ".nueva.md")
    nueva.write_text("\n\n".join(textos), encoding="utf8")
    try:
        fusion = subprocess.run(
            ["git", "merge-file", "-p", "-L", "correcciones", "-L", "base anterior",
             "-L", "guiones actuales", str(ruta_md), str(ruta_base), str(nueva)],
            capture_output=True, text=True,
        )
        if fusion.returncode < 0:
            print(f"la fusion no corrio: {fusion.stderr.strip()}", file=sys.stderr)
            return 1
        fundido = fusion.stdout
        if "<<<<<<<" in fundido:
            ruta_md.write_text(fundido, encoding="utf8")
            conflictos = fundido.count("<<<<<<<")
            print(
                f"{conflictos} conflicto(s) entre las correcciones y lo que los guiones escriben\n"
                f"ahora. Estan marcados en {ruta_md.name} y NO se ha vuelto a sellar: resuelvalos\n"
                "y repita esta orden. La construccion queda detenida hasta entonces, que es lo\n"
                "correcto: un documento con marcas de conflicto dentro no se entrega.",
                file=sys.stderr,
            )
            return 1
        ruta_md.write_text(fundido, encoding="utf8")
    finally:
        nueva.unlink(missing_ok=True)
    sello = _sellar(textos, ruta_md)
    print(
        f"resellado: {len(textos)} parrafos de base, {len(fundido.split(chr(10) * 2))} en "
        f"{ruta_md.name} · sello {sello}"
    )
    return 0


def main(argv: list[str] | None = None) -> int:
    argv = argv if argv is not None else sys.argv[1:]
    if len(argv) != 3 or argv[1] not in ("escribir", "comparar", "resellar", "sellar"):
        print(
            "uso: extraer.py <docx|document.xml> escribir|resellar|sellar|comparar <informe.md>",
            file=sys.stderr,
        )
        return 2
    origen, modo, ruta_md = Path(argv[0]), argv[1], Path(argv[2])
    parrafos = parrafos_de(origen)
    textos = [t for t, _ in parrafos]

    if modo == "escribir":
        if ruta_md.exists():
            print(
                f"{ruta_md.name} ya existe, y «escribir» lo sobrescribiria con el texto del\n"
                "documento: es exactamente la destruccion de trabajo que esta tuberia dejo de\n"
                "hacer. Para volver a sellar conservando las correcciones:\n"
                f"  extraer.py {origen} resellar {ruta_md}",
                file=sys.stderr,
            )
            return 1
        ruta_md.write_text("\n\n".join(textos), encoding="utf8")
        print(f"{len(textos)} parrafos -> {ruta_md.name} · sello {_sellar(textos, ruta_md)}")
        return 0

    if modo == "sellar":
        # «Ya lo resolvi, sella». Hace falta porque `resellar` vuelve a marcar la
        # misma region en cada pasada: `git merge-file` informa conflicto cuando los
        # dos lados cambiaron respecto de la base, y resolverlo en el lado de las
        # correcciones no altera que el otro lado tambien cambio. Sin esta orden, un
        # conflicto legitimo no tenia salida y se resolvia a mano y a ciegas.
        if not ruta_md.exists():
            print(f"sin {ruta_md}: nada que sellar.", file=sys.stderr)
            return 1
        contenido = ruta_md.read_text(encoding="utf8")
        for marca in ("<<<<<<<", "=======\n", ">>>>>>>"):
            if marca in contenido:
                print(
                    f"{ruta_md.name} todavia trae marcas de conflicto. Resuelvalas antes de\n"
                    "sellar: sellar con marcas dentro entrega un documento con «<<<<<<<» impreso.",
                    file=sys.stderr,
                )
                return 1
        print(f"sellado: {len(textos)} parrafos de base · sello {_sellar(textos, ruta_md)}")
        return 0

    if modo == "resellar":
        if not ruta_md.exists():
            print(f"sin {ruta_md}: nada que resellar. Arranquelo con «escribir».", file=sys.stderr)
            return 1
        return _resellar(textos, ruta_md)

    if not ruta_md.exists():
        print(f"sin {ruta_md}: nada que cotejar. Arranquelo con «escribir».", file=sys.stderr)
        return 1

    faltan, eximidos = diferencias(parrafos, ruta_md.read_text(encoding="utf8").split("\n\n"))
    eximidas = f" ({eximidos} parrafos eximidos: su pagina la mide el PDF)"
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
