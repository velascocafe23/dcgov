#!/usr/bin/env python3
"""La lista de figuras y la de tablas, con su numero de pagina.

    python docs/tesis/listas.py paginas    un/word/document.xml <informe.pdf>
    python docs/tesis/listas.py comprobar  un/word/document.xml <informe.pdf>
    python docs/tesis/listas.py huerfanas  un/word/document.xml

EL DEFECTO. La tabla de contenido traia el numero de pagina de cada apartado y
las otras dos listas no: la de figuras enumeraba cuarenta rotulos y la de tablas
uno, sin pagina y sin puntos de relleno. Quien busca la Figura 27 tiene que
hojear el documento entero, que es exactamente lo que una lista existe para
evitar.

COMO SE MIDE, Y POR QUE NO SE SUPONE. El numero no se calcula del documento sino
que se lee del PDF ya compuesto: se busca en que hoja aparece el rotulo de la
figura y se le resta el desfase entre la hoja del PDF y la pagina impresa, que es
el mismo que usa `tabla_de_contenido.py`. Por eso la construccion corre dos veces:
la primera compone para medir y la segunda escribe lo medido.

El rotulo se busca **despues** de la lista, porque el mismo texto aparece dos
veces -una en la lista y otra debajo de la figura- y la primera aparicion es
siempre la de la lista.

`huerfanas` resuelve otra cosa. El documento arrastraba un «Ilustración 1 Diseño
de la solución» al final del capitulo 6: un rotulo automatico de Word cuya imagen
ya no esta, numerado ademas en una serie distinta de la que usan las cuarenta
figuras. Un rotulo sin figura es un defecto que se ve.
"""

from __future__ import annotations

import html
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from tabla_de_contenido import _texto_pdf, desfase  # noqa: E402

_PARRAFO = re.compile(r"<w:p[ >].*?</w:p>", re.S)
_TEXTO = re.compile(r"<w:t(?:>|\s[^>]*>)([^<]*)")
_ROTULO = re.compile(r"^(Figura|Tabla)\s+(\d+)\.")
_SERIE_AJENA = re.compile(r"^(Ilustración|Gráfico|Imagen)\s+\d+")
_MARCO = re.compile(r"<w:pict\b.*?</w:pict>", re.S)
_DENTRO_DEL_MARCO = re.compile(r"<w:txbxContent>(.*?)</w:txbxContent>", re.S)

TABULADOR_DERECHO = 8505
"""Donde cae el numero de pagina, en vigesimas de punto.

8505 son 15,01 cm, el ancho util de la caja con los margenes de la plantilla. Es
el mismo sitio en que la tabla de contenido pone los suyos, para que las tres
listas del documento alineen sus numeros en la misma columna."""

ENCABEZADOS = ("LISTA DE FIGURAS", "LISTA DE TABLAS")


def texto_de(parrafo: str) -> str:
    return " ".join(html.unescape("".join(_TEXTO.findall(parrafo))).split())


def rotulo_y_pagina(parrafo: str) -> tuple[str, int | None]:
    """El rotulo de una entrada y la pagina que anuncia, si ya trae una.

    Se parte por el `<w:tab/>` del XML y no por el texto extraido: el tabulador no
    deja espacio al extraer, de modo que «…(nivel 1 del modelo C4).» seguido de la
    pagina 60 se lee «…C4).60» y ningun recorte por espacios lo separa. Fue el
    defecto de la primera version: la segunda pasada no reconocia su propio rotulo.
    """
    antes, tab, despues = parrafo.partition("<w:tab/>")
    rotulo = texto_de(antes)
    if not tab:
        return rotulo, None
    cola = texto_de(despues)
    return rotulo, int(cola) if cola.isdigit() else None


def entradas_de_las_listas(piezas: list[re.Match[str]]) -> list[int]:
    """Los indices de los parrafos que son una entrada de una de las dos listas.

    Una entrada es un rotulo que cae dentro del bloque de una lista. El bloque
    acaba en el primer parrafo que no es ni un rotulo ni un parrafo vacio, de modo
    que no hace falta saber que titulo viene despues.
    """
    salida: list[int] = []
    n = 0
    while n < len(piezas):
        if texto_de(piezas[n].group(0)) in ENCABEZADOS:
            k = n + 1
            while k < len(piezas):
                q = texto_de(piezas[k].group(0))
                if _ROTULO.match(q):
                    salida.append(k)
                elif q:
                    break
                k += 1
            n = k
        else:
            n += 1
    return salida


