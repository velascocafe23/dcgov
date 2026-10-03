"""Diagramas de arquitectura de dcgov en el estilo de las arquitecturas de referencia de Databricks.

    python docs/arquitectura/generar.py

Produce SVG y PNG de las tres figuras del capitulo 6. Iconos de linea dibujados
aqui mismo, sin dependencias de terceros; tipografia DM Sans si esta instalada.
"""

from __future__ import annotations

import html
import math
from pathlib import Path

import cairosvg

AQUI = Path(__file__).parent
TEAL = "#1B3139"
NARANJA = "#FF5F46"
VERDE = "#6FB39B"
GRIS = "#EEEDE9"
BORDE = "#C9C7C1"
TEXTO_SUAVE = "#5A6670"
FUENTE = "'DM Sans 14pt', 'DM Sans', 'DejaVu Sans', sans-serif"
FUENTE_MEDIA = "'DM Sans 14pt Medium', 'DM Sans', 'DejaVu Sans', sans-serif"
TRAZO = 2.2
ESCALA_TEXTO = 1.25
"""Factor sobre todos los tamanos de letra: las figuras se imprimen en pagina horizontal del informe."""


# ------------------------------------------------------------------ iconos
# Cada icono se dibuja en una caja de 48 x 48 con centro en (0, 0).

def _g(x, y, cuerpo, escala=1.0, color=TEAL):
    return (f'<g transform="translate({x},{y}) scale({escala})" fill="none" stroke="{color}" '
            f'stroke-width="{TRAZO}" stroke-linecap="round" stroke-linejoin="round">{cuerpo}</g>')


ICONOS = {
    "edificio": '<rect x="-14" y="-18" width="20" height="36"/><rect x="6" y="-6" width="10" height="24"/>'
                '<path d="M-9 -11h4M-9 -4h4M-9 3h4M-2 -11h2M-2 -4h2M-2 3h2M10 0h2M10 7h2"/><path d="M-19 18h38"/>',
    "base_datos": '<ellipse cx="0" cy="-12" rx="14" ry="5"/><path d="M-14 -12v24c0 3 6 5 14 5s14-2 14-5v-24"/>'
                  '<path d="M-14 0c0 3 6 5 14 5s14-2 14-5"/>',
    "documento": '<path d="M-12 -18h16l8 8v28h-24z"/><path d="M4 -18v8h8"/><path d="M-7 -2h14M-7 5h14M-7 12h9"/>',
    "contrato": '<path d="M-14 -18h16l8 8v28h-24z"/><path d="M2 -18v8h8"/><path d="M-9 -4h10M-9 3h8"/>'
                '<path d="M8 4l8 3v6c0 5-4 8-8 9c-4-1-8-4-8-9v-6z"/><path d="M5 12l2 2l4-4"/>',
    "chispa": '<path d="M-2 -18c1 10 5 14 15 15c-10 1-14 5-15 15c-1-10-5-14-15-15c10-1 14-5 15-15z"/>'
              '<path d="M13 -16v8M9 -12h8"/>',
    "censo": '<path d="M-16 14v-8M-9 14v-16M-2 14v-10"/><circle cx="8" cy="-4" r="8"/><path d="M14 2l6 6"/>'
             '<path d="M-19 14h16"/>',
    "persona_ok": '<circle cx="-4" cy="-9" r="7"/><path d="M-17 16c0-8 6-12 13-12c4 0 7 1 9 3"/>'
                  '<path d="M6 11l4 4l8-8"/>',
    "persona": '<circle cx="0" cy="-9" r="7"/><path d="M-14 16c0-8 6-12 14-12s14 4 14 12"/>',
    "checklist": '<rect x="-14" y="-16" width="28" height="34" rx="2"/><path d="M-6 -20h12v6h-12z"/>'
                 '<path d="M-8 -3l3 3l5-5M-8 9l3 3l5-5M4 -1h5M4 11h5"/>',
    "engranaje": ('<circle cx="0" cy="0" r="6"/>'
                  + "".join(f'<path d="M{8*math.cos(a):.1f} {8*math.sin(a):.1f}L{15*math.cos(a):.1f} {15*math.sin(a):.1f}"/>'
                            for a in [i * math.pi / 4 for i in range(8)])
                  + '<circle cx="0" cy="0" r="11"/>'),
    "etiqueta": '<path d="M-16 -4l12-12h18v18l-12 12z" transform="translate(0 2)"/><circle cx="8" cy="-8" r="3"/>',
    "separar": '<path d="M-18 0h12"/><path d="M-6 0c6 0 8-10 16-10h8M-6 0c6 0 8 10 16 10h8"/>'
               '<path d="M14 -14l4 4l-4 4M14 6l4 4l-4 4"/>',
    "tabla": '<rect x="-17" y="-14" width="34" height="28" rx="2"/><path d="M-17 -5h34M-17 4h34M-5 -14v28M6 -14v28"/>',
    "escudo": '<path d="M0 -18l14 5v10c0 10-6 17-14 20c-8-3-14-10-14-20v-10z"/><path d="M0 -7v9M0 8v1"/>',
    "grafico": '<rect x="-18" y="-15" width="36" height="28" rx="2"/><path d="M-11 7v-6M-4 7v-12M3 7v-8M10 7v-15"/>'
               '<path d="M-6 17h12M0 13v4"/>',
    "capas": '<path d="M0 -16l18 8l-18 8l-18-8z"/><path d="M-18 0l18 8l18-8"/><path d="M-18 8l18 8l18-8"/>',
    "flujo": '<rect x="-18" y="-16" width="12" height="10" rx="2"/><rect x="6" y="-16" width="12" height="10" rx="2"/>'
             '<rect x="-6" y="6" width="12" height="10" rx="2"/><path d="M-6 -11h12M-12 -6v7h6M12 -6v7h-6"/>',
    "linaje": '<circle cx="-13" cy="0" r="4"/><circle cx="10" cy="-11" r="4"/><circle cx="10" cy="11" r="4"/>'
              '<path d="M-9 -1l15-8M-9 1l15 8"/>',
    "producto": '<path d="M0 -17l15 8v17l-15 8l-15-8v-17z"/><path d="M-15 -9l15 8l15-8M0 -1v17"/>',
}


