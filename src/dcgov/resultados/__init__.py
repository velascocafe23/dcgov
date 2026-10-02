"""Analisis y figuras del capitulo de resultados.

Cruza las salidas de una corrida con el registro de la taxonomia: no interesa
solo cuanto detecto cada linea base, sino que clase de fallo alcanza cada una.
"""

from .analisis import (  # noqa: F401
    brecha,
    cargar,
    mapa_de_instancias,
    matriz_de_cobertura,
    por_alcance,
    por_procedencia,
    relaciones_entre_campos,
    tabla_para_informe,
)

__all__ = [
    "brecha",
    "cargar",
    "mapa_de_instancias",
    "matriz_de_cobertura",
    "por_alcance",
    "por_procedencia",
    "relaciones_entre_campos",
    "tabla_para_informe",
]
