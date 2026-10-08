#!/usr/bin/env python3
"""Aplica al documento las correcciones hechas sobre el markdown.

    python docs/tesis/ronda6.py un/word/document.xml docs/tesis/informe.md

EL PROBLEMA QUE CIERRA. `construir.sh` terminaba volcando los parrafos del
`.docx` sobre el markdown, de modo que el markdown era un **derivado**: quien
corregia el texto ahi -y es lo que hace cualquiera, porque es el unico sitio
donde el documento se puede leer y buscar- veia su trabajo desaparecer en la
construccion siguiente sin un aviso. Tres editores perdieron asi media jornada.

La prosa seguia viviendo en `base.docx`, un binario, mas una pila de guiones de
busqueda y reemplazo. Eso funciona para corregir una frase y no para reescribir
un capitulo: recortar cuatro mil palabras del marco conceptual no se expresa
como un reemplazo.

Este guion invierte la direccion. El markdown pasa a ser la superficie editable
y el `.docx` el producto. La correspondencia es uno a uno -`extraer.py` escribe
un parrafo de markdown por cada `<w:p>` del documento- de modo que alinear las
dos listas y aplicar las diferencias es exacto, no aproximado.

QUE SABE HACER:

- **reescribir** el texto de un parrafo conservando su formato;
- **borrar** el parrafo que el markdown ya no trae. Un recorte de capitulo es
  esto y nada mas, y borrar no exige decidir nada: el parrafo entero sale;
- **anadir** el parrafo que el markdown trae de mas, heredando el `pPr` de su
  vecino del mismo bloque. El estilo no se adivina: el parrafo de al lado lo
  tiene, y es el unico candidato defendible.

EL SELLO, y por que sustituyo a una cota. La primera version se negaba a correr
cuando el markdown movia mas de un tercio de los parrafos, con el argumento de
que «un markdown de otra version los toca casi todos». Es falso, y medirlo lo
desmonto: `informe_v13.md`, de la version anterior, mueve el 4,5 % -las
versiones consecutivas de una tesis son casi identicas- y la cota lo habria
aplicado sobre el documento equivocado en silencio. De modo que ya no se estima:
`extraer.py` sella la lista de parrafos de la que extrajo, y aqui se comprueba.
Si el documento no es ese, esto no corre.

LO QUE NO TOCA, y es lo que lo hace seguro. Un parrafo con un campo (`fldChar`,
`instrText`) gobierna la tabla de contenido y sus referencias de pagina; uno con
un dibujo lleva una figura cuyo texto no esta en el markdown. Esos no se
reescriben ni se borran. Y para borrar hay cuatro vetos mas, porque borrar
destruye y reescribir no:

- un `sectPr`: ahi vive la orientacion y el margen de todo lo que viene antes, y
  borrarlo reflota el bloque entero a la seccion siguiente;
- un `bookmarkStart`: es el ancla a la que apunta un `PAGEREF` del indice;
- una nota al pie o un comentario: borrar el parrafo deja la nota huerfana en
  `footnotes.xml` o parte el rango del comentario, y Word pide reparar;
- un parrafo dentro de una tabla: Word exige al menos un `<w:p>` por celda.

Y no aplana formato sin avisar. Si los runs con texto de un parrafo llevan
formatos distintos -una cita en cursiva al final, un termino en negrita- y el
markdown no lo declara con `**negrita**` o `*cursiva*`, se niega a reescribirlo:
fundirlos en uno entregaria al jurado un parrafo en redonda donde habia una
cita, y el recuento diria «corregido».
"""

from __future__ import annotations

import difflib
import hashlib
import html
import re
import sys
from pathlib import Path

_PARRAFO = re.compile(r"<w:p[ >].*?</w:p>", re.S)
_TEXTO = re.compile(r"<w:t(?:>|\s[^>]*>)([^<]*)")
"""El texto de un run.

Anclada a `<w:t>` o `<w:t ` a proposito. La version laxa -`<w:t[^>]*>`- casaba
tambien con `<w:tab/>`, `<w:tbl>`, `<w:tc>` y `<w:tblGrid>`, de modo que un run
que solo llevaba un tabulador pasaba por run de texto y se barria al reescribir
el parrafo."""

