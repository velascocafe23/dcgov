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
    W, H = 1600, 960
    s = []
    # Fuentes
    s.append(columna_externa(30, 70, 210, 520, "Fuentes"))
    s.append(item(135, 160, "edificio", "Productor\nDANE · USAFacts"))
    s.append(item(135, 300, "documento", "Documentación\ninstrumental (DDI)"))
    s.append(item(135, 440, "base_datos", "Datos crudos"))

    # Plataforma
    PX, PY, PW, PH = 290, 30, 1030, 900
    s.append(marco_plataforma(PX, PY, PW, PH))
    s.append(barra(PX + 30, PY + 70, PW - 60, 44, "Orquestación con Apache Airflow · un DAG por fuente", "flujo"))
    s.append(insignia(PX + 30, PY + 70, 1))

    # 2 Autoria de contratos
    ax, ay, aw, ah = PX + 30, 170, 640, 230
    s.append(caja(ax, ay, aw, ah, "#FFFFFF", TEAL, discontinua=True))
    s.append(encabezado(ax, ay, aw, "Autoría de contratos"))
    s.append(insignia(ax, ay, 2))
    cols = [ax + 80, ax + 240, ax + 400, ax + 560]
    s.append(item(cols[0], ay + 110, "documento", "Contexto base\nDDI + esquema"))
    s.append(item(cols[1], ay + 110, "chispa", "El LLM propone\nreglas con citas"))
    s.append(item(cols[2], ay + 110, "censo", "Censo contra\ndatos reales"))
    s.append(item(cols[3], ay + 110, "persona_ok", "Gobierno de datos\nacepta o rechaza"))
    for a, b in zip(cols, cols[1:]):
        s.append(flecha([(a + 34, ay + 110), (b - 34, ay + 110)]))

    # 3 Contrato
    cx, cy, cw, ch = PX + 710, 170, 290, 230
    s.append(caja(cx, cy, cw, ch, "#FFFFFF", TEAL, discontinua=True))
    s.append(encabezado(cx, cy, cw, "Contrato de datos"))
    s.append(insignia(cx, cy, 3))
    s.append(item(cx + cw / 2, cy + 110, "contrato", "ODCS v3.1.0 con\nperfil de procedencia"))
    s.append(texto(cx + cw / 2, cy + 205, "versionado en Git · validado en CI", 12, 400, TEXTO_SUAVE))
    s.append(flecha([(ax + aw, ay + 110), (cx, ay + 110)]))

    # Bronze
    bx, by, bw, bh = PX + 30, 470, 150, 190
    s.append(caja(bx, by, bw, bh, "#FFFFFF", BORDE))
    s.append(caja(bx, by, bw, 8, "#B08D57", "#B08D57"))
    s.append(item(bx + bw / 2, by + 80, "tabla", "Bronze\ntal cual llega"))
    s.append(texto(bx + bw / 2, by + 165, "<fuente>_bronze", 12, 400, TEXTO_SUAVE))

    # 4 Validacion
    vx, vy, vw, vh = PX + 220, 450, 560, 230
    s.append(caja(vx, vy, vw, vh, "#FFFFFF", TEAL, discontinua=True))
    s.append(encabezado(vx, vy, vw, "Validación en la frontera Bronze → Silver"))
    s.append(insignia(vx, vy, 4))
    vc = [vx + 75, vx + 210, vx + 350, vx + 485]
    s.append(item(vc[0], vy + 110, "checklist", "Valida el\ncontrato"))
    s.append(item(vc[1], vy + 110, "engranaje", "DQX compila\nlas reglas"))
    s.append(item(vc[2], vy + 110, "etiqueta", "dcgov agrega\nla procedencia"))
    s.append(item(vc[3], vy + 110, "separar", "DQX aplica\ny separa"))
    for a, b in zip(vc, vc[1:]):
        s.append(flecha([(a + 32, vy + 110), (b - 32, vy + 110)]))
    s.append(flecha([(bx + bw, by + 95), (vx, by + 95)]))
    s.append(flecha([(cx + cw / 2, cy + ch), (cx + cw / 2, 425), (vc[0], 425), (vc[0], vy)]))

    # 5 Destinos
    dx, dw = PX + 815, 200
    s.append(caja(dx, 450, dw, 105, "#FFFFFF", BORDE))
    s.append(caja(dx, 450, 8, 105, "#2F7D63", "#2F7D63"))
    s.append(icono("tabla", dx + 38, 502, 0.8, "#2F7D63"))
    s.append(texto(dx + 125, 488, "Silver", 16, 700, TEAL))
    s.append(texto(dx + 125, 515, "filas conformes", 12, 400, TEXTO_SUAVE))
    s.append(caja(dx, 575, dw, 105, "#FFFFFF", BORDE))
    s.append(caja(dx, 575, 8, 105, "#C4553A", "#C4553A"))
    s.append(icono("escudo", dx + 38, 627, 0.8, "#C4553A"))
    s.append(texto(dx + 125, 605, "Cuarentena", 16, 700, TEAL))
    s.append(texto(dx + 125, 642, "por fuente, con\nregla y fuente", 12, 400, TEXTO_SUAVE))
    s.append(insignia(dx, 450, 5))
    s.append(flecha([(vx + vw, 540), (vx + vw + 20, 540), (vx + vw + 20, 502), (dx, 502)], "#2F7D63"))
    s.append(flecha([(vx + vw, 590), (vx + vw + 20, 590), (vx + vw + 20, 627), (dx, 627)], "#C4553A"))

    # 6 Observabilidad
    ox, oy, ow, oh = PX + 220, 720, 780, 100
    s.append(caja(ox, oy, ow, oh, "#FFFFFF", TEAL, discontinua=True))
    s.append(insignia(ox, oy, 6))
    s.append(icono("grafico", ox + 70, oy + 50))
    s.append(texto(ox + 110, oy + 38, "Observabilidad", 16, 700, TEAL, "start"))
    s.append(texto(ox + 110, oy + 64, "resultados y métricas por regla y por versión del contrato · tablero en Databricks SQL",
                   13, 400, TEXTO_SUAVE, "start"))
    s.append(flecha([(vc[3], vy + vh), (vc[3], oy)]))

    # 7 Unity Catalog
    ux, uy, uw, uh = PX + 30, 850, PW - 60, 56
    s.append(barra(ux, uy, uw, uh, "Unity Catalog · propiedades del contrato, etiquetas y linaje a nivel de columna",
                   "capas", 16))
    s.append(insignia(ux, uy, 7))

    # Flujos desde fuentes
    s.append(flecha([(240, 300), (270, 300), (270, ay + 110), (cols[0] - 34, ay + 110)]))
    s.append(flecha([(240, 440), (262, 440), (262, 565), (bx, 565)]))

    # Consumidores
    s.append(columna_externa(1360, 70, 210, 760, "Consumidores"))
    s.append(item(1465, 190, "grafico", "Analítica y BI"))
    s.append(item(1465, 350, "producto", "Productos de datos\n(capa Gold)"))
    s.append(item(1465, 560, "persona", "Gobierno de datos\nremediación y revisión"))
    s.append(flecha([(dx + dw, 502), (1340, 502), (1340, 190), (1420, 190)], "#2F7D63"))
    s.append(flecha([(1340, 350), (1420, 350)], "#2F7D63"))
    s.append(flecha([(dx + dw, 627), (1330, 627), (1330, 548), (1428, 548)], "#C4553A"))
    s.append(flecha([(ox + ow, oy + 50), (1345, oy + 50), (1345, 572), (1428, 572)], TEXTO_SUAVE, discontinua=True))
    guardar("arquitectura_dcgov", lienzo(W, H, "".join(s)))


