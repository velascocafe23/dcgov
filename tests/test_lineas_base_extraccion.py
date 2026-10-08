

# --- las reglas que el motor no sabe compilar --------------------------------

def test_una_sql_expression_vacia_se_reconoce_sin_spark():
    """La segunda corrida de L5 de la sesión 8 trajo una `sql_expression` vacía y
    `PARSE_EMPTY_STATEMENT` tumbó L2 y L5 a la vez. Lo vacío se reconoce antes
    de preguntarle a Spark."""
    from dcgov.lineas_base.spark import _expresion_vacia

    assert _expresion_vacia({"name": "x", "check": {"function": "sql_expression", "arguments": {"expression": ""}}})
    assert _expresion_vacia({"name": "x", "check": {"function": "sql_expression", "arguments": {"expression": "   "}}})
    assert _expresion_vacia({"name": "x", "check": {"function": "sql_expression", "arguments": {}}})
    assert not _expresion_vacia({"check": {"function": "sql_expression", "arguments": {"expression": "a > 0"}}})
    assert not _expresion_vacia({"check": {"function": "is_not_null", "arguments": {"column": "a"}}})


def test_las_inaplicables_viajan_en_la_extraccion():
    from dcgov.lineas_base.extraccion import Extraccion

    e = Extraccion(inaplicables=["r1: sql_expression vacia"])
    assert e.inaplicables == ["r1: sql_expression vacia"] and e.detecciones == []


def test_juntar_une_las_detecciones_sin_repetir_pares():
    from dcgov.lineas_base.extraccion import Extraccion
    from dcgov.lineas_base.spark import _juntar

    a = Extraccion(detecciones=[(1, "x"), (2, "y")], sin_columnas=1, por_regla={"r1": 2})
    b = Extraccion(detecciones=[(2, "y"), (3, "z")], omitidas=1, por_regla={"r1": 1, "r2": 1})
    t = _juntar([a, b])
    assert t.detecciones == [(1, "x"), (2, "y"), (3, "z")]
    assert (t.sin_columnas, t.omitidas) == (1, 1)
    assert t.por_regla == {"r1": 3, "r2": 1}


def test_el_proponente_sube_el_tiempo_de_espera_del_cliente():
    """La primera autoría de la sesión 8 murió por el read timeout de 60 s del SDK
    con el modelo todavía escribiendo."""
    from types import SimpleNamespace

    from dcgov.autoria.proponente import ProponenteLLM

    cliente = SimpleNamespace(config=SimpleNamespace(http_timeout_seconds=60))
    ProponenteLLM(cliente, "m")
    assert cliente.config.http_timeout_seconds == ProponenteLLM.TIEMPO_LIMITE
    cliente = SimpleNamespace(config=SimpleNamespace(http_timeout_seconds=3600))
    ProponenteLLM(cliente, "m")
    assert cliente.config.http_timeout_seconds == 3600, "un tiempo mayor no se recorta"