_RUN = re.compile(r"<w:r[ >].*?</w:r>", re.S)
_RPR = re.compile(r"<w:rPr>.*?</w:rPr>", re.S)
_PPR = re.compile(r"<w:pPr>.*?</w:pPr>", re.S)
_SECTPR = re.compile(r"<w:sectPr[ >].*?</w:sectPr>|<w:sectPr[^>]*/>", re.S)
_CAMPO = re.compile(r"<w:(fldChar|instrText)")
_DIBUJO = re.compile(r"<w:(drawing|pict|object)")
_SECCION = re.compile(r"<w:sectPr[ >/]")
_MARCADOR = re.compile(r"<w:bookmarkStart[ >/]")
_NOTA = re.compile(r"<w:(footnoteReference|endnoteReference)[ >/]")
_COMENTARIO = re.compile(r"<w:comment(RangeStart|RangeEnd|Reference)[ >/]")
_TABLA = re.compile(r"<(/?)w:tbl[ >]")
_ENFASIS = re.compile(r"\*\*(.+?)\*\*|\*(.+?)\*", re.S)


def texto_de(parrafo: str) -> str:
    return " ".join(html.unescape("".join(_TEXTO.findall(parrafo))).split())


def _normalizar(texto: str) -> str:
    return " ".join(texto.split())


def sello_de(parrafos: list[str]) -> str:
    """La huella de una lista de parrafos, para identificar un documento.

    Sobre el texto normalizado y no sobre el XML: entre que `extraer.py` sella y
    que esto comprueba no debe haber cambiado el texto, pero el XML puede haber
    cambiado de forma sin que importe.
    """
    h = hashlib.blake2b(digest_size=16)
    for p in parrafos:
        h.update(_normalizar(p).encode("utf8"))
        h.update(b"\x00")
    return h.hexdigest()


def ruta_del_sello(ruta_md: Path) -> Path:
    return ruta_md.with_suffix(".sello")


def intocable(parrafo: str) -> str:
    """Por que este parrafo no se puede reescribir, o cadena vacia si se puede."""
    if _CAMPO.search(parrafo):
        return "lleva un campo (tabla de contenido o referencia de pagina)"
    if _DIBUJO.search(parrafo):
        return "lleva una imagen o un objeto"
    return ""


PALABRAS_DE_TITULO = 15
"""Mas palabras que esto y el texto no es un titulo, sea cual sea su estilo.

`base.docx` trae cuarenta y seis titulos de nivel 4 y el mas largo tiene diez
palabras. El margen es deliberado: no se trata de adivinar donde acaba un titulo,
sino de distinguirlo de un parrafo de cien."""

_ESTILO_DE_TITULO = re.compile(r'<w:pStyle w:val="(Ttulo|Titulo|Heading)(\d)"/>')


def estilo_de_titulo(parrafo: str) -> str:
    """El estilo de titulo del parrafo, o cadena vacia si no lleva uno."""
    m = _ESTILO_DE_TITULO.search(parrafo)
    return m.group(0) if m else ""


def degrada_a_cuerpo(parrafo: str, nuevo: str) -> bool:
    """Si este parrafo dejo de ser un titulo porque su texto nuevo es prosa.

    EL DEFECTO QUE CIERRA. La cirugia del 4.1 fusiono subapartados: donde
    `base.docx` tenia un titulo de nivel 4 seguido de su prosa, el markdown pasa a
    traer prosa en la posicion del titulo. `ronda6` reescribia el texto y el
    **estilo sobrevivia**, de modo que el documento salia con ocho parrafos de
    entre setenta y siete y doscientas veinte palabras en negrita, con espaciado de
    titulo y numerados como 4.1.1.1, 4.1.2.3, 4.1.4.2 y los demas. Es lo primero
    que se ve al abrir el capitulo, y la tubería lo producia sin una sola queja.

    Negarse no servia: habria dejado el texto viejo del titulo contradiciendo al
    markdown, y el cotejo informando ocho diferencias que el editor no puede
    resolver desde el markdown. De modo que el estilo sigue al contenido: el texto
    lo manda el markdown, y un parrafo cuyo texto es prosa no es un titulo.
    """
    return bool(estilo_de_titulo(parrafo)) and len(nuevo.split()) > PALABRAS_DE_TITULO


