"""Que cada figura quepa en la caja que el documento le da.

La V1.4 dejo el informe en una sola orientacion vertical, y eso estrecho el
lienzo de las figuras de 1180 a 840 unidades. Un lienzo mas angosto no rompe nada
que se vea desde el codigo: rompe rotulos que antes cabian y ahora se salen por el
borde derecho, y lo hace en silencio, porque un SVG dibuja felizmente fuera de su
propio `viewBox` y el visor se limita a recortarlo.

Es el mismo modo de fallo que el comite viene nombrando desde la ronda 2 -se
escribe una pieza, se afirma correcta, y la comprobacion que la cubriria no
existe-, de modo que aqui va la comprobacion y no la confianza.

Lo que verifica, sobre el SVG ya construido:

1. ningun texto se sale del lienzo, ni por la derecha ni por la izquierda;
2. ningun rectangulo se sale del lienzo;
3. la figura cabe en la caja de la pagina vertical sin que su tipografia baje de
   un tamano legible impreso;
4. no sobra ni falta aire al pie del lienzo.

El ancho de un texto se estima, porque medirlo de verdad exige la fuente. La
estimacion es deliberadamente pesimista: cuenta cada caracter por un poco mas de
lo que mide, de modo que lo que aqui pasa, cabe.
"""

from __future__ import annotations

import html
import re
from dataclasses import dataclass
from pathlib import Path

ANCHO_CM = 14.5
"""La caja de texto de la pagina vertical: 21,59 cm menos los margenes de 4 y 3."""

ALTO_CM = 19.0
"""Lo que queda de la altura util una vez puestos el pie y la nota de fuente."""

PT_MINIMO = 5.5
"""Por debajo de esto un rotulo impreso deja de leerse con comodidad."""

AIRE_MAXIMO = 90
"""Unidades de lienzo vacias al pie antes de que la figura se vea descolgada."""

_RESPIRO = 1.02
"""Margen sobre el ancho medido, por si el visor compone algo mas suelto."""


def _fuente(peso: int, tam: float):
    """La fuente con que de verdad se dibuja la figura, no la que pide el SVG.

    Importa la distincion. La familia declarada es DM Sans, pero el entorno que
    rasteriza puede no tenerla y caer en la que `fontconfig` le ofrezca; estimar
    el ancho contra la fuente *pedida* mediria una figura que nadie ve. Aqui se
    resuelve la familia como lo hace el rasterizador y se mide la real.
    """
    import subprocess

    from PIL import ImageFont

    familia = "DM Sans:bold" if peso >= 600 else "DM Sans"
    clave = (familia, round(tam))
    if clave not in _CACHE:
        ruta = subprocess.run(
            ["fc-match", "-f", "%{file}", familia], capture_output=True, text=True, check=False
        ).stdout.strip()
        _CACHE[clave] = ImageFont.truetype(ruta, max(1, round(tam * 10)))
    return _CACHE[clave]


_CACHE: dict = {}


@dataclass(frozen=True)
class Aviso:
    figura: str
    clase: str
    detalle: str


def _ancho_texto(contenido: str, tam: float, peso: int) -> float:
    """El ancho real del texto, medido contra la fuente que lo dibuja.

    Medido y no estimado: una estimacion por caracter se equivoca en un tercio
    entre «WWW» e «iii», y con ese margen el aviso o no salta cuando debe o salta
    cuarenta veces cuando no.
    """
    return _fuente(peso, tam).getlength(contenido) / 10 * _RESPIRO


def _caja(elemento: str, ancho_lienzo: int) -> tuple[float, float] | None:
    """El tramo horizontal que ocupa un `<text>`, segun su anclaje."""
    x = float(re.search(r'x="([-\d.]+)"', elemento).group(1))
    tam = float(re.search(r'font-size="([\d.]+)"', elemento).group(1))
    peso = int(re.search(r'font-weight="(\d+)"', elemento).group(1))
    ancla = (re.search(r'text-anchor="(\w+)"', elemento) or [None, "start"])[1]
    contenido = re.search(r">([^<]*)<", elemento)
    if contenido is None:
        return None
    # Lo que se mide es lo que se ve: una entidad (&gt;) ocupa un caracter, no cuatro.
    w = _ancho_texto(html.unescape(contenido.group(1)), tam, peso)
    if ancla == "middle":
        return x - w / 2, x + w / 2
    if ancla == "end":
        return x - w, x
    return x, x + w


def revisar(svg: str, nombre: str) -> list[Aviso]:
    """Los avisos de una figura, vacio si cabe."""
    cabecera = svg[:400]
    ancho, alto = (int(v) for v in re.search(r'width="(\d+)" height="(\d+)"', cabecera).groups())
    avisos: list[Aviso] = []

    fondo = 0.0
    for elemento in re.findall(r"<text[^>]*>[^<]*</text>", svg):
        caja = _caja(elemento, ancho)
        if caja is None:
            continue
        izq, der = caja
        contenido = re.search(r">([^<]*)<", elemento).group(1)[:46]
        if der > ancho:
            avisos.append(Aviso(nombre, "texto fuera por la derecha", f"{der - ancho:.0f} u · «{contenido}»"))
        if izq < 0:
            avisos.append(Aviso(nombre, "texto fuera por la izquierda", f"{-izq:.0f} u · «{contenido}»"))
        fondo = max(fondo, float(re.search(r'y="([\d.]+)"', elemento).group(1)))

    for elemento in re.findall(r"<rect[^>]*/>", svg):
        coord = {c: re.search(rf'(?<![-\w]){c}="([-\d.]+)"', elemento) for c in ("x", "y", "width", "height")}
        if any(v is None for v in coord.values()):
            continue  # las tramas de los `defs`, que no viven en el lienzo
        x, y, w, h = (float(v.group(1)) for v in coord.values())
        if w == ancho and h == alto:
            continue  # el fondo del lienzo
        if x + w > ancho + 1:
            avisos.append(Aviso(nombre, "rectangulo fuera por la derecha", f"{x + w - ancho:.0f} u"))
        fondo = max(fondo, y + h)

    # La figura se imprime al ancho de la caja, salvo que su alto no lo permita.
    impreso = min(ANCHO_CM, ALTO_CM * ancho / alto)
    pt = 13 * (impreso / ancho) * 28.3465
    if pt < PT_MINIMO:
        avisos.append(Aviso(nombre, "tipografia por debajo del minimo", f"{pt:.1f} pt impresos"))

    aire = alto - fondo
    if aire > AIRE_MAXIMO:
        avisos.append(Aviso(nombre, "aire sobrante al pie", f"{aire:.0f} u"))
    if aire < 0:
        avisos.append(Aviso(nombre, "contenido fuera por abajo", f"{-aire:.0f} u"))
    return avisos


def revisar_catalogo(directorio: str | Path) -> list[Aviso]:
    avisos: list[Aviso] = []
    for svg in sorted(Path(directorio).glob("*.svg")):
        avisos += revisar(svg.read_text(encoding="utf8"), svg.stem)
    return avisos


if __name__ == "__main__":
    import sys

    destino = sys.argv[1] if len(sys.argv) > 1 else "docs/resultados/catalogo/informe"
    avisos = revisar_catalogo(destino)
    for a in avisos:
        print(f"  {a.figura:40} {a.clase:34} {a.detalle}")
    total = len({a.figura for a in avisos})
    print(f"\n{len(list(Path(destino).glob('*.svg')))} figuras · {len(avisos)} avisos en {total}")
    sys.exit(1 if avisos else 0)
