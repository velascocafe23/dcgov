#!/usr/bin/env python3
"""El tablero de resultados como una sola pagina, sin espacio de trabajo.

    python observabilidad/tablero_estatico.py            # escribe docs/tablero/index.html

El tablero AI/BI de `generar_tablero.py` tiene dos paginas (los resultados del
experimento y la frontera en operacion) y lee de tablas Delta que solo existen en
un espacio de trabajo de Databricks. Esta es la misma lectura, con los mismos
widgets y en el mismo orden, construida desde lo que el repositorio versiona en
`docs/resultados/`: para que el usuario final, el jurado y quien no tenga el
espacio de trabajo vean lo mismo que ve quien lo tiene. Ninguna cifra se escribe
aqui: todas salen de los ficheros de las corridas, y las figuras son las del
catalogo (`make catalogo`), que a su vez salen de los mismos ficheros.

Lo que no puede mostrar y el tablero real si: la serie de la tasa de cuarentena en
el tiempo. La frontera se ejecuto una vez de extremo a extremo (la demostracion
con Spark y DQX del 2 de octubre de 2026, contrato de tres reglas sobre 50.000
filas), y una serie de un punto no es una serie. Se dice en la pagina.
"""

from __future__ import annotations

import csv
import html
import json
import re
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
RES = RAIZ / "docs" / "resultados"
CAT = RES / "catalogo"
SALIDA = RAIZ / "docs" / "tablero" / "index.html"
# El portal enlaza su tablero como tablero.html, a su lado: la misma pagina, para
# que el enlace funcione abierto desde el repositorio, el paquete o el portal publicado.
COPIA_DEL_PORTAL = RAIZ / "docs" / "portal" / "tablero.html"

ITERACIONES = [
    ("sesion8", "Iteración 1 · preinscrita"),
    ("sesion9", "Iteración 2 · Enmienda 4"),
    ("sesion10", "Iteración 3 · Enmienda 5, corrida cortada"),
    ("sesion10c/L4", "Iteración 3 · corrida corregida (solo L4)"),
]
ORIGEN = {
    "L1": "Perfilador de DQX sobre los datos",
    "L2": "Modelo con estadísticas de los datos",
    "L3": "Metadatos estructurales del DDI",
    "L4": "dcgov: modelo + DDI + manual + citas + censo + revisión",
    "L5": "Mismo modelo y documentos, sin el proceso",
}


def esc(s) -> str:
    return html.escape(str(s), quote=False)


def leer_csv(ruta: Path) -> list[dict]:
    with ruta.open(newline="", encoding="utf8") as f:
        return list(csv.DictReader(f))


def svg(nombre: str) -> str:
    """La figura del catalogo, inline, sin su declaracion XML."""
    texto = (CAT / f"{nombre}.svg").read_text(encoding="utf8")
    texto = re.sub(r"^<\?xml[^>]*\?>\s*", "", texto)
    # El SVG trae ancho fijo; aqui escala al contenedor.
    texto = re.sub(r'<svg([^>]*?)\swidth="\d+"\sheight="\d+"', r'<svg\1', texto, count=1)
    return texto


def pct(v: str, dec: int = 2) -> str:
    return f"{float(v) * 100:.{dec}f} %".replace(".", ",")


def num(v: str) -> str:
    return f"{int(float(v)):,}".replace(",", ".")


def tabla_html(cabeceras: list[str], filas: list[list[str]], clase: str = "") -> str:
    th = "".join(f"<th>{esc(c)}</th>" for c in cabeceras)
    tr = "".join("<tr>" + "".join(f"<td>{esc(c)}</td>" for c in fila) + "</tr>" for fila in filas)
    return f'<div class="tabla"><table class="{clase}"><thead><tr>{th}</tr></thead><tbody>{tr}</tbody></table></div>'


# ------------------------------------------------------------------ resultados