_PPR_CUERPO = (
    '<w:pPr><w:pStyle w:val="Normal"/>'
    '<w:spacing w:lineRule="auto" w:line="360" w:before="0" w:after="120"/>'
    '<w:ind w:firstLine="720"/><w:jc w:val="both"/><w:rPr/></w:pPr>'
)
"""El formato del cuerpo del documento (el `pPr` mas frecuente entre los parrafos
largos): interlineado 1,5, sangria de primera linea y justificado. Un parrafo
que baja de titulo a cuerpo recibe este y no el vacio, que es el formato por
omision de la plantilla (sencillo y sin sangria) y se notaba a simple vista."""


def a_cuerpo(parrafo: str) -> str:
    """El parrafo con su estilo de titulo retirado y el formato del cuerpo puesto."""
    if _ESTILO_DE_TITULO.search(parrafo):
        return _PPR.sub(_PPR_CUERPO, parrafo, count=1) if _PPR.search(parrafo) else parrafo
    return parrafo


def inborrable(parrafo: str, en_tabla: bool) -> str:
    """Por que este parrafo no se puede borrar, o cadena vacia si se puede.

    Borrar es destructivo de un modo que reescribir no es: el parrafo deja de
    existir y con el todo lo que colgaba de su estructura. De ahi que los vetos
    sean mas que los de la reescritura.
    """
    motivo = intocable(parrafo)
    if motivo:
        return motivo
    if _SECCION.search(parrafo):
        return "lleva el fin de seccion (orientacion y margenes del bloque anterior)"
    if _MARCADOR.search(parrafo):
        return "lleva un marcador al que apunta la tabla de contenido"
    if _NOTA.search(parrafo):
        return "llama a una nota al pie, que quedaria huerfana en footnotes.xml"
    if _COMENTARIO.search(parrafo):
        return "parte el rango de un comentario"
    if en_tabla:
        return "esta dentro de una tabla (Word exige un parrafo por celda)"
    return ""


def _dentro_de_tabla(xml: str, piezas: list[re.Match[str]]) -> list[bool]:
    """Para cada parrafo, si cae dentro de un `<w:tbl>`.

    Se cuenta la profundidad de aperturas y cierres de tabla que lo preceden; una
    profundidad mayor que cero lo pone dentro. Por profundidad y no por paridad:
    con tablas anidadas la paridad vuelve a cero al cerrar la interior y dejaria
    fuera lo que sigue dentro de la exterior.
    """
    cortes = [(m.start(), m.group(1) == "/") for m in _TABLA.finditer(xml)]
    dentro, nivel, i = [], 0, 0
    for m in piezas:
        while i < len(cortes) and cortes[i][0] < m.start():
            nivel += -1 if cortes[i][1] else 1
            i += 1
        dentro.append(nivel > 0)
    return dentro


def _campo_abierto_tras(piezas: list[re.Match[str]]) -> list[bool]:
    """Para cada parrafo, si al terminar queda un campo abierto.

    Un campo de Word puede abarcar muchos parrafos: la tabla de contenido de este
    documento es **un solo campo** que va del parrafo 70 al 137. Lo que importa
    para decidir si un alta puede ponerse detras del parrafo n no es si n lleva un
    campo, sino si el `begin` de alguno sigue sin su `end`.
    """
    salida, nivel = [], 0
    for m in piezas:
        for tipo in re.findall(r'<w:fldChar[^>]*w:fldCharType="(\w+)"', m.group(0)):
            if tipo == "begin":
                nivel += 1
            elif tipo == "end":
                nivel = max(0, nivel - 1)
        salida.append(nivel > 0)
    return salida


_CONTROL = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f]")
"""Los caracteres de control que XML 1.0 no admite ni escapados.

Tabulador, salto de linea y retorno quedan fuera a proposito: son legitimos."""


def _escapar(texto: str) -> str:
    return texto.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def caracteres_prohibidos(texto: str) -> str:
    """Los controles que harian que el documento no abriera, nombrados.

    `_escapar` los dejaba pasar -no son `&`, `<` ni `>`- y el `document.xml`
    resultante daba «not well-formed», con `sin_aplicar` en cero y el residuo
    vacio. Un NUL en el markdown no se corrige adivinando: se informa."""
    hallados = sorted({f"U+{ord(c):04X}" for c in _CONTROL.findall(texto)})
    return ", ".join(hallados)