def icono(nombre, x, y, escala=1.0, color=TEAL):
    return _g(x, y, ICONOS[nombre], escala, color)


# ------------------------------------------------------------------ primitivas

def texto(x, y, t, tam=14, peso=400, color=TEAL, ancla="middle", media=False):
    lineas = t.split("\n")
    familia = FUENTE_MEDIA if media else FUENTE
    tam = round(tam * ESCALA_TEXTO, 1)
    out = []
    for i, linea in enumerate(lineas):
        dy = (i - (len(lineas) - 1) / 2) * tam * 1.25
        out.append(f'<text x="{x}" y="{y + dy:.1f}" font-family="{familia}" font-size="{tam}" '
                   f'font-weight="{peso}" fill="{color}" text-anchor="{ancla}" dominant-baseline="central">{html.escape(linea)}</text>')
    return "".join(out)


def caja(x, y, w, h, relleno="#FFFFFF", borde=BORDE, discontinua=False, radio=0, grosor=1.5):
    dash = ' stroke-dasharray="5 4"' if discontinua else ""
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{radio}" fill="{relleno}" stroke="{borde}" '
            f'stroke-width="{grosor}"{dash}/>')


def encabezado(x, y, w, t, relleno=TEAL, color="#FFFFFF", alto=40, tam=16):
    return caja(x, y, w, alto, relleno, relleno) + texto(x + w / 2, y + alto / 2, t, tam, 700, color)


def insignia(x, y, n):
    return (f'<circle cx="{x}" cy="{y}" r="15" fill="{VERDE}" stroke="{TEAL}" stroke-width="1.5"/>'
            + texto(x, y + 0.5, str(n), 15, 700, TEAL))


