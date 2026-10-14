#!/usr/bin/env python3
"""Las tablas de variables de los dos certificados del RUAF-ND, del PDF del manual a texto.

    .venv/bin/python docs/fuentes/extraer_manual.py            # escribe el .txt
    .venv/bin/python docs/fuentes/extraer_manual.py --comprobar # compara con el versionado

POR QUE EXISTE. El manual del RUAF-ND (MINSALUD-RUAF-ND.pdf, V3.0) describe las
41 variables del certificado de nacido vivo y las 58 del certificado de defuncion
en tablas de tres columnas: variable, descripcion y validacion. `pdftotext` no
respeta la tabla: con disposicion de pagina entrelaza las columnas y parte las
frases, y sin ella agrupa por bloque y separa cada variable de su validacion. Lo
que un modelo de lenguaje reciba tiene que ser la tabla, fila a fila, con el
numero de variable delante, porque ese numero es el localizador (`R1` a `R41` en
nacimientos, `D1` a `D58` en defunciones) con el que una cita remite al documento.

`pdfplumber` lee las celdas de verdad. Una fila con la columna de variable vacia
es la continuacion de la anterior (la tabla salta de pagina a mitad de celda).

El resultado se VERSIONA (`MINSALUD-RUAF-ND.nacimientos.txt` y
`MINSALUD-RUAF-ND.defunciones.txt`) y no se regenera en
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
_VARIABLE = re.compile(r"^\s*(\d{1,2})\.\s*(.+)$", re.S)

# Los dos certificados del manual. El de nacido vivo va primero (variables 1 a 41) y el
# de defuncion despues (1 a 58, numeradas de nuevo); cada uno tiene sus cabeceras de
# seccion y la cabecera que lo cierra. El segundo caso de estudio usa el de defuncion.
CERTIFICADOS = {
    "nacimientos": {
        "salida": AQUI / "MINSALUD-RUAF-ND.nacimientos.txt",
        "cabeceras": (
            "DATOS DEL NACIMIENTO",
            "DATOS DE LOS PADRES DEL NACIDO VIVO",
            "DATOS DE QUIEN CERTIFICA",
        ),
        "inicio": None,
        "fin": "INFORMACIÓN GENERAL",  # empieza el certificado de defuncion
        "ultima": 41,
        "prefijo": "R",
        "titulo": "Certificado de nacido vivo",
    },
    "defunciones": {
        "salida": AQUI / "MINSALUD-RUAF-ND.defunciones.txt",
        "cabeceras": (
            "INFORMACIÓN GENERAL",
            "MUERTES FETALES O DE MENORES DE 1 AÑO",
            "MUJERES EN EDAD FERTIL",
            "DEFUNCIONES NO NATURALES",
            "ANTECEDENTES QUIRURGICOS",
            "CAUSAS DE MUERTE",
            "DATOS DE QUIEN CERTIFICA",
        ),
        "inicio": "INFORMACIÓN GENERAL",  # solo a partir de aqui: antes van las tablas del nacido vivo
        "fin": None,
        "ultima": 58,
        "prefijo": "D",
        "titulo": "Certificado de defuncion",
    },
}
SALIDA = CERTIFICADOS["nacimientos"]["salida"]


def _limpio(celda) -> str:
    return " ".join(str(celda or "").split())


def _es_cabecera(celda: str, nombre: str) -> bool:
    """La celda es la cabecera de seccion `nombre`, con o sin numeral romano delante."""
    return bool(re.match(r"^(?:[IVX]+\.\s*)?" + re.escape(nombre), celda))


def filas_del_manual(
    pdf_path: Path = PDF, certificado: str = "nacimientos"
) -> list[tuple[int, str, str, str]]:
    """(numero, variable, descripcion, validacion) por variable del certificado pedido."""
    import pdfplumber

    c = CERTIFICADOS[certificado]
    cabeceras, fin, inicio, ultima = c["cabeceras"], c["fin"], c["inicio"], c["ultima"]
    filas: list[list[str]] = []
    dentro = False
    empezado = inicio is None
    with pdfplumber.open(str(pdf_path)) as pdf:
        for pagina in pdf.pages:
            for tabla in pagina.extract_tables():
                for fila in tabla:
                    celdas = [_limpio(c) for c in fila]
                    primera = celdas[0] if celdas else ""
                    if inicio and any(_es_cabecera(ce, inicio) for ce in celdas if ce):
                        empezado = True
                    if not empezado:
                        continue
                    if fin and any(ce.startswith(fin) for ce in celdas if ce):
                        # Literal, sin numeral: asi se extrajo el texto de nacimientos que el
                        # experimento recibio (su huella esta en el preregistro), y la cabecera
                        # real del manual lleva «I.» delante, de modo que este corte nunca
                        # dispara y la variable 41 arrastra dos frases del certificado de
                        # defuncion. Se conserva tal cual para no cambiar un fichero versionado.
                        dentro = False
                    if any(_es_cabecera(primera, h) for h in cabeceras):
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
    # Las variables van de 1 a `ultima` y en orden; lo que no, es otra tabla.
    limpias, esperado = [], 1
    for n, v, d, val in salida:
        if n > ultima:
            break
        if n == esperado:
            limpias.append((n, v, d, val))
            esperado += 1
        elif limpias and n == limpias[-1][0]:
            n0, v0, d0, val0 = limpias[-1]
            limpias[-1] = (n0, v0, _limpio(d0 + " " + d), _limpio(val0 + " " + val))
    return limpias


def como_texto(filas, certificado: str = "nacimientos") -> str:
    c = CERTIFICADOS[certificado]
    p = c["prefijo"]
    bloques = [
        "MANUAL DE USUARIOS, MODULO DE NACIMIENTOS Y DEFUNCIONES RUAF-ND (Ministerio de Salud y "
        f"Proteccion Social, V3.0, junio de 2026). {c['titulo']}: variables de captura, "
        "con la descripcion y la validacion que el aplicativo aplica. El localizador de cada variable "
        f"es {p} seguido de su numero.\n"
    ]
    for n, variable, descripcion, validacion in filas:
        bloques.append(f"## {p}{n} · {n}. {variable}\nDescripcion: {descripcion}\nValidacion: {validacion}\n")
    return "\n".join(bloques)


def main(argv: list[str]) -> int:
    certificados = [a for a in argv if a in CERTIFICADOS] or list(CERTIFICADOS)
    for certificado in certificados:
        salida = CERTIFICADOS[certificado]["salida"]
        texto = como_texto(filas_del_manual(certificado=certificado), certificado)
        if "--comprobar" in argv:
            actual = salida.read_text(encoding="utf8") if salida.exists() else ""
            if actual != texto:
                print(f"{salida.name} no coincide con lo que sale del PDF: regenerelo", file=sys.stderr)
                return 1
            print(f"{salida.name} coincide con el PDF")
            continue
        salida.write_text(texto, encoding="utf8")
        n = texto.count("\n## ")
        print(f"{salida.name}: {n} variables, {len(texto):,} caracteres")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
