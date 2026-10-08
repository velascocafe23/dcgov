"""Primitivas de dibujo para las figuras del informe.

SVG escrito a mano, por la misma razon que los diagramas de arquitectura:
control exacto de la tipografia y del color, y un vectorial que el documento
escala sin perder nitidez.

Tres reglas gobiernan todas las figuras de aqui:

- La paleta categorica pasa las seis comprobaciones de accesibilidad, incluida
  la separacion bajo deuteranopia y protanopia. Por eso no aparece el par
  verde-rojo, que es el que falla.
- El color nunca es el unico codigo: una celda cubierta lleva marca ademas de
  relleno, y toda serie lleva su rotulo, de modo que la figura se lee impresa en
  blanco y negro.
- Cada figura termina con la nota de fuente que exige el formato del documento.
"""

from __future__ import annotations

import html
import unicodedata
from pathlib import Path

ANCHO = 840
"""Ancho de lienzo de todas las figuras, en unidades de usuario del SVG.

Sale de la caja de texto del documento y no de un gusto. La pagina es vertical
-21,59 cm con margenes de 4 y 3- de modo que una figura dispone de 14,5 cm de
ancho, y 840 unidades repartidas en 14,5 cm dejan el texto de 13 px en 6,4 pt
impresos, que es el tamano con que se verificaron estas figuras.

Hasta la version V1.3 el lienzo media 1180 y cada figura abria su propia seccion
horizontal: cuarenta y ocho secciones alternadas que obligaban a girar el
documento cuarenta veces para leerlo. Estrechar el lienzo es lo que permite que
el informe sea vertical de principio a fin, y obliga a que cada figura quepa a lo
alto en vez de a lo ancho: es el cambio que reordeno las figuras de la V1.4."""

TINTA = "#1B2430"
TINTA_SUAVE = "#5A6670"
BORDE = "#D8D4CE"
SUPERFICIE = "#FFFFFF"
BANDA = "#F2EFEA"
PISTA = "#F6F4F1"
VACIA = "#EDEAE5"

SERIES = ["#1F6FA8", "#D97706", "#932031", "#3F7D28", "#7C4DA0"]
"""Hasta cinco series, en este orden y nunca en otro.

Las tres primeras pasan la verificacion estricta de `dcgov.resultados.paleta`
sobre *todos* sus pares -no solo los adyacentes-: 25,0 de separacion en vision
normal y 16,9 bajo la peor de las tres dicromacias, contra minimos de 15 y 8.
Con ellas el color puede portar la identidad de la serie por si solo.

La cuarta y la quinta bajan esas distancias a 13,4 y 7,6, por debajo del minimo
estricto. Son admisibles unicamente porque llevan trama: cuando una figura usa
mas de tres series, la cuarta y la quinta se rellenan con `relleno_serie`, que
les anade un rayado diagonal. El color deja de ser el unico codigo y la figura
sigue leyendose bajo dicromacia y en impresion monocroma.

Que el conjunto incluya un verde y un rojo no contradice lo anterior: pasan
porque difieren en luminosidad -0,50 frente a 0,44- y porque van tramados. El
par verde-rojo *de igual luminosidad y sin trama* es el que no pasa, y por eso
el estado de una celda nunca se codifica asi."""

SERIES_SEGURAS = SERIES[:3]
"""Las que pueden usarse sin trama. Si una figura necesita mas, usa trama."""

ACENTO = "#1F6FA8"
ALERTA = "#932031"
LOGRO = "#2C7D6B"

_TRAMADAS = (3, 4)
"""Indices de serie que exigen codificacion secundaria."""


def relleno_serie(j: int) -> str:
    """El relleno de la serie j: color plano, o color con trama si j lo exige."""
    return f"url(#dcgov-trama-{j})" if j in _TRAMADAS else SERIES[j % len(SERIES)]


def _defs() -> str:
    """Las tramas de la cuarta y la quinta serie: rayado a 45 y a 135 grados."""
    partes = []
    for j, angulo in zip(_TRAMADAS, (45, 135)):
        color = SERIES[j]
        partes.append(
            f'<pattern id="dcgov-trama-{j}" width="6" height="6" patternUnits="userSpaceOnUse" '
            f'patternTransform="rotate({angulo})"><rect width="6" height="6" fill="{color}"/>'
            f'<path d="M0 0 L0 6" stroke="#FFFFFF" stroke-width="2" opacity="0.55"/></pattern>'
        )
    return f"<defs>{''.join(partes)}</defs>"