def flecha(puntos, color=TEAL, discontinua=False, grosor=2):
    d = "M" + " L".join(f"{px} {py}" for px, py in puntos)
    dash = ' stroke-dasharray="6 5"' if discontinua else ""
    return (f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{grosor}"{dash} '
            f'marker-end="url(#punta-{color.strip("#")})"/>')


def item(x, y, nombre_icono, rotulo, ancho=120, tam=13, color=TEAL):
    """Icono con su rotulo debajo, centrado en x."""
    return icono(nombre_icono, x, y, 1.0, color) + texto(x, y + 50, rotulo, tam, 500, TEAL, media=True)


def lienzo(w, h, cuerpo):
    marcadores = "".join(
        f'<marker id="punta-{c.strip("#")}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" '
        f'orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="{c}"/></marker>'
        for c in (TEAL, NARANJA, VERDE, "#2F7D63", "#C4553A", TEXTO_SUAVE)
    )
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">'
            f'<defs>{marcadores}</defs><rect width="{w}" height="{h}" fill="#FFFFFF"/>{cuerpo}</svg>')


def guardar(nombre, svg):
    (AQUI / f"{nombre}.svg").write_text(svg, encoding="utf-8")
    cairosvg.svg2png(bytestring=svg.encode("utf-8"), write_to=str(AQUI / f"{nombre}.png"), scale=2)
    print(f"-> {nombre}.svg / .png")


def ancho_texto(t, tam, peso=700):
    """Ancho aproximado de una linea en DM Sans, para ubicar iconos junto al texto."""
    return len(t) * tam * ESCALA_TEXTO * (0.56 if peso >= 600 else 0.52)


def barra(x, y, w, h, t, nombre_icono, tam=17, relleno=TEAL):
    """Barra oscura con icono y texto centrados como un solo bloque."""
    ancho = ancho_texto(t, tam) + 44
    inicio = x + (w - ancho) / 2
    return (caja(x, y, w, h, relleno, relleno) + icono(nombre_icono, inicio + 16, y + h / 2, 0.62, "#FFFFFF")
            + texto(inicio + 44, y + h / 2, t, tam, 700, "#FFFFFF", "start"))


def marco_plataforma(x, y, w, h, titulo="Data Intelligence Platform · Databricks"):
    medio = ancho_texto(titulo, 19) / 2
    return (caja(x, y, w, h, "#FFFFFF", NARANJA, grosor=3)
            + caja(x, y, w, 44, NARANJA, NARANJA)
            + icono("capas", x + w / 2 - medio - 26, y + 22, 0.6, "#FFFFFF")
            + texto(x + w / 2, y + 22, titulo, 19, 700, "#FFFFFF")
            + icono("capas", x + w / 2 + medio + 26, y + 22, 0.6, "#FFFFFF"))


def columna_externa(x, y, w, h, titulo):
    return caja(x, y, w, h, "#FFFFFF", BORDE) + encabezado(x, y, w, titulo, GRIS, TEAL, 44, 16)


# ------------------------------------------------------------------ figura 2: arquitectura

