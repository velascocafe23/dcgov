"""Ledger de verdad-terreno.

Registra, para cada corrupcion aplicada, que registro se toco, que columna, que
valor tenia y cual quedo. Sin este archivo no hay evaluacion posible: es lo que
convierte un dataset sucio en un instrumento de medicion.

Cada anotacion lleva dos identificadores que responden preguntas distintas
(ADR-002):

- `strategy`: el mecanismo de corrupcion (`E06_desplazamiento_de_categoria`).
  Es agnostico al dominio. Con el se argumenta la validez interna: que la
  corrupcion se produjo de forma controlada y reproducible.
- `instance`: la expectativa del dominio que la corrupcion viola
  (`B3_ges_doble_codificacion`). Con ella se mide la cobertura. Puede ir vacia
  cuando el plan inyecta sin declarar expectativa, como en el demo.

Incluye ademas el bloque de trampas: registros legitimos, raros pero correctos,
que NO fueron corrompidos. Toda deteccion sobre ellos es un falso positivo.

Esquema v2 (sesion 3). El v1 tenia una sola columna `error_type` que mezclaba
ambas nociones; `load` lo sigue leyendo para no invalidar ledgers archivados.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

import pandas as pd

SCHEMA_VERSION = 2

LEDGER_COLUMNS = [
    "row_id",
    "column",
    "strategy",
    "instance",
    "original_value",
    "injected_value",
    "is_trap",
    "rationale",
]

_COLUMNAS_V1 = [
    "row_id",
    "column",
    "error_type",
    "original_value",
    "injected_value",
    "is_trap",
    "rationale",
]

ROW_LEVEL = "*"
"""Columna comodin: la anotacion refiere a la fila entera (duplicados, trampas)."""


@dataclass
class Entry:
    """Una anotacion de verdad-terreno."""

    row_id: Any
    column: str
    strategy: str
    original_value: Any = None
    injected_value: Any = None
    is_trap: bool = False
    rationale: str = ""
    instance: str = ""
    # `instance` va al final para no desplazar los argumentos posicionales del
    # esquema v1. El orden de columnas del CSV lo fija LEDGER_COLUMNS, no este.

    @property
    def unidad(self) -> str:
        """Unidad contra la que se mide la cobertura: instancia si existe."""
        return self.instance or self.strategy


class Ledger:
    """Coleccion de anotaciones con serializacion verificable."""

    def __init__(self, entries: list[Entry] | None = None, metadata: dict | None = None):
        self.entries: list[Entry] = list(entries or [])
        self.metadata: dict = dict(metadata or {})

    def add(self, entry: Entry) -> None:
        self.entries.append(entry)

    def extend(self, entries: list[Entry]) -> None:
        self.entries.extend(entries)

    @property
    def corruptions(self) -> list[Entry]:
        return [e for e in self.entries if not e.is_trap]

    @property
    def traps(self) -> list[Entry]:
        return [e for e in self.entries if e.is_trap]

    def to_frame(self) -> pd.DataFrame:
        if not self.entries:
            return pd.DataFrame(columns=LEDGER_COLUMNS)
        frame = pd.DataFrame([asdict(e) for e in self.entries])
        return frame[LEDGER_COLUMNS]

    def checksum(self) -> str:
        """Huella estable del contenido, independiente del orden de insercion."""
        return _firmar(self.to_frame(), LEDGER_COLUMNS)

    def save(self, path: str | Path) -> Path:
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        self.to_frame().to_csv(path, index=False)
        sidecar = path.with_suffix(path.suffix + ".meta.json")
        sidecar.write_text(
            json.dumps(
                {
                    "schema_version": SCHEMA_VERSION,
                    "checksum_sha256": self.checksum(),
                    "n_corruptions": len(self.corruptions),
                    "n_traps": len(self.traps),
                    **self.metadata,
                },
                indent=2,
                ensure_ascii=False,
                default=str,
            ),
            encoding="utf-8",
        )
        return path

    @classmethod
    def load(cls, path: str | Path) -> Ledger:
        # dtype=str evita que pandas convierta codigos categoricos ("1") en
        # flotantes (1.0) al releer, lo que rompia el checksum en el roundtrip.
        frame = pd.read_csv(path, dtype=str, keep_default_na=False)
        meta_path = Path(str(path) + ".meta.json")
        metadata = json.loads(meta_path.read_text(encoding="utf-8")) if meta_path.exists() else {}
        expected = metadata.get("checksum_sha256")
        if "error_type" in frame.columns and "strategy" not in frame.columns:
            # Esquema v1: se verifica con su firma original y luego se migra.
            if expected and expected != _firmar(frame, _COLUMNAS_V1):
                raise ValueError(f"Checksum del ledger v1 no coincide: {path}")
            expected = None
            frame = frame.rename(columns={"error_type": "strategy"})
            frame["instance"] = ""
        entries = []
        for row in frame.to_dict(orient="records"):
            row["is_trap"] = str(row.get("is_trap", "")).lower() == "true"
            for key in ("original_value", "injected_value"):
                if row.get(key) == "":
                    row[key] = None
            entries.append(Entry(**{k: row.get(k, "") for k in LEDGER_COLUMNS}))
        ledger = cls(entries, metadata)
        if expected and expected != ledger.checksum():
            raise ValueError(
                f"Checksum del ledger no coincide. Esperado {expected}, "
                f"obtenido {ledger.checksum()}. El archivo fue modificado."
            )
        return ledger

    def __len__(self) -> int:
        return len(self.entries)


def _firmar(frame: pd.DataFrame, columnas: list[str]) -> str:
    frame = frame[columnas].astype(str)
    # None en memoria y NaN leido de CSV son el mismo hecho: normalizar antes
    # de firmar, o el ledger no sobrevive a su propio viaje de ida y vuelta.
    frame = frame.replace({"nan": "", "None": "", "<NA>": "", "NaT": ""})
    payload = frame.sort_values(columnas).to_csv(index=False).encode()
    return hashlib.sha256(payload).hexdigest()
