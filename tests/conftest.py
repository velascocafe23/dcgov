"""Corpus sintetico con el esquema y las categorias declaradas en el DDI F35.

Permite probar el arnes sobre la forma real de EEVV sin descargar microdatos:
mismos nombres de columna, mismos codigos. Las columnas se generan de forma
independiente, de modo que el corpus contiene violaciones nativas de varias
instancias. Eso es deliberado: prueba que el motor no las confunde con
corrupciones inyectadas.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import pytest

from dcgov.fuentes import variables_ddi
from dcgov.seeds import rng

DDI = Path(__file__).resolve().parents[1] / "docs/fuentes/COL-DANE-EEVV-2023.xml"


def eevv_sintetico(n: int = 3000, etiqueta: str = "tests:eevv") -> pd.DataFrame:
    g = rng(etiqueta)
    datos = {}
    for var in variables_ddi(DDI, "F35"):
        codigos = [c for c, _ in var.categorias if c and c != '"']
        if len(codigos) >= 2:
            datos[var.nombre] = [str(int(c)) if c.isdigit() else c for c in g.choice(codigos, size=n)]
        else:
            datos[var.nombre] = [None] * n
    frame = pd.DataFrame(datos)
    # Variables que el DDI solo documenta por su codigo de faltante.
    # La paridad real se concentra en 1 y 2; uniforme sobre 1-22 dejaria sin
    # primeros embarazos a B8.
    hijos = pd.Series(g.geometric(0.45, size=n)).clip(upper=22)
    frame["n_hijosv"] = hijos.astype(str).to_numpy()
    frame["n_emb"] = (hijos + g.integers(0, 3, size=n)).astype(str).to_numpy()
    frame.insert(0, "row_id", range(n))
    frame.index = frame["row_id"].to_numpy()
    return frame


@pytest.fixture
def eevv() -> pd.DataFrame:
    return eevv_sintetico()


@pytest.fixture
def registro():
    from dcgov.taxonomies.eevv_nacimientos_2023 import REGISTRO

    return REGISTRO