FUENTE = "'DM Sans 14pt', 'DM Sans', 'DejaVu Sans', sans-serif"
FUENTE_MEDIA = "'DM Sans 14pt Medium', 'DM Sans', 'DejaVu Sans', sans-serif"
PIE = "Fuente: elaboración propia."
PIE_CORRIDA = "Fuente: elaboración propia a partir de la corrida del experimento."

SIN_PIE = False
"""Suprime la nota de fuente dentro de la figura.

El formato del documento exige que la nota vaya como texto del informe, debajo de
la figura, y no dibujada dentro de ella: asi se puede seleccionar, se indexa y se
lee con el resto del parrafo. Pero una figura que sale del repositorio por su
cuenta -en el README, en una presentacion- tiene que llevar su fuente consigo.
De ahi las dos variantes: con nota para el repositorio, sin ella para el informe,
que la pone como parrafo."""


def esc(t) -> str:
    return html.escape(str(t), quote=False)


def sin_acentos(t: str) -> str:
    plano = unicodedata.normalize("NFKD", str(t))
    return "".join(c for c in plano if not unicodedata.combining(c))


def texto(x, y, t, tam=13, peso=400, color=TINTA, ancla="start", media=False):
    familia = FUENTE_MEDIA if media else FUENTE
    salida = []
    for i, linea in enumerate(str(t).split("\n")):
        dy = (i - (len(str(t).split("\n")) - 1) / 2) * tam * 1.3
        salida.append(
            f'<text x="{x}" y="{y + dy:.1f}" font-family="{familia}" font-size="{tam}" font-weight="{peso}" '
            f'fill="{color}" text-anchor="{ancla}" dominant-baseline="central">{esc(linea)}</text>'
        )
    return "".join(salida)


def rect(x, y, w, h, relleno, borde=None, radio=0, grosor=1):
    linea = f' stroke="{borde}" stroke-width="{grosor}"' if borde else ""
    return (
        f'<rect x="{x}" y="{y:.1f}" width="{max(w, 0):.1f}" height="{max(h, 0):.1f}" '
        f'rx="{radio}" fill="{relleno}"{linea}/>'
    )


def linea(x1, y1, x2, y2, color=BORDE, grosor=1, discontinua=False):
    guion = ' stroke-dasharray="4 4"' if discontinua else ""
    return f'<path d="M{x1} {y1} L{x2} {y2}" stroke="{color}" stroke-width="{grosor}" fill="none"{guion}/>'


_ANCHO_CARACTER = 6.85
"""Ancho medio de un caracter a 13 px. Solo se usa si no se puede medir la fuente."""

_FUENTES: dict = {}


def ancho_de_texto(contenido: str, tam: float = 13, peso: int = 400) -> float:
    """Lo que mide un texto dibujado, en unidades del lienzo.

    Medido contra la fuente con que el rasterizador lo va a dibujar, y no contado
    por caracteres: entre «WWW» e «iii» la cuenta por caracteres se equivoca en un
    tercio, y con ese margen un rotulo cabe en la cuenta y se sale en la figura.

    La distincion entre la fuente *pedida* y la *dibujada* importa: la familia
    declarada es DM Sans y el entorno que rasteriza puede no tenerla, de modo que
    se resuelve como lo hace el rasterizador y se mide la que de verdad sale.

    Si no hay con que medir -ni PIL ni `fontconfig`-, se vuelve a la cuenta por
    caracteres, que es conservadora y por tanto parte antes de tiempo en vez de
    tarde.
    """
    clave = (round(tam, 1), peso >= 600)
    if clave not in _FUENTES:
        try:
            import subprocess

            from PIL import ImageFont

            familia = "DM Sans:bold" if peso >= 600 else "DM Sans"
            ruta = subprocess.run(
                ["fc-match", "-f", "%{file}", familia], capture_output=True, text=True, check=False
            ).stdout.strip()
            _FUENTES[clave] = ImageFont.truetype(ruta, max(1, round(tam * 10)))
        except Exception:  # noqa: BLE001 - sin fuente que medir, se estima
            _FUENTES[clave] = None
    fuente = _FUENTES[clave]
    if fuente is None:
        return len(contenido) * _ANCHO_CARACTER * tam / 13
    return fuente.getlength(contenido) / 10