def _con(rpr: str, marca: str) -> str:
    """El `rPr` con la marca de enfasis anadida, si no la traia ya.

    Un titulo entero en negrita con una palabra en `**negrita**` no lleva dos
    `<w:b/>`: Word lo tolera, pero un `rPr` con la etiqueta repetida es lo que
    luego nadie entiende al abrir el XML."""
    if marca in rpr:
        return rpr
    return rpr.replace("</w:rPr>", marca + "</w:rPr>") if rpr else f"<w:rPr>{marca}</w:rPr>"


def _runs_del_markdown(texto: str, base: str) -> str:
    """El texto del markdown como runs, traduciendo `**negrita**` y `*cursiva*`.

    Sin esto los asteriscos entran crudos en el `.docx` y el jurado los lee. Un
    asterisco sin pareja se queda como esta: es mas probable que sea prosa -una
    llamada, un producto- que un enfasis a medio escribir.
    """
    piezas, cursor = [], 0
    for m in _ENFASIS.finditer(texto):
        if m.start() > cursor:
            piezas.append((texto[cursor : m.start()], ""))
        negrita, cursiva = m.group(1), m.group(2)
        piezas.append((negrita, "<w:b/>") if negrita is not None else (cursiva, "<w:i/>"))
        cursor = m.end()
    if cursor < len(texto):
        piezas.append((texto[cursor:], ""))

    salida = []
    for trozo, marca in piezas:
        if not trozo:
            continue
        propio = _con(base, marca) if marca else base
        salida.append(
            f"<w:r>{propio}<w:t xml:space=\"preserve\">{_escapar(trozo)}</w:t></w:r>"
        )
    return "".join(salida)


def _rprs_con_texto(parrafo: str) -> list[str]:
    salida = []
    for run in _RUN.findall(parrafo):
        if _TEXTO.search(run):
            m = _RPR.search(run)
            salida.append(m.group(0) if m else "")
    return salida


def formatos_distintos(parrafo: str) -> int:
    """Cuantos formatos de caracter distintos llevan los runs con texto."""
    return len(set(_rprs_con_texto(parrafo)))


_CURSIVA_PREDOMINANTE = re.compile(r'<w:i(?: w:val="(?:true|1|on)")?/>')
_RPR_CUERPO = (
    '<w:rPr><w:rFonts w:cs="Arial" w:ascii="Arial" w:hAnsi="Arial"/>'
    '<w:b w:val="false"/><w:i w:val="false"/><w:sz w:val="22"/></w:rPr>'
)
"""El formato de caracter del cuerpo (el mas frecuente en los parrafos largos):
Arial 11, redonda. Un parrafo nuevo largo lo recibe en vez de heredar el de su
vecino, que puede ser la nota de fuente de una figura (cursiva, 10 puntos) o un
titulo (negrita)."""


def formato_predominante(parrafo: str) -> str:
    """El `rPr` que gobierna el parrafo: el que mas runs de texto comparten.

    No se le quita el enfasis. Quitarlo -lo que hacia la primera version de
    esto- des-negritaba cualquier titulo al corregirle una errata, porque en un
    titulo la negrita **es** el formato del parrafo y no un enfasis dentro de el.
    Con empate gana el primero, que es el que abre el parrafo y por tanto el que
    marca el tono.
    """
    rprs = _rprs_con_texto(parrafo)
    return max(rprs, key=lambda r: (rprs.count(r), -rprs.index(r))) if rprs else ""


