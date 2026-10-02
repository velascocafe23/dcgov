"""Las figuras y la paleta, comprobadas en vez de miradas.

Dos cosas se afirman en el capitulo de resultados y las dos son verificables sin
abrir un visor: que la paleta de las figuras se distingue bajo las tres
dicromacias, y que ninguna figura codifica su informacion solo con color.

La primera se mide. La segunda se comprueba sobre el SVG: una celda cubierta
lleva marca, y una serie que no pasa la verificacion estricta lleva trama.
"""

import itertools

import pytest

from dcgov.resultados import graficos as g
from dcgov.resultados import paleta as p

DICROMACIAS = ("deuteranopia", "protanopia", "tritanopia")


def _peor(serie, simular=None):
    pares = itertools.combinations(serie, 2)
    if simular is None:
        return min(p.distancia(a, b) for a, b in pares)
    return min(min(p.distancia(p.simular(a, t), p.simular(b, t)) for t in DICROMACIAS) for a, b in pares)


def test_las_tres_series_sin_trama_pasan_la_verificacion_estricta():
    """Sobre TODOS los pares, no solo los adyacentes: una figura usa los tres a la vez."""
    assert _peor(g.SERIES_SEGURAS) >= p.SEPARACION_NORMAL
    assert _peor(g.SERIES_SEGURAS, simular=True) >= p.SEPARACION_CVD


def test_las_tres_series_sin_trama_pasan_las_seis_comprobaciones():
    fallidas = [c.nombre for c in p.verificar(g.SERIES_SEGURAS) if not c.pasa]
    assert not fallidas, f"comprobaciones fallidas: {fallidas}"


def test_la_cuarta_y_la_quinta_serie_exigen_trama():
    """Justifican su existencia: no pasan el minimo estricto, y por eso van tramadas."""
    assert _peor(g.SERIES) < p.SEPARACION_NORMAL
    assert g.relleno_serie(0) == g.SERIES[0]
    assert g.relleno_serie(1) == g.SERIES[1]
    assert g.relleno_serie(2) == g.SERIES[2]
    for j in (3, 4):
        assert g.relleno_serie(j).startswith("url(#dcgov-trama-")


def test_las_cinco_series_con_trama_pasan_el_minimo_relajado():
    """Con codificacion secundaria el minimo baja, pero no desaparece."""
    fallidas = [c.nombre for c in p.verificar(g.SERIES, trama=True) if not c.pasa]
    assert not fallidas, f"comprobaciones fallidas: {fallidas}"
    assert _peor(g.SERIES) >= p.SEPARACION_NORMAL_TRAMA
    assert _peor(g.SERIES, simular=True) >= p.SEPARACION_CVD_TRAMA


def test_la_paleta_retirada_suspende_la_verificacion():
    """Una prueba que nada suspende no prueba nada; esta suspende la paleta anterior."""
    fallidas = [c.nombre for c in p.contraejemplo() if not c.pasa]
    assert "Separación en visión normal" in fallidas
    assert any(n.startswith("Separación bajo") for n in fallidas)


def test_la_verificacion_mira_todos_los_pares_no_solo_los_contiguos():
    """El error que dejo pasar la paleta retirada: su peor par no era contiguo."""
    retirada = p.PALETA_RETIRADA
    contiguos = min(p.distancia(a, b) for a, b in zip(retirada, retirada[1:]))
    todos = _peor(retirada)
    assert todos < contiguos


def test_la_trama_esta_definida_en_cada_lienzo():
    svg = g.lienzo(100, 100, "", "prueba")
    for j in (3, 4):
        assert f'id="dcgov-trama-{j}"' in svg


@pytest.mark.parametrize("hexa", g.SERIES)
def test_cada_serie_contrasta_con_la_superficie(hexa):
    assert p.contraste(hexa, g.SUPERFICIE) >= p.CONTRASTE_MINIMO


def test_toda_figura_lleva_su_nota_de_fuente():
    """Lo exige el formato del documento, y se verifica aqui y no al revisar a mano."""
    figuras = [
        g.barras([("a", 1)], "T"),
        g.barras_agrupadas([("a", "n", [1, 2])], ["x", "y"], "T"),
        g.cifras([("1", "uno")], "T"),
        g.embudo([("a", 1, "n")], "T"),
        g.plano({("f", "c"): "x"}, ["f"], ["c"], "T"),
        g.comparacion(("a", "1", g.ACENTO, ["x"]), ("b", "2", g.ALERTA, ["y"]), "T"),
        g.lista_de_estado([("si", "a", "b")], "T"),
        g.cuadricula({("f", "c"): ("x", "cubierta")}, ["f"], ["c"], "T"),
        g.tabla(["a", "b"], [["1", "2"]], "T"),
        g.apiladas([("a", [1, 2])], ["x", "y"], "T"),
    ]
    for svg in figuras:
        assert "Fuente:" in svg


def test_el_estado_de_una_celda_no_se_codifica_solo_con_color():
    """Cada estado aporta una marca distinta, de modo que la figura se lea impresa."""
    marcas = {marca for _, _, marca in g.ESTADOS.values()}
    assert len(marcas) == len(g.ESTADOS)
    svg = g.cuadricula({("f", "c"): ("x", "cubierta")}, ["f"], ["c"], "T")
    assert g.ESTADOS["cubierta"][2] in svg
