from dcgov.evaluation import clasificar, comparison_table, evaluate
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


B6 = Ledger(
    [
        Entry(
            row_id=5,
            column="tipo_parto",
            strategy="E02_contradiccion_entre_campos",
            original_value="1",
            injected_value="2",
            instance="B6_cesarea_partera_domicilio",
        ),
    ]
)
CAMPOS_B6 = {"B6_cesarea_partera_domicilio": ("tipo_parto", "aten_par", "sit_parto")}


def test_acierto_por_fila_dentro_de_las_columnas_de_la_instancia():
    """Decision de la sesion 4: la herramienta vio B6 aunque lo reporte por aten_par."""
    r = evaluate(B6, [(5, "aten_par")], "por_fila", n_rows=100, campos=CAMPOS_B6)
    assert r.recall == 1.0 and r.precision == 1.0


def test_columna_ajena_a_la_instancia_no_cuenta():
    r = evaluate(B6, [(5, "sexo")], "ajena", n_rows=100, campos=CAMPOS_B6)
    assert r.recall == 0.0 and r.precision == 0.0


def test_varias_detecciones_de_la_misma_unidad_cuentan_una_vez():
    r = evaluate(
        B6, [(5, "tipo_parto"), (5, "aten_par"), (5, "sit_parto")], "triple", n_rows=100, campos=CAMPOS_B6
    )
    assert r.recall == 1.0 and r.precision == 1.0
    assert r.per_type.set_index("tipo").loc["B6_cesarea_partera_domicilio", "n_injected"] == 1


def test_sin_mapa_de_campos_el_criterio_es_por_celda():
    r = evaluate(B6, [(5, "aten_par")], "celda", n_rows=100)
    assert r.recall == 0.0


def test_tasa_de_falsos_positivos_es_por_fila_y_no_supera_uno():
    """Decision de la sesion 4. Antes: celdas / filas, y L3 dio 42,46."""
    ledger = Ledger([Entry(row_id=1, column="sexo", strategy="E06_desplazamiento_de_categoria")])
    muchas = [(r, c) for r in range(2, 12) for c in ("a", "b", "c", "d")]
    r = evaluate(ledger, muchas, "ruidosa", n_rows=11)
    assert r.false_positive_rate == 1.0


def test_falso_positivo_en_fila_corrompida_no_cuenta_como_fila_limpia():
    ledger = Ledger([Entry(row_id=1, column="sexo", strategy="E06_desplazamiento_de_categoria")])
    r = evaluate(ledger, [(1, "sexo"), (1, "area")], "x", n_rows=100)
    assert r.precision == 0.5
    assert r.false_positive_rate == 0.0


DETECCIONES = [(1, "sexo"), (3, "area"), (9, "area"), (50, "peso"), (51, "peso")]


def test_la_clasificacion_reproduce_la_precision_de_evaluate():
    """La adjudicacion parte de `clasificar`: si las dos piezas se separan, la
    precision ajustada corregiria una cifra distinta de la publicada."""
    r = evaluate(LEDGER, DETECCIONES, "x", n_rows=100)
    c = clasificar(LEDGER, DETECCIONES)
    assert len(c.detecciones) == r.n_detections
    assert len(c.validas) / len(c.detecciones) == r.precision
    assert len(c.validas) + len(c.invalidas) == len(c.detecciones)


def test_la_clasificacion_respeta_las_nativas_excluidas():
    c = clasificar(LEDGER, DETECCIONES, excluidas=["50", "51"])
    assert c.excluidas == frozenset({"50", "51"})
    assert not {celda for celda in c.detecciones if celda[0] in {"50", "51"}}


def test_la_clasificacion_usa_el_mapa_de_campos_de_la_instancia():
    """Mismo criterio que evaluate: por fila dentro de las columnas de la instancia."""
    assert clasificar(B6, [(5, "aten_par")], campos=CAMPOS_B6).invalidas == frozenset()
    assert clasificar(B6, [(5, "aten_par")]).invalidas == frozenset({("5", "aten_par")})
