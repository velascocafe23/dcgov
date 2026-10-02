"""Traduce los resultados de cada herramienta a pares (row_id, columna).

Es la unica pieza que depende del formato de salida de terceros, por eso vive
aislada y probada: si DQX o GX cambian su estructura, falla aqui y no en una
metrica silenciosamente erronea.
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from dataclasses import dataclass, field

# DQX documenta los nombres por defecto de forma inconsistente entre paginas
# (`_error`/`_warning` frente a `_errors`/`_warnings`). Se aceptan ambos.
COLUMNAS_RESULTADO_DQX = ("_errors", "_warnings", "_error", "_warning")


@dataclass
class Extraccion:
    detecciones: list[tuple] = field(default_factory=list)
    sin_columnas: int = 0
    """Fallas reportadas sin columnas (reglas de conjunto, sql_expression)."""
    omitidas: int = 0
    """Reglas que DQX no pudo evaluar (skipped=True): se reportan, no se cuentan."""
    por_regla: dict = field(default_factory=dict)


def _como_lista(valor) -> list:
    if valor is None:
        return []
    if isinstance(valor, (list, tuple)):
        return list(valor)
    return [valor]


def detecciones_dqx(filas: Iterable[Mapping], id_col: str = "row_id") -> Extraccion:
    """Recorre filas con las columnas de resultado de DQX.

    Cada fila es un mapping con `row_id` y las columnas de resultado; cada
    resultado es un struct con `columns`, `name` y, opcionalmente, `skipped`.
    """
    salida = Extraccion()
    vistos: set = set()
    for fila in filas:
        row_id = fila[id_col]
        for nombre_col in COLUMNAS_RESULTADO_DQX:
            for res in _como_lista(fila.get(nombre_col)):
                res = dict(res) if not isinstance(res, dict) else res
                regla = res.get("name") or res.get("function") or "?"
                if res.get("skipped"):
                    salida.omitidas += 1
                    continue
                columnas = [c for c in _como_lista(res.get("columns")) if c]
                if not columnas:
                    salida.sin_columnas += 1
                    continue
                salida.por_regla[regla] = salida.por_regla.get(regla, 0) + 1
                for col in columnas:
                    par = (row_id, str(col).strip("`"))
                    if par not in vistos:
                        vistos.add(par)
                        salida.detecciones.append(par)
    return salida


def detecciones_gx(resultados: Iterable[Mapping], id_col: str = "row_id") -> Extraccion:
    """Recorre resultados de expectativas de GX 1.x serializados como dict.

    Requiere que la validacion se haya corrido con result_format COMPLETE y
    `unexpected_index_column_names=[id_col]`. Una expectativa sin columna
    (multicolumna o de tabla) se atribuye a las columnas de `column_list`.
    """
    salida = Extraccion()
    vistos: set = set()
    for r in resultados:
        config = r.get("expectation_config") or {}
        kwargs = config.get("kwargs") or {}
        columnas = (
            [kwargs["column"]]
            if kwargs.get("column")
            else list(
                kwargs.get("column_list")
                or [c for c in (kwargs.get("column_A"), kwargs.get("column_B")) if c]
            )
        )
        nombre = config.get("type") or config.get("expectation_type") or "?"
        if (r.get("exception_info") or {}).get("raised_exception"):
            salida.omitidas += 1
            continue
        indices = (r.get("result") or {}).get("unexpected_index_list") or []
        if indices and not columnas:
            salida.sin_columnas += len(indices)
            continue
        for idx in indices:
            row_id = idx.get(id_col) if isinstance(idx, Mapping) else idx
            salida.por_regla[nombre] = salida.por_regla.get(nombre, 0) + 1
            for col in columnas:
                par = (row_id, col)
                if par not in vistos:
                    vistos.add(par)
                    salida.detecciones.append(par)
    return salida


def contrato_desde_esquema(nombre: str, columnas: Iterable[str], tipo_fisico: str = "STRING") -> dict:
    """Contrato ODCS v3.1.0 que solo declara el esquema: L3.

    Es lo que produce cualquier herramienta que importa un contrato a partir de
    una tabla: nombres y tipos, sin reglas semanticas ni procedencia. DQX exige
    `physicalType` con un tipo de Unity Catalog en cada propiedad.
    """
    return {
        "apiVersion": "v3.1.0",
        "kind": "DataContract",
        "id": f"urn:dcgov:{nombre}:esquema",
        "version": "1.0.0",
        "status": "draft",
        "name": f"{nombre} (solo esquema)",
        "schema": [
            {
                "name": nombre,
                "physicalType": "table",
                "properties": [
                    {"name": c, "logicalType": "string", "physicalType": tipo_fisico, "required": False}
                    # row_id se incluye: la verificacion de esquema de DQX es
                    # estricta y, sin el, fallaba en todas las filas.
                    for c in columnas
                ],
            }
        ],
    }
