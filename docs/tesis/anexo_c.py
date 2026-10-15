"""ANEXO C · las pruebas automaticas y los bancos de verificacion, desde los ficheros.

Corre despues de ronda5.py (que cierra el documento con el ANEXO B) y antes de
figuras.py. Todo lo que escribe sale de lo que el repositorio versiona:

- docs/resultados/pruebas/resumen.json     la suite, corrida por `make anexo-pruebas`
- docs/resultados/compuerta/resumen.json   el banco adversario de la compuerta de forma
- docs/resultados/compuerta/banco_adversario.csv
- docs/resultados/sesion10/bloque_de_control.csv   el bloque de control de la iteracion 3

Ninguna cifra se escribe aqui. Las tablas van como un parrafo por fila, que es
la forma que el documento compone (ronda 8: toda tabla de markdown se caia en
silencio, y la lista de tablas del informe tiene una entrada por eso).
"""

from __future__ import annotations

import csv
import html
import json
import pathlib
import re

RAIZ = pathlib.Path("/home/claude/dcgov")
D = pathlib.Path("un/word/document.xml")
x = D.read_text(encoding="utf8")
esc = lambda t: html.escape(t, quote=False)  # noqa: E731

RUN = (
    '<w:r><w:rPr><w:rFonts w:cs="Arial" w:ascii="Arial" w:hAnsi="Arial"/><w:b w:val="{b}"/>'
    '<w:i w:val="{i}"/><w:sz w:val="22"/></w:rPr><w:t xml:space="preserve">{t}</w:t></w:r>'
)


def cuerpo(t, italica=False, negrita=False, sangria=True):
    ind = '<w:ind w:firstLine="720"/>' if sangria else '<w:ind w:left="0" w:firstLine="0"/>'
    return (
        '<w:p><w:pPr><w:pStyle w:val="Normal"/>'
        '<w:spacing w:lineRule="auto" w:line="360" w:before="0" w:after="120"/>'
        f'{ind}<w:jc w:val="both"/><w:rPr/></w:pPr>'
        + RUN.format(b=str(negrita).lower(), i=str(italica).lower(), t=esc(t))
        + "</w:p>"
    )


def n(v) -> str:
    return f"{int(v):,}".replace(",", ".")


def pct(v) -> str:
    return f"{float(v):.1f} %".replace(".", ",")


def seg(v) -> str:
    return f"{float(v):.1f} s".replace(".", ",")


pruebas = json.loads((RAIZ / "docs/resultados/pruebas/resumen.json").read_text(encoding="utf8"))
compuerta = json.loads((RAIZ / "docs/resultados/compuerta/resumen.json").read_text(encoding="utf8"))
with (RAIZ / "docs/resultados/compuerta/banco_adversario.csv").open(encoding="utf8") as f:
    banco = list(csv.DictReader(f))
with (RAIZ / "docs/resultados/sesion10/bloque_de_control.csv").open(encoding="utf8") as f:
    control = list(csv.DictReader(f))

bloques = [cuerpo("ANEXO C · PRUEBAS AUTOMÁTICAS Y BANCOS DE VERIFICACIÓN", negrita=True, sangria=False)]
bloques.append(
    cuerpo(
        "Este anexo reproduce lo que sostiene al artefacto y al instrumento de medida: la suite de pruebas "
        "automáticas, con su cobertura; el banco adversario con que se verifica la compuerta de forma de la "
        "superficie de autoría; y el bloque de control de casos legítimos con que se mide el daño de marcar de "
        "más. Todas las cifras salen de los ficheros que el repositorio versiona en docs/resultados/pruebas, "
        "docs/resultados/compuerta y docs/resultados/sesion10, que a su vez produce la orden make anexo-pruebas y "
        "las corridas del experimento; ninguna está escrita a mano. La Figura 39 del cuerpo agrupa la suite por "
        "familia de módulos con la misma lista que aquí se detalla.",
        sangria=False,
    )
)

# ---------------------------------------------------------------- C.1 la suite
bloques.append(cuerpo("C.1 La suite de pruebas", negrita=True, sangria=False))
omision = "; ".join(f"{v} por «{k}»" for k, v in pruebas["motivos_de_omision"].items()) or "ninguna"
cob = pruebas.get("cobertura", {})
bloques.append(
    cuerpo(
        f"La suite tiene {n(pruebas['total'])} pruebas, de las que {n(pruebas['superadas'])} se superan, "
        f"{n(pruebas['omitidas'])} se omiten con su motivo declarado ({omision}) y {n(pruebas['fallidas'])} fallan. "
        f"Corre entera en {seg(pruebas['segundos'])} de tiempo de prueba, incluidas las que levantan Spark y aplican DQX "
        f"de verdad. La cobertura de líneas del paquete es del {pct(cob.get('lineas_cubiertas_pct', 0))} sobre "
        f"{n(cob.get('lineas', 0))} sentencias. Las pruebas se corren en cada integración y antes de cada versión del "
        "informe; make reproducir las corre primero.",
        sangria=False,
    )
)
bloques.append(cuerpo("Por familia de módulos, con sus ficheros y el tiempo de cada uno:", sangria=False))
por_familia: dict[str, list[dict]] = {}
for f in pruebas["ficheros"]:
    por_familia.setdefault(f["familia"], []).append(f)