def pagina_del_rotulo(rotulo: str, paginas: list[str], salto: int, desde: int) -> int | None:
    """La pagina impresa en que aparece el rotulo, buscando a partir de `desde`.

    El rotulo aparece dos veces en el documento, en la lista y debajo de su
    figura, y la de la lista va primero: buscar desde el final de la lista evita
    que una entrada se anuncie en su propia pagina.
    """
    aguja = " ".join(rotulo.split())[:60]
    for n in range(desde, len(paginas)):
        if aguja in " ".join(paginas[n].split()):
            # `n` es indice de hoja desde cero y `salto` se midio sobre ese mismo
            # indice (tabla_de_contenido.desfase): la pagina impresa es n - salto.
            # Con el + 1 que hubo aqui las dos listas anunciaban una pagina de mas,
            # y la comprobacion, que usa esta misma funcion, no lo veia.
            return n - salto
    return None


def escribir(documento: Path, pdf: Path, solo_comprobar: bool = False) -> tuple[int, list[str]]:
    """Pone (o comprueba) el numero de pagina de cada entrada de las dos listas."""
    xml = documento.read_text(encoding="utf8")
    paginas = _texto_pdf(pdf)
    salto = desfase(paginas)
    piezas = list(_PARRAFO.finditer(xml))
    entradas = entradas_de_las_listas(piezas)
    fin_de_listas = max(entradas) + 1 if entradas else 0
    # La hoja del PDF en que acaban las listas, para no buscar antes de ella.
    desde = 0
    if entradas:
        ultimo, _ = rotulo_y_pagina(piezas[max(entradas)].group(0))
        for n, p in enumerate(paginas):
            if " ".join(ultimo.split())[:40] in " ".join(p.split()):
                desde = n + 1
                break

    quejas: list[str] = []
    cambios = 0
    salida, pendientes = [], 0
    for n, m in enumerate(piezas):
        salida.append(xml[pendientes : m.start()])
        pendientes = m.end()
        parrafo = m.group(0)
        if n in entradas:
            rotulo, anunciada = rotulo_y_pagina(parrafo)
            pagina = pagina_del_rotulo(rotulo, paginas, salto, desde)
            if pagina is None:
                quejas.append(f"sin encontrar en el PDF: {rotulo[:60]}")
            elif solo_comprobar:
                if anunciada is None:
                    quejas.append(f"sin numero de pagina: {rotulo[:60]}")
                elif anunciada != pagina:
                    quejas.append(
                        f"anuncia la pagina {anunciada} y esta en la {pagina}: {rotulo[:50]}"
                    )
            else:
                parrafo = _con_pagina(parrafo, rotulo, pagina)
                cambios += 1
        salida.append(parrafo)
    salida.append(xml[pendientes:])
    if not solo_comprobar:
        documento.write_text("".join(salida), encoding="utf8")
    del fin_de_listas
    return cambios, quejas


def _con_pagina(parrafo: str, rotulo: str, pagina: int) -> str:
    """La entrada con su rotulo, un tabulador y el numero de pagina.

    Se reescribe el texto completo en un solo run en vez de anadir uno: si la
    entrada ya traia un numero de una medicion anterior, anadir otro dejaria dos.
    """
    runs = re.findall(r"<w:r[ >].*?</w:r>", parrafo, re.S)
    con_texto = [r for r in runs if _TEXTO.search(r)]
    if not con_texto:
        return parrafo
    rpr = re.search(r"<w:rPr>.*?</w:rPr>", con_texto[0], re.S)
    escapado = rotulo.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    parrafo = _con_tabulador_derecho(parrafo)
    runs = re.findall(r"<w:r[ >].*?</w:r>", parrafo, re.S)
    con_texto = [r for r in runs if _TEXTO.search(r)]
    nuevo = (
        "<w:r>"
        + (rpr.group(0) if rpr else "")
        + f'<w:t xml:space="preserve">{escapado}</w:t>'
        + "<w:tab/>"
        + f"<w:t>{pagina}</w:t>"
        + "</w:r>"
    )
    salida, hecho, resto = [], False, parrafo
    for run in runs:
        antes, _, resto = resto.partition(run)
        salida.append(antes)
        if run not in con_texto:
            salida.append(run)
        elif not hecho:
            salida.append(nuevo)
            hecho = True
    salida.append(resto)
    return "".join(salida)


def marcos_vacios(xml: str) -> tuple[str, int]:
    """Retira los marcos flotantes de la plantilla que no tienen nada dentro.

    El documento arrastraba uno: un `<v:rect>` llamado «Text Box 65», de 167 por
    112 puntos, colocado en posicion absoluta sobre la lista de figuras, con el
    cuadro de texto vacio y sin imagen dentro. Tres mil cien caracteres de residuo
    que se dibujaban encima de las cuatro primeras entradas, justo sobre la
    columna donde van los numeros de pagina.

    Solo se retira el que esta vacio: un marco con texto o con una imagen dentro
    es contenido, aunque flote.
    """
    fuera = []
    for m in _MARCO.finditer(xml):
        dentro = _DENTRO_DEL_MARCO.search(m.group(0))
        texto = "".join(re.findall(r"<w:t[^>]*>([^<]*)", dentro.group(1))) if dentro else ""
        imagen = re.search(r"<w:drawing|<v:imagedata|<w:object", m.group(0))
        if not texto.strip() and not imagen:
            fuera.append(m.span())
    if not fuera:
        return xml, 0
    salida, cursor = [], 0
    for a, b in fuera:
        salida.append(xml[cursor:a])
        cursor = b
    salida.append(xml[cursor:])
    return "".join(salida), len(fuera)