def recortar(contenido: str, limite: float, tam: float = 12, peso: int = 400) -> str:
    """El texto que cabe en `limite`, con puntos suspensivos si hubo que cortar.

    Una celda de tabla no se puede envolver sin descuadrar la fila, de modo que
    lo que no cabe se corta. Cortar a la vista es correcto; salirse del lienzo y
    que el documento lo recorte en silencio, no: el lector no tiene forma de
    saber que falta algo.
    """
    if ancho_de_texto(contenido, tam, peso) <= limite:
        return contenido
    corto = contenido
    while corto and ancho_de_texto(corto + "…", tam, peso) > limite:
        corto = corto[:-1]
    return corto.rstrip(" ,;:·-") + "…"


def envolver(subtitulo: str, ancho: int, x: int = 34, tam: int = 13, peso: int = 400) -> list[str]:
    """El subtitulo partido en lineas que caben en el lienzo.

    Sin esto, un subtitulo largo se sale por el margen derecho y el documento se
    lleva la figura cortada. Las lineas que el autor separo con un salto se
    respetan y se envuelven por separado.
    """
    disponible = ancho - 2 * x
    salida: list[str] = []
    for parrafo in str(subtitulo).split("\n"):
        palabras = parrafo.split()
        if not palabras:
            salida.append("")
            continue
        linea_actual = palabras[0]
        for palabra in palabras[1:]:
            tentativa = f"{linea_actual} {palabra}"
            if ancho_de_texto(tentativa, tam, peso) <= disponible:
                linea_actual = tentativa
            else:
                salida.append(linea_actual)
                linea_actual = palabra
        salida.append(linea_actual)
    return salida


def encabezado(titulo, subtitulo="", x=34, y=40, ancho=None):
    """Titulo y subtitulo. Con `ancho`, el subtitulo se envuelve al lienzo."""
    s = [texto(x, y, titulo, 21, 700)]
    lineas = envolver(subtitulo, ancho, x) if (subtitulo and ancho) else str(subtitulo).split("\n")
    if subtitulo:
        for i, parte in enumerate(lineas):
            s.append(texto(x, y + 26 + i * 20, parte, 13, 400, TINTA_SUAVE))
    return "".join(s)


def _desplazamiento(subtitulo, ancho, x=34, base=2) -> int:
    """Pixeles extra que hay que bajar el contenido cuando el subtitulo ocupa
    mas lineas de las que el alto de la figura da por supuestas."""
    if not subtitulo:
        return 0
    return max(0, len(envolver(subtitulo, ancho, x)) - base) * 20


def leyenda(x, y, etiquetas, colores=None, paso=None):
    """Rotulo por serie. El cuadro lleva la misma trama que el relleno de la serie.

    Los rotulos fluyen segun su largo en vez de ir a paso fijo: con paso fijo, un
    rotulo de cuatro palabras se monta sobre el siguiente.
    """
    s = []
    lx = x
    for i, et in enumerate(etiquetas):
        relleno = colores[i % len(colores)] if colores else relleno_serie(i)
        s.append(rect(lx, y - 6, 12, 12, relleno, radio=2))
        s.append(texto(lx + 20, y, et, 13, 500, TINTA, media=True))
        lx += paso if paso else 20 + len(str(et)) * _ANCHO_CARACTER + 26
    return "".join(s)


def lienzo(w, h, cuerpo, titulo="", pie=PIE, x_pie=34):
    nota = texto(x_pie, h - 24, pie, 12, 400, TINTA_SUAVE) if (pie and not SIN_PIE) else ""
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
        f'role="img" aria-label="{esc(sin_acentos(titulo))}"><title>{esc(sin_acentos(titulo))}</title>'
        f'{_defs()}<rect width="{w}" height="{h}" fill="{SUPERFICIE}"/>{cuerpo}{nota}</svg>'
    )


