from dcgov.evaluation import comparison_table, evaluate
from dcgov.injection.ledger import Entry, Ledger

LEDGER = Ledger(
    [
        Entry(1, "sexo", "E06_desplazamiento_de_categoria", "1", "2"),
        Entry(2, "sexo", "E06_desplazamiento_de_categoria", "2", "1"),
        Entry(3, "area", "E01_valor_fuera_de_dominio", "1", "99"),
        Entry(9, "area", "TRAP", is_trap=True),
    ]
)


def test_deteccion_perfecta():
    r = evaluate(LEDGER, [(1, "sexo"), (2, "sexo"), (3, "area")], "oraculo", n_rows=100)
    assert r.recall == 1.0
    assert r.precision == 1.0
    assert r.types_covered == 2


def test_perfilador_ciego_a_lo_semantico():
    """Detecta el valor fuera de dominio y nada mas: el caso DQX medido."""
    r = evaluate(LEDGER, [(3, "area")], "profiler", n_rows=100)
    assert r.recall == 1 / 3
    assert r.types_covered == 1
    assert r.per_type.set_index("tipo").loc["E06_desplazamiento_de_categoria", "recall"] == 0.0


def test_falsos_positivos_sobre_trampas():
    r = evaluate(LEDGER, [(3, "area"), (9, "area")], "ruidoso", n_rows=100)
    assert r.trap_false_positive_rate == 1.0
    assert r.precision == 0.5


def test_columna_equivocada_no_cuenta():
    r = evaluate(LEDGER, [(1, "area")], "confundido", n_rows=100)
    assert r.recall == 0.0


def test_tabla_comparativa():
    a = evaluate(LEDGER, [(1, "sexo")], "A", n_rows=100)
    b = evaluate(LEDGER, [(3, "area")], "B", n_rows=100)
    tabla = comparison_table([a, b])
    assert list(tabla["Herramienta"]) == ["A", "B"]
    assert "Tipos cubiertos" in tabla.columns


def test_identificadores_normalizados_entre_formatos():
    """El mismo id llegando como int, str o float debe contar igual."""
    r = evaluate(LEDGER, [("1", "sexo"), (2.0, "sexo")], "csv", n_rows=100)
    assert r.recall == 2 / 3


def test_detecciones_sobre_filas_nativas_no_cuentan():
    """La fila 50 ya violaba algo en los datos oficiales: marcarla no es error."""
    r = evaluate(LEDGER, [(3, "area"), (50, "sexo")], "atento", n_rows=100, excluidas=["50"])
    assert r.precision == 1.0
    assert r.false_positive_rate == 0.0
    assert r.n_detections == 1
    sin = evaluate(LEDGER, [(3, "area"), (50, "sexo")], "atento", n_rows=100)
    assert sin.precision == 0.5
