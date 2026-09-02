"""Ledger de verdad-terreno.

Registra, para cada corrupcion aplicada, que registro se toco, que columna, que
valor tenia y cual quedo. Sin este archivo no hay evaluacion posible: es lo que
convierte un dataset sucio en un instrumento de medicion.

Incluye ademas el bloque de trampas: registros legitimos, raros pero correctos,
que NO fueron corrompidos. Toda deteccion sobre ellos es un falso positivo.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

import pandas as pd

LEDGER_COLUMNS = [
    "row_id",
    "column",
    "error_type",
    "original_value",
    "injected_value",
    "is_trap",
    "rationale",
]


@dataclass
class Entry:
    """Una anotacion de verdad-terreno."""

    row_id: Any
    column: str
    error_type: str
    original_value: Any = None
    injected_value: Any = None
    is_trap: bool = False
    rationale: str = ""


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
        frame = self.to_frame().astype(str)
        # None en memoria y NaN leido de CSV son el mismo hecho: normalizar antes
        # de firmar, o el ledger no sobrevive a su propio viaje de ida y vuelta.
        frame = frame.replace({"nan": "", "None": "", "<NA>": "", "NaT": ""})
        payload = frame.sort_values(LEDGER_COLUMNS).to_csv(index=False).encode()
        return hashlib.sha256(payload).hexdigest()

    def save(self, path: str | Path) -> Path:
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        self.to_frame().to_csv(path, index=False)
        sidecar = path.with_suffix(path.suffix + ".meta.json")
        sidecar.write_text(
            json.dumps(
                {
                    "checksum_sha256": self.checksum(),
                    "n_corruptions": len(self.corruptions),
                    "n_traps": len(self.traps),
                    **self.metadata,
                },
                indent=2,
                ensure_ascii=False,
            ),
            encoding="utf-8",
        )
        return path

    @classmethod
    def load(cls, path: str | Path) -> Ledger:
        # dtype=str evita que pandas convierta codigos categoricos ("1") en
        # flotantes (1.0) al releer, lo que rompia el checksum en el roundtrip.
        frame = pd.read_csv(path, dtype=str, keep_default_na=False)
        entries = []
        for row in frame.to_dict(orient="records"):
            row["is_trap"] = str(row.get("is_trap", "")).lower() == "true"
            for key in ("original_value", "injected_value"):
                if row.get(key) == "":
                    row[key] = None
            entries.append(Entry(**row))
        meta_path = Path(str(path) + ".meta.json")
        metadata = json.loads(meta_path.read_text(encoding="utf-8")) if meta_path.exists() else {}
        ledger = cls(entries, metadata)
        expected = metadata.get("checksum_sha256")
        if expected and expected != ledger.checksum():
            raise ValueError(
                f"Checksum del ledger no coincide. Esperado {expected}, "
                f"obtenido {ledger.checksum()}. El archivo fue modificado."
            )
        return ledger

    def __len__(self) -> int:
        return len(self.entries)
