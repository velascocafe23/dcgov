#!/usr/bin/env python3
"""La tabla de variables del certificado de nacido vivo, del PDF del manual a texto.

    .venv/bin/python docs/fuentes/extraer_manual.py            # escribe el .txt
    .venv/bin/python docs/fuentes/extraer_manual.py --comprobar # compara con el versionado

POR QUE EXISTE. El manual del RUAF-ND (MINSALUD-RUAF-ND.pdf, V3.0) describe las
41 variables del certificado en una tabla de tres columnas: variable, descripcion
y validacion. `pdftotext` no respeta la tabla: con disposicion de pagina entrelaza
las columnas y parte las frases, y sin ella agrupa por bloque y separa cada
variable de su validacion. Lo que un modelo de lenguaje reciba tiene que ser la
tabla, fila a fila, con el numero de variable delante, porque ese numero es el
localizador (`R1` a `R41`) con el que una cita remite al documento.

`pdfplumber` lee las celdas de verdad. Una fila con la columna de variable vacia
es la continuacion de la anterior (la tabla salta de pagina a mitad de celda).

El resultado se VERSIONA (`MINSALUD-RUAF-ND.nacimientos.txt`) y no se regenera en
cada corrida: el job de Databricks no tiene por que llevar `pdfplumber`, y lo que
importa es que el texto que recibio el modelo sea exactamente el que esta en el
repositorio, con su huella. `--comprobar` regenera y compara, para que el fichero
versionado no se separe del PDF sin que nadie lo note.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
PDF = AQUI / "MINSALUD-RUAF-ND.pdf"
SALIDA = AQUI / "MINSALUD-RUAF-ND.nacimientos.txt"

_CABECERAS = ("DATOS DEL NACIMIENTO", "DATOS DE LOS PADRES DEL NACIDO VIVO", "DATOS DE QUIEN CERTIFICA")
_FIN = "INFORMACIÓN GENERAL"  # empieza el certificado de defuncion
ULTIMA = 41  # el certificado de nacido vivo tiene 41 variables; de la 42 en adelante es el de defuncion
_VARIABLE = re.compile(r"^\s*(\d{1,2})\.\s*(.+)$", re.S)


def _limpio(celda) -> str:
    return " ".join(str(celda or "").split())


def filas_del_manual(pdf_path: Path = PDF) -> list[tuple[int, str, str, str]]:
    """(numero, variable, descripcion, validacion) por variable del certificado de nacido vivo."""
    import pdfplumber

    filas: list[list[str]] = []
    dentro = False
    with pdfplumber.open(str(pdf_path)) as pdf:
        for pagina in pdf.pages:
            for tabla in pagina.extract_tables():
                for fila in tabla:
                    celdas = [_limpio(c) for c in fila]
                    primera = celdas[0] if celdas else ""
                    if any(c.startswith(_FIN) for c in celdas if c):
                        dentro = False
                    if any(primera.startswith(h) or primera.startswith("I. " + h) or primera.startswith("II. " + h) or primera.startswith("III. " + h) for h in _CABECERAS):
                        dentro = True
                        continue
                    if not dentro or len(celdas) != 3:
                        continue
                    if celdas == ["VARIABLE", "DESCRIPCIÒN", "VALIDACIÒN"] or celdas[0] == "VARIABLE":
                        continue
                    filas.append(celdas)

    salida: list[list] = []
    for variable, descripcion, validacion in filas:
        m = _VARIABLE.match(variable)
        if m:
            salida.append([int(m.group(1)), _limpio(m.group(2)), descripcion, validacion])
        elif salida:
            # continuacion de la celda anterior, que salto de pagina
            salida[-1][2] = _limpio(salida[-1][2] + " " + descripcion)
            salida[-1][3] = _limpio(salida[-1][3] + " " + validacion)
    # Las variables van de 1 a 41 y en orden; lo que no, es otra tabla.
    limpias, esperado = [], 1
    for n, v, d, val in salida:
        if n > ULTIMA:
            break
        if n == esperado:
            limpias.append((n, v, d, val))
            esperado += 1
        elif limpias and n == limpias[-1][0]:
            n0, v0, d0, val0 = limpias[-1]
            limpias[-1] = (n0, v0, _limpio(d0 + " " + d), _limpio(val0 + " " + val))
    return limpias


def como_texto(filas) -> str:
    bloques = [
        "MANUAL DE USUARIOS, MODULO DE NACIMIENTOS Y DEFUNCIONES RUAF-ND (Ministerio de Salud y "
        "Proteccion Social, V3.0, junio de 2026). Certificado de nacido vivo: variables de captura, "
        "con la descripcion y la validacion que el aplicativo aplica. El localizador de cada variable "
        "es R seguido de su numero.\n"
    ]
    for n, variable, descripcion, validacion in filas:
        bloques.append(f"## R{n} · {n}. {variable}\nDescripcion: {descripcion}\nValidacion: {validacion}\n")
    return "\n".join(bloques)


def main(argv: list[str]) -> int:
    texto = como_texto(filas_del_manual())
    if "--comprobar" in argv:
        actual = SALIDA.read_text(encoding="utf8") if SALIDA.exists() else ""
        if actual != texto:
            print(f"{SALIDA.name} no coincide con lo que sale del PDF: regenerelo", file=sys.stderr)
            return 1
        print(f"{SALIDA.name} coincide con el PDF")
        return 0
    SALIDA.write_text(texto, encoding="utf8")
    n = texto.count("\n## R")
    print(f"{SALIDA.name}: {n} variables, {len(texto):,} caracteres")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
