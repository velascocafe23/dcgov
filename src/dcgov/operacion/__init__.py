"""Operacion del framework: validacion, cuarentena y observabilidad (ADR-005).

Bronze ──> validar contra el contrato ──> Silver (conformes)
                                     └──> cuarentena (no conformes, con su regla y su fuente)
"""

from .pipeline import (  # noqa: F401
    COLUMNAS_INCUMPLIMIENTO,
    Ejecucion,
    detalle_por_regla,
    escribir_tabla,
    etiquetar_columnas,
    metricas,
    separar,
)

__all__ = [
    "COLUMNAS_INCUMPLIMIENTO",
    "Ejecucion",
    "detalle_por_regla",
    "escribir_tabla",
    "etiquetar_columnas",
    "metricas",
    "separar",
]
