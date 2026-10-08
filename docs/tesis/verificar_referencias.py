"""Compuerta sobre la bibliografia del informe, del mismo tipo que la del contrato.

El revisor de autoria lo dijo en la ronda 6 y la frase se quedo:

    «Usted construyo una compuerta que verifica localizadores contra el documento
    y su propia bibliografia no la pasa.»

Tenia razon dos veces. La lista tenia dos secuencias alfabeticas, una cita
apuntaba a una entrada que no existia, tres entradas no las invocaba ninguna cita
y dos entradas estaban mal copiadas, una de ellas al punto de atribuir un trabajo
arbitrado a autores que no son los suyos. En una tesis cuya tesis es que una cita
bien formada pero falsa invalida el proceso que la produjo, eso no era una erratas
de aparato formal: era el mismo modo de fallo, en el documento que lo denuncia.

Lo que esto verifica sobre el informe construido:

1. toda cita del cuerpo tiene entrada en la lista;
2. toda entrada de la lista la invoca al menos una cita del cuerpo;
3. la lista esta en una sola secuencia alfabetica;
4. las letras de desambiguacion de un mismo autor y ano son consecutivas y
   empiezan en «a», que es lo que hace que `2026e` sea detectable;
5. ninguna entrada arrastra un marcador de pendiente -«[DOI por confirmar]» fue
   lo que dejo pasar la cita mal copiada-.

No verifica que la fuente diga lo que la cita le atribuye. Eso lo hace una persona
leyendo la fuente, y es lo que hubo que hacer con las cinco citas de literatura
anadidas en las rondas 4 y 6.

Uso:  python docs/tesis/verificar_referencias.py docs/tesis/informe.md
"""

from __future__ import annotations

import re
import sys
import unicodedata
from pathlib import Path

# Autores corporativos: su «apellido» es el nombre entero, de modo que la cita
# «(Monte Carlo Data, 2025)» no se puede buscar por la primera palabra.
CORPORATIVOS = (
    "Databricks Labs",
    "Databricks",
    "Data Contract CLI",
    "Monte Carlo Data",
    "Open Data Contract Standard",
    "Congreso de la República de Colombia",
    "DAMA International",
    "Departamento Administrativo Nacional de Estadística",
    "Soda",
    "SDMX Technical Working Group",
    "DDI Alliance",
)

PENDIENTES = ("por confirmar", "[PENDIENTE", "TBD", "pendiente]")


def plano(s: str) -> str:
    """Sin tildes y en minusculas, para ordenar como ordena una bibliografia."""
    return "".join(
        c for c in unicodedata.normalize("NFD", s.lower()) if unicodedata.category(c) != "Mn"
    ).replace(" ", "")


def partir(texto: str) -> tuple[str, list[str]]:
    """El cuerpo y las entradas de la lista de referencias."""
    inicio = texto.index("\nREFERENCIAS\n")
    fin = texto.index("\nANEXOS\n", inicio)
    entradas = [
        linea.strip()
        for linea in texto[inicio:fin].split("\n")
        if linea.strip() and linea.strip() != "REFERENCIAS"
    ]
    return texto[:inicio], entradas


def clave(entrada: str) -> tuple[str, str]:
    """El autor y el ano con que una entrada se cita en el cuerpo."""
    for nombre in CORPORATIVOS:
        if entrada.startswith(nombre):
            anio = re.search(r"\((\d{4}[a-z]?)", entrada)
            return nombre, (anio.group(1) if anio else "?")
    # Sin exigir el parentesis de cierre: hay entradas con fecha completa,
    # «(2023, 4 de octubre)», y exigirlo las dejaba sin clave y por tanto sin
    # verificar, que es el modo de fallo que esta compuerta viene a cerrar.
    m = re.match(r"^(.+?)\s*\((\d{4}[a-z]?)[),]", entrada)
    if not m:
        return "?", "?"
    autores = m.group(1)
    primero = autores.split(",")[0].strip()
    return primero, m.group(2)


def autores_planos(entrada: str) -> str:
    """La cadena de autores entera, sin puntuacion ni tildes, para ordenar."""
    m = re.match(r"^(.+?)\s*\((\d{4}[a-z]?)[),]", entrada)
    autores = m.group(1) if m else clave(entrada)[0]
    return plano(re.sub(r"[^\w ]", "", autores))