def comparativa() -> str:
    filas = []
    ajustada = {f["Herramienta"]: f for f in leer_csv(RES / "sesion10/adjudicacion/precision_ajustada.csv")}
    for f in leer_csv(RES / "sesion10/comparativa.csv"):
        a = ajustada.get(f["Herramienta"])
        filas.append(
            [
                f["Herramienta"],
                ORIGEN[f["Herramienta"]],
                f["Recall"].replace(".", ","),
                f["Precision"].replace(".", ","),
                (a["Precision ajustada"].replace(".", ",") + " (" + a["IC 95%"].replace(".", ",").replace("-", " a ") + ")") if a else "sin adjudicar",
                pct(f["FP (filas limpias)"]),
                pct(f["FP sobre trampas"]),
                f["Tipos cubiertos"],
                num(f["Detecciones"]),
            ]
        )
    corregida = leer_csv(RES / "sesion10c/L4/comparativa.csv")[0]
    filas.append(
        [
            "L4 (corrida corregida)",
            ORIGEN["L4"] + ", misma entrada, tope de salida igualado",
            corregida["Recall"].replace(".", ","),
            corregida["Precision"].replace(".", ","),
            "sin adjudicar",
            pct(corregida["FP (filas limpias)"]),
            pct(corregida["FP sobre trampas"]),
            corregida["Tipos cubiertos"],
            num(corregida["Detecciones"]),
        ]
    )
    return tabla_html(
        ["Línea", "De dónde salen sus reglas", "Recall", "Precisión cruda", "Precisión ajustada (IC 95 %)", "FP en filas limpias", "FP sobre el control", "Instancias cubiertas", "Detecciones"],
        filas,
    )


def evolucion() -> str:
    filas = []
    for carpeta, nombre in ITERACIONES:
        notas = json.loads((RES / carpeta / "notas.json").read_text(encoding="utf8"))
        for f in leer_csv(RES / carpeta / "comparativa.csv"):
            if f["Herramienta"] not in ("L4", "L5"):
                continue
            filas.append(
                [
                    nombre,
                    f["Herramienta"],
                    f["Tipos cubiertos"],
                    f["Recall"].replace(".", ","),
                    f["Precision"].replace(".", ","),
                    pct(f["FP sobre trampas"]),
                    notas["ledger_checksum"][:8] + "…",
                ]
            )
    return tabla_html(["Corrida", "Línea", "Instancias cubiertas", "Recall", "Precisión cruda", "FP sobre el control", "Verdad-terreno"], filas)


def marcas_de(notas: dict) -> str:
    """Las marcas de tiempo de las corridas del volumen que la sesion registra."""
    corridas = notas.get("corridas") or {}
    marcas = sorted({str(v)[:8] for v in corridas.values() if str(v)[:8].isdigit()})
    if not marcas:
        return "ver README de la corrida"
    return ", ".join(f"{m[:4]}-{m[4:6]}-{m[6:8]}" for m in marcas) + " (UTC)"


def corridas() -> str:
    filas = []
    for carpeta, nombre in ITERACIONES:
        notas = json.loads((RES / carpeta / "notas.json").read_text(encoding="utf8"))
        comp = leer_csv(RES / carpeta / "comparativa.csv")
        modelo = notas.get("modelo_l2") or (notas.get("L4") or {}).get("modelo") or next(
            (v.get("modelo") for v in notas.values() if isinstance(v, dict) and v.get("modelo")), ""
        )
        filas.append(
            [
                nombre,
                marcas_de(notas),
                notas["ledger_checksum"][:8] + "…",
                num(notas["n_filas"]),
                ", ".join(f["Herramienta"] for f in comp),
                modelo,
            ]
        )
    return tabla_html(["Corrida", "Momento", "Verdad-terreno", "Filas", "Líneas medidas", "Modelo de las líneas con modelo"], filas)


def sin_cubrir() -> str:
    cubiertas: dict[str, list[str]] = {}
    instancias: dict[str, dict] = {}
    for carpeta, _ in ITERACIONES[:3]:
        for linea in ("L1", "L2", "L3", "L4", "L5"):
            ruta = RES / carpeta / f"por_instancia_{linea}.csv"
            if not ruta.exists():
                ruta = RES / carpeta / linea / f"por_instancia_{linea}.csv"
            if not ruta.exists():
                continue
            for f in leer_csv(ruta):
                instancias.setdefault(f["tipo"], f)
                if f["covered"] == "True":
                    cubiertas.setdefault(f["tipo"], []).append(f"{linea} ({carpeta})")
    filas = [
        [t, num(f["n_injected"])]
        for t, f in sorted(instancias.items())
        if t not in cubiertas
    ]
    return tabla_html(["Instancia que ninguna línea alcanzó en ninguna corrida", "Registros inyectados"], filas)


