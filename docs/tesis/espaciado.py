#!/usr/bin/env python3
"""Las paginas en blanco, y lo que las produce.

    python docs/tesis/espaciado.py limpiar   un/word/document.xml [un/word/styles.xml]
    python docs/tesis/espaciado.py comprobar <informe.pdf>

EL DEFECTO. La V1.5 salio con seis paginas en blanco, y las seis estaban justo
antes de un titulo de capitulo: antes de la tabla de contenido, del resumen, de la
introduccion, del planteamiento, de los objetivos y de los anexos. Un jurado las
cuenta.

La causa no era el salto de pagina: era lo que habia delante. El final de los
agradecimientos traia cinco parrafos vacios, la lista de tablas once y la
bibliografia dieciocho. Esos vacios desbordan el final de la pagina, de modo que
el parrafo siguiente -el que lleva el salto- ya empieza en una pagina nueva, y su
salto avanza otra vez. Entre las dos queda una pagina que solo contiene parrafos
vacios y su numero.

TRES REGLAS, Y LA SEGUNDA Y LA TERCERA SALIERON DE QUE LA PRIMERA NO BASTO. La
compuerta midio el PDF despues de aplicar la primera y seguian quedando tres
paginas, que es justo para lo que esta la compuerta.

1. Se retiran los parrafos vacios que estan **inmediatamente antes** de un parrafo
   con salto de pagina. No hacen nada: el salto ya mueve a la pagina siguiente, de
   modo que el espacio vertical que anaden cae al final de una pagina que nadie
   vuelve a mirar. Eran cuarenta y uno, y con ellos se fueron tres paginas.

2. Se retira el parrafo del salto **cuando el titulo que sigue ya rompe pagina por
   estilo**. `Ttulo1` lleva `pageBreakBefore` en `styles.xml`, de modo que cada
   capitulo empieza en pagina nueva por su cuenta y el salto explicito de delante
   es una segunda ruptura: avanza a una pagina, deja ahi el parrafo vacio del
   salto, y el titulo avanza otra vez. Nueve habia. El capitulo sigue empezando en
   pagina nueva, porque lo decide el estilo.

3. Se retiran los vacios que quedan **entre un fin de seccion y uno de esos
   titulos**. El fin de seccion ya avanzo la pagina; si el titulo queda primero en
   ella, su `pageBreakBefore` no hace nada, y si hay un vacio por delante, si. Es
   el caso del paso de los preliminares al cuerpo, donde la seccion cambia la
   numeracion de romana a arabe y no se puede quitar.

Las tres se leen de `styles.xml` y no fijan `Ttulo1` a mano: lo que importa es que
el estilo rompa pagina, no como se llame.

Lo que NO se toca, y es la mitad del valor de la regla: un vacio seguido de texto.
La portada, la hoja de la declaracion y la de firmas colocan «FIRMA AUTOR», «Ciudad
y fecha» y la declaracion a cierta altura con rachas de cuatro, seis y tres
parrafos vacios. Ahi el espacio es la composicion, no un residuo, y borrarlo
subiria las firmas al medio de la hoja.

`comprobar` es la compuerta. Mide el PDF y falla si alguna pagina llega sin texto,
porque el defecto no se arregla una vez: cualquier cambio de longitud en el
capitulo anterior vuelve a desplazar el desbordamiento.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

CARACTERES_DE_PAGINA_VACIA = 40
"""Menos texto que esto en una pagina y la pagina esta vacia.

