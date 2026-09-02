"""Motor de inyeccion de errores, agnostico al dataset.

El spike inyectaba errores con codigo acoplado a EEVV Nacimientos. Aqui la
estrategia de corrupcion se separa del dataset: cada tipo de la taxonomia
registra una funcion que recibe el frame, la configuracion de columnas y un
generador aleatorio propio, y devuelve las anotaciones del ledger.

Anadir un tipo nuevo es escribir una funcion y decorarla. Correrlo sobre un
dataset nuevo es escribir un YAML, no tocar el codigo.
"""

from __future__ import annotations

import re
from typing import Callable

import numpy as np
import pandas as pd

from ..seeds import rng
from .ledger import Entry, Ledger

Strategy = Callable[[pd.DataFrame, dict, np.random.Generator], list[Entry]]

_REGISTRY: dict[str, Strategy] = {}


_ID_ESTRATEGIA = re.compile(r"E\d{2}_[a-z0-9_]+$")


def _validar_id_estrategia(error_id: str) -> None:
    """Las estrategias son mecanismos de corrupcion, no tipos de un dominio.

    Deliberadamente NO se validan contra `dcgov.taxonomy`: el arnes debe correr
    sobre cualquier dataset, y resolver identificadores contra un registro fijo
    lo ataria a EEVV. La union entre estrategia y tipo del dominio la declara la
    configuracion del experimento (Sesion 3), no el inyector.
    """
    if not _ID_ESTRATEGIA.match(error_id):
        raise ValueError(f"identificador de estrategia invalido: {error_id!r}")


def strategy(error_id: str) -> Callable[[Strategy], Strategy]:
    """Registra una estrategia de corrupcion para un tipo de la taxonomia."""

    def decorator(fn: Strategy) -> Strategy:
        _validar_id_estrategia(error_id)
        _REGISTRY[error_id] = fn
        return fn

    return decorator


def registered() -> list[str]:
    return sorted(_REGISTRY)


def _target_rows(
    frame: pd.DataFrame, rate: float, generator: np.random.Generator, exclude: set
) -> np.ndarray:
    candidates = np.array([i for i in frame.index if i not in exclude])
    n = int(round(len(frame) * rate))
    n = min(n, len(candidates))
    return generator.choice(candidates, size=n, replace=False) if n else np.array([])


# --------------------------------------------------------------------------
# Estrategias genericas. Las especificas del spike se portan en el Chat 3.
# --------------------------------------------------------------------------


@strategy("E01_valor_fuera_de_dominio")
def fuera_de_dominio(frame: pd.DataFrame, cfg: dict, generator: np.random.Generator) -> list[Entry]:
    """Sustituye por un valor que no pertenece al catalogo declarado."""
    column = cfg["column"]
    sentinel = cfg.get("sentinel", "99")
    rows = _target_rows(frame, cfg["rate"], generator, set(cfg.get("protected", [])))
    entries = []
    for row_id in rows:
        original = frame.at[row_id, column]
        frame.at[row_id, column] = sentinel
        entries.append(Entry(row_id, column, "E01_valor_fuera_de_dominio", original, sentinel))
    return entries


@strategy("E06_desplazamiento_de_categoria")
def desplazamiento_categoria(frame: pd.DataFrame, cfg: dict, generator: np.random.Generator) -> list[Entry]:
    """Sustituye por otro valor del mismo catalogo: valido pero incorrecto.

    Este es el tipo que ningun perfilador puede detectar, porque el valor
    resultante pertenece al dominio observado.
    """
    column = cfg["column"]
    domain = cfg.get("domain") or sorted(frame[column].dropna().unique().tolist())
    rows = _target_rows(frame, cfg["rate"], generator, set(cfg.get("protected", [])))
    entries = []
    for row_id in rows:
        original = frame.at[row_id, column]
        alternatives = [v for v in domain if v != original]
        if not alternatives:
            continue
        injected = alternatives[int(generator.integers(len(alternatives)))]
        frame.at[row_id, column] = injected
        entries.append(Entry(row_id, column, "E06_desplazamiento_de_categoria", original, injected))
    return entries


@strategy("E08_violacion_de_dependencia_condicional")
def dependencia_condicional(frame: pd.DataFrame, cfg: dict, generator: np.random.Generator) -> list[Entry]:
    """Fija un valor prohibido dado el valor de otra columna del registro."""
    column, condition_column = cfg["column"], cfg["condition_column"]
    condition_value, forbidden = cfg["condition_value"], cfg["forbidden_value"]
    eligible = frame.index[frame[condition_column].astype(str) == str(condition_value)]
    subset = frame.loc[eligible]
    rows = _target_rows(subset, cfg["rate"], generator, set(cfg.get("protected", [])))
    entries = []
    for row_id in rows:
        original = frame.at[row_id, column]
        frame.at[row_id, column] = forbidden
        entries.append(
            Entry(
                row_id,
                column,
                "E08_violacion_de_dependencia_condicional",
                original,
                forbidden,
                rationale=f"{condition_column}={condition_value}",
            )
        )
    return entries


def inject(
    frame: pd.DataFrame,
    plan: list[dict],
    traps: list[dict] | None = None,
    run_label: str = "default",
) -> tuple[pd.DataFrame, Ledger]:
    """Aplica un plan de inyeccion y devuelve el frame corrupto y su ledger.

    Args:
        frame: datos limpios. No se modifica in situ.
        plan: lista de bloques {error_type, column, rate, ...}.
        traps: registros legitimos raros marcados como verdad-negativa.
        run_label: etiqueta que determina la semilla derivada de la corrida.
    """
    corrupted = frame.copy()
    ledger = Ledger(metadata={"run_label": run_label, "n_rows": len(frame)})
    already_touched: set = set()

    for block in plan:
        error_id = block["error_type"]
        if error_id not in _REGISTRY:
            raise NotImplementedError(
                f"Sin estrategia registrada para {error_id}. Registradas: {registered()}"
            )
        cfg = {**block, "protected": already_touched}
        generator = rng(f"{run_label}:{error_id}:{block.get('column', '')}")
        entries = _REGISTRY[error_id](corrupted, cfg, generator)
        ledger.extend(entries)
        already_touched |= {e.row_id for e in entries}

    for trap in traps or []:
        ledger.add(
            Entry(
                row_id=trap["row_id"],
                column=trap.get("column", ""),
                error_type=trap.get("error_type", "TRAP"),
                is_trap=True,
                rationale=trap.get("rationale", ""),
            )
        )

    return corrupted, ledger
