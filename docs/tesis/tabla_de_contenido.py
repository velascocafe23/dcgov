"""Que la tabla de contenido diga las paginas que son.

El jurado leyo «REFERENCIAS ... 67» en un documento cuya pagina de referencias es
la 127. Los numeros no estaban mal escritos: eran los que la plantilla original
traia guardados. La tabla es un campo `TOC` de verdad y cada entrada un campo
`PAGEREF`, y un campo guarda su ultimo resultado para poder mostrarse sin
recalcular. Nadie lo habia recalculado nunca, y el documento habia pasado de
ochenta paginas a ciento cuarenta y ocho.

Hay dos lectores y cada uno necesita una cosa distinta:

- **Word** recalcula los campos si el documento se lo pide. Eso es `updateFields`,
  y basta con escribirlo en los ajustes.
- **El PDF** no tiene campos: lo que se exporta queda impreso. Y la conversion a
  PDF *no* recalcula el indice, de modo que exportar sin mas congela los numeros
  viejos para siempre. Esto se resuelve midiendo: se construye el PDF, se mira en
  que pagina cae de verdad cada encabezado, se escriben esos numeros en el
  documento y se vuelve a exportar.

La medicion no se fia del titulo, que puede repetirse, sino del numero del
apartado al principio del renglon, que es unico. Y el numero impreso no es el
indice de la hoja del PDF: los preliminares van en romanos y la numeracion arabiga
empieza despues, de modo que el desfase se deduce de los pies de pagina en vez de
suponerse.

Uso en dos pasadas, que es lo que hace `construir.sh`:

    python tabla_de_contenido.py ajustes un/word/settings.xml
    python tabla_de_contenido.py paginas un/word/document.xml informe.pdf
"""

from __future__ import annotations

import html
import re
import sys
from collections import Counter
from pathlib import Path

AJUSTE = '<w:updateFields w:val="true"/>'


def pedir_actualizacion(ajustes: Path) -> bool:
    """Deja escrito en el documento que sus campos hay que recalcularlos."""
    t = ajustes.read_text(encoding="utf8")
    if AJUSTE in t:
        return False
    # El esquema ordena los elementos de `settings`: `updateFields` va justo antes
    # de `hdrShapeDefaults`. Puesto en otro sitio, Word avisa de que el archivo
    # tiene contenido ilegible y ofrece repararlo.
    ancla = "<w:hdrShapeDefaults>"
    if ancla not in t:
        raise SystemExit("no se encontro donde insertar updateFields en settings.xml")
    ajustes.write_text(t.replace(ancla, AJUSTE + ancla, 1), encoding="utf8")
    return True


ANCHO_PIE_PT = 28.0
"""Ancho minimo del marco que contiene el numero de pagina, en puntos.

La plantilla lo traia en 5 y en 11,2 pt, que es lo que mide un numero de una o dos
cifras. El trabajo paso de ochenta paginas a ciento cuarenta y ocho, y a partir de
la 100 el numero no cabia: se partia en dos renglones y el pie de la pagina 102
decia «10» encima de «2». Con 28 pt caben cuatro cifras.
"""


def ensanchar_pie(carpeta: Path) -> list[str]:
    """Ensancha los marcos del numero de pagina de todos los pies.

    El marco esta anclado al margen derecho, de modo que ensancharlo crece hacia
    la izquierda y el numero no se mueve de donde estaba.
    """
    marco = re.compile(r"margin-left:(-?[\d.]+)pt;(margin-top:[\d.]+pt;)width:([\d.]+)pt")

    def ensanchado(m: re.Match) -> str:
        izquierda, medio, ancho = float(m.group(1)), m.group(2), float(m.group(3))
        if ancho >= ANCHO_PIE_PT:
            return m.group(0)
        izquierda -= ANCHO_PIE_PT - ancho
        return f"margin-left:{izquierda:g}pt;{medio}width:{ANCHO_PIE_PT:g}pt"

    tocados = []
    for pie in sorted(carpeta.glob("footer*.xml")):
        antes = pie.read_text(encoding="utf8")
        despues = marco.sub(ensanchado, antes)
        if despues != antes:
            pie.write_text(despues, encoding="utf8")
            tocados.append(pie.name)
    return tocados


