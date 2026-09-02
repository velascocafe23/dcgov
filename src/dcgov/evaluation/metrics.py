"""Metricas de evaluacion contra verdad-terreno.

Toda linea base -perfilador DQX, Great Expectations, contrato compilado, capa
LLM- se evalua con la misma funcion. Esa es la condicion para que la tabla
comparativa signifique algo.

Convencion: una deteccion es un par (row_id, column). El acierto se cuenta a
nivel de celda, no de fila: marcar la fila correcta por la columna equivocada
no es una deteccion, es coincidencia.
"""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass

import pandas as pd

from ..injection.ledger import Ledger

Cell = tuple[object, str]


@dataclass
class Result:
    """Resultado de una linea base sobre un corpus."""

    tool: str
    recall: float
    precision: float
    false_positive_rate: float
    trap_false_positive_rate: float
    types_covered: int
    types_total: int
    n_detections: int
    per_type: pd.DataFrame

    def summary(self) -> str:
        return (
            f"{self.tool}: recall {self.recall:.1%}, precision {self.precision:.1%}, "
            f"FP {self.false_positive_rate:.2%}, trampas {self.trap_false_positive_rate:.1%}, "
            f"cobertura {self.types_covered}/{self.types_total} tipos"
        )


def _key(row_id: object) -> str:
    """Normaliza el identificador de fila a texto.

    Las detecciones de cada herramienta llegan por CSV o por Spark y el mismo
    id aparece como 1, "1" o 1.0 segun el camino. Comparar sin normalizar
    produce recall cero por una razon que no tiene nada que ver con la
    herramienta evaluada.
    """
    if isinstance(row_id, float) and row_id.is_integer():
        return str(int(row_id))
    return str(row_id)


def _as_cells(detections: Iterable) -> set[Cell]:
    return {(_key(row_id), str(column)) for row_id, column in detections}


def evaluate(
    ledger: Ledger,
    detections: Iterable,
    tool: str,
    n_rows: int,
    coverage_threshold: float = 0.5,
) -> Result:
    """Compara las detecciones de una herramienta contra el ledger.

    Args:
        ledger: verdad-terreno de la corrida.
        detections: iterable de pares (row_id, column).
        tool: nombre de la linea base evaluada.
        n_rows: filas del corpus, para normalizar la tasa de falsos positivos.
        coverage_threshold: fraccion de instancias de un tipo que deben
            detectarse para considerarlo cubierto. Con 0.0 basta un acierto,
            lo que sobreestima la cobertura de herramientas que aciertan por azar.
    """
    detected = _as_cells(detections)
    truth = {(_key(e.row_id), e.column) for e in ledger.corruptions}
    trap_cells = {(_key(e.row_id), e.column) for e in ledger.traps}

    true_positives = detected & truth
    false_positives = detected - truth
    trap_hits = detected & trap_cells

    recall = len(true_positives) / len(truth) if truth else 0.0
    precision = len(true_positives) / len(detected) if detected else 0.0
    clean_cells = max(n_rows - len(truth), 1)
    fp_rate = len(false_positives) / clean_cells
    trap_rate = len(trap_hits) / len(trap_cells) if trap_cells else 0.0

    rows: list[dict] = []
    for error_type in sorted({e.error_type for e in ledger.corruptions}):
        type_cells = {(_key(e.row_id), e.column) for e in ledger.corruptions if e.error_type == error_type}
        hits = len(type_cells & detected)
        type_recall = hits / len(type_cells) if type_cells else 0.0
        rows.append(
            {
                "error_type": error_type,
                "n_injected": len(type_cells),
                "n_detected": hits,
                "recall": type_recall,
                "covered": type_recall >= coverage_threshold,
            }
        )
    per_type = pd.DataFrame(rows)
    covered = int(per_type["covered"].sum()) if not per_type.empty else 0

    return Result(
        tool=tool,
        recall=recall,
        precision=precision,
        false_positive_rate=fp_rate,
        trap_false_positive_rate=trap_rate,
        types_covered=covered,
        types_total=len(per_type),
        n_detections=len(detected),
        per_type=per_type,
    )


def comparison_table(results: list[Result]) -> pd.DataFrame:
    """Matriz comparativa entre lineas base. Esta es la tabla de la sustentacion."""
    return pd.DataFrame(
        [
            {
                "Herramienta": r.tool,
                "Recall": round(r.recall, 4),
                "Precision": round(r.precision, 4),
                "Falsos positivos": round(r.false_positive_rate, 4),
                "FP sobre trampas": round(r.trap_false_positive_rate, 4),
                "Tipos cubiertos": f"{r.types_covered}/{r.types_total}",
                "Detecciones": r.n_detections,
            }
            for r in results
        ]
    )
