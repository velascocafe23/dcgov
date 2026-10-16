#!/usr/bin/env python3
"""Convierte cada ruta del repositorio que el documento nombra en un enlace directo a GitHub.

    python docs/tesis/enlaces.py un/word/document.xml [--base URL] [--rama main]

POR QUE. El director pidio que cada parte del documento lleve el enlace directo a su
contraparte en el repositorio. El texto ya nombra las rutas (docs/preregistro.md,
src/dcgov/fuentes.py, docs/resultados/defunciones); lo que faltaba era que la ruta
fuera un hipervinculo y no un rotulo. Se hace sobre el documento compuesto y no sobre
el markdown, porque el markdown no sabe de hipervinculos y porque asi la regla es
una sola: toda ruta que exista en el repositorio es un enlace, sin excepciones
escritas a mano.

COMO. Recorre los runs del documento, encuentra en su texto las rutas que casan con el
patron (los directorios de primer nivel del repositorio mas los ficheros sueltos de
la raiz) y que EXISTEN en el arbol versionado, parte el run en tres (antes, la ruta,
despues) y envuelve la ruta en un `w:hyperlink` con relacion externa a
`<base>/blob/<rama>/<ruta>` (fichero) o `<base>/tree/<rama>/<ruta>` (carpeta). Una
ruta que el texto nombra y el repositorio no tiene se informa y no se enlaza: un
enlace roto es peor que ninguno. Las direcciones completas al repositorio
(https://github.com/<propietario>/<repo>...) se enlazan tal cual.

LO QUE NO TOCA. Los parrafos con campos (la tabla de contenido y sus referencias) y
los runs que ya estan dentro de un hipervinculo.
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path

BASE = "https://github.com/velascocafe23/dcgov"
RAMA = "main"
RAIZ = Path(__file__).resolve().parents[2]

_RUN = re.compile(r"<w:r[ >].*?</w:r>", re.S)
_PARRAFO = re.compile(r"<w:p[ >].*?</w:p>", re.S)
_HYPER = re.compile(r"<w:hyperlink[ >].*?</w:hyperlink>", re.S)
_RPR = re.compile(r"<w:rPr>.*?</w:rPr>", re.S)
_T = re.compile(r"<w:t(?:>|\s[^>]*>)([^<]*)</w:t>")

RUTA = re.compile(
    r"(?<![\w/.\-])("
    r"(?:docs|src|tests|experiments|contratos|notebooks|scripts|revision|orquestacion|"
    r"observabilidad|plantilla|data|\.github)/[\w./\-]*[\w/]"
    r"|Makefile|README\.md|REPRODUCIR\.md|CITATION\.cff|pyproject\.toml|Dockerfile|databricks\.yml|LICENSE"
    r"|https://github\.com/[\w./\-]+[\w/]"
    r")"
)


def versionados() -> tuple[set[str], set[str]]:
    salida = subprocess.run(["git", "ls-files"], cwd=RAIZ, capture_output=True, text=True, check=True)
    ficheros = set(salida.stdout.split())
    carpetas: set[str] = set()
    for f in ficheros:
        partes = f.split("/")
        for i in range(1, len(partes)):
            carpetas.add("/".join(partes[:i]))
    return ficheros, carpetas


def _t(texto: str) -> str:
    atributo = ' xml:space="preserve"' if texto != texto.strip() or not texto else ""
    return f"<w:t{atributo}>{texto}</w:t>"


class Enlazador:
    def __init__(self, base: str, rama: str) -> None:
        self.base, self.rama = base.rstrip("/"), rama
        self.ficheros, self.carpetas = versionados()
        self.rels: list[tuple[str, str]] = []
        self.enlazadas: dict[str, int] = {}
        self.ausentes: dict[str, int] = {}
        self._siguiente = 0

    def destino(self, ruta: str) -> str | None:
        if ruta.startswith("https://"):
            return ruta if ruta.startswith(self.base) else None
        limpia = ruta.rstrip("/")
        if limpia in self.ficheros:
            return f"{self.base}/blob/{self.rama}/{limpia}"
        if limpia in self.carpetas:
            return f"{self.base}/tree/{self.rama}/{limpia}"
        return None

    def _rid(self, url: str) -> str:
        for rid, u in self.rels:
            if u == url:
                return rid
        rid = f"rIdEnlace{self._siguiente}"
        self._siguiente += 1
        self.rels.append((rid, url))
        return rid

    def run(self, run: str) -> str:
        """Un run, partido en runs y enlaces. Devuelve el run intacto si no hay ruta."""
        ts = _T.findall(run)
        if len(ts) != 1 or run.count("<w:t") != 1:
            return run
        texto = ts[0]
        if not RUTA.search(texto):
            return run
        rpr = _RPR.search(run)
        rpr_xml = rpr.group(0) if rpr else ""
        rpr_enlace = (
            rpr_xml.replace("<w:rPr>", '<w:rPr><w:rStyle w:val="Hipervnculo"/>', 1)
            if rpr_xml
            else '<w:rPr><w:rStyle w:val="Hipervnculo"/></w:rPr>'
        )
        piezas: list[str] = []
        pos = 0
        for m in RUTA.finditer(texto):
            ruta = m.group(1)
            url = self.destino(ruta)
            if url is None:
                self.ausentes[ruta] = self.ausentes.get(ruta, 0) + 1
                continue
            antes = texto[pos : m.start()]
            if antes:
                piezas.append(f"<w:r>{rpr_xml}{_t(antes)}</w:r>")
            rid = self._rid(url)
            piezas.append(f'<w:hyperlink r:id="{rid}" w:history="1"><w:r>{rpr_enlace}{_t(ruta)}</w:r></w:hyperlink>')
            self.enlazadas[ruta] = self.enlazadas.get(ruta, 0) + 1
            pos = m.end()
        if not piezas:
            return run
        resto = texto[pos:]
        if resto:
            piezas.append(f"<w:r>{rpr_xml}{_t(resto)}</w:r>")
        return "".join(piezas)

    def parrafo(self, parrafo: str) -> str:
        if "fldChar" in parrafo or "instrText" in parrafo:
            return parrafo
        # Los hipervinculos que ya existen (la tabla de contenido) se dejan como estan:
        # se protegen sustituyendolos por marcas y devolviendolos al final.
        protegidos: list[str] = []

        def proteger(m: re.Match) -> str:
            protegidos.append(m.group(0))
            return f"\x00{len(protegidos) - 1}\x00"

        cuerpo = _HYPER.sub(proteger, parrafo)
        cuerpo = _RUN.sub(lambda m: self.run(m.group(0)), cuerpo)
        return re.sub(r"\x00(\d+)\x00", lambda m: protegidos[int(m.group(1))], cuerpo)


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("documento")
    p.add_argument("--base", default=BASE)
    p.add_argument("--rama", default=RAMA)
    p.add_argument("--minimo", type=int, default=20, help="enlaces que el documento debe tener como poco")
    args = p.parse_args()

    doc = Path(args.documento)
    xml = doc.read_text(encoding="utf8")
    if 'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"' not in xml:
        print("el documento no declara el espacio de nombres r:", file=sys.stderr)
        return 1
    e = Enlazador(args.base, args.rama)
    xml = _PARRAFO.sub(lambda m: e.parrafo(m.group(0)), xml)
    doc.write_text(xml, encoding="utf8")

    rels = doc.parent / "_rels" / (doc.name + ".rels")
    rx = rels.read_text(encoding="utf8")
    nuevas = "".join(
        f'<Relationship Id="{rid}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink" '
        f'Target="{url}" TargetMode="External"/>'
        for rid, url in e.rels
    )
    rels.write_text(rx.replace("</Relationships>", nuevas + "</Relationships>"), encoding="utf8")

    total = sum(e.enlazadas.values())
    print(f"enlaces: {total} sobre {len(e.enlazadas)} rutas distintas, {len(e.rels)} destinos")
    for ruta, n in sorted(e.ausentes.items()):
        print(f"  sin enlazar, no existe en el repositorio: {ruta} ({n})")
    if total < args.minimo:
        print(f"menos de {args.minimo} enlaces: el documento no nombra sus partes", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