# ------------------------------------------------------------------ leer el PDF


def _texto_pdf(pdf: Path) -> list[str]:
    import subprocess

    salida = subprocess.run(
        ["pdftotext", "-layout", str(pdf), "-"], capture_output=True, text=True, check=True
    ).stdout
    return salida.split("\f")


def desfase(paginas: list[str]) -> int:
    """Cuanto hay que restarle al numero de hoja del PDF para dar con el impreso.

    Los preliminares llevan numeracion romana y la arabiga empieza despues, de
    modo que la hoja decimoquinta del PDF es la pagina 2 del trabajo. El desfase
    se lee de los pies de pagina y se toma el que mas se repite: un pie suelto mal
    extraido no puede entonces desplazar la tabla entera.
    """
    medidas: Counter[int] = Counter()
    for i, pagina in enumerate(paginas):
        lineas = [ln.strip() for ln in pagina.splitlines() if ln.strip()]
        if not lineas:
            continue
        # Un numero de tres cifras llega partido en dos o tres renglones cuando
        # va centrado: se prueban las tres lecturas y decide la mayoria.
        for pie in (lineas[-1], "".join(lineas[-2:]), "".join(lineas[-3:])):
            if pie.isdigit():
                medidas[i - int(pie)] += 1
    if not medidas:
        raise SystemExit("no se pudo leer ningun pie de pagina del PDF")
    return medidas.most_common(1)[0][0]


def paginas_de_los_apartados(paginas: list[str], salto: int) -> dict[str, int]:
    """En que pagina impresa empieza cada apartado numerado.

    Se busca el numero del apartado al principio de un renglon, que es la forma en
    que el cuerpo escribe sus encabezados, y se descarta la propia tabla de
    contenido, donde todos los numeros aparecen juntos y antes.
    """
    ubicacion: dict[str, int] = {}
    for i, pagina in enumerate(paginas):
        for linea in pagina.splitlines():
            # Un renglon con hilera de puntos es una entrada de indice, no un
            # encabezado: es como se distinguen las dos sin tener que adivinar
            # donde termina la tabla de contenido.
            if ".." in linea:
                continue
            m = re.match(r"^\s*(\d+(?:\.\d+)*)\s+[A-ZÁÉÍÓÚÑ¿¡]", linea)
            if m and m.group(1) not in ubicacion:
                ubicacion[m.group(1)] = i - salto
    return ubicacion


# ------------------------------------------------------------------ escribir el docx

_ENTRADA = re.compile(r"<w:p[ >](?:(?!</w:p>).)*?PAGEREF(?:(?!</w:p>).)*?</w:p>", flags=re.S)
# El resultado guardado de un campo PAGEREF: lo que va entre su `separate` y su
# `end`. La instruccion tiene que entrar en el patron. Sin ella, el primer parrafo
# de la tabla -que es el unico que lleva ademas el `begin` del campo TOC que la
# envuelve- emparejaba con ese otro `separate`, y el numero de pagina acababa
# escrito encima del numero del apartado y de su titulo: la entrada de la
# introduccion quedo diciendo «2 2 2».
_RESULTADO = re.compile(
    r'(PAGEREF[^<]*</w:instrText>.*?<w:fldChar w:fldCharType="separate"/></w:r>)(.*?)'
    r'(<w:r[^>]*>(?:(?!</w:r>).)*?<w:fldChar w:fldCharType="end"/>)',
    flags=re.S,
)


def _numero_de_apartado(parrafo: str) -> str | None:
    """El numero del apartado al que apunta la entrada.

    Se busca solo en lo que hay ANTES de la instruccion del campo: el numero de
    pagina guardado tambien es un numero, y leerlo como si fuera el del apartado
    haria que la entrada se midiera contra si misma.
    """
    cabeza = parrafo.split("PAGEREF", 1)[0]
    for texto_ in (html.unescape(t) for t in re.findall(r"<w:t[^>]*>([^<]*)", cabeza)):
        if re.fullmatch(r"\d+(?:\.\d+)*", texto_.strip()):
            return texto_.strip()
    return None