No cero: una pagina en blanco lleva su numero, y a veces el encabezado. Cuarenta
caracteres estan muy por debajo de cualquier pagina con una linea de prosa."""

_PARRAFO = re.compile(r"<w:p[ >].*?</w:p>", re.S)
_TEXTO = re.compile(r"<w:t(?:>|\s[^>]*>)([^<]*)")
_SALTO = re.compile(r'<w:br[^>]*w:type="page"')
_CONTENIDO = re.compile(r"<w:(drawing|pict|object|fldChar|instrText|sectPr|tbl)")
_SECCION = re.compile(r"<w:sectPr[ >]")
_ESTILO = re.compile(r'<w:pStyle w:val="([^"]+)"')


def estilos_que_rompen_pagina(styles_xml: str) -> set[str]:
    """Los estilos de parrafo que empiezan pagina por si mismos.

    Se leen y no se suponen: el documento usa `Ttulo1`, pero fijar ese nombre en el
    codigo haria que la regla dejara de aplicarse en silencio el dia que la
    plantilla renombre el estilo."""
    salida = set()
    for m in re.finditer(r'<w:style [^>]*w:styleId="([^"]+)".*?</w:style>', styles_xml, re.S):
        if "pageBreakBefore" in m.group(0) and 'w:val="false"' not in m.group(0):
            salida.add(m.group(1))
    return salida


def _estilo_de(parrafo: str) -> str:
    m = _ESTILO.search(parrafo)
    return m.group(1) if m else ""


def lleva_salto(parrafo: str) -> bool:
    return bool(_SALTO.search(parrafo))


def esta_vacio(parrafo: str) -> bool:
    """Sin texto y sin nada que ocupe sitio o sostenga la estructura.

    El `sectPr` cuenta como contenido aunque no se vea: lleva la orientacion y los
    margenes del bloque anterior, y borrar el parrafo que lo guarda reflota ese
    bloque a la seccion siguiente."""
    if _CONTENIDO.search(parrafo):
        return False
    return not "".join(_TEXTO.findall(parrafo)).strip()


def limpiar(xml: str, rompen_pagina: set[str] = frozenset()) -> tuple[str, dict]:
    """El XML sin lo que produce paginas en blanco, y el recuento por regla."""
    piezas = list(_PARRAFO.finditer(xml))
    sobran: set[int] = set()
    cuenta = {"antes_del_salto": 0, "salto_redundante": 0, "tras_la_seccion": 0}

    def siguiente_real(n: int) -> int:
        k = n + 1
        while k < len(piezas) and esta_vacio(piezas[k].group(0)):
            k += 1
        return k

    for n, m in enumerate(piezas):
        g = m.group(0)
        if lleva_salto(g):
            # Regla 2: el titulo que sigue ya rompe pagina por estilo.
            k = siguiente_real(n)
            if k < len(piezas) and _estilo_de(piezas[k].group(0)) in rompen_pagina:
                if esta_vacio(g):
                    sobran.add(n)
                    cuenta["salto_redundante"] += 1
            # Regla 1: los vacios de delante no hacen nada.
            j = n - 1
            while j >= 0 and esta_vacio(piezas[j].group(0)):
                if j not in sobran:
                    cuenta["antes_del_salto"] += 1
                sobran.add(j)
                j -= 1
        elif _SECCION.search(g):
            # Regla 3: el fin de seccion ya avanzo la pagina.
            k = siguiente_real(n)
            if k < len(piezas) and _estilo_de(piezas[k].group(0)) in rompen_pagina:
                for j in range(n + 1, k):
                    if j not in sobran:
                        cuenta["tras_la_seccion"] += 1
                    sobran.add(j)

    salida, pendientes = [], 0
    for n, m in enumerate(piezas):
        salida.append(xml[pendientes : m.start()])
        pendientes = m.end()
        if n not in sobran:
            salida.append(m.group(0))
    salida.append(xml[pendientes:])
    return "".join(salida), cuenta


def paginas_vacias(pdf: Path) -> list[int]:
    import pypdf

    lector = pypdf.PdfReader(str(pdf))
    return [
        n
        for n, pagina in enumerate(lector.pages, 1)
        if len((pagina.extract_text() or "").strip()) < CARACTERES_DE_PAGINA_VACIA
    ]


def main(argv: list[str] | None = None) -> int:
    argv = argv if argv is not None else sys.argv[1:]
    if len(argv) != 2 or argv[0] not in ("limpiar", "comprobar"):
        print("uso: espaciado.py limpiar <document.xml> | comprobar <informe.pdf>", file=sys.stderr)
        return 2
    modo, ruta = argv[0], Path(argv[1])

    if modo == "limpiar":
        xml = ruta.read_text(encoding="utf8")
        estilos = ruta.parent / "styles.xml"
        rompen = estilos_que_rompen_pagina(estilos.read_text(encoding="utf8")) if estilos.exists() else set()
        nuevo, cuenta = limpiar(xml, rompen)
        ruta.write_text(nuevo, encoding="utf8")
        print(
            f"espaciado: {cuenta['antes_del_salto']} vacios antes de un salto, "
            f"{cuenta['salto_redundante']} saltos que el estilo ya hace, "
            f"{cuenta['tras_la_seccion']} vacios tras un fin de seccion"
            + (f" · estilos que rompen pagina: {', '.join(sorted(rompen))}" if rompen else "")
        )
        return 0

    vacias = paginas_vacias(ruta)
    if not vacias:
        print(f"espaciado: ninguna pagina en blanco en {ruta.name}")
        return 0
    print(
        f"{len(vacias)} pagina(s) en blanco en {ruta.name}: "
        + ", ".join(str(n) for n in vacias)
        + ".\nSon parrafos vacios que desbordan el final de la pagina anterior. Mire que hay\n"
        "justo antes del titulo que sigue a cada una.",
        file=sys.stderr,
    )
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