def guardar(nombre: str, svg: str, destino: Path, escala: int = 2) -> Path:
    import cairosvg

    destino = Path(destino)
    destino.mkdir(parents=True, exist_ok=True)
    (destino / f"{nombre}.svg").write_text(svg, encoding="utf-8")
    png = destino / f"{nombre}.png"
    cairosvg.svg2png(bytestring=svg.encode("utf-8"), write_to=str(png), scale=escala)
    return png


# ------------------------------------------------------------------ formas comunes


def barras(
    filas,
    titulo,
    subtitulo="",
    ancho=ANCHO,
    x_eti=34,
    x0=430,
    alto_barra=24,
    paso=38,
    maximo=None,
    color=ACENTO,
    formato=None,
    pie=PIE_CORRIDA,
):
    """Barras horizontales: una por fila (etiqueta, valor) o (etiqueta, valor, color).

    Horizontales porque las etiquetas son nombres largos; girar el texto para
    meterlo bajo una barra vertical lo haria ilegible en el documento impreso.
    """
    formato = formato or (lambda v: f"{v:,}".replace(",", "."))
    extra = _desplazamiento(subtitulo, ancho, x_eti)
    alto = 120 + extra + len(filas) * paso + 40
    util = ancho - x0 - 170
    tope = maximo or max([f[1] for f in filas] + [1])
    s = [encabezado(titulo, subtitulo, x_eti, ancho=ancho)]
    y = 120 + extra
    for fila in filas:
        etiqueta, valor = fila[0], fila[1]
        col = fila[2] if len(fila) > 2 else color
        largo = util * (valor / tope) if tope else 0
        s.append(texto(x_eti, y + alto_barra / 2, etiqueta, 13, 500, TINTA, media=True))
        s.append(rect(x0, y, util, alto_barra, PISTA, radio=3))
        if valor:
            s.append(rect(x0, y, max(largo, 3), alto_barra, col, radio=3))
        s.append(
            texto(
                x0 + max(largo, 3) + 12, y + alto_barra / 2, formato(valor), 12, 500, TINTA_SUAVE, media=True
            )
        )
        y += paso
    return lienzo(ancho, alto, "".join(s), titulo, pie)


def barras_agrupadas(
    grupos,
    series,
    titulo,
    subtitulo="",
    ancho=ANCHO,
    x_eti=34,
    x0=430,
    formato=None,
    pie=PIE_CORRIDA,
    maximo=None,
):
    """Un grupo por fila con una barra por serie. `grupos`: (etiqueta, nota, [valores])."""
    formato = formato or (lambda v: f"{v:g}")
    alto_barra, paso = 20, 26
    extra = _desplazamiento(subtitulo, ancho, x_eti)
    alto = 150 + extra + sum(len(series) * paso + 46 for _ in grupos)
    util = ancho - x0 - 170
    tope = maximo or max([max(g[2]) for g in grupos] + [1])
    s = [encabezado(titulo, subtitulo, x_eti, ancho=ancho), leyenda(x0, 93 + extra, series)]
    y = 140 + extra
    for etiqueta, nota, valores in grupos:
        s.append(texto(x_eti, y + 12, etiqueta, 15, 700))
        if nota:
            s.append(texto(x_eti, y + 34, nota, 12, 400, TINTA_SUAVE))
        for j, valor in enumerate(valores):
            yy = y + j * paso
            largo = util * (valor / tope) if tope else 0
            s.append(rect(x0, yy, util, alto_barra, PISTA, radio=3))
            if valor:
                s.append(rect(x0, yy, max(largo, 3), alto_barra, relleno_serie(j), radio=3))
            s.append(
                texto(
                    x0 + max(largo, 3) + 10,
                    yy + alto_barra / 2,
                    formato(valor),
                    12,
                    500,
                    TINTA_SUAVE,
                    media=True,
                )
            )
        y += len(series) * paso + 46
    return lienzo(ancho, alto, "".join(s), titulo, pie)