def citas(cuerpo: str) -> set[tuple[str, str]]:
    """Las citas del cuerpo, en parentesis o narrativas."""
    halladas: set[tuple[str, str]] = set()
    # (Autor, 2026a) · (Autor y Otro, 2021) · (Autor et al., 2015) · (A, 2020; B, 2015)
    for bloque in re.findall(r"\(([^()]{0,220}?\d{4}[a-z]?)\)", cuerpo):
        for trozo in bloque.split(";"):
            m = re.search(r"([^,;(]+?),\s*(\d{4}[a-z]?)\s*$", trozo.strip())
            if m:
                halladas.add((limpiar(m.group(1)), m.group(2)))
    # Autor et al. (2015) · Autor y Otro (2021) · Autor (2023). El tramo capturado
    # arrastra las palabras que vienen antes cuando la frase empieza en mayuscula
    # -«El metodo de Fellegi y Holt (1976)»-, de modo que se prueban todos sus
    # sufijos y no solo el tramo entero: la alternativa era dejar sin verificar
    # justo las citas narrativas, que son las de la literatura.
    for autor, anio in re.findall(r"([A-ZÁÉÍÓÚÑ][\w'’.\- ]{1,60}?)\s*\((\d{4}[a-z]?)\)", cuerpo):
        palabras = limpiar(autor).split()
        for i in range(len(palabras)):
            halladas.add((" ".join(palabras[i:]), anio))
    return halladas


def limpiar(autor: str) -> str:
    autor = autor.strip().rstrip(".").strip()
    autor = re.sub(r"\s+et al\.?$", "", autor)
    autor = re.sub(r"\s+(y|&|and)\s+.*$", "", autor)
    return autor.strip()


def verificar(ruta: Path) -> list[str]:
    texto = ruta.read_text(encoding="utf8")
    cuerpo, entradas = partir(texto)
    fallos: list[str] = []

    claves = {}
    for e in entradas:
        a, anio = clave(e)
        claves.setdefault((a, anio), []).append(e)

    # 1 · toda cita tiene entrada
    invocadas = citas(cuerpo)
    conocidas = set(claves)
    apellidos = {a for a, _ in conocidas}
    for autor, anio in sorted(invocadas):
        if (autor, anio) in conocidas:
            continue
        if autor not in apellidos:
            continue  # no es una cita: es un ano entre parentesis en prosa
        fallos.append(f"cita sin entrada en la lista: ({autor}, {anio})")

    # 2 · toda entrada se cita
    for (autor, anio), cuales in sorted(claves.items()):
        if (autor, anio) not in invocadas:
            fallos.append(f"entrada no citada por el cuerpo: {autor} ({anio}) · {cuales[0][:60]}")

    # 3 · una sola secuencia alfabetica, por la cadena de autores entera y no
    # solo por el primero: dos trabajos del mismo primer autor se ordenan por el
    # segundo (Abedjan, Chu… antes que Abedjan, Golab…), como manda APA.
    orden = [autores_planos(e) + clave(e)[1] for e in entradas]
    for anterior, siguiente, entrada in zip(orden, orden[1:], entradas[1:]):
        if siguiente < anterior:
            fallos.append(f"lista fuera de orden alfabetico en: {entrada[:60]}")

    # 4 · las letras de un mismo autor y ano, consecutivas desde la «a»
    series: dict[tuple[str, str], list[str]] = {}
    for autor, anio in conocidas:
        if anio[-1].isalpha():
            series.setdefault((autor, anio[:4]), []).append(anio[-1])
    for (autor, anio), letras in sorted(series.items()):
        esperado = [chr(ord("a") + i) for i in range(len(letras))]
        if sorted(letras) != esperado:
            fallos.append(f"letras no consecutivas para {autor} ({anio}): {sorted(letras)}")

    # 5 · ningun marcador de pendiente en la lista
    for e in entradas:
        for marca in PENDIENTES:
            if marca in e:
                fallos.append(f"entrada con pendiente sin cerrar: {e[:70]}")

    print(f"{len(entradas)} entradas · {len(invocadas & conocidas)} citas resueltas")
    return fallos


if __name__ == "__main__":
    ruta = Path(sys.argv[1] if len(sys.argv) > 1 else "docs/tesis/informe.md")
    problemas = verificar(ruta)
    for p in problemas:
        print("  ·", p)
    sys.exit(1 if problemas else 0)
