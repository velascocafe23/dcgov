"""La traduccion de resultados de terceros a pares (fila, columna)."""

import importlib

from dcgov.lineas_base.extraccion import contrato_desde_esquema, detecciones_dqx, detecciones_gx


def _res(nombre, columnas, **extra):
    return {"name": nombre, "message": "m", "columns": columnas, "function": "f", **extra}


def test_dqx_extrae_una_deteccion_por_columna_reportada():
    filas = [
        {"row_id": "1", "_errors": [_res("sexo_in_list", ["sexo"])], "_warnings": None},
        {"row_id": "2", "_errors": [], "_warnings": [_res("par", ["tipo_parto", "aten_par"])]},
    ]
    ext = detecciones_dqx(filas)
    assert ext.detecciones == [("1", "sexo"), ("2", "tipo_parto"), ("2", "aten_par")]
    assert ext.por_regla == {"sexo_in_list": 1, "par": 1}


def test_dqx_acepta_los_dos_nombres_de_columna_documentados():
    ext = detecciones_dqx([{"row_id": 7, "_error": [_res("r", ["mes"])], "_warning": []}])
    assert ext.detecciones == [(7, "mes")]


def test_dqx_separa_fallas_sin_columnas_y_reglas_omitidas():
    filas = [
        {
            "row_id": "1",
            "_errors": [_res("esquema", []), _res("rota", ["x"], skipped=True), _res("ok", ["sexo"])],
        }
    ]
    ext = detecciones_dqx(filas)
    assert ext.detecciones == [("1", "sexo")]
    assert ext.sin_columnas == 1 and ext.omitidas == 1


def test_dqx_no_duplica_pares_repetidos_por_varias_reglas():
    filas = [{"row_id": "1", "_errors": [_res("a", ["sexo"]), _res("b", ["sexo"])]}]
    assert detecciones_dqx(filas).detecciones == [("1", "sexo")]


def test_gx_extrae_filas_de_unexpected_index_list():
    resultados = [
        {
            "expectation_config": {"type": "expect_column_values_to_be_in_set", "kwargs": {"column": "sexo"}},
            "result": {"unexpected_index_list": [{"row_id": "4", "sexo": "7"}, {"row_id": "9", "sexo": "8"}]},
            "exception_info": {"raised_exception": False},
        },
        {
            "expectation_config": {
                "type": "expect_column_pair_values_a_to_be_greater_than_b",
                "kwargs": {"column_A": "n_emb", "column_B": "n_hijosv"},
            },
            "result": {"unexpected_index_list": [{"row_id": "5"}]},
        },
    ]
    ext = detecciones_gx(resultados)
    assert ext.detecciones == [("4", "sexo"), ("9", "sexo"), ("5", "n_emb"), ("5", "n_hijosv")]


def test_gx_cuenta_como_omitida_la_expectativa_que_fallo_al_ejecutarse():
    r = [
        {
            "expectation_config": {"type": "x", "kwargs": {"column": "a"}},
            "result": {},
            "exception_info": {"raised_exception": True},
        }
    ]
    ext = detecciones_gx(r)
    assert ext.detecciones == [] and ext.omitidas == 1


def test_contrato_l3_declara_solo_esquema_incluido_row_id():
    """Sin row_id, la verificacion estricta de esquema fallaba en todas las filas."""
    c = contrato_desde_esquema("eevv_2023", ["row_id", "sexo", "mes"])
    props = c["schema"][0]["properties"]
    assert [p["name"] for p in props] == ["row_id", "sexo", "mes"]
    assert all(p["physicalType"] == "STRING" and not p["required"] for p in props)
    assert c["apiVersion"] == "v3.1.0" and "quality" not in c["schema"][0]


def test_el_modulo_spark_se_importa_sin_dependencias_de_databricks():
    modulo = importlib.import_module("dcgov.lineas_base.spark")
    assert callable(modulo.aplicar_dqx) and callable(modulo.aplicar_gx)


def test_ddi_como_texto_cubre_las_39_variables_y_es_determinista():
    from pathlib import Path

    from dcgov.fuentes import ddi_como_texto, huella_texto

    ddi = Path(__file__).resolve().parents[1] / "docs/fuentes/COL-DANE-EEVV-2023.xml"
    a, b = ddi_como_texto(ddi, "F35"), ddi_como_texto(ddi, "F35")
    assert huella_texto(a) == huella_texto(b)
    assert a.count("\n## ") + a.startswith("## ") == 39
    assert "incluido el presente" in a
    assert "reserva estad" not in a.lower()
    assert "mas no listadas" in a


def test_la_entrada_de_l5_no_filtra_nada_del_experimento():
    """La independencia de L5 depende de lo que recibe: nada de taxonomia ni ledger."""
    from dcgov.lineas_base.spark import INSTRUCCION_L5

    prohibidas = ("instancia", "taxonom", "ledger", "inyec", "corromp", "trampa", "B8", "F12", "oracul")
    assert not any(p.lower() in INSTRUCCION_L5.lower() for p in prohibidas)