def arquitectura():
    """La arquitectura de contenedores, apilada en vez de tendida.

    Es el diagrama mas denso de los tres y el que mas sufrio al pasar la pagina a
    vertical: sus dos columnas externas -fuentes a la izquierda, consumidores a la
    derecha- se comian casi un tercio del ancho, que a lo alto no sobra. Pasan a
    ser una fila arriba y una fila abajo, y el recorrido de la carga, que ya era de
    arriba abajo dentro de la plataforma, se lee ahora de corrido.
    """
    W = ANCHO_VERTICAL
    s = []
    FX, FW = 20, W - 40

    # Fuentes, en fila.
    s.append(columna_externa(FX, 20, FW, 128, "Fuentes"))
    for i, (ic, rotulo) in enumerate((
        ("edificio", "Productor\nDANE · USAFacts"),
        ("documento", "Documentación\ninstrumental (DDI)"),
        ("base_datos", "Datos crudos"),
    )):
        s.append(item(FX + FW * (i + 0.5) / 3, 92, ic, rotulo))

    # La plataforma, con el recorrido completo dentro.
    PX, PY, PW = FX, 196, FW
    # El marco se dibuja al final, cuando se sabe donde termina lo que contiene:
    # fijarlo a mano dejaba un palmo de blanco bajo Unity Catalog y obligaba a
    # recalcularlo a ojo cada vez que una banda cambiaba de alto.
    marco = len(s)
    s.append("")
    ix, iw = PX + 26, PW - 52

    y = PY + 62
    s.append(barra(ix, y, iw, 42, "Orquestación con Apache Airflow · un DAG por fuente", "flujo", 15))
    s.append(insignia(ix, y, 1))

    # 2 · autoria: cuatro pasos en fila, que es lo que el ancho ahora permite.
    y += 66
    ah = 196
    s.append(caja(ix, y, iw, ah, "#FFFFFF", TEAL, discontinua=True))
    s.append(encabezado(ix, y, iw, "Autoría de contratos", TEAL, "#FFFFFF", 36, 15))
    s.append(insignia(ix, y, 2))
    cols = [ix + iw * (i + 0.5) / 4 for i in range(4)]
    for cx_, (ic, rotulo) in zip(cols, (
        ("documento", "Contexto base\nDDI + esquema"),
        ("chispa", "El LLM propone\nreglas con citas"),
        ("censo", "Censo contra\ndatos reales"),
        ("persona_ok", "Gobierno de datos\nacepta o rechaza"),
    )):
        s.append(item(cx_, y + 100, ic, rotulo))
    for a, b in zip(cols, cols[1:]):
        s.append(flecha([(a + 34, y + 100), (b - 34, y + 100)]))

    # 3 · el contrato, como banda: su contenido es una linea, no una columna.
    y += ah + 18
    s.append(caja(ix, y, iw, 86, "#FFFFFF", TEAL, discontinua=True))
    s.append(insignia(ix, y, 3))
    s.append(icono("contrato", ix + 54, y + 43, 0.9))
    s.append(texto(ix + 96, y + 32, "Contrato de datos · ODCS v3.1.0 con perfil de procedencia",
                   15, 700, TEAL, "start"))
    s.append(texto(ix + 96, y + 60, "versionado en Git · validado en CI", 12, 400, TEXTO_SUAVE, "start"))
    s.append(flecha([(ix + iw / 2, y - 18), (ix + iw / 2, y)]))

    # Bronze, tambien como banda.
    y += 104
    s.append(caja(ix, y, iw, 78, "#FFFFFF", BORDE))
    s.append(caja(ix, y, iw, 8, "#B08D57", "#B08D57"))
    s.append(icono("tabla", ix + 54, y + 44, 0.9))
    s.append(texto(ix + 96, y + 34, "Bronze · tal cual llega", 15, 700, TEAL, "start"))
    s.append(texto(ix + 96, y + 60, "<fuente>_bronze", 12, 400, TEXTO_SUAVE, "start"))

    # 4 · la validacion, cuatro pasos en fila.
    y += 96
    vh = 196
    s.append(caja(ix, y, iw, vh, "#FFFFFF", TEAL, discontinua=True))
    s.append(encabezado(ix, y, iw, "Validación en la frontera Bronze → Silver", TEAL, "#FFFFFF", 36, 15))
    s.append(insignia(ix, y, 4))
    vc = [ix + iw * (i + 0.5) / 4 for i in range(4)]
    for cx_, (ic, rotulo) in zip(vc, (
        ("checklist", "Valida el\ncontrato"),
        ("engranaje", "DQX compila\nlas reglas"),
        ("etiqueta", "dcgov agrega\nla procedencia"),
        ("separar", "DQX aplica\ny separa"),
    )):
        s.append(item(cx_, y + 100, ic, rotulo))
    for a, b in zip(vc, vc[1:]):
        s.append(flecha([(a + 34, y + 100), (b - 34, y + 100)]))
    s.append(flecha([(ix + iw / 2, y - 18), (ix + iw / 2, y)]))

    # 5 · los dos destinos, uno al lado del otro.
    y += vh + 20
    dw = (iw - 24) / 2
    for i, (dx, color, ic, titulo, sub) in enumerate((
        (ix, "#2F7D63", "tabla", "Silver", "filas conformes"),
        (ix + dw + 24, "#C4553A", "escudo", "Cuarentena", "por fuente, con regla y fuente"),
    )):
        s.append(caja(dx, y, dw, 92, "#FFFFFF", BORDE))
        s.append(caja(dx, y, 8, 92, color, color))
        s.append(icono(ic, dx + 56, y + 46, 0.85, color))
        s.append(texto(dx + 98, y + 36, titulo, 15, 700, TEAL, "start"))
        s.append(texto(dx + 98, y + 62, sub, 12, 400, TEXTO_SUAVE, "start"))
        s.append(flecha([(vc[3], y - 20), (vc[3], y - 10), (dx + dw / 2, y - 10), (dx + dw / 2, y)], color))
    s.append(insignia(ix, y, 5))
    silver_x, cuarentena_x = ix + dw / 2, ix + dw + 24 + dw / 2

    # 6 · observabilidad.
    y += 112
    s.append(caja(ix, y, iw, 76, "#FFFFFF", TEAL, discontinua=True))
    s.append(insignia(ix, y, 6))
    s.append(icono("grafico", ix + 54, y + 38, 0.9))
    s.append(texto(ix + 96, y + 28, "Observabilidad", 15, 700, TEAL, "start"))
    s.append(texto(ix + 96, y + 54, "métricas por regla y por versión del contrato · tablero en Databricks SQL",
                   12, 400, TEXTO_SUAVE, "start"))

    # 7 · Unity Catalog, que atraviesa todo lo anterior.
    y += 94
    s.append(barra(ix, y, iw, 42, "Unity Catalog · propiedades, etiquetas y linaje de columna", "capas", 15))
    s.append(insignia(ix, y, 7))

    PH = y + 42 + 26 - PY
    s[marco] = marco_plataforma(PX, PY, PW, PH)

    # Consumidores, en fila al pie.
    cy = PY + PH + 26
    s.append(columna_externa(FX, cy, FW, 128, "Consumidores"))
    destinos = []
    for i, (ic, rotulo) in enumerate((
        ("grafico", "Analítica y BI"),
        ("producto", "Productos de datos\n(capa Gold)"),
        ("persona", "Gobierno de datos\nremediación y revisión"),
    )):
        cx_ = FX + FW * (i + 0.5) / 3
        s.append(item(cx_, cy + 72, ic, rotulo))
        destinos.append(cx_)
    s.append(flecha([(silver_x, PY + PH), (silver_x, cy - 14), (destinos[0], cy - 14), (destinos[0], cy)], "#2F7D63"))
    s.append(flecha([(silver_x, cy - 14), (destinos[1], cy - 14), (destinos[1], cy)], "#2F7D63"))
    s.append(flecha([(cuarentena_x, PY + PH), (cuarentena_x, cy - 14), (destinos[2], cy - 14), (destinos[2], cy)],
                    "#C4553A"))

    # Lo que entra a la plataforma desde las fuentes.
    s.append(flecha([(FX + FW / 2, 148), (FX + FW / 2, PY)]))
    guardar("arquitectura_dcgov", lienzo(W, cy + 128 + 20, "".join(s)))


