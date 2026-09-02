import pandas as pd

from dcgov.injection import inject


def _frame(n=1000):
    return pd.DataFrame(
        {
            "sexo": ["1", "2"] * (n // 2),
            "area": ["1"] * (n // 2) + ["2"] * (n // 2),
            "peso": list(range(n)),
        }
    )


PLAN = [
    {"error_type": "E01_valor_fuera_de_dominio", "column": "sexo", "rate": 0.02, "sentinel": "9"},
    {"error_type": "E06_desplazamiento_de_categoria", "column": "area", "rate": 0.02},
]


def test_inyeccion_determinista():
    a, la = inject(_frame(), PLAN, run_label="t")
    b, lb = inject(_frame(), PLAN, run_label="t")
    assert la.checksum() == lb.checksum()
    assert a.equals(b)


def test_etiqueta_de_corrida_cambia_el_resultado():
    _, la = inject(_frame(), PLAN, run_label="t1")
    _, lb = inject(_frame(), PLAN, run_label="t2")
    assert la.checksum() != lb.checksum()


def test_tasa_de_corrupcion_respetada():
    _, ledger = inject(_frame(1000), PLAN, run_label="t")
    por_tipo = ledger.to_frame().groupby("error_type").size()
    assert por_tipo["E01_valor_fuera_de_dominio"] == 20


def test_no_hay_doble_corrupcion_en_la_misma_fila():
    _, ledger = inject(_frame(1000), PLAN, run_label="t")
    ids = [e.row_id for e in ledger.corruptions]
    assert len(ids) == len(set(ids))


def test_desplazamiento_produce_valores_del_dominio():
    corrupto, ledger = inject(_frame(), PLAN, run_label="t")
    desplazados = [e for e in ledger.corruptions if e.column == "area"]
    assert desplazados
    assert set(corrupto["area"].unique()) <= {"1", "2"}
    assert all(e.original_value != e.injected_value for e in desplazados)
