"""El estudio de adopción sobre fuentes públicas ajenas: preparación y declaración de fuentes."""

import importlib.util
import sys
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]


def _modulo(nombre):
    spec = importlib.util.spec_from_file_location(nombre, RAIZ / "experiments" / "adopcion" / f"{nombre}.py")
    m = importlib.util.module_from_spec(spec)
    sys.modules[nombre] = m
    spec.loader.exec_module(m)
    return m


def test_el_documento_lleva_un_localizador_por_campo_en_orden():
    preparar = _modulo("preparar")
    decl = {"titulo": "T", "productor": "P", "licencia": "CC BY 4.0"}
    doc = preparar._documento(decl, [("a", "text", "La a."), ("b", "", "")], "x")
    assert "## C1 · a" in doc and "## C2 · b" in doc
    assert doc.index("## C1") < doc.index("## C2")
    assert "sin descripción en el diccionario" in doc
    assert "no declarado" in doc


def test_la_muestra_viaja_como_texto_y_sin_nan():
    preparar = _modulo("preparar")
    frame = pd.DataFrame({"x": pd.array([1, None], dtype="Int64"), "y": ["a", ""]})
    salida = preparar._como_texto(frame, "row_id")
    assert list(salida.columns) == ["row_id", "x", "y"]
    assert salida["x"].iloc[0] == "1" and salida["x"].iloc[1] is None
    assert salida["y"].iloc[1] is None


def test_las_tres_fuentes_declaradas_estan_completas():
    import yaml

    for f in (RAIZ / "experiments" / "adopcion" / "fuentes").glob("*.yaml"):
        decl = yaml.safe_load(f.read_text(encoding="utf8"))
        for clave in ("fuente", "titulo", "productor", "licencia", "origen", "clave_de_fila", "tabla"):
            assert clave in decl, f"{f.name} sin {clave}"
        assert decl["origen"]["tipo"] in ("socrata", "csv_y_diccionario", "parquet_y_pdf")