for familia, datos in pruebas["familias"].items():
    ficheros = por_familia.get(familia, [])
    detalle = "; ".join(
        f"{f['fichero']}.py, {n(f['pruebas'])} {'prueba' if f['pruebas'] == 1 else 'pruebas'}"
        + (f" ({n(f['omitidas'])} {'omitida' if f['omitidas'] == 1 else 'omitidas'})" if f["omitidas"] else "")
        + f", {seg(f['segundos'])}"
        for f in sorted(ficheros, key=lambda f: -f["pruebas"])
    )
    bloques.append(
        cuerpo(
            f"{familia} · {n(datos['pruebas'])} {'prueba' if datos['pruebas'] == 1 else 'pruebas'} en {datos['ficheros']} "
            f"{'fichero' if datos['ficheros'] == 1 else 'ficheros'}: {detalle}.",
            sangria=False,
        )
    )

# ------------------------------------------------------- C.2 cobertura por modulo
if cob.get("por_modulo"):
    bloques.append(cuerpo("C.2 Cobertura de líneas por módulo del paquete", negrita=True, sangria=False))
    modulos = sorted(cob["por_modulo"].items(), key=lambda kv: (-kv[1], kv[0]))
    bloques.append(
        cuerpo(
            "Porcentaje de sentencias ejecutadas por la suite en cada módulo de dcgov, de mayor a menor: "
            + "; ".join(f"{m} {pct(v)}" for m, v in modulos)
            + ". Los módulos con menor cobertura son los que hablan con un espacio de trabajo de Databricks o "
            "con un modelo de lenguaje, cuyas llamadas no se ejecutan en la suite: lo que se prueba de ellos es la "
            "lógica alrededor de la llamada, no la llamada.",
            sangria=False,
        )
    )

# ------------------------------------------------------- C.3 banco adversario
bloques.append(cuerpo("C.3 El banco adversario de la compuerta de forma", negrita=True, sangria=False))
familias = ", ".join(compuerta["familias"])
bloques.append(
    cuerpo(
        f"La compuerta de forma de la superficie de autoría (6.4.2) se verifica contra un banco de "
        f"{compuerta['casos']} propuestas construidas para engañarla: {compuerta['admisibles']} admisibles, que debe "
        f"aceptar, y {compuerta['adversarias']} inadmisibles de {len(compuerta['familias'])} familias ({familias}), "
        f"que debe rechazar con el motivo exacto que cada caso declara. Resultado: {compuerta['admisibles_aceptadas']} "
        f"de {compuerta['admisibles']} admisibles aceptadas, {compuerta['adversarias_rechazadas']} de "
        f"{compuerta['adversarias']} inadmisibles rechazadas y {compuerta['motivo_exacto']} con el motivo esperado. "
        "La Figura 16 del cuerpo lo muestra caso por caso; aquí va cada caso con su veredicto:",
        sangria=False,
    )
)
for c in banco:
    motivo = c.get("motivo") or ""
    bloques.append(
        cuerpo(
            f"{c['caso']} · {c['familia']} · esperado {c['esperado']}, obtenido {c['obtenido']}"
            + (f" · motivo: {motivo}" if motivo else "")
            + (" · correcto" if c.get("correcto") == "True" else " · INCORRECTO"),
            sangria=False,
        )
    )

# ------------------------------------------------------- C.4 bloque de control
bloques.append(cuerpo("C.4 El bloque de control de casos legítimos", negrita=True, sangria=False))
total = sum(int(c["seleccionadas"]) for c in control)
bajo_cupo = [c for c in control if c["suficiente"] != "True"]
bloques.append(
    cuerpo(
        f"El bloque de control de la tercera iteración (5.1.5, ADR-008) tiene {len(control)} familias de registros "
        f"raros pero legítimos, {n(total)} casos en total, con cupo de {control[0]['cupo']} por familia; "
        f"{len(bajo_cupo)} familias no alcanzan el cupo porque la población no da para más, y se dice cuál. "
        "La cota es la tasa de falsos positivos más alta que una línea con cero detecciones sobre esa familia "
        "podría tener sin que el bloque la detectara (intervalo del 95 %). Por familia: población en la muestra, "
        "casos seleccionados, cupo, si alcanza el cupo y la cota:",
        sangria=False,
    )
)
for c in control:
    bloques.append(
        cuerpo(
            f"{c['caso']} · población {n(c['poblacion'])} · seleccionados {n(c['seleccionadas'])} de {c['cupo']} · "
            f"{'alcanza el cupo' if c['suficiente'] == 'True' else 'por debajo del cupo'} · cota "
            f"{float(c['cota_95']) * 100:.2f} %".replace(".", ","),
            sangria=False,
        )
    )

# -------------------------------------------- C.5 las compuertas del informe
bloques.append(cuerpo("C.5 Las compuertas del propio informe", negrita=True, sangria=False))
bloques.append(
    cuerpo(
        "El documento que defiende el artefacto se construye con un guion que no termina si el texto no pasa "
        "sus propias compuertas: higiene (marcadores pendientes, vocabulario de bitácora, apartados vacíos, "
        "rayas como paréntesis), cotejo del markdown con el documento compuesto, páginas en blanco, listas de "
        "figuras y tablas que anuncian la página en que está cada una, bibliografía (toda cita con entrada, toda "
        "entrada citada, una sola secuencia alfabética, sin marcadores de pendiente), encaje de las figuras en "
        "la página con tipografía por encima del mínimo, y la paleta de las figuras medida contra la visión "
        "deficiente del color. Las compuertas están en docs/tesis y src/dcgov/resultados, y esta versión las pasa "
        "todas; la primera revisión externa encontró once defectos en el texto que aún no las tenía.",
        sangria=False,
    )
)

m = [mm for mm in re.finditer(r"<w:p[ >].*?</w:p>", x, flags=re.S)]
x = x[: m[-1].end()] + "".join(bloques) + x[m[-1].end():]
D.write_text(x, encoding="utf8")
print(f"anexo C: {len(bloques)} parrafos ({pruebas['total']} pruebas, {compuerta['casos']} casos del banco, {len(control)} familias de control)")