# ------------------------------------------------------------------ figura 1: contexto

def contexto():
    W, H = 1600, 700
    s = []
    PX, PY, PW, PH = 500, 150, 540, 420
    s.append(marco_plataforma(PX, PY, PW, PH, "dcgov · Databricks"))
    s.append(icono("contrato", PX + 150, PY + 170, 1.3))
    s.append(icono("separar", PX + 280, PY + 170, 1.3))
    s.append(icono("capas", PX + 410, PY + 170, 1.3))
    s.append(texto(PX + PW / 2, PY + 280, "Contratos de datos con procedencia documental", 17, 700, TEAL))
    s.append(texto(PX + PW / 2, PY + 310, "validación en la frontera Bronze → Silver sobre Unity Catalog", 14, 400, TEXTO_SUAVE))

    def actor(x, y, nombre_icono, titulo, sub):
        return (caja(x, y, 300, 120, "#FFFFFF", BORDE) + caja(x, y, 300, 36, GRIS, GRIS)
                + texto(x + 150, y + 18, titulo, 15, 700, TEAL)
                + icono(nombre_icono, x + 50, y + 80, 0.9)
                + texto(x + 90, y + 80, sub, 13, 400, TEXTO_SUAVE, "start"))

    def rotulo(x, y, t, color=TEXTO_SUAVE):
        return texto(x, y, t, 12, 500, color, "middle", True)

    izq, der = 360, 1240
    s.append(actor(60, 150, "edificio", "Productor de la fuente", "entrega datos y su\ndocumentación (DDI)"))
    s.append(flecha([(izq, 210), (PX, 210)]))
    s.append(rotulo((izq + PX) / 2, 196, "datos y DDI"))
    s.append(actor(60, 450, "flujo", "Apache Airflow", "dispara la validación\nde cada carga"))
    s.append(flecha([(izq, 510), (PX, 510)]))
    s.append(rotulo((izq + PX) / 2, 496, "cada carga"))

    s.append(actor(der, 150, "chispa", "Modelos de lenguaje", "propone reglas\ncon citas"))
    s.append(flecha([(PX + PW, 190), (der, 190)]))
    s.append(rotulo((PX + PW + der) / 2, 164, "documentación\ny esquema"))
    s.append(flecha([(der, 240), (PX + PW, 240)], TEXTO_SUAVE, discontinua=True))
    s.append(rotulo((PX + PW + der) / 2, 256, "reglas propuestas"))
    s.append(actor(der, 300, "persona_ok", "Gobierno de datos", "acepta o rechaza reglas;\nrevisa la cuarentena"))
    s.append(flecha([(der, 360), (PX + PW, 360)]))
    s.append(rotulo((PX + PW + der) / 2, 346, "decisiones"))
    s.append(actor(der, 450, "grafico", "Consumidores analíticos", "reciben solo datos\nconformes (Silver)"))
    s.append(flecha([(PX + PW, 510), (der, 510)], "#2F7D63"))
    s.append(rotulo((PX + PW + der) / 2, 496, "datos conformes", "#2F7D63"))
    guardar("contexto_dcgov", lienzo(W, H, "".join(s)))