def escribir_paginas(documento: Path, ubicacion: dict[str, int]) -> tuple[int, list[str]]:
    """Guarda en cada campo el numero de pagina que le corresponde.

    Se cambia el resultado guardado del campo y no el campo: la instruccion
    `PAGEREF` sigue intacta, de modo que Word puede recalcularla y dar lo mismo.
    """
    x = documento.read_text(encoding="utf8")
    cambios, sin_ubicar = 0, []

    def nueva(parrafo: re.Match) -> str:
        nonlocal cambios
        bloque = parrafo.group(0)
        numero = _numero_de_apartado(bloque)
        if numero is None or numero not in ubicacion:
            if numero is not None:
                sin_ubicar.append(numero)
            return bloque
        pagina = str(ubicacion[numero])

        def sustituir(m: re.Match) -> str:
            dentro = re.sub(r"(<w:t[^>]*>)[^<]*(</w:t>)", rf"\g<1>{pagina}\g<2>", m.group(2))
            return m.group(1) + dentro + m.group(3)

        nuevo, n = _RESULTADO.subn(sustituir, bloque, count=1)
        cambios += n
        return nuevo

    x = _ENTRADA.sub(nueva, x)
    documento.write_text(x, encoding="utf8")
    return cambios, sin_ubicar


def comprobar(paginas: list[str], salto: int, documento: Path) -> list[str]:
    """Las entradas cuya pagina anunciada no coincide con la del PDF.

    Es la comprobacion que importa: que el guion haya pedido la actualizacion no
    demuestra que el documento la traiga, y es exactamente la clase de cosa que
    este trabajo se ha hecho el habito de no dar por supuesta.
    """
    ubicacion = paginas_de_los_apartados(paginas, salto)
    x = documento.read_text(encoding="utf8")
    fallos = []
    for parrafo in _ENTRADA.findall(x):
        numero = _numero_de_apartado(parrafo)
        if numero is None or numero not in ubicacion:
            continue
        m = _RESULTADO.search(parrafo)
        if not m:
            continue
        dice = "".join(re.findall(r"<w:t[^>]*>([^<]*)", m.group(2))).strip()
        if dice != str(ubicacion[numero]):
            fallos.append(
                f"{numero}: la tabla dice {dice or '(vacio)'}, el PDF la trae en {ubicacion[numero]}"
            )
    return fallos


if __name__ == "__main__":
    accion = sys.argv[1]
    if accion == "ajustes":
        ajustes = Path(sys.argv[2])
        print("updateFields anadido" if pedir_actualizacion(ajustes) else "updateFields ya estaba")
        tocados = ensanchar_pie(ajustes.parent)
        print(f"marco del numero de pagina ensanchado en: {', '.join(tocados) or 'ninguno'}")
    elif accion == "paginas":
        documento, pdf = Path(sys.argv[2]), Path(sys.argv[3])
        hojas = _texto_pdf(pdf)
        salto = desfase(hojas)
        ubicacion = paginas_de_los_apartados(hojas, salto)
        cambios, sin_ubicar = escribir_paginas(documento, ubicacion)
        print(f"tabla de contenido: {cambios} entradas al dia · desfase de {salto} hojas")
        if sin_ubicar:
            print("  sin ubicar en el PDF: " + ", ".join(sorted(set(sin_ubicar))))
    elif accion == "comprobar":
        documento, pdf = Path(sys.argv[2]), Path(sys.argv[3])
        hojas = _texto_pdf(pdf)
        fallos = comprobar(hojas, desfase(hojas), documento)
        for f in fallos:
            print("  ·", f)
        print(f"tabla de contenido: {len(fallos)} discrepancias")
        sys.exit(1 if fallos else 0)
    else:
        raise SystemExit("acciones: ajustes | paginas | comprobar")
