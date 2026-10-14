"""El catalogo DIVIPOLA en la forma que el arnes lee, desde el CSV del geoportal del DANE.

    .venv/bin/python scripts/divipola_desde_dane.py data/raw/divipola_dane_original.csv

Escribe data/raw/divipola.csv con dos columnas, cod_dpto (2 digitos) y cod_munic
(3 digitos), que es la forma que `cargar_contexto` espera. El CSV del DANE trae el
codigo de municipio con cinco digitos, departamento incluido; aqui se parte. No se
versiona ninguno de los dos ficheros (data/ esta fuera del repositorio); sus huellas
estan en data/README.md.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

import pandas as pd


def main(argv: list[str]) -> int:
    origen = Path(argv[0]) if argv else Path("data/raw/divipola_dane_original.csv")
    destino = Path(argv[1]) if len(argv) > 1 else Path("data/raw/divipola.csv")
    tabla = pd.read_csv(origen, dtype=str)
    columna = next(c for c in tabla.columns if re.search(r"c[oó]d.*munic", c, re.I))
    codigo = tabla[columna].str.strip().str.zfill(5)
    salida = pd.DataFrame({"cod_dpto": codigo.str[:2], "cod_munic": codigo.str[2:]}).drop_duplicates()
    salida.to_csv(destino, index=False)
    print(f"{destino}: {len(salida)} pares, {salida['cod_dpto'].nunique()} departamentos")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
