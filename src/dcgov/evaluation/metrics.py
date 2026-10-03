"""Metricas de evaluacion contra verdad-terreno.

Toda linea base -perfilador DQX, Great Expectations, contrato compilado, capa
LLM- se evalua con la misma funcion. Esa es la condicion para que la tabla
comparativa signifique algo.

Convencion: una deteccion es un par (row_id, column). El acierto se cuenta a
nivel de celda, no de fila: marcar la fila correcta por la columna equivocada
no es una deteccion, es coincidencia.

Criterio de acierto (decision del autor, sesion 4). La unidad es el par
(fila, instancia). Una instancia que involucra varias columnas, como B6, se
cuenta acertada si la herramienta marca esa fila por cualquiera de las columnas
que la instancia declara: una herramienta que reporta la violacion por
`aten_par` cuando la corrupcion toco `tipo_parto` vio el fallo. Marcarla por
una columna ajena a la instancia no cuenta. Sin mapa de campos, la unidad
admite solo las columnas corrompidas, que es el criterio por celda anterior.

Excepcion: las anotaciones de fila completa (columna `*`), que son los
duplicados inyectados y las trampas. No tienen una celda culpable, y se cuentan
como acertadas si la herramienta marca cualquier columna de esa fila.

La cobertura se desglosa por instancia de la taxonomia cuando el ledger la
declara, y por estrategia en caso contrario (ADR-002).
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from dataclasses import dataclass

import pandas as pd

from ..injection.ledger import ROW_LEVEL, Ledger

Cell = tuple[object, str]


@dataclass(frozen=True)
class Clasificacion:
    """Las detecciones admitidas de una herramienta, separadas en validas e invalidas.

    Se expone como pieza propia porque la adjudicacion manual tiene que partir de
    exactamente las mismas detecciones invalidas que `evaluate` cuenta como
    falsos positivos. Si la adjudicacion reimplementara el predicado, la
    precision ajustada corregiria una cifra que ya no seria la publicada, y el
    jurado no tendria forma de saberlo.
    """

    detecciones: frozenset
    validas: frozenset
    invalidas: frozenset
    aciertos: frozenset
    """Claves (fila, unidad) de verdad-terreno que la herramienta vio."""
    unidades: Mapping
    """Clave (fila, unidad) -> columnas admitidas, o None si la anotacion es de fila."""
    etiqueta: Mapping
    """Clave (fila, unidad) -> estrategias que la produjeron."""
    columnas_por_fila: Mapping
    excluidas: frozenset


def clasificar(
    ledger: Ledger,
    detections: Iterable,
    excluidas: Iterable | None = None,
    campos: Mapping[str, Iterable[str]] | None = None,
) -> Clasificacion:
    """Aplica el criterio de acierto del experimento sin calcular ninguna metrica.

    Los argumentos tienen el mismo significado que en `evaluate`, que delega aqui.
    """
    fuera = {_key(r) for r in (() if excluidas is None else excluidas)}
    detected = {c for c in _as_cells(detections) if c[0] not in fuera}
    columnas_por_fila: dict[str, set] = {}
    for row, col in detected:
        columnas_por_fila.setdefault(row, set()).add(col)

    # Unidades de verdad-terreno: (fila, instancia o estrategia) -> columnas admitidas.
    unidades: dict[tuple, set | None] = {}
    etiqueta: dict[tuple, set] = {}
    for e in ledger.corruptions:
        clave = (_key(e.row_id), e.unidad)
        if e.column == ROW_LEVEL:
            unidades[clave] = None  # fila completa
        elif unidades.get(clave, set()) is not None:
            declaradas = set((campos or {}).get(e.instance, ())) - {ROW_LEVEL}
            unidades[clave] = unidades.get(clave, set()) | (declaradas or {e.column})
        etiqueta.setdefault(clave, set()).add(e.strategy)

    validas_por_fila: dict[str, set | None] = {}
    for (row, _), admitidas in unidades.items():
        previas = validas_por_fila.get(row, set())
        validas_por_fila[row] = None if admitidas is None or previas is None else previas | admitidas

    def valida(cell: Cell) -> bool:
        if cell[0] not in validas_por_fila:
            return False
        admitidas = validas_por_fila[cell[0]]
        return admitidas is None or cell[1] in admitidas

    def acertada(clave: tuple) -> bool:
        vistas = columnas_por_fila.get(clave[0], set())
        admitidas = unidades[clave]
        return bool(vistas) if admitidas is None else bool(vistas & admitidas)

    invalidas = {c for c in detected if not valida(c)}
    return Clasificacion(
        detecciones=frozenset(detected),
        validas=frozenset(detected - invalidas),
        invalidas=frozenset(invalidas),
        aciertos=frozenset(c for c in unidades if acertada(c)),
        unidades=unidades,
        etiqueta=etiqueta,
        columnas_por_fila=columnas_por_fila,
        excluidas=frozenset(fuera),
    )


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
    excluidas: Iterable | None = None,
    campos: Mapping[str, Iterable[str]] | None = None,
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
        excluidas: filas que ya violaban alguna instancia en los datos
            oficiales. Una deteccion sobre ellas no es acierto ni error: la
            herramienta puede estar viendo un fallo real que el ledger no
            anota. Se descartan antes de contar, y tambien salen del
            denominador de celdas limpias.
        campos: columnas que declara cada instancia ({id: campos}). Con el,
            el acierto se cuenta por fila dentro de esas columnas.
    """
    clas = clasificar(ledger, detections, excluidas=excluidas, campos=campos)
    detected, unidades, etiqueta = clas.detecciones, clas.unidades, clas.etiqueta

    trap_rows = {_key(e.row_id) for e in ledger.traps}
    aciertos = clas.aciertos
    false_positives = clas.invalidas
    trap_hits = trap_rows & set(clas.columnas_por_fila)

    recall = len(aciertos) / len(unidades) if unidades else 0.0
    precision = (len(detected) - len(false_positives)) / len(detected) if detected else 0.0
    # Tasa de falsos positivos por fila (decision del autor, sesion 4): la
    # proporcion de filas limpias con al menos una deteccion invalida. Antes
    # se dividian celdas entre filas y la tasa podia superar 1.
    filas_con_verdad = {row for row, _ in unidades}
    filas_limpias = max(n_rows - len(clas.excluidas) - len(filas_con_verdad), 1)
    filas_fp = {row for row, _ in false_positives if row not in filas_con_verdad}
    fp_rate = len(filas_fp) / filas_limpias
    trap_rate = len(trap_hits) / len(trap_rows) if trap_rows else 0.0

    rows: list[dict] = []
    for unidad in sorted({u for _, u in unidades}):
        claves = [c for c in unidades if c[1] == unidad]
        hits = sum(1 for c in claves if c in aciertos)
        type_recall = hits / len(claves) if claves else 0.0
        rows.append(
            {
                "tipo": unidad,
                "estrategias": ",".join(sorted(set().union(*(etiqueta[c] for c in claves)))),
                "n_injected": len(claves),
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
                "FP (filas limpias)": round(r.false_positive_rate, 4),
                "FP sobre trampas": round(r.trap_false_positive_rate, 4),
                "Tipos cubiertos": f"{r.types_covered}/{r.types_total}",
                "Detecciones": r.n_detections,
            }
            for r in results
        ]
    )
