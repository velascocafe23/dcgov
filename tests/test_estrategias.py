"""Las diez estrategias como mecanismos, sin dominio."""

import numpy as np
import pytest

from dcgov.injection import injector as inj
from dcgov.seeds import rng

G = rng("tests:estrategias")


def _proponer(sid, fila, **cfg):
    return inj._REGISTRY[sid].proponer(fila, cfg, G)


def test_estan_registradas_las_once():
    esperadas = {f"E{n:02d}" for n in range(1, 12)}
    assert {sid[:3] for sid in inj.registered()} == esperadas


def test_e01_sustituye_por_centinela():
    cambio = _proponer("E01_valor_fuera_de_dominio", {"sexo": "1"}, column="sexo", sentinels=["7"])
    assert cambio == {"sexo": "7"}


def test_e02_fija_la_combinacion_completa():
    comb = {"tipo_parto": "2", "aten_par": "5", "sit_parto": "2"}
    assert _proponer("E02_contradiccion_entre_campos", {}, combinaciones=[comb]) == comb


@pytest.mark.parametrize("sentido,signo", [("mayor", 1), ("menor", -1)])
def test_e03_rompe_el_orden_respecto_de_la_referencia(sentido, signo):
    fila = {"n_hijosv": "2", "n_emb": "4"}
    cambio = _proponer(
        "E03_incoherencia_aritmetica",
        fila,
        column="n_hijosv",
        referencia="n_emb",
        sentido=sentido,
        delta_max=3,
    )
    nuevo = int(cambio["n_hijosv"])
    assert (nuevo - 4) * signo >= 1
    assert isinstance(cambio["n_hijosv"], str), "conserva la representacion del original"


def test_e03_no_aplica_sin_referencia_numerica():
    assert _proponer("E03_incoherencia_aritmetica", {"a": "1", "b": None}, column="a", referencia="b") is None


def test_e04_toma_un_codigo_del_pool_distinto_del_actual():
    cambio = _proponer(
        "E04_codigo_invalido_estructura_valida",
        {"cod_munic": "1"},
        column="cod_munic",
        _observado=["1", "88", "360"],
    )
    assert cambio["cod_munic"] in {"88", "360"}


@pytest.mark.parametrize("base,esperado_tipo", [("5", str), ("2024-01-10", str)])
def test_e05_desplaza_despues_de_la_referencia(base, esperado_tipo):
    cambio = _proponer(
        "E05_relacion_temporal_imposible",
        {"fin": base, "inicio": base},
        column="inicio",
        referencia="fin",
        orden="despues",
    )
    assert isinstance(cambio["inicio"], esperado_tipo)
    assert cambio["inicio"] > base


def test_e06_produce_un_valor_del_mismo_dominio():
    cambio = _proponer("E06_desplazamiento_de_categoria", {"t": "3"}, column="t", domain=["1", "2", "3"])
    assert cambio["t"] in {"1", "2"}


def test_e07_escribe_el_relleno_y_no_aplica_si_ya_lo_tiene():
    assert _proponer("E07_nulo_semantico_enmascarado", {"x": "4"}, column="x", _moda="1") == {"x": "1"}
    assert _proponer("E07_nulo_semantico_enmascarado", {"x": "1"}, column="x", _moda="1") is None


def test_e08_solo_aplica_bajo_la_condicion():
    cfg = dict(column="niv_edum", condition_column="edad_madre", condition_value="1", forbidden_value=["12"])
    e08 = "E08_violacion_de_dependencia_condicional"
    assert _proponer(e08, {"edad_madre": "1"}, **cfg) == {"niv_edum": "12"}
    assert _proponer(e08, {"edad_madre": "5"}, **cfg) is None


def test_e09_copia_exacta_y_copia_perturbada():
    fila = {"a": "1", "b": "2"}
    assert _proponer("E09_duplicado_semantico", fila) == fila
    otra = _proponer("E09_duplicado_semantico", fila, perturbar=["b"], _observados={"b": ["2", "3"]})
    assert otra == {"a": "1", "b": "3"}


def test_e10_escala_magnitudes_y_no_aplica_a_texto():
    cambio = _proponer("E10_unidad_o_escala_incorrecta", {"peso": 3.2}, column="peso", factor=1000)
    assert cambio == {"peso": 3200.0}
    assert _proponer("E10_unidad_o_escala_incorrecta", {"peso": "N/D"}, column="peso") is None


def test_identificador_de_estrategia_invalido():
    with pytest.raises(ValueError):
        inj.strategy("B3_no_es_estrategia")


def test_la_representacion_del_original_se_conserva():
    assert inj._como_original(7.0, "3") == "7"
    assert inj._como_original(7.0, np.int64(3)) == 7
    assert inj._como_original(7.5, 3.0) == 7.5


def test_e11_anula_y_no_aplica_sobre_un_nulo():
    assert _proponer("E11_anulacion_de_valor", {"peso_nac": "5"}, column="peso_nac") == {"peso_nac": None}
    assert _proponer("E11_anulacion_de_valor", {"peso_nac": None}, column="peso_nac") is None