# ------------------------------------------------------------------ figura 1: contexto

# El informe es vertical de principio a fin desde la V1.4, y estos tres diagramas
# eran lo unico que seguia obligando a girarlo. No se reducen: se vuelven a
# disponer a lo alto. Reducir un lienzo de 1600 a la caja de 14,5 cm habria dejado
# su tipografia en 4 puntos impresos, que no es una figura mas pequena sino una
# figura ilegible.
#
# 1130 es el ancho que deja el texto al mismo tamano impreso que tenia a lo ancho:
# 1600 x 14,5 / 20,4. Y 1480 el alto maximo, que es ese ancho por la proporcion de
# la caja de la pagina.
ANCHO_VERTICAL, ALTO_MAXIMO = 1130, 1480


def contexto():
    W, H = ANCHO_VERTICAL, 960
    s = []
    # La plataforma al centro, lo que entra encima y lo que sale debajo: es el
    # mismo diagrama de contexto, leido de arriba abajo en vez de izquierda a
    # derecha, que es como se lee una pagina vertical.
    PX, PY, PW, PH = 30, 300, W - 60, 280
    s.append(marco_plataforma(PX, PY, PW, PH, "dcgov · Databricks"))
    cxm = PX + PW / 2
    for k, nombre in enumerate(("contrato", "separar", "capas")):
        s.append(icono(nombre, cxm - 150 + k * 150, PY + 118, 1.3))
    s.append(texto(cxm, PY + 196, "Contratos de datos con procedencia documental", 17, 700, TEAL))
    s.append(texto(cxm, PY + 226, "validación en la frontera Bronze → Silver sobre Unity Catalog",
                   14, 400, TEXTO_SUAVE))

    def actor(x, y, w, nombre_icono, titulo, sub):
        return (caja(x, y, w, 150, "#FFFFFF", BORDE) + caja(x, y, w, 40, GRIS, GRIS)
                + texto(x + w / 2, y + 20, titulo, 15, 700, TEAL)
                + icono(nombre_icono, x + 46, y + 100, 0.9)
                + texto(x + 86, y + 100, sub, 13, 400, TEXTO_SUAVE, "start"))

    def rotulo(x, y, t, color=TEXTO_SUAVE):
        return texto(x, y, t, 12, 500, color, "middle", True)

    # Lo que entra: la fuente y el orquestador.
    ancho_arriba = (W - 90) / 2
    s.append(actor(30, 30, ancho_arriba, "edificio", "Productor de la fuente",
                   "entrega datos y su\ndocumentación (DDI)"))
    s.append(actor(60 + ancho_arriba, 30, ancho_arriba, "flujo", "Apache Airflow",
                   "dispara la validación\nde cada carga"))
    for cx_, et in ((30 + ancho_arriba / 2, "datos y DDI"), (60 + ancho_arriba * 1.5, "cada carga")):
        s.append(flecha([(cx_, 180), (cx_, PY)]))
        s.append(rotulo(cx_ + 74, 246, et))

    # Lo que sale: quien propone, quien decide y quien consume.
    ancho_abajo = (W - 120) / 3
    columnas = [30 + i * (ancho_abajo + 30) for i in range(3)]
    s.append(actor(columnas[0], 760, ancho_abajo, "chispa", "Modelos de lenguaje",
                   "propone reglas\ncon citas"))
    s.append(actor(columnas[1], 760, ancho_abajo, "persona_ok", "Gobierno de datos",
                   "acepta o rechaza reglas;\nrevisa la cuarentena"))
    s.append(actor(columnas[2], 760, ancho_abajo, "grafico", "Consumidores analíticos",
                   "reciben solo datos\nconformes (Silver)"))

    # El modelo tiene dos flechas y las demas una: la de ida y la de vuelta se
    # separan en el eje horizontal para que no se dibujen una encima de la otra.
    c0 = columnas[0] + ancho_abajo / 2
    s.append(flecha([(c0 - 64, PY + PH), (c0 - 64, 760)]))
    s.append(rotulo(c0 - 64, 640, "documentación\ny esquema"))
    s.append(flecha([(c0 + 64, 760), (c0 + 64, PY + PH)], TEXTO_SUAVE, discontinua=True))
    s.append(rotulo(c0 + 140, 640, "reglas\npropuestas"))

    c1 = columnas[1] + ancho_abajo / 2
    s.append(flecha([(c1, 760), (c1, PY + PH)]))
    s.append(rotulo(c1 + 62, 660, "decisiones"))

    c2 = columnas[2] + ancho_abajo / 2
    s.append(flecha([(c2, PY + PH), (c2, 760)], "#2F7D63"))
    s.append(rotulo(c2 + 86, 660, "datos conformes", "#2F7D63"))
    guardar("contexto_dcgov", lienzo(W, H, "".join(s)))