# ------------------------------------------------------------------ figura 3: ciclo de vida

def ciclo():
    W, H = 1600, 560
    s = []
    pasos = [
        ("chispa", "El LLM propone", "reglas entre variables\ndesde el contexto base"),
        ("censo", "Censo", "contraste con\ndatos reales"),
        ("persona_ok", "Gobierno de datos", "acepta, rechaza,\nagrega o elimina"),
        ("contrato", "Contrato publicado", "versión semántica\ny huella"),
        ("separar", "Operación", "validación Bronze → Silver\nen cada carga"),
        ("grafico", "Retroalimentación", "patrones en cuarentena\ny en las métricas"),
    ]
    x0, ancho, paso_x, y = 60, 210, 252, 150
    centros = []
    for i, (ic, titulo, sub) in enumerate(pasos):
        x = x0 + i * paso_x
        acento = TEAL if i < 4 else ("#2F7D63" if i == 4 else "#C4553A")
        s.append(caja(x, y, ancho, 230, "#FFFFFF", BORDE))
        s.append(caja(x, y, ancho, 8, acento, acento))
        s.append(icono(ic, x + ancho / 2, y + 80, 1.15))
        s.append(texto(x + ancho / 2, y + 140, titulo, 17, 700, TEAL))
        s.append(texto(x + ancho / 2, y + 185, sub, 13, 400, TEXTO_SUAVE))
        s.append(insignia(x, y, i + 1))
        centros.append(x + ancho / 2)
        if i:
            s.append(flecha([(x - (paso_x - ancho) + 2, y + 80), (x - 2, y + 80)]))
    s.append(caja(x0 - 20, 55, 250, 55, GRIS, GRIS))
    s.append(texto(x0 + 105, 82, "Contexto base\nDDI + esquema", 12, 500, TEAL, media=True))
    s.append(flecha([(x0 + 70, 110), (x0 + 70, y)]))
    # censo refuta -> propone
    s.append(flecha([(centros[1], y), (centros[1], 125), (centros[0] + 40, 125), (centros[0] + 40, y)], "#C4553A", True))
    s.append(texto((centros[0] + centros[1]) / 2 + 20, 112, "refutada: se reformula", 12, 500, "#C4553A", media=True))
    # retroalimentacion -> propone y -> gobierno
    s.append(flecha([(centros[5], y + 230), (centros[5], 460), (centros[0], 460), (centros[0], y + 230)], TEXTO_SUAVE, True))
    s.append(texto((centros[0] + centros[5]) / 2, 480, "nuevas propuestas", 13, 500, TEXTO_SUAVE, media=True))
    s.append(flecha([(centros[5] - 40, y + 230), (centros[5] - 40, 420), (centros[2], 420), (centros[2], y + 230)],
                    TEXTO_SUAVE, True))
    s.append(texto((centros[2] + centros[5]) / 2, 405, "reglas a retirar o ajustar", 13, 500, TEXTO_SUAVE, media=True))
    guardar("ciclo_vida_contrato", lienzo(W, H, "".join(s)))


if __name__ == "__main__":
    contexto()
    arquitectura()
    ciclo()
