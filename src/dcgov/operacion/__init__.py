"""Operacion del framework: validacion, cuarentena y observabilidad (ADR-005).

Bronze ──> validar contra el contrato ──> Silver (conformes)
                                     └──> cuarentena (no conformes, con su regla y su fuente)
"""

from .pipeline import (  # noqa: F401
    CLAVE_ETIQUETA,
    COLUMNAS_INCUMPLIMIENTO,
    ESTADOS,
    Ejecucion,
    SinClaveDeFila,
    clave_de_fila,
    comprobar_esquema,
    detalle_por_regla,
    escribir_tabla,
    etiquetar_columnas,
    fusionar,
    metricas,
    separar,
    verificar_clave,
)

__all__ = [
    "CLAVE_ETIQUETA",
    "COLUMNAS_INCUMPLIMIENTO",
    "ESTADOS",
    "Ejecucion",
    "SinClaveDeFila",
    "clave_de_fila",
    "comprobar_esquema",
    "detalle_por_regla",
    "escribir_tabla",
    "etiquetar_columnas",
    "fusionar",
    "metricas",
    "separar",
    "verificar_clave",
]