def cifras(tarjetas, titulo, subtitulo="", ancho=ANCHO, pie=PIE_CORRIDA, por_fila=4):
    """Cifras grandes con su rotulo. Para los numeros que resumen el experimento."""
    filas = [tarjetas[i : i + por_fila] for i in range(0, len(tarjetas), por_fila)]
    extra = _desplazamiento(subtitulo, ancho)
    alto = 130 + extra + len(filas) * 180 + 30
    ancho_t = (ancho - 68 - (por_fila - 1) * 20) / por_fila
    s = [encabezado(titulo, subtitulo, ancho=ancho)]
    # El rotulo se envuelve al ancho de su tarjeta, y la tarjeta crece con el. En
    # el lienzo ancho los rotulos cabian en una linea; en el vertical, uno de
    # cuatro palabras se salia por el borde de la figura (ronda 7).
    envueltos = [[envolver(t[1], int(ancho_t) + 68, 34, 13) for t in fila] for fila in filas]
    lineas_max = max((max(len(e) for e in fila) for fila in envueltos), default=1)
    alto_t = 136 + lineas_max * 18
    alto = 130 + extra + len(filas) * (alto_t + 20) + 30
    y = 130 + extra
    for fila, rotulos in zip(filas, envueltos):
        for i, tarjeta in enumerate(fila):
            col = tarjeta[2] if len(tarjeta) > 2 else ACENTO
            x = 34 + i * (ancho_t + 20)
            s.append(rect(x, y, ancho_t, alto_t, PISTA, BORDE, 6))
            s.append(texto(x + 24, y + 56, tarjeta[0], 46, 700, col))
            for k, parte in enumerate(rotulos[i]):
                s.append(texto(x + 24, y + 96 + k * 18, parte, 13, 400, TINTA))
        y += alto_t + 20
    return lienzo(ancho, alto, "".join(s), titulo, pie)


def embudo(etapas, titulo, subtitulo="", ancho=ANCHO, pie=PIE_CORRIDA):
    """Etapas de un proceso con lo que sobrevive a cada una. `etapas`: (nombre, n, nota)."""
    extra = _desplazamiento(subtitulo, ancho)
    # En el lienzo vertical la columna de rotulos y la pista se disputan el mismo
    # ancho: la nota de cada etapa se envuelve debajo de su nombre, y la pista
    # ocupa el ancho entero de la figura bajo las dos (ronda 7).
    x0, util = 34, ancho - 34 - 72
    notas = [envolver(nota, ancho - 74, 20, 12) for _, _, nota in etapas]
    altos = [56 + len(n) * 17 for n in notas]
    alto = 130 + extra + sum(altos) + 40
    tope = max([e[1] for e in etapas] + [1])
    s = [encabezado(titulo, subtitulo, ancho=ancho)]
    y = 130 + extra
    for i, ((nombre, n, _), partes, alto_etapa) in enumerate(zip(etapas, notas, altos)):
        largo = util * (n / tope) if tope else 0
        s.append(rect(34, y, 22, 22, SERIES[0] if i == 0 else BANDA, radio=11))
        s.append(texto(45, y + 11, str(i + 1), 12, 700, "#FFFFFF" if i == 0 else TINTA, "middle"))
        s.append(texto(68, y + 11, nombre, 15, 700, media=True))
        for k, parte in enumerate(partes):
            s.append(texto(68, y + 30 + k * 17, parte, 12, 400, TINTA_SUAVE))
        yb = y + 28 + len(partes) * 17
        s.append(rect(x0, yb, util, 20, PISTA, radio=3))
        s.append(rect(x0, yb, max(largo, 4), 20, SERIES[0], radio=3))
        s.append(texto(x0 + util + 10, yb + 10, f"{n}", 14, 700, TINTA, media=True))
        y += alto_etapa
    return lienzo(ancho, alto, "".join(s), titulo, pie)


