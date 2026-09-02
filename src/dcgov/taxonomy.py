"""Taxonomia operativa de fallos semanticos en la frontera Bronze-Silver.

ESTADO: borrador heredado del spike. Los diez tipos siguientes son los que ya
se inyectaron y midieron sobre EEVV Nacimientos 2023. En el Chat 2 se derivan
formalmente de las dimensiones de calidad y de la documentacion instrumental,
se declara el criterio de exhaustividad y se congela la version 1.0.

No editar los identificadores sin bumpear TAXONOMY_VERSION: el ledger de
verdad-terreno y los resultados publicados los referencian.
"""

from __future__ import annotations

from dataclasses import dataclass, field

TAXONOMY_VERSION = "0.1.0-draft"


@dataclass(frozen=True)
class ErrorType:
    """Definicion operativa de un tipo de fallo.

    Attributes:
        id: identificador estable, referenciado por el ledger.
        nombre: etiqueta legible en espanol.
        dimension: dimension de calidad afectada (exactitud, consistencia, ...).
        definicion: criterio que permite decidir si un registro pertenece o no
            al tipo. Debe ser verificable sin ambiguedad por un tercero.
        detectable_por_esquema: si el fallo puede detectarse con validacion
            estructural sola. Los tipos con False son el objeto de la tesis.
        fuente_autoritativa: documento que fundamenta la regla correspondiente.
    """

    id: str
    nombre: str
    dimension: str
    definicion: str
    detectable_por_esquema: bool = False
    fuente_autoritativa: str = ""
    notas: str = field(default="")


TAXONOMY: dict[str, ErrorType] = {
    t.id: t
    for t in [
        ErrorType(
            id="E01_valor_fuera_de_dominio",
            nombre="Valor fuera del dominio declarado",
            dimension="validez",
            definicion="El valor no pertenece al catalogo de categorias definido por el instrumento.",
            detectable_por_esquema=False,
        ),
        ErrorType(
            id="E02_contradiccion_entre_campos",
            nombre="Contradiccion entre campos",
            dimension="consistencia",
            definicion="Dos o mas campos del mismo registro sostienen hechos mutuamente excluyentes.",
        ),
        ErrorType(
            id="E03_incoherencia_aritmetica",
            nombre="Incoherencia aritmetica",
            dimension="consistencia",
            definicion="Una relacion aritmetica declarada entre campos no se satisface.",
            notas="27 casos hallados en datos oficiales sin inyeccion alguna.",
        ),
        ErrorType(
            id="E04_codigo_invalido_estructura_valida",
            nombre="Codigo invalido con estructura valida",
            dimension="validez",
            definicion="El valor respeta longitud y tipo pero no corresponde a ninguna entidad real.",
        ),
        ErrorType(
            id="E05_relacion_temporal_imposible",
            nombre="Relacion temporal imposible",
            dimension="consistencia",
            definicion="El orden entre marcas temporales del registro viola una precedencia obligatoria.",
        ),
        ErrorType(
            id="E06_desplazamiento_de_categoria",
            nombre="Desplazamiento de categoria",
            dimension="exactitud",
            definicion="El valor se sustituye por otro del mismo catalogo, valido pero incorrecto.",
            notas="Indetectable por perfilado: el valor pertenece al dominio observado.",
        ),
        ErrorType(
            id="E07_nulo_semantico_enmascarado",
            nombre="Nulo semantico enmascarado",
            dimension="completitud",
            definicion="La ausencia se codifica como un valor valido del catalogo en lugar de nulo.",
        ),
        ErrorType(
            id="E08_violacion_de_dependencia_condicional",
            nombre="Violacion de dependencia condicional",
            dimension="consistencia",
            definicion="Un campo toma un valor prohibido dado el valor de otro campo del registro.",
        ),
        ErrorType(
            id="E09_duplicado_semantico",
            nombre="Duplicado semantico",
            dimension="unicidad",
            definicion="Dos registros describen la misma entidad sin ser identicos byte a byte.",
        ),
        ErrorType(
            id="E10_unidad_o_escala_incorrecta",
            nombre="Unidad o escala incorrecta",
            dimension="exactitud",
            definicion="El valor esta expresado en una unidad distinta de la declarada por el instrumento.",
        ),
    ]
}


def get(error_id: str) -> ErrorType:
    if error_id not in TAXONOMY:
        raise KeyError(f"Tipo de error desconocido: {error_id!r}. Tipos validos: {sorted(TAXONOMY)}")
    return TAXONOMY[error_id]
