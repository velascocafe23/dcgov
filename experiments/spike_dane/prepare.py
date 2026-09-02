"""Prepara la muestra estratificada de EEVV Nacimientos 2023.

Lee el .sav crudo, toma una muestra estratificada reproducible y la deja en
parquet para que la inyeccion no dependa de pyreadstat.

    python experiments/spike_dane/prepare.py

PENDIENTE (Chat 3): portar aqui la logica de estratificacion del spike y el
parseo del DDI XML para las etiquetas de valor, que el .sav no trae.
"""

from __future__ import annotations

import sys
from pathlib import Path

from dcgov.seeds import derive_seed

RAW = Path("data/raw/eevv_nacimientos_2023.sav")
OUT = Path("data/interim/eevv_2023_muestra_50k.parquet")
N_MUESTRA = 50_000
ESTRATOS = ["AREANAC"]


def main() -> int:
    if not RAW.exists():
        print(f"Falta {RAW}. Ver docs/reproducibilidad.md", file=sys.stderr)
        return 1

    import pyreadstat  # requiere pyreadstat<1.3 en Python 3.9

    frame, _ = pyreadstat.read_sav(str(RAW))
    print(f"crudo: {len(frame):,} filas x {frame.shape[1]} columnas")

    fraccion = N_MUESTRA / len(frame)
    muestra = (
        frame.groupby(ESTRATOS, group_keys=False)
        .apply(lambda g: g.sample(frac=fraccion, random_state=derive_seed("muestreo_estratificado")))
        .reset_index(drop=True)
    )
    muestra.insert(0, "row_id", range(len(muestra)))

    OUT.parent.mkdir(parents=True, exist_ok=True)
    muestra.to_parquet(OUT, index=False)
    print(f"muestra: {len(muestra):,} filas -> {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
