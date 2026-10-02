"""Superficie de autoria asistida: de la documentacion de la fuente al contrato.

El componente central del framework (ADR-006). Cuatro pasos:

    contexto base ─> el proponente escribe ─> censo contra datos ─> revision ─> contrato

La linea base L4 del experimento es el contrato que produce este recorrido; L5
es el mismo modelo con el mismo documento sin recorrerlo.
"""

from .censo import UMBRAL, aplicador_duckdb, aplicador_spark, censar, censar_todas  # noqa: F401
from .contexto import (  # noqa: F401
    EXIGENCIA_PROCEDENCIA,
    INSTRUCCION_BASE,
    ContextoBase,
    Corrida,
    contexto_desde_ddi,
)
from .proponente import Proponente, ProponenteFijo, ProponenteLLM  # noqa: F401
from .propuesta import DIMENSIONES, Propuesta, parsear  # noqa: F401
from .revision import aceptar_automaticamente, acta, decidir, escribir, publicar  # noqa: F401
from .superficie import Superficie  # noqa: F401

__all__ = [
    "DIMENSIONES",
    "EXIGENCIA_PROCEDENCIA",
    "INSTRUCCION_BASE",
    "UMBRAL",
    "ContextoBase",
    "Corrida",
    "Proponente",
    "ProponenteFijo",
    "ProponenteLLM",
    "Propuesta",
    "Superficie",
    "aceptar_automaticamente",
    "acta",
    "aplicador_duckdb",
    "aplicador_spark",
    "censar",
    "censar_todas",
    "contexto_desde_ddi",
    "decidir",
    "escribir",
    "parsear",
    "publicar",
]
