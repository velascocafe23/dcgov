"""Operacion del framework: validacion, cuarentena y observabilidad (ADR-005).

Bronze ──> validar contra el contrato ──> Silver (conformes)
                                     └──> cuarentena (no conformes, con su regla y su fuente)
"""

from .enmienda import (  # noqa: F401
    Desviacion,
    filas_de_recenso,
    informe_de_recenso,
    para_reproceso,
    recensar,
    remediar,
)
from .gobierno import (  # noqa: F401
    COLUMNAS_DECISION,
    MOTIVOS,
    Decision,
    DecisionInvalida,
    aplicar_a_csv,
    aplicar_a_tabla,
    leer_decisiones,
    reglas_a_revision,
)
from .pipeline import (  # noqa: F401
    CLAVE_ETIQUETA,
    COLUMNAS_INCUMPLIMIENTO,
    ESTADOS,
    Ejecucion,
    Reparto,
    SinClaveDeFila,
    clave_de_fila,
    columnas_declaradas,
    columnas_gobernadas,
    comprobar_esquema,
    detalle_por_regla,
    escribir_tabla,
    etiquetar_columnas,
    fusionar,
    metricas,
    no_evaluables_por_regla,
    separar,
    verificar_clave,
)

__all__ = [
    "CLAVE_ETIQUETA",
    "Desviacion",
    "filas_de_recenso",
    "informe_de_recenso",
    "para_reproceso",
    "recensar",
    "remediar",
    "COLUMNAS_INCUMPLIMIENTO",
    "ESTADOS",
    "Ejecucion",
    "Reparto",
    "SinClaveDeFila",
    "clave_de_fila",
    "columnas_declaradas",
    "comprobar_esquema",
    "detalle_por_regla",
    "escribir_tabla",
    "etiquetar_columnas",
    "fusionar",
    "metricas",
    "no_evaluables_por_regla",
    "separar",
    "verificar_clave",
]