def marcas_dudosas(texto: str) -> str:
    """Por que el enfasis de este texto no se puede traducir, o cadena vacia.

    `**negrita**` y `*cursiva*` son todo lo que el markdown de este informe sabe
    decir, y ahi se queda. Las dos formas que no sabe decir no se adivinan:

    - `***asi***`, que querria negrita y cursiva a la vez. La expresion de
      enfasis lo casa como negrita de `*asi` y deja el asterisco de cierre
      suelto, de modo que el jurado lee `*asi*` en el documento. Y no lo ve
      nadie: el cotejo compara el markdown ya desmarcado contra el documento, y
      los dos dicen lo mismo.
    - un `*` dentro de un par, que seria enfasis anidado.
    """
    if "***" in texto:
        return "«***» pediria negrita y cursiva a la vez, que no se sabe traducir"
    for m in _ENFASIS.finditer(texto):
        dentro = m.group(1) if m.group(1) is not None else m.group(2)
        if "*" in dentro:
            return "enfasis anidado"
    # Un asterisco suelto se admite -es mas probable que sea prosa, una llamada o
    # un producto- pero no junto a un enfasis: ahi se empareja con la marca real,
    # la cursiva cae sobre el tramo equivocado y el asterisco sobrante llega al
    # jurado. Y no lo ve nadie, porque `sin_marcas` se equivoca igual y el cotejo
    # compara los dos lados ya desmarcados.
    if _ENFASIS.search(texto) and sin_marcas(texto).count("*"):
        return "un asterisco sin pareja junto a un enfasis (se emparejaria con el)"
    return ""


def _encendido(etiqueta: str) -> bool:
    """Si `<w:b/>` o `<w:i/>` enciende el adorno o lo apaga.

    `<w:b/>` sin `w:val` enciende; `w:val="0"`, `"false"` y `"off"` apagan. La
    base de este documento trae 290 etiquetas de negrita apagada y 217 de cursiva
    apagada, de modo que tratarlas como el adorno encendido confundia «en negrita»
    con «negrita explicitamente quitada»."""
    m = re.search(r'w:val="([^"]*)"', etiqueta)
    return m.group(1) not in ("0", "false", "off") if m else True


def _descomponer(rpr: str) -> tuple[str, frozenset[str]]:
    """El `rPr` separado en lo que el markdown no sabe decir y lo que si.

    Lo primero es el formato de fondo -tipografia, cuerpo, subindice-, y lo
    segundo la negrita y la cursiva. La separacion importa porque solo lo segundo
    se puede declarar en el markdown, y porque comparar los `rPr` como cadenas
    daria por perdido un formato que solo cambio de orden de atributos.
    """
    adornos = frozenset(
        m.group(1) for m in re.finditer(r"<w:(b|i)(?:\s[^>]*)?/>", rpr) if _encendido(m.group(0))
    )
    fondo = re.sub(r"<w:(b|i)(?:\s[^>]*)?/>", "", rpr)
    if fondo in ("<w:rPr></w:rPr>", "<w:rPr/>"):
        # Un `rPr` que solo llevaba la cursiva no es un fondo distinto de no
        # llevar `rPr`: es el mismo fondo con un adorno. Sin esta normalizacion,
        # un parrafo en redonda con una cita en cursiva parecia tener dos fondos
        # y el veto se levantaba aunque el markdown declarase la cursiva.
        fondo = ""
    return fondo, adornos


def aplana_formato(parrafo: str, nuevo: str) -> bool:
    """Si reescribir este parrafo con este texto perderia formato en silencio.

    Dos preguntas, y en este orden. La primera: si los runs con texto no comparten
    el mismo formato de fondo, el markdown no puede expresar la diferencia -no
    tiene manera de decir «esto en otra tipografia», «esto en subindice»- y
    reescribir lo perderia. La segunda: si lo comparten, lo unico que los
    distingue es la negrita y la cursiva, y entonces basta comprobar que el
    markdown declare las que hay.

    No basta preguntar si el markdown trae **alguna** marca, que es lo que hacia
    la primera version: un parrafo con un subindice, una cursiva y un `**` puesto
    en otro sitio levantaba el veto entero y perdia los otros dos sin residuo.
    """
    partes = [_descomponer(r) for r in _rprs_con_texto(parrafo)]
    if len({fondo for fondo, _ in partes}) > 1:
        return True
    todos = [adornos for _, adornos in partes]
    # Solo los adornos que **distinguen** unos runs de otros hay que declarar: el
    # que llevan todos es el formato del parrafo y lo conserva `formato_predominante`.
    # De un titulo entero en negrita no se exige que el markdown diga `**`.
    comunes = frozenset.intersection(*todos) if todos else frozenset()
    distintivos = {a for adornos in todos for a in adornos} - comunes
    declarados = {"b" if m.group(1) is not None else "i" for m in _ENFASIS.finditer(nuevo)}
    return not distintivos <= declarados


