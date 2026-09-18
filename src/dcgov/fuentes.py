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