def _con_tabulador_derecho(parrafo: str) -> str:
    """El parrafo con un tabulador de alineacion derecha y punteado.

    Sin el, el numero queda pegado al final del rotulo y las entradas no alinean:
    cada una acaba donde acaba su texto. Con el, los numeros caen todos en la
    misma columna y los puntos llevan la vista, que es como esta compuesta la
    tabla de contenido y lo que pide el formato."""
    tabs = (
        f'<w:tabs><w:tab w:val="right" w:leader="dot" w:pos="{TABULADOR_DERECHO}"/></w:tabs>'
    )
    m = re.search(r"<w:pPr>(.*?)</w:pPr>", parrafo, re.S)
    if not m:
        return parrafo.replace("<w:p>", f"<w:p><w:pPr>{tabs}</w:pPr>", 1)
    dentro = re.sub(r"<w:tabs>.*?</w:tabs>", "", m.group(1), flags=re.S)
    return parrafo.replace(m.group(0), f"<w:pPr>{tabs}{dentro}</w:pPr>", 1)


def huerfanas(documento: Path) -> list[str]:
    """Retira los rotulos de una serie ajena que no tienen figura al lado.

    `Ilustración 1 Diseño de la solución` era un rotulo automatico de Word cuya
    imagen ya no esta, y numerado en una serie distinta de la de las cuarenta
    figuras del trabajo. Solo se retira si no hay figura en el parrafo anterior
    ni en el siguiente: un rotulo de otra serie con su figura puesta es un
    problema de estilo y no un huerfano, y ese se arregla mirandolo.
    """
    xml = documento.read_text(encoding="utf8")
    piezas = list(_PARRAFO.finditer(xml))
    tiene_figura = [bool(re.search(r"<w:(drawing|pict|object)", m.group(0))) for m in piezas]
    fuera, retirados = set(), []
    for n, m in enumerate(piezas):
        q = texto_de(m.group(0))
        if not _SERIE_AJENA.match(q):
            continue
        vecinos = tiene_figura[max(0, n - 1) : n + 2]
        if not any(vecinos):
            fuera.add(n)
            retirados.append(q[:70])
    if fuera:
        salida, pendientes = [], 0
        for n, m in enumerate(piezas):
            salida.append(xml[pendientes : m.start()])
            pendientes = m.end()
            if n not in fuera:
                salida.append(m.group(0))
        salida.append(xml[pendientes:])
        xml = "".join(salida)
    xml, marcos = marcos_vacios(xml)
    if marcos:
        retirados.append(f"{marcos} marco(s) flotante(s) vacio(s) de la plantilla")
    if fuera or marcos:
        documento.write_text(xml, encoding="utf8")
    return retirados


def main(argv: list[str] | None = None) -> int:
    argv = argv if argv is not None else sys.argv[1:]
    if not argv or argv[0] not in ("paginas", "comprobar", "huerfanas"):
        print("uso: listas.py paginas|comprobar <document.xml> <informe.pdf>", file=sys.stderr)
        print("     listas.py huerfanas <document.xml>", file=sys.stderr)
        return 2

    if argv[0] == "huerfanas":
        retirados = huerfanas(Path(argv[1]))
        print(
            f"listas: {len(retirados)} rotulo(s) sin figura retirado(s)"
            + ("; " + "; ".join(retirados) if retirados else "")
        )
        return 0

    if len(argv) != 3:
        print("uso: listas.py paginas|comprobar <document.xml> <informe.pdf>", file=sys.stderr)
        return 2
    cambios, quejas = escribir(Path(argv[1]), Path(argv[2]), solo_comprobar=argv[0] == "comprobar")
    if argv[0] == "paginas":
        print(f"listas: {cambios} entradas con su numero de pagina")
        if quejas:
            for q in quejas:
                print(f"  {q}", file=sys.stderr)
            return 1
        return 0

    if quejas:
        print(f"listas: {len(quejas)} discrepancia(s)", file=sys.stderr)
        for q in quejas:
            print(f"  {q}", file=sys.stderr)
        return 1
    print("listas: las entradas anuncian la pagina en que estan")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