def reemplazar_texto(parrafo: str, nuevo: str) -> str:
    """El parrafo con su texto cambiado y su formato intacto.

    Se conserva el `pPr`, se emiten los runs que el markdown declara y se
    eliminan los runs de texto viejos. Los runs sin texto se quedan: llevan
    saltos, tabulaciones o marcadores.
    """
    runs = _RUN.findall(parrafo)
    if not any(_TEXTO.search(r) for r in runs):
        return parrafo
    base = formato_predominante(parrafo)
    if len(nuevo.split()) > PALABRAS_DE_TITULO and (
        _CURSIVA_PREDOMINANTE.search(base) or _ESTILO_DE_TITULO.search(parrafo)
    ):
        # El alineador puede emparejar un parrafo largo del markdown con una nota
        # de fuente en cursiva o con un titulo: el texto nuevo saldria entero en
        # cursiva y a diez puntos, o en la fuente del titulo (Carlito, negrita).
        # Un parrafo largo es cuerpo, salvo que el markdown lo declare.
        base = _RPR_CUERPO
        parrafo = _PPR.sub(_PPR_CUERPO, parrafo, count=1) if _PPR.search(parrafo) else parrafo
    nuevos = _runs_del_markdown(nuevo, base)

    salida, hecho = [], False
    resto = parrafo
    for run in runs:
        antes, _, resto = resto.partition(run)
        salida.append(antes)
        if not _TEXTO.search(run):
            salida.append(run)
        elif not hecho:
            salida.append(nuevos)
            hecho = True
    salida.append(resto)
    return "".join(salida)


def parrafo_nuevo(vecino: str, texto: str) -> str:
    """Un parrafo con el texto dado y el formato de su vecino.

    El `pPr` del vecino decide el estilo -cuerpo, vineta, numeracion- y es la
    unica evidencia disponible: el parrafo de al lado dentro del mismo bloque
    reescrito. Se le quita el `sectPr`, que no se hereda nunca: duplicarlo
    partiria el documento en dos secciones donde habia una.
    """
    m = _PPR.search(vecino)
    ppr = _SECTPR.sub("", m.group(0)) if m else ""
    if ppr and not _PPR.search(ppr):  # el sectPr era todo el pPr
        ppr = ""
    base = formato_predominante(vecino)
    if len(texto.split()) > PALABRAS_DE_TITULO:
        # El vecino puede ser un titulo, y entonces heredar su `pPr` convertiria el
        # parrafo nuevo en un titulo de cien palabras: el mismo defecto que
        # `degrada_a_cuerpo` cierra, por la puerta del alta en vez de la reescritura.
        ppr = a_cuerpo(ppr) or _PPR_CUERPO
        # Y el formato de caracter del vecino tampoco se hereda si lleva enfasis:
        # un parrafo nuevo detras de la nota de fuente de una figura (en cursiva)
        # salia entero en cursiva, y detras de un titulo, en negrita. El cuerpo va
        # en redonda; el enfasis dentro de el lo declara el markdown.
        base = _RPR_CUERPO
    return "<w:p>" + ppr + _runs_del_markdown(texto, base) + "</w:p>"


def _plan(
    actuales: list[str], deseados: list[str]
) -> tuple[dict[int, str], set[int], dict[int, list[str]]]:
    """Que parrafo se reescribe, cual se borra y que altas van detras de cual.

    Un `replace` de distinta longitud se descompone: los primeros parrafos se
    emparejan uno a uno, y el excedente es un borrado o un alta segun de que lado
    sobre. Con el excedente del lado del markdown, la primera version emparejaba
    por posicion y dejaba el resto sin aplicar, lo que **sobrescribia el ultimo
    parrafo del bloque con el texto del penultimo** y perdia uno de verdad: la
    compuerta ejecutable del 4.1.9 desaparecio asi del documento construido. Las
    altas van ahora detras del ultimo parrafo emparejado del bloque, que es donde
    el markdown las pone.
    """
    reescrituras: dict[int, str] = {}
    borrados: set[int] = set()
    altas: dict[int, list[str]] = {}
    cotejo = difflib.SequenceMatcher(None, actuales, deseados, autojunk=False)
    for etiqueta, i1, i2, j1, j2 in cotejo.get_opcodes():
        if etiqueta == "equal":
            continue
        comunes = min(i2 - i1, j2 - j1)
        for k in range(comunes):
            reescrituras[i1 + k] = deseados[j1 + k]
        borrados.update(range(i1 + comunes, i2))
        sobran = [deseados[k] for k in range(j1 + comunes, j2) if deseados[k].strip()]
        if sobran:
            # Detras del ultimo parrafo del bloque: el emparejado si lo hay, y si
            # no, el parrafo anterior al bloque (-1 si el bloque abre el cuerpo).
            altas.setdefault(i1 + comunes - 1, []).extend(sobran)
    return reescrituras, borrados, altas