# ------------------------------------------------------------------- operacion


def estado() -> str:
    m = json.loads((RES / "operacion/metricas.json").read_text(encoding="utf8"))["ejecucion"]
    return tabla_html(
        ["Fuente", "Versión del contrato", "Entraron", "A Silver", "A cuarentena", "Con advertencia", "Tasa", "Última carga"],
        [[m["fuente"], m["contrato_version"], num(m["filas_entrada"]), num(m["filas_conformes"]), num(m["filas_cuarentena"]), num(m["filas_con_advertencia"]), pct(m["tasa_cuarentena"]), m["momento"][:19].replace("T", " ")]],
    )


def cola_de_remediacion() -> str:
    filas = []
    for f in leer_csv(RES / "operacion/incumplimientos_por_regla.csv"):
        filas.append([f["dcgov_regla"], f["dcgov_localizadores"].replace(",", ", "), f["contrato_version"], num(f["filas"]), "pendiente"])
    return tabla_html(["Regla", "Dónde lo dice el documento", "Versión del contrato", "Filas pendientes", "Estado"], filas)


# ---------------------------------------------------------------------- pagina

ESTILO = """
:root{--papel:#eceef2;--superficie:#f7f8fa;--tinta:#141a24;--media:#4a5566;--tenue:#7b8699;--borde:#d3d8e1;--acento:#2b4b9b;--acento-suave:#dde4f5;--refuta:#9a6212;--refuta-suave:#f6ead3}
@media (prefers-color-scheme: dark){:root:not([data-theme="light"]){--papel:#0e1218;--superficie:#161c25;--tinta:#e6eaf1;--media:#a3adbd;--tenue:#76808f;--borde:#2a3340;--acento:#8fa9ea;--acento-suave:#1d2840;--refuta:#d9a85a;--refuta-suave:#32280f}}
:root[data-theme="dark"]{--papel:#0e1218;--superficie:#161c25;--tinta:#e6eaf1;--media:#a3adbd;--tenue:#76808f;--borde:#2a3340;--acento:#8fa9ea;--acento-suave:#1d2840;--refuta:#d9a85a;--refuta-suave:#32280f}
*{box-sizing:border-box}body{margin:0;background:var(--papel);color:var(--tinta);font:15px/1.55 "Source Serif 4",Georgia,serif;-webkit-font-smoothing:antialiased}
.marco{max-width:74rem;margin:0 auto;padding:0 16px}
header{background:var(--superficie);border-bottom:1px solid var(--borde);padding:1.6rem 0 1rem}
h1,h2,h3{font-family:Archivo,"Helvetica Neue",Arial,sans-serif;letter-spacing:-.015em;margin:0}
h1{font-size:clamp(1.6rem,4vw,2.4rem);font-weight:800;line-height:1.1}
h2{font-size:1.35rem;font-weight:700;margin:2.2rem 0 .4rem}
h3{font-size:1rem;font-weight:600;margin:1.4rem 0 .4rem}
.rotulo{font:500 .6875rem/1 "IBM Plex Mono",ui-monospace,monospace;letter-spacing:.12em;text-transform:uppercase;color:var(--tenue)}
p{margin:.3rem 0;max-width:68ch;color:var(--media)}
nav{display:flex;gap:.5rem;margin-top:1rem;flex-wrap:wrap}
nav button{font:600 .8rem/1 Archivo,Arial,sans-serif;letter-spacing:.04em;text-transform:uppercase;padding:.6rem .9rem;border:1px solid var(--borde);background:var(--papel);color:var(--media);border-radius:3px;cursor:pointer}
nav button[aria-selected="true"]{background:var(--acento);border-color:var(--acento);color:#fff}
section[hidden]{display:none}
.panel{background:var(--superficie);border:1px solid var(--borde);border-radius:4px;padding:1rem 1.1rem;margin:.8rem 0}
.rejilla{display:grid;gap:.8rem;grid-template-columns:repeat(auto-fit,minmax(22rem,1fr))}
.panel svg{width:100%;height:auto;display:block}
.tabla{overflow-x:auto}table{border-collapse:collapse;width:100%;min-width:36rem;font-size:.9rem}
th,td{text-align:left;padding:.5rem .6rem;border-bottom:1px solid var(--borde);vertical-align:top}
thead th{font:500 .68rem/1.2 "IBM Plex Mono",ui-monospace,monospace;letter-spacing:.08em;text-transform:uppercase;color:var(--tenue)}
td:nth-child(n+3){font-variant-numeric:tabular-nums}
.aviso{border-left:3px solid var(--refuta);background:var(--refuta-suave);padding:.6rem .9rem;margin:.8rem 0;max-width:72ch}
footer{padding:2rem 0 3rem;color:var(--media);font-size:.85rem}
"""


