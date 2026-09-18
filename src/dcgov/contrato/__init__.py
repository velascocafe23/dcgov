"""Lenguaje de contratos de dcgov: ODCS v3.1.0 con perfil de procedencia.

Ver `docs/contratos/perfil-procedencia.md` y ADR-004.
"""

from .perfil import (  # noqa: F401
    PERFIL,
    cargar,
    construir_regla,
    enriquecer,
    reglas_dqx,
    validar,
)