def aplicar(xml: str, parrafos_md: list[str]) -> tuple[str, dict]:
    """El XML con el texto del markdown aplicado, y el recuento de lo hecho."""
    piezas = list(_PARRAFO.finditer(xml))
    en_tabla = _dentro_de_tabla(xml, piezas)
    campo_abierto_tras = _campo_abierto_tras(piezas)
    actuales = [texto_de(m.group(0)) for m in piezas]
    deseados = [_normalizar(p) for p in parrafos_md]

    reescrituras, borrados, altas = _plan(actuales, deseados)
    cuenta = {
        "iguales": len(actuales) - len(reescrituras) - len(borrados),
        "cambiados": 0,
        "borrados": 0,
        "anadidos": 0,
        "degradados": 0,
        "saltados": 0,
        "sin_aplicar": 0,
    }
    residuo: list[str] = []

    def poner_altas(n: int, vecino: str) -> None:
        for texto in altas.pop(n, []):
            if not vecino:
                cuenta["sin_aplicar"] += 1
                residuo.append(f"alta sin vecino del que heredar estilo: {texto[:90]}")
                continue
            if prohibidos := caracteres_prohibidos(texto):
                cuenta["sin_aplicar"] += 1
                residuo.append(
                    f"alta con caracteres que XML no admite ({prohibidos}): {texto[:90]}"
                )
                continue
            if n >= 0 and campo_abierto_tras[n]:
                # Entre el `begin` y el `end` de un campo. El indice del documento
                # real es un campo solo que va del parrafo 70 al 137: un parrafo
                # colado ahi dentro lo descarta Word al refrescar el campo, y el
                # editor no sabria por que su correccion no aparece.
                cuenta["sin_aplicar"] += 1
                residuo.append(f"alta dentro de un campo (indice o referencia): {texto[:90]}")
                continue
            salida.append(parrafo_nuevo(vecino, texto))
            cuenta["anadidos"] += 1

    salida, pendientes = [], 0
    if piezas:
        # El preambulo del XML va PRIMERO. Emitir aqui un alta de clave -1, antes
        # de el, dejaba el parrafo delante de `<?xml?>` y de `<w:document>`: el
        # fichero no abria, y ronda6 informaba exito y devolvia 0.
        salida.append(xml[: piezas[0].start()])
        pendientes = piezas[0].start()
    poner_altas(-1, piezas[0].group(0) if piezas else "")
    for n, m in enumerate(piezas):
        salida.append(xml[pendientes : m.start()])
        pendientes = m.end()
        parrafo = m.group(0)
        if n in borrados:
            motivo = inborrable(parrafo, en_tabla[n])
            if motivo:
                cuenta["saltados"] += 1
                residuo.append(f"no se borra porque {motivo}: {actuales[n][:90]}")
            else:
                cuenta["borrados"] += 1
                poner_altas(n, parrafo)
                continue  # el parrafo entero sale del XML
        elif n in reescrituras:
            motivo = intocable(parrafo)
            deseado = reescrituras[n]
            dudoso = marcas_dudosas(deseado) or (
                f"lleva caracteres que XML no admite ({prohibidos})"
                if (prohibidos := caracteres_prohibidos(deseado))
                else ""
            )
            if motivo:
                cuenta["saltados"] += 1
            elif dudoso:
                cuenta["sin_aplicar"] += 1
                residuo.append(f"{dudoso}: {deseado[:90]}")
            elif aplana_formato(parrafo, deseado):
                cuenta["sin_aplicar"] += 1
                residuo.append(
                    f"formato mixto que el markdown no declara: {deseado[:90]}"
                )
            else:
                degradar = degrada_a_cuerpo(parrafo, deseado)
                candidato = reemplazar_texto(parrafo, deseado)
                # Que el reemplazo haya devuelto el texto pedido no se da por
                # supuesto: un parrafo cuyos runs no admiten reescritura volveria
                # igual, y contarlo como corregido mentiria en el recuento.
                if texto_de(candidato) == sin_marcas(deseado):
                    if degradar:
                        candidato = a_cuerpo(candidato)
                        cuenta["degradados"] += 1
                        residuo.append(
                            f"era un titulo y su texto nuevo es prosa, pasa a cuerpo: "
                            f"{deseado[:70]}"
                        )
                    parrafo = candidato
                    cuenta["cambiados"] += 1
                else:
                    cuenta["sin_aplicar"] += 1
                    residuo.append(f"la reescritura no cuajo: {deseado[:90]}")
        salida.append(parrafo)
        poner_altas(n, parrafo)
    salida.append(xml[pendientes:])
    for sobrantes in altas.values():  # vecino intocable o bloque sin ancla
        cuenta["sin_aplicar"] += len(sobrantes)
        residuo.extend(f"alta sin sitio donde ponerse: {t[:90]}" for t in sobrantes)
    cuenta["residuo"] = residuo
    return "".join(salida), cuenta


