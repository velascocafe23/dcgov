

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
