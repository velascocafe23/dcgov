"""Lectura de la documentacion instrumental versionada en `docs/fuentes/`.

El DDI es la unica fuente de semantica de EEVV: el `.sav` no trae etiquetas de
valor. Este modulo expone lo minimo que el arnes necesita de el, el esquema
declarado de un fichero y sus categorias, sin depender de los microdatos. Eso
permite verificar en CI, sin descargar nada, que toda instancia de la taxonomia
nombra campos que existen en la fuente.
"""

from __future__ import annotations

import xml.etree.ElementTree as ET
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class VariableDDI:
    id: str
    nombre: str
    etiqueta: str
    categorias: tuple[tuple[str, str], ...]


def variables_ddi(path: str | Path, fichero: str) -> list[VariableDDI]:
    """Variables que el DDI asigna a un fichero, en el orden del documento.

    Los nombres se devuelven en minuscula porque asi vienen en el `.sav`; el
    DDI los escribe en mayuscula.
    """
    raiz = ET.parse(str(path)).getroot()
    ns = raiz.tag.split("}")[0] + "}" if raiz.tag.startswith("{") else ""
    salida = []
    for var in raiz.iter(f"{ns}var"):
        if var.get("files") != fichero:
            continue
        etiqueta = (var.findtext(f"{ns}labl") or "").strip()
        categorias = tuple(
            ((c.findtext(f"{ns}catValu") or "").strip(), (c.findtext(f"{ns}labl") or "").strip())
            for c in var.findall(f"{ns}catgry")
        )
        salida.append(VariableDDI(var.get("ID", ""), var.get("name", "").lower(), etiqueta, categorias))
    return salida


def esquema_declarado(path: str | Path, fichero: str) -> set[str]:
    return {v.nombre for v in variables_ddi(path, fichero)}


MAX_CATEGORIAS = 40
"""Por encima de este numero se listan las primeras y se declara el resto.

Solo afecta a variables con catalogos largos y sin etiquetas utiles
(`codmunre`, 581 codigos; `otro_sit`, 540 textos libres). Sin tope, el texto
supera con holgura lo que admite una llamada al modelo.
"""

_CAMPOS_TEXTO = (
    ("labl", "Etiqueta"),
    ("qstn", "Pregunta"),
    ("universe", "Universo"),
    ("respUnit", "Informante"),
)


def ddi_como_texto(path: str | Path, fichero: str, max_categorias: int = MAX_CATEGORIAS) -> str:
    """Presentacion canonica del DDI para un modelo de lenguaje.

    La usan L4 (superficie de autoria de dcgov) y L5 (ablacion). Deben recibir
    exactamente el mismo texto: si no, la diferencia entre ambas se podria
    atribuir a como se presento el documento y no al proceso de dcgov.

    Incluye, por variable: nombre, identificador, etiqueta, pregunta,
    universo, informante, rango valido si el DDI lo declara y categorias.
    Excluye la nota de reserva estadistica, identica en todas las variables.
    """
    raiz = ET.parse(str(path)).getroot()
    ns = raiz.tag.split("}")[0] + "}" if raiz.tag.startswith("{") else ""
    limpio = lambda nodo: " ".join("".join(nodo.itertext()).split()) if nodo is not None else ""  # noqa: E731
    bloques = []
    for var in raiz.iter(f"{ns}var"):
        if var.get("files") != fichero:
            continue
        lineas = [f"## {var.get('name', '').lower()} ({var.get('ID', '')})"]
        for etiqueta_xml, nombre in _CAMPOS_TEXTO:
            texto = limpio(var.find(f"{ns}{etiqueta_xml}"))
            if texto:
                lineas.append(f"{nombre}: {texto[:400]}")
        rango = var.find(f"{ns}valrng")
        if rango is not None:
            partes = [f"{k}={v}" for nodo in rango for k, v in sorted(nodo.attrib.items())]
            if partes:
                lineas.append("Rango valido: " + ", ".join(partes))
        categorias = [
            (limpio(c.find(f"{ns}catValu")), limpio(c.find(f"{ns}labl"))) for c in var.findall(f"{ns}catgry")
        ]
        if categorias:
            lineas.append(f"Categorias ({len(categorias)}):")
            for codigo, etiqueta in categorias[:max_categorias]:
                lineas.append(f"  {codigo} = {etiqueta}" if etiqueta else f"  {codigo}")
            if len(categorias) > max_categorias:
                lineas.append(f"  ... y {len(categorias) - max_categorias} categorias mas no listadas")
        bloques.append("\n".join(lineas))
    return "\n\n".join(bloques) + "\n"


def huella_texto(texto: str) -> str:
    import hashlib

    return hashlib.sha256(texto.encode("utf-8")).hexdigest()
