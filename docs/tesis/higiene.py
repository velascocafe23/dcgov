#!/usr/bin/env python3
"""Compuerta de higiene sobre el documento construido.

    python docs/tesis/higiene.py salida/word/document.xml

El trabajo aplica compuertas a la bibliografía, a la tabla de contenido, a las
figuras y a las reglas del contrato. No se aplicaba ninguna a su propio texto, y
el documento entregado como V1.4 llevaba cinco `[Completar]` en la portada, un
`[PENDIENTE]` donde va la contribución, un párrafo entero entre corchetes y la
palabra «sesión 13» —vocabulario de la bitácora interna— en mitad del apartado
de métricas.

Un jurado no necesita leer más que eso para formarse una opinión sobre el
acabado, y esa opinión contamina todo lo que lea después. Esta compuerta hace
fallar la construcción en vez de dejar que el defecto llegue a la entrega.

Lo que NO comprueba, y conviene decirlo: la lectura en voz alta. Los párrafos
que se dicen dos veces a sí mismos, el conteo que anuncia seis y enumera cinco,
el punto en mitad de una oración: eso lo encuentra una persona leyendo, y
ninguna compuerta automática lo va a encontrar por ella.
"""

from __future__ import annotations

import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"

MARCAS = (
    (r"\[Completar\]", "un campo de la plantilla sin rellenar"),
    (r"\[PENDIENTE", "un marcador de pendiente en el texto"),
    (r"\[DECIDIR", "una decisión sin tomar"),
    (r"\bLorem ipsum\b", "texto de relleno"),
    (r"\bsesi[oó]n \d+\b", "vocabulario de la bitácora interna del proyecto"),
    (r"\bronda \d+\b", "vocabulario de la bitácora interna del proyecto"),
    # Un punto seguido de coma es un residuo de dos fragmentos pegados, salvo
    # tras una abreviatura. `et al.,` y `p. ej.,` son correctos y abundan en una
    # bibliografía; exigir cuatro letras antes del punto los deja fuera sin
    # tener que enumerarlos.
    (r"[a-záéíóúñ]{4,}\.,", "un punto en mitad de una oración: dos fragmentos pegados"),
    # La raya como paréntesis. Ciento dieciséis había en la V1.5, y es el tic de
    # redacción que delata un texto escrito con asistencia automática: nadie
    # escribe a mano «la medida (el corpus con huella) permite», con raya, ciento
    # dieciséis veces en treinta y cuatro mil palabras. Lo que el aposito pide es
    # un paréntesis o un par de comas, que es lo que APA espera y lo que un lector
    # no nota.
    #
    # La semirraya NO se persigue, y la diferencia importa: `Bronze–Silver`,
    # `Kolmogorov–Smirnov` y los rangos de página de la bibliografía la llevan, y
    # APA la exige ahí. Quitarla de todas partes habría roto cincuenta entradas.
    ("—", "una raya usada como paréntesis: el aposito va entre paréntesis o entre comas"),
    ("―", "una barra horizontal usada como raya"),
    (r"(?<=\w) - (?=\w)", "un guion con espacios usado como raya"),
    (r"--", "dos guiones usados como raya"),
)

MARCAS_SENSIBLES = (
    # En mayúsculas y con distinción: `TODO` es una nota de trabajo y `todo` es
    # la palabra más común del castellano.
    (r"\bTODO\b", "una nota de trabajo"),
    (r"\bFIXME\b", "una nota de trabajo"),
    (r"\bXXX\b", "una nota de trabajo"),
)

# Un párrafo que abre corchete y lo cierra al final es un comentario de autor que
# se quedó dentro. Uno que cita `[12]` no lo es.
_PARRAFO_ENTRE_CORCHETES = re.compile(r"^\[.{40,}\]$", re.S)


def parrafos(ruta: Path) -> list[str]:
    raiz = ET.parse(str(ruta)).getroot()
    salida = []
    for p in raiz.iter(f"{W}p"):
        texto = "".join(t.text or "" for t in p.iter(f"{W}t"))
        salida.append(" ".join(texto.split()))
    return salida


def es_encabezado(parrafo_xml) -> bool:
    estilo = parrafo_xml.find(f"{W}pPr/{W}pStyle")
    return estilo is not None and "eading" in (estilo.get(f"{W}val") or "")


def encabezados_vacios(ruta: Path) -> list[str]:
    """Un apartado con título y sin una línea debajo.

    Es como llegó el apartado 6 del anexo A: «Parámetros fijados antes de medir»
    y nada. El lector no puede distinguir un apartado vacío de uno que se perdió
    al construir, y aquí se perdió al construir.
    """
    raiz = ET.parse(str(ruta)).getroot()
    bloques = list(raiz.iter(f"{W}p"))
    salida = []
    for i, p in enumerate(bloques):
        if not es_encabezado(p):
            continue
        titulo = " ".join("".join(t.text or "" for t in p.iter(f"{W}t")).split())
        if not titulo:
            continue
        siguiente = next(
            (
                " ".join("".join(t.text or "" for t in q.iter(f"{W}t")).split())
                for q in bloques[i + 1 :]
                if " ".join("".join(t.text or "" for t in q.iter(f"{W}t")).split())
            ),
            "",
        )
        hay_tabla_despues = any(bloques[i + 1 : i + 2])
        if not siguiente and not hay_tabla_despues:
            salida.append(titulo)
    return salida


def revisar(ruta: str | Path) -> list[str]:
    ruta = Path(ruta)
    textos = parrafos(ruta)
    defectos = []
    for numero, texto in enumerate(textos, 1):
        for patron, motivo, banderas in [(p, m, re.IGNORECASE) for p, m in MARCAS] + [
            (p, m, 0) for p, m in MARCAS_SENSIBLES
        ]:
            encontrado = re.search(patron, texto, banderas)
            if encontrado:
                contexto = texto[max(0, encontrado.start() - 40) : encontrado.end() + 40]
                defectos.append(f"párrafo {numero}: {motivo} — «…{contexto}…»")
        if _PARRAFO_ENTRE_CORCHETES.match(texto):
            defectos.append(f"párrafo {numero}: el párrafo entero está entre corchetes — «{texto[:80]}…»")
    return defectos


def main(argv: list[str] | None = None) -> int:
    argv = argv if argv is not None else sys.argv[1:]
    if not argv:
        print("uso: higiene.py <document.xml>", file=sys.stderr)
        return 2
    ruta = Path(argv[0])
    defectos = revisar(ruta)
    vacios = encabezados_vacios(ruta)
    for d in defectos:
        print(f"  {d}")
    for v in vacios:
        print(f"  apartado sin contenido: «{v}»")
    total = len(defectos) + len(vacios)
    if total:
        print(f"\nhigiene del documento: {total} defectos. La construcción no termina así.")
        return 1
    print(f"higiene del documento: limpio ({len(parrafos(ruta))} párrafos revisados)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