# ------------------------------------------------------------------ figura 3: ciclo de vida

def ciclo():
    """El ciclo de vida del contrato, leido de arriba abajo.

    Los seis pasos van apilados y los dos retornos suben por la derecha, fuera de
    la columna: un ciclo dibujado a lo ancho obligaba a girar la pagina, y los
    retornos -que son la parte que de verdad lo hace un ciclo y no una lista-
    quedaban como dos lineas largas por debajo que nadie seguia.
    """
    W = ANCHO_VERTICAL
    pasos = [
        ("chispa", "El LLM propone", "reglas entre variables desde el contexto base"),
        ("censo", "Censo", "contraste con datos reales"),
        ("persona_ok", "Gobierno de datos", "acepta, rechaza, agrega o elimina"),
        ("contrato", "Contrato publicado", "versión semántica y huella"),
        ("separar", "Operación", "validación Bronze → Silver en cada carga"),
        ("grafico", "Retroalimentación", "patrones en cuarentena y en las métricas"),
    ]
    x0, ancho, alto, paso_y, y0 = 40, 700, 110, 148, 180
    H = y0 + (len(pasos) - 1) * paso_y + alto + 30
    s = []
    centros = []
    for i, (ic, titulo, sub) in enumerate(pasos):
        y = y0 + i * paso_y
        acento = TEAL if i < 4 else ("#2F7D63" if i == 4 else "#C4553A")
        s.append(caja(x0, y, ancho, alto, "#FFFFFF", BORDE))
        s.append(caja(x0, y, 8, alto, acento, acento))
        s.append(icono(ic, x0 + 90, y + alto / 2, 1.15))
        s.append(texto(x0 + 150, y + 42, titulo, 17, 700, TEAL, "start"))
        s.append(texto(x0 + 150, y + 76, sub, 13, 400, TEXTO_SUAVE, "start"))
        s.append(insignia(x0, y, i + 1))
        centros.append(y + alto / 2)
        if i:
            s.append(flecha([(x0 + 90, y - paso_y + alto + 2), (x0 + 90, y - 2)]))

    # Lo unico que entra al ciclo desde fuera.
    s.append(caja(x0, 48, 300, 56, GRIS, GRIS))
    s.append(texto(x0 + 150, 76, "Contexto base · DDI + esquema", 12, 500, TEAL, media=True))
    s.append(flecha([(x0 + 90, 104), (x0 + 90, y0)]))

    # Los tres retornos suben por la derecha, en tres carriles a distinta distancia
    # para que no se crucen, y ninguno pasa por la columna de las insignias.
    carriles = [x0 + ancho + 50, x0 + ancho + 130, x0 + ancho + 210]
    retornos = [
        (1, 0, carriles[0], "#C4553A", "refutada:\nse reformula", -18),
        (5, 2, carriles[1], TEXTO_SUAVE, "reglas a retirar\no ajustar", 0),
        (5, 0, carriles[2], TEXTO_SUAVE, "nuevas\npropuestas", 18),
    ]
    for desde, hasta, carril, color, etiqueta, sesgo in retornos:
        s.append(flecha([(x0 + ancho, centros[desde] + sesgo), (carril, centros[desde] + sesgo),
                         (carril, centros[hasta] + sesgo), (x0 + ancho, centros[hasta] + sesgo)], color, True))
        s.append(texto(carril + 12, (centros[desde] + centros[hasta]) / 2 + sesgo, etiqueta,
                       12, 500, color, "start", True))
    guardar("ciclo_vida_contrato", lienzo(W, H, "".join(s)))


if __name__ == "__main__":
    contexto()
    arquitectura()
    ciclo()