def plano(celdas, filas, columnas, titulo, subtitulo="", ancho=ANCHO, pie=PIE, etiqueta_fila=None):
    """Cuadricula de dos facetas: `celdas[(fila, columna)]` -> texto de la celda."""
    etiqueta_fila = etiqueta_fila or (lambda f: f)
    x0, ancho_col, alto_fila = 330, (ancho - 330 - 40) / len(columnas), 86
    extra = _desplazamiento(subtitulo, ancho)
    alto = 150 + extra + len(filas) * alto_fila + 40
    s = [encabezado(titulo, subtitulo, ancho=ancho)]
    for j, col in enumerate(columnas):
        s.append(texto(x0 + j * ancho_col + ancho_col / 2, 124 + extra, col, 13, 700, TINTA, "middle"))
    y = 142 + extra
    for f in filas:
        s.append(texto(34, y + alto_fila / 2, etiqueta_fila(f), 13, 700))
        for j, col in enumerate(columnas):
            x = x0 + j * ancho_col
            contenido = celdas.get((f, col))
            lleno = bool(contenido)
            s.append(
                rect(x + 4, y + 4, ancho_col - 8, alto_fila - 8, BANDA if lleno else SUPERFICIE, BORDE, 4)
            )
            if lleno:
                s.append(
                    texto(
                        x + ancho_col / 2, y + alto_fila / 2, contenido, 13, 500, TINTA, "middle", media=True
                    )
                )
            else:
                s.append(texto(x + ancho_col / 2, y + alto_fila / 2, "—", 14, 400, BORDE, "middle"))
        y += alto_fila
    return lienzo(ancho, alto, "".join(s), titulo, pie)


def comparacion(izquierda, derecha, titulo, subtitulo="", ancho=ANCHO, pie=PIE_CORRIDA):
    """Dos paneles enfrentados. Cada lado: (titulo, cifra, color, [lineas])."""
    extra = _desplazamiento(subtitulo, ancho)
    # El panel crece con el texto: la primera linea cae 152 px bajo su borde
    # superior y cada siguiente 24 mas, y abajo quedan 10 de respiro.
    renglones = max(len(izquierda[3]), len(derecha[3]))
    cuerpo_alto = max(280, 162 + renglones * 24)
    alto = 130 + extra + cuerpo_alto + 54
    mitad = (ancho - 88) / 2
    s = [encabezado(titulo, subtitulo, ancho=ancho)]
    for i, (sub, cifra, color, lineas) in enumerate([izquierda, derecha]):
        x = 34 + i * (mitad + 20)
        s.append(rect(x, 130 + extra, mitad, cuerpo_alto, PISTA, BORDE, 6))
        s.append(texto(x + 26, 164 + extra, sub, 14, 700, color))
        s.append(texto(x + 26, 226 + extra, cifra, 52, 700, color))
        yy = 282 + extra
        for linea_txt in lineas:
            s.append(texto(x + 26, yy, linea_txt, 13, 400, TINTA))
            yy += 24
    return lienzo(ancho, alto, "".join(s), titulo, pie)


ESTADOS = {
    "poblada": (ACENTO, "#E4EEF6", "●"),
    "vacia": (TINTA_SUAVE, BANDA, "○"),
    "imposible": (BORDE, SUPERFICIE, "×"),
    "cubierta": (LOGRO, "#E3EFEB", "✓"),
    "descubierta": (ALERTA, "#F6E6EC", "✗"),
    "neutra": (TINTA_SUAVE, PISTA, "–"),
}
"""Estado de una celda: tinta, relleno y marca. La marca existe para que la
cuadricula se lea impresa en blanco y negro, donde el relleno no distingue."""


def cuadricula(celdas, filas, columnas, titulo, subtitulo="", ancho=ANCHO, pie=PIE, x0=300, alto_fila=76):
    """Cuadricula de dos facetas con estado por celda: `celdas[(fila, col)] = (texto, estado)`."""
    ancho_col = (ancho - x0 - 40) / len(columnas)
    extra = _desplazamiento(subtitulo, ancho)
    alto = 150 + extra + len(filas) * alto_fila + 44
    s = [encabezado(titulo, subtitulo, ancho=ancho)]
    for j, col in enumerate(columnas):
        s.append(texto(x0 + j * ancho_col + ancho_col / 2, 124 + extra, col, 12, 700, TINTA, "middle"))
    y = 142 + extra
    for f in filas:
        s.append(texto(34, y + alto_fila / 2, f, 12, 700))
        for j, col in enumerate(columnas):
            x = x0 + j * ancho_col
            contenido, estado = celdas.get((f, col), ("", "imposible"))
            tinta, relleno, marca = ESTADOS.get(estado, ESTADOS["neutra"])
            s.append(rect(x + 4, y + 4, ancho_col - 8, alto_fila - 8, relleno, BORDE, 4))
            s.append(texto(x + ancho_col / 2, y + alto_fila / 2 - 11, marca, 15, 700, tinta, "middle"))
            if contenido:
                s.append(
                    texto(
                        x + ancho_col / 2,
                        y + alto_fila / 2 + 13,
                        contenido,
                        11,
                        500,
                        tinta,
                        "middle",
                        media=True,
                    )
                )
        y += alto_fila
    return lienzo(ancho, alto, "".join(s), titulo, pie)


