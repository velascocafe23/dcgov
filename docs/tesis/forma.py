#!/usr/bin/env python3
"""Correcciones de forma sobre el documento ya compuesto, antes de medir paginas.

    python docs/tesis/forma.py un/word/document.xml

Corre despues de `ronda6.py`, de modo que alcanza tambien a lo que el markdown
anadio. Lo que hace, cada cosa por un defecto que la revision de forma de la
ronda 10 encontro en la V1.5:

1. Las tres figuras de arquitectura del capitulo 6 vivian cada una en su propia
   seccion con salto de pagina a ambos lados, y dejaban tres paginas a medias.
   Las secciones identicas a la del cuerpo pasan a continuas: la figura fluye
   con el texto como las demas.
2. La Tabla 1 se partia entre dos paginas sin repetir su encabezado: la primera
   fila de cada tabla del cuerpo se marca como encabezado repetible y ninguna
   fila se parte.
3. Las entradas de la lista de referencias que los guiones anadieron iban
   justificadas y sin sangria francesa, al lado de las de la plantilla, que si la
   llevan: todas reciben el mismo formato.
4. Los rotulos del anexo del preregistro (parrafos cortos en negrita) quedaban
   solos al pie de pagina: llevan keepNext, como un titulo.
5. «OBJETIVO GENERAL.» era el unico encabezado con punto final.
6. La fecha de la portada es la de la version que se entrega.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

FECHA_PORTADA = "2026.10.08"
PARRAFO = re.compile(r"<w:p[ >].*?</w:p>", re.S)
PPR = re.compile(r"<w:pPr>.*?</w:pPr>", re.S)
PPR_REFERENCIA = '<w:pPr><w:spacing w:after="120" w:line="360" w:lineRule="auto"/><w:ind w:left="720" w:hanging="720"/></w:pPr>'


def txt(p: str) -> str:
    return "".join(re.findall(r"<w:t[^>]*>([^<]*)", p)).strip()


def secciones_continuas(x: str) -> tuple[str, int]:
    """Las secciones que no reinician la numeracion ni cambian la orientacion se
    funden con la siguiente: se retira el `sectPr` del parrafo vacio que lo lleva.

    Marcarlas como continuas no basta: LibreOffice sigue partiendo la pagina en
    una seccion continua con pie de pagina propio, aunque sea el mismo pie. Los
    pies de estas secciones son los mismos de la seccion del cuerpo (se
    comprueba), de modo que retirarlas no cambia nada visible salvo el salto.
    """
    cuerpo_final = x.rfind("<w:sectPr")
    cabeza, cola = x[:cuerpo_final], x[cuerpo_final:]
    pies_del_cuerpo = sorted(re.findall(r'<w:(?:footer|header)Reference[^>]*/>', cola))
    n = 0

    def retirar(m: re.Match) -> str:
        nonlocal n
        p = m.group(0)
        if "<w:sectPr" not in p:
            return p
        s = re.search(r"<w:sectPr.*?</w:sectPr>", p, re.S).group(0)
        if 'w:orient="landscape"' in s or "w:start=" in s or "w:fmt=" in s:
            return p
        if sorted(re.findall(r'<w:(?:footer|header)Reference[^>]*/>', s)) != pies_del_cuerpo:
            return p
        if txt(p) or "<w:drawing" in p:
            return p
        n += 1
        # Se retira el `sectPr` y se conserva el parrafo vacio: ronda6 alinea el
        # markdown con el documento parrafo a parrafo, y quitar uno desplazaria
        # la alineacion de todo lo que sigue.
        return p.replace(s, "")

    cabeza = PARRAFO.sub(retirar, cabeza)
    return cabeza + cola, n


def tablas_con_encabezado(x: str) -> tuple[str, int]:
    """Primera fila repetible y filas que no se parten, en las tablas del cuerpo."""
    n = 0

    def arreglar(m: re.Match) -> str:
        nonlocal n
        t = m.group(0)
        filas = list(re.finditer(r"<w:tr[ >].*?</w:tr>", t, flags=re.S))
        if len(filas) < 3:
            return t
        n += 1
        piezas, cursor = [], 0
        for k, f in enumerate(filas):
            piezas.append(t[cursor : f.start()])
            fila = f.group(0)
            extra = "<w:cantSplit/>" + ("<w:tblHeader/>" if k == 0 else "")
            if "<w:trPr>" in fila:
                fila = fila.replace("<w:trPr>", "<w:trPr>" + extra, 1)
            else:
                fila = re.sub(r"(<w:tr[^>]*>)", r"\1<w:trPr>" + extra + "</w:trPr>", fila, count=1)
            fila = fila.replace("<w:cantSplit/><w:cantSplit/>", "<w:cantSplit/>").replace(
                "<w:tblHeader/><w:tblHeader/>", "<w:tblHeader/>"
            )
            piezas.append(fila)
            cursor = f.end()
        piezas.append(t[cursor:])
        return "".join(piezas)

    return re.sub(r"<w:tbl>.*?</w:tbl>", arreglar, x, flags=re.S), n


def referencias_uniformes(x: str) -> tuple[str, int]:
    """Toda entrada de la lista de referencias con la sangria francesa de la plantilla."""
    piezas = list(PARRAFO.finditer(x))
    inicio = [k for k, m in enumerate(piezas) if txt(m.group(0)) == "REFERENCIAS"]
    if not inicio:
        return x, 0
    k0 = inicio[-1] + 1
    fin = next((k for k in range(k0, len(piezas)) if txt(piezas[k].group(0)).startswith("ANEXO ")), len(piezas))
    salida, cursor, n = [], 0, 0
    for m in piezas[k0:fin]:
        p = m.group(0)
        if len(txt(p)) < 30 or "<w:drawing" in p or "fldChar" in p:
            continue
        nuevo = PPR.sub(PPR_REFERENCIA, p, count=1) if PPR.search(p) else p.replace("<w:p>", "<w:p>" + PPR_REFERENCIA, 1)
        if nuevo != p:
            n += 1
            salida.append(x[cursor : m.start()])
            salida.append(nuevo)
            cursor = m.end()
    salida.append(x[cursor:])
    return "".join(salida), n


def rotulos_del_anexo(x: str) -> tuple[str, int]:
    """Un parrafo corto, todo en negrita y sin punto final, que abre un bloque del
    anexo, lleva keepNext para no quedarse solo al pie de la pagina."""
    piezas = list(PARRAFO.finditer(x))
    inicio = [k for k, m in enumerate(piezas) if txt(m.group(0)).startswith("ANEXO A")]
    if not inicio:
        return x, 0
    salida, cursor, n = [], 0, 0
    for m in piezas[inicio[0] :]:
        p = m.group(0)
        t = txt(p)
        runs = re.findall(r"<w:r[ >].*?</w:r>", p, flags=re.S)
        con_texto = [r for r in runs if "<w:t" in r]
        if not t or len(t.split()) > 20 or "<w:keepNext/>" in p or not con_texto:
            continue
        if not all('<w:b/>' in r or '<w:b w:val="true"/>' in r for r in con_texto):
            continue
        if t.endswith(".") and not re.search(r"\d\.$", t):
            continue
        nuevo = p.replace("<w:pPr>", "<w:pPr><w:keepNext/>", 1) if "<w:pPr>" in p else p.replace("<w:p>", "<w:p><w:pPr><w:keepNext/></w:pPr>", 1)
        n += 1
        salida.append(x[cursor : m.start()])
        salida.append(nuevo)
        cursor = m.end()
    salida.append(x[cursor:])
    return "".join(salida), n


def main(ruta: Path, solo_referencias: bool = False) -> int:
    x = ruta.read_text(encoding="utf8")
    if solo_referencias:
        # Despues de ronda6: las entradas que el markdown anadio heredan el formato
        # de su vecina, que ya es el bueno, pero se comprueba.
        x, c = referencias_uniformes(x)
        ruta.write_text(x, encoding="utf8")
        print(f"forma: {c} referencias con sangria francesa (tras el markdown)")
        return 0
    x, a = secciones_continuas(x)
    x, b = tablas_con_encabezado(x)
    x, c = referencias_uniformes(x)
    x, d = rotulos_del_anexo(x)
    e = x.count("<w:t>OBJETIVO GENERAL.</w:t>")
    x = x.replace("<w:t>OBJETIVO GENERAL.</w:t>", "<w:t>OBJETIVO GENERAL</w:t>")
    f = len(re.findall(r"Medellín, 2026\.\d\d\.\d\d", x))
    x = re.sub(r"Medellín, 2026\.\d\d\.\d\d", f"Medellín, {FECHA_PORTADA}", x)
    ruta.write_text(x, encoding="utf8")
    print(
        f"forma: {a} secciones fundidas con el cuerpo · {b} tablas con encabezado repetible · "
        f"{c} referencias con sangria francesa · {d} rotulos del anexo con keepNext · "
        f"{e} punto final retirado · {f} fecha de portada {FECHA_PORTADA}"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main(Path(sys.argv[1]), "--solo-referencias" in sys.argv))