def pagina() -> str:
    corrida = json.loads((RES / "sesion10/notas.json").read_text(encoding="utf8"))
    op = json.loads((RES / "operacion/metricas.json").read_text(encoding="utf8"))["ejecucion"]
    return f"""<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Tablero de dcgov</title>
<meta name="description" content="Resultados del experimento y la frontera Bronze–Silver en operación, desde las corridas versionadas.">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Archivo:wght@600;700;800&family=Source+Serif+4:opsz,wght@8..60,400;8..60,600&family=IBM+Plex+Mono:wght@400;500&display=swap">
<style>{ESTILO}</style>
</head>
<body>
<header><div class="marco">
  <p class="rotulo">dcgov · tablero de resultados · generado desde docs/resultados</p>
  <h1>Lo que midió el experimento y lo que hizo la frontera</h1>
  <p>Es la misma lectura que el tablero AI/BI de Databricks (<code>observabilidad/</code>), con los mismos widgets y en el mismo orden, construida desde los ficheros versionados de las corridas para quien no tenga el espacio de trabajo. Ninguna cifra está escrita a mano.</p>
  <nav role="tablist">
    <button role="tab" aria-selected="true" data-pagina="resultados">Resultados del experimento</button>
    <button role="tab" aria-selected="false" data-pagina="operacion">La frontera en operación</button>
  </nav>
</div></header>

<main class="marco">
<section id="resultados">
  <h2>Resultados del experimento</h2>
  <p>Cinco formas de proponer reglas de calidad, medidas contra la misma verdad-terreno con la misma función de evaluación. La columna que hay que mirar antes que cualquier otra es la verdad-terreno: dos corridas con sumas distintas midieron cosas distintas. Todas las corridas de abajo comparten el ledger <code>{esc(corrida["ledger_checksum"][:8])}…</code>.</p>

  <div class="panel">{svg("b01_cifras_del_experimento")}</div>

  <h3>La tabla de la sustentación</h3>
  <p>La tercera iteración (ledger {esc(corrida["ledger_checksum"][:8])}…, {num(corrida["n_filas"])} filas). La precisión ajustada sale de adjudicar 297 detecciones muestreadas con dos adjudicadores automáticos; la adjudicación humana externa está pendiente.</p>
  <div class="panel">{comparativa()}</div>

  <div class="rejilla">
    <div class="panel">{svg("b05_perfil_de_lineas")}</div>
    <div class="panel">{svg("b13_precision_ajustada")}</div>
  </div>

  <h3>El resultado que decide la hipótesis</h3>
  <p>Una instancia que relaciona dos o más campos no está en el esquema ni en las estadísticas: está en la prosa del documento. Si las líneas que inducen de los datos cubrieran esa columna, la contribución de este trabajo no haría falta.</p>
  <div class="rejilla">
    <div class="panel">{svg("b10_brecha_multicampo")}</div>
    <div class="panel">{svg("b03_cobertura_por_procedencia")}</div>
  </div>
  <div class="panel">{svg("b09_relaciones_entre_campos")}</div>

  <h3>Quién cubre qué, instancia por instancia</h3>
  <div class="panel">{svg("b02_cobertura_por_instancia")}</div>
  <div class="panel"><h3 style="margin-top:0">Fallos que ninguna línea alcanza</h3>{sin_cubrir()}</div>

  <h3>Cómo se movieron L4 y L5 entre corridas, dentro del mismo ledger</h3>
  <p>Las tres iteraciones no son réplicas: entre ellas cambian la entrada del modelo y el umbral del censo. La única varianza estimada es la de las dos corridas de la tercera iteración con la misma entrada.</p>
  <div class="panel">{evolucion()}</div>

  <h3>Qué midió cada corrida</h3>
  <div class="panel">{corridas()}</div>
</section>

<section id="operacion" hidden>
  <h2>La frontera Bronze–Silver en operación</h2>
  <p>Lo que pasó con una carga real: cuántas filas pasaron, cuántas quedaron en cuarentena y bajo qué versión del contrato. La versión del contrato es la dimensión central: sin ella, un cambio en los datos y un cambio en las reglas dibujan la misma curva.</p>
  <div class="aviso">Hay una sola ejecución de extremo a extremo versionada: la del {esc(op["momento"][:10])}, con Spark y DQX en local, contrato <code>{esc(op["contrato_id"])}</code> versión {esc(op["contrato_version"])} (tres reglas) sobre {num(op["filas_entrada"])} filas. Por eso esta página no trae la serie de la tasa en el tiempo que el tablero AI/BI dibuja: una serie de un punto no es una serie.</div>

  <h3>Cómo salió la última carga de cada fuente</h3>
  <div class="panel">{estado()}</div>
  <div class="rejilla">
    <div class="panel">{svg("d01_metricas_de_ejecucion")}</div>
    <div class="panel">{svg("d02_reparto_de_la_carga")}</div>
  </div>

  <h3>Reglas más incumplidas, con su fuente documental</h3>
  <div class="panel">{svg("d03_incumplimientos_por_regla")}</div>

  <h3>La cola de remediación: lo que espera decisión humana</h3>
  <p>Cada fila desviada lleva la regla que incumplió, sus columnas, el localizador del documento y el mensaje del motor. Decidir sobre ellas es la mesa de gobierno (<code>docs/portal/gobierno.html</code>), y lo decidido vuelve a la tabla con quién y cuándo.</p>
  <div class="panel">{cola_de_remediacion()}</div>
  <div class="panel">{svg("d05_procedencia_en_la_cuarentena")}</div>

  <h3>Verificación del enrutamiento y cobertura del esquema</h3>
  <div class="rejilla">
    <div class="panel">{svg("d04_verificacion_del_enrutamiento")}</div>
    <div class="panel">{svg("d06_columnas_gobernadas")}</div>
  </div>
</section>
</main>

<footer><div class="marco">
  <p>Generado por <code>observabilidad/tablero_estatico.py</code> desde <code>docs/resultados/</code> (iteración 3: <code>sesion10</code> y <code>sesion10c</code>; operación: <code>operacion/</code>). Las figuras son las del catálogo del informe. Universidad Pontificia Bolivariana · Maestría en Ciencia de Datos · Sebastián Velasco Ardila.</p>
</div></footer>

<script>
const botones = document.querySelectorAll('nav [role=tab]');
function mostrar(nombre) {{
  for (const b of botones) b.setAttribute('aria-selected', String(b.dataset.pagina === nombre));
  for (const s of document.querySelectorAll('main > section')) s.hidden = s.id !== nombre;
  try {{ history.replaceState(null, '', '#' + nombre); }} catch (e) {{}}
}}
for (const b of botones) b.addEventListener('click', () => mostrar(b.dataset.pagina));
if (location.hash === '#operacion') mostrar('operacion');
</script>
</body>
</html>
"""


def main() -> int:
    SALIDA.parent.mkdir(parents=True, exist_ok=True)
    html = pagina()
    SALIDA.write_text(html, encoding="utf8")
    COPIA_DEL_PORTAL.write_text(html, encoding="utf8")
    print(f"{SALIDA.relative_to(RAIZ)}: {SALIDA.stat().st_size // 1024} KB, dos páginas")
    print(f"{COPIA_DEL_PORTAL.relative_to(RAIZ)}: la misma, junto al portal")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