def envolver_celda(
    contenido: str, limite: float, tam: float = 12, peso: int = 400, max_lineas: int = 3
) -> list[str]:
    """El texto partido en lineas que caben en `limite`; la ultima se recorta si
    hacen falta mas de `max_lineas`. Antes la celda se cortaba a una linea con
    puntos suspensivos y en las tablas de texto (el bloque de control, el banco
    adversario, el veredicto de las predicciones) se perdia la mitad de cada
    celda (ronda 10, revision de forma)."""
    # Un margen de seguridad: el ancho se estima y las entidades (&gt;) se miden
    # distinto de como se escriben.
    limite = limite - 14
    palabras = contenido.split()
    lineas, actual = [], ""
    for palabra in palabras:
        candidata = (actual + " " + palabra).strip()
        if actual and ancho_de_texto(candidata, tam, peso) > limite:
            lineas.append(actual)
            actual = palabra
        else:
            actual = candidata
    if actual:
        lineas.append(actual)
    if len(lineas) > max_lineas:
        sobra = " ".join(lineas[max_lineas - 1 :])
        lineas = lineas[: max_lineas - 1] + [recortar(sobra, limite, tam, peso)]
    return [recortar(ln, limite, tam, peso) for ln in lineas] or [""]


def tabla(
    cabeceras,
    filas,
    titulo,
    subtitulo="",
    ancho=ANCHO,
    pie=PIE_CORRIDA,
    anchos=None,
    estados=None,
    max_lineas=3,
):
    """Tabla con cabecera. `filas`: listas de celdas; `estados`: estado por fila, opcional.

    Las celdas se envuelven hasta en `max_lineas` lineas y la fila crece con ellas."""
    anchos = anchos or [1 / len(cabeceras)] * len(cabeceras)
    total = ancho - 68
    alto_linea, margen = 17, 17
    extra = _desplazamiento(subtitulo, ancho)
    xs, acumulado = [], 34.0
    for peso in anchos:
        xs.append(acumulado)
        acumulado += total * peso

    # Primero se envuelve todo, para saber cuanto mide cada fila.
    celdas_por_fila = []
    for k, fila in enumerate(filas):
        estado = (estados or [None] * len(filas))[k]
        envueltas = []
        for i, celda in enumerate(fila):
            caben = total * anchos[i] - 14
            if i == 0 and estado in ESTADOS:
                envueltas.append(envolver_celda(str(celda), caben - 10, 12, 500, max_lineas))
            else:
                envueltas.append(envolver_celda(str(celda), caben, 12, 500 if i == 0 else 400, max_lineas))
        celdas_por_fila.append(envueltas)
    altos = [max(len(c) for c in envueltas) * alto_linea + margen for envueltas in celdas_por_fila]
    alto_cab = alto_linea + margen
    alto = 140 + extra + alto_cab + sum(altos) + 44
    s = [encabezado(titulo, subtitulo, ancho=ancho)]
    y = 124 + extra
    s.append(rect(34, y, total, alto_cab, BANDA, radio=3))
    for x, cab in zip(xs, cabeceras):
        s.append(texto(x + 10, y + alto_cab / 2, cab, 12, 700))
    y += alto_cab
    for k, envueltas in enumerate(celdas_por_fila):
        estado = (estados or [None] * len(filas))[k]
        alto_fila = altos[k]
        if k % 2:
            s.append(rect(34, y, total, alto_fila, PISTA))
        s.append(linea(34, y, 34 + total, y, BORDE, 1))
        for i, (x, lineas) in enumerate(zip(xs, envueltas)):
            # Solo la primera celda lleva el color y la marca del estado: tenir
            # la fila entera convierte el color en ruido y pierde la marca.
            y0 = y + margen / 2 + alto_linea / 2
            for j, ln in enumerate(lineas):
                cy = y0 + j * alto_linea
                if i == 0 and estado in ESTADOS:
                    tinta, _, marca = ESTADOS[estado]
                    if j == 0:
                        s.append(texto(x + 2, cy, marca, 12, 700, tinta))
                    s.append(texto(x + 20, cy, ln, 12, 500, tinta, media=True))
                else:
                    peso = 500 if i == 0 else 400
                    s.append(texto(x + 10, cy, ln, 12, peso, TINTA, media=i == 0))
        y += alto_fila
    s.append(linea(34, y, 34 + total, y, BORDE, 1))
    return lienzo(ancho, alto, "".join(s), titulo, pie)