def sin_marcas(texto: str) -> str:
    """El texto sin las marcas de enfasis, que es lo que queda en el `<w:t>`.

    El cotejo la necesita tambien: comparar el markdown con `**` crudo contra el
    documento, donde esas marcas ya son `<w:b/>`, daba cuatro diferencias falsas."""
    return _ENFASIS.sub(lambda m: m.group(1) if m.group(1) is not None else m.group(2), texto)


def main(argv: list[str] | None = None) -> int:
    argv = argv if argv is not None else sys.argv[1:]
    if len(argv) != 2:
        print("uso: ronda6.py <document.xml> <informe.md>", file=sys.stderr)
        return 2
    ruta_xml, ruta_md = Path(argv[0]), Path(argv[1])
    if not ruta_md.exists():
        print(f"sin {ruta_md}: no hay correcciones que aplicar")
        return 0

    xml = ruta_xml.read_text(encoding="utf8")
    parrafos_md = ruta_md.read_text(encoding="utf8").split("\n\n")

    ruta_sello = ruta_del_sello(ruta_md)
    if not ruta_sello.exists():
        print(
            f"sin {ruta_sello.name}: no se sabe de que documento salio {ruta_md.name},\n"
            "y aplicarlo sobre otro lo destruiria. Sellelo con:\n"
            f"  extraer.py {ruta_xml} escribir {ruta_md}",
            file=sys.stderr,
        )
        return 1
    sellado = ruta_sello.read_text(encoding="utf8").split()
    if not sellado:
        print(
            f"{ruta_sello.name} esta vacio: no dice de que documento salio {ruta_md.name}.\n"
            f"Vuelva a sellarlo con:  extraer.py {ruta_xml} escribir {ruta_md}",
            file=sys.stderr,
        )
        return 1
    esperado = sellado[0]
    presente = sello_de([texto_de(m.group(0)) for m in _PARRAFO.finditer(xml)])
    if presente != esperado:
        print(
            f"{ruta_md.name} no salio de este documento.\n"
            f"  sello del markdown: {esperado}\n"
            f"  sello del documento: {presente}\n"
            "Aplicarlo lo destruiria en silencio. Si un guion de ronda cambio lo que\n"
            "escribe, lleve las correcciones a la base nueva y vuelva a sellar con:\n"
            f"  extraer.py {ruta_xml} resellar {ruta_md}",
            file=sys.stderr,
        )
        return 1

    nuevo, cuenta = aplicar(xml, parrafos_md)
    ruta_xml.write_text(nuevo, encoding="utf8")
    print(
        f"ronda6: {cuenta['cambiados']} corregidos, {cuenta['borrados']} borrados, "
        f"{cuenta['anadidos']} anadidos, {cuenta['degradados']} degradados a cuerpo, "
        f"{cuenta['iguales']} iguales, {cuenta['saltados']} intocables, "
        f"{cuenta['sin_aplicar']} sin aplicar"
    )
    for linea in cuenta["residuo"][:12]:
        print(f"  - {linea}")
    if len(cuenta["residuo"]) > 12:
        print(f"  ... y {len(cuenta['residuo']) - 12} mas")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