def apiladas(filas, series, titulo, subtitulo="", ancho=ANCHO, pie=PIE_CORRIDA, x0=300, formato=None):
    """Una barra apilada por fila, con un segmento por serie. `filas`: (etiqueta, [valores]).

    Entre segmentos queda un hueco del color de la superficie: sin el, dos
    segmentos de tono proximo se leen como uno solo.
    """
    formato = formato or (lambda v: f"{v:,}".replace(",", "."))
    alto_barra, paso = 30, 50
    extra = _desplazamiento(subtitulo, ancho)
    alto = 150 + extra + len(filas) * paso + 44
    util = ancho - x0 - 150
    s = [encabezado(titulo, subtitulo, ancho=ancho), leyenda(x0, 110 + extra, series)]
    y = 142 + extra
    for etiqueta, valores in filas:
        suma = sum(valores) or 1
        s.append(texto(34, y + alto_barra / 2, etiqueta, 13, 500, TINTA, media=True))
        s.append(rect(x0, y, util, alto_barra, PISTA, radio=3))
        x = x0
        for j, valor in enumerate(valores):
            largo = util * valor / suma
            if valor:
                s.append(rect(x, y, max(largo - 2, 1), alto_barra, relleno_serie(j), radio=3))
                if largo > 54:
                    s.append(
                        texto(
                            x + largo / 2 - 1,
                            y + alto_barra / 2,
                            formato(valor),
                            11,
                            500,
                            "#FFFFFF",
                            "middle",
                            media=True,
                        )
                    )
            x += largo
        s.append(texto(x0 + util + 12, y + alto_barra / 2, formato(suma), 12, 500, TINTA_SUAVE, media=True))
        y += paso
    return lienzo(ancho, alto, "".join(s), titulo, pie)


def lista_de_estado(items, titulo, subtitulo="", ancho=ANCHO, pie=PIE):
    """Filas con un estado a la izquierda. `items`: (estado, titulo, detalle)."""
    colores = {"si": LOGRO, "no": ALERTA, "pendiente": "#D97706", "neutro": TINTA_SUAVE}
    marcas = {"si": "✓", "no": "✗", "pendiente": "•", "neutro": "–"}
    extra = _desplazamiento(subtitulo, ancho)
    # El detalle se envuelve al ancho que queda a la derecha de la marca. Sin
    # esto, en el lienzo vertical tres de los cuatro detalles se salian de la
    # figura por el borde derecho (ronda 7).
    partidos = [envolver(d, ancho - 42, 34, 12) for _, _, d in items]
    s = [encabezado(titulo, subtitulo, ancho=ancho)]
    alto = 130 + extra + sum(40 + len(p) * 18 for p in partidos) + 40
    y = 126 + extra
    for (estado, tit, _), detalle in zip(items, partidos):
        color = colores.get(estado, TINTA_SUAVE)
        s.append(rect(34, y, 26, 26, color, radio=13))
        s.append(texto(47, y + 13, marcas.get(estado, "–"), 14, 700, "#FFFFFF", "middle"))
        s.append(texto(76, y + 6, tit, 14, 700))
        for k, parte in enumerate(detalle):
            s.append(texto(76, y + 28 + k * 18, parte, 12, 400, TINTA_SUAVE))
        y += 40 + len(detalle) * 18
    return lienzo(ancho, alto, "".join(s), titulo, pie)
