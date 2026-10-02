"""El motor con instancias: oraculo, protecciones y trazabilidad."""

import pandas as pd
import pytest

from dcgov.evaluation import evaluate
from dcgov.injection import ROW_LEVEL, inject
from dcgov.injection.preparacion import censo_de_instancias, seleccionar_trampas

B8 = {
    "strategy": "E03_incoherencia_aritmetica",
    "instance": "B8_hijos_vs_embarazos",
    "column": "n_hijosv",
    "referencia": "mul_parto",
    "n": 40,
}
B3 = {
    "strategy": "E06_desplazamiento_de_categoria",
    "instance": "B3_ges_doble_codificacion",
    "column": "t_ges_agru_cie",
    "domain": ["1", "2", "3", "4", "5"],
    "n": 40,
}
B9 = {
    "strategy": "E08_violacion_de_dependencia_condicional",
    "instance": "B9_educacion_vs_edad",
    "column": "niv_edum",
    "condition_column": "edad_madre",
    "condition_value": "1",
    "forbidden_value": ["11", "12"],
    "n": 20,
}
A4 = {"strategy": "E09_duplicado_semantico", "instance": "A4_duplicado_exacto", "n": 10}


def test_toda_anotacion_viola_su_instancia_y_el_original_no(eevv, registro):
    corrupto, ledger = inject(eevv, [B8, B3, B9], run_label="t", registro=registro)
    assert ledger.corruptions
    for fila_id in {e.row_id for e in ledger.corruptions}:
        inst_id = next(e.instance for e in ledger.corruptions if e.row_id == fila_id)
        inst = registro[inst_id]
        assert inst.evaluar(eevv.loc[fila_id].to_dict()) is False, "el original ya violaba"
        assert inst.evaluar(corrupto.loc[fila_id].to_dict()) is True, "la corrupcion no viola"


def test_el_ledger_registra_estrategia_e_instancia(eevv, registro):
    _, ledger = inject(eevv, [B3], run_label="t", registro=registro)
    frame = ledger.to_frame()
    assert set(frame["strategy"]) == {"E06_desplazamiento_de_categoria"}
    assert set(frame["instance"]) == {"B3_ges_doble_codificacion"}


def test_el_oraculo_descarta_el_par_legitimo_de_la_semana_37(eevv, registro):
    """E06 sobre t_ges_agru_cie puede proponer (3,4), que es legitimo. Nunca entra."""
    _, ledger = inject(eevv, [B3], run_label="t", registro=registro)
    frame = ledger.to_frame()
    pares = {(eevv.at[r, "t_ges"], v) for r, v in zip(frame["row_id"], frame["injected_value"])}
    assert ("3", "4") not in pares


def test_las_violaciones_nativas_nunca_se_anotan(eevv, registro):
    censo = censo_de_instancias(eevv, registro)
    nativas_b3 = set(censo.nativas.loc[censo.nativas["instance"] == "B3_ges_doble_codificacion", "row_id"])
    assert nativas_b3, "el corpus sintetico debe traer violaciones nativas"
    _, ledger = inject(eevv, [B3], run_label="t", registro=registro)
    assert nativas_b3.isdisjoint({e.row_id for e in ledger.corruptions})


def test_filas_protegidas_y_trampas_no_se_tocan(eevv, registro):
    trampas = [{"row_id": r, "instance": "C3_partera_rural_domicilio"} for r in range(0, 3000, 2)]
    protegidas = set(range(1, 500, 2))
    _, ledger = inject(eevv, [B8, B3], traps=trampas, run_label="t", registro=registro, protegidas=protegidas)
    tocadas = {e.row_id for e in ledger.corruptions}
    assert tocadas.isdisjoint(protegidas)
    assert tocadas.isdisjoint({t["row_id"] for t in trampas})
    assert len(ledger.traps) == len(trampas)


def test_una_fila_solo_recibe_una_corrupcion(eevv, registro):
    _, ledger = inject(eevv, [B8, B3, B9], run_label="t", registro=registro)
    por_fila = ledger.to_frame().groupby("row_id")["instance"].nunique()
    assert (por_fila == 1).all()


def test_el_faltante_queda_registrado_en_la_metadata(eevv, registro):
    raro = {**B9, "n": 10_000}
    _, ledger = inject(eevv, [raro], run_label="t", registro=registro)
    bloque = ledger.metadata["bloques"][0]
    assert bloque["aplicadas"] < bloque["solicitadas"]
    assert bloque["no_aplica"] + bloque["no_evaluables"] + bloque["ya_violaban"] > 0


def test_duplicado_exacto_agrega_filas_y_se_evalua_por_fila(eevv, registro):
    corrupto, ledger = inject(eevv, [A4], run_label="t", registro=registro)
    assert len(corrupto) == len(eevv) + 10
    nuevas = [e for e in ledger.corruptions]
    assert all(e.column == ROW_LEVEL for e in nuevas)
    r = evaluate(ledger, [(nuevas[0].row_id, "sexo")], "x", n_rows=len(corrupto))
    assert r.per_type.set_index("tipo").loc["A4_duplicado_exacto", "n_detected"] == 1


def test_inyeccion_con_instancias_es_determinista(eevv, registro):
    _, a = inject(eevv, [B8, B3, B9, A4], run_label="t", registro=registro)
    _, b = inject(eevv, [B8, B3, B9, A4], run_label="t", registro=registro)
    assert a.checksum() == b.checksum()


def test_la_instancia_exige_registro_explicito(eevv):
    with pytest.raises(ValueError, match="registro global"):
        inject(eevv, [B3], run_label="t")


def test_una_forma_no_es_unidad_de_medida(eevv, registro):
    with pytest.raises(ValueError, match="forma"):
        inject(eevv, [{**B3, "instance": "F11_discrepancia_entre_codificaciones"}], registro=registro)


def test_plan_con_esquema_v1_se_rechaza(eevv):
    with pytest.raises(ValueError, match="strategy"):
        inject(eevv, [{"error_type": "E01_valor_fuera_de_dominio", "column": "sexo", "rate": 0.01}])


def test_trampas_excluyen_nativas_y_respetan_el_cupo(eevv, registro):
    censo = censo_de_instancias(eevv, registro)
    trampas, conteo = seleccionar_trampas(eevv, registro, cupo=5, run_label="t", excluir=censo.filas_nativas)
    assert {e.row_id for e in trampas}.isdisjoint(censo.filas_nativas)
    assert (conteo["seleccionadas"] <= 5).all()
    assert all(e.is_trap and e.column == ROW_LEVEL for e in trampas)


def test_trampas_deterministas(eevv, registro):
    a, _ = seleccionar_trampas(eevv, registro, cupo=5, run_label="t")
    b, _ = seleccionar_trampas(eevv, registro, cupo=5, run_label="t")
    assert [e.row_id for e in a] == [e.row_id for e in b]


def test_una_deteccion_sobre_una_trampa_es_falso_positivo(eevv, registro):
    trampas, _ = seleccionar_trampas(eevv, registro, cupo=5, run_label="t")
    if not trampas:
        pytest.skip("el corpus sintetico no realiza ningun caso legitimo")
    _, ledger = inject(eevv, [B3], traps=trampas, run_label="t", registro=registro)
    r = evaluate(ledger, [(trampas[0].row_id, "t_ges")], "ruidoso", n_rows=len(eevv))
    assert r.trap_false_positive_rate > 0


def test_censo_informa_contexto_faltante(eevv, registro):
    censo = censo_de_instancias(eevv, registro)
    b1 = censo.resumen.set_index("instance").loc["B1_divipola_par_inexistente"]
    assert b1["evaluables"] == 0 and "divipola" in b1["nota"]


def test_b1_con_catalogo_solo_anota_pares_inexistentes(eevv, registro):
    catalogo = {(int(d), int(m)) for d, m in zip(eevv["cod_dpto"], eevv["cod_munic"])}
    bloque = {
        "strategy": "E04_codigo_invalido_estructura_valida",
        "instance": "B1_divipola_par_inexistente",
        "column": "cod_munic",
        "n": 20,
    }
    corrupto, ledger = inject(eevv, [bloque], run_label="t", registro=registro, ctx={"divipola": catalogo})
    assert len(ledger.corruptions) == 20
    for e in ledger.corruptions:
        par = (int(corrupto.at[e.row_id, "cod_dpto"]), int(e.injected_value))
        assert par not in catalogo


def test_corpus_resultante_conserva_representacion(eevv, registro):
    corrupto, _ = inject(eevv, [B8], run_label="t", registro=registro)
    assert all(isinstance(v, str) for v in corrupto["n_hijosv"].dropna())
    assert isinstance(corrupto, pd.DataFrame)


def test_b8_solo_se_inyecta_en_primeros_embarazos_con_multiplicidad_exacta(eevv, registro):
    corrupto, ledger = inject(eevv, [B8], run_label="t", registro=registro)
    assert len(ledger.corruptions) == 40
    for e in ledger.corruptions:
        fila = corrupto.loc[e.row_id]
        assert fila["n_emb"] == "1" and fila["mul_parto"] in {"1", "2", "3"}
        assert int(fila["n_hijosv"]) > int(fila["mul_parto"])


def test_el_censo_marca_para_revision_una_fundamentada_con_tasa_alta(eevv, registro):
    censo = censo_de_instancias(eevv, registro, umbral_revision=0.0)
    tabla = censo.resumen.set_index("instance")
    con_nativas = tabla[(tabla["violaciones_nativas"] > 0) & tabla["fundamentada"]]
    assert not con_nativas.empty and con_nativas["revisar"].all()
    assert not tabla.loc[~tabla["fundamentada"], "revisar"].any(), "las pendientes ya estan en revision"
    holgado = censo_de_instancias(eevv, registro, umbral_revision=1.0)
    assert not holgado.resumen["revisar"].any()


def test_a1_es_alcanzable_y_el_nulo_es_nulo(eevv, registro):
    bloque = {
        "strategy": "E11_anulacion_de_valor",
        "instance": "A1_nulo_campo_obligatorio",
        "column": "peso_nac",
        "n": 25,
    }
    corrupto, ledger = inject(eevv, [bloque], run_label="t", registro=registro)
    assert len(ledger.corruptions) == 25
    assert all(corrupto.at[e.row_id, "peso_nac"] is None for e in ledger.corruptions)


def test_selectores_amplian_la_poblacion_de_trampas(eevv, registro):
    _, conteo = seleccionar_trampas(eevv, registro, cupo=150, run_label="t")
    assert (conteo["poblacion"] > 0).all(), conteo.to_string()


def test_la_compuerta_exige_que_el_ejemplo_cumpla_su_selector(registro):
    from dataclasses import replace

    from dcgov.taxonomy import verificar_registro

    malo = replace(registro.casos_legitimos[0], selector=lambda f: False)
    reg = replace(registro, casos_legitimos=(malo,))
    assert any("su propio selector" in e for e in verificar_registro(reg))


def test_la_copia_inyectada_lleva_su_propio_row_id(eevv, registro):
    """Si conservara el de la original, las detecciones se atribuirian mal."""
    corrupto, ledger = inject(eevv, [A4], run_label="t", registro=registro)
    nuevas = {e.row_id for e in ledger.corruptions}
    copias = corrupto.loc[list(nuevas)]
    assert set(copias["row_id"]) == nuevas
    assert corrupto["row_id"].is_unique


def test_trampas_con_row_id_de_texto_quedan_protegidas(eevv, registro):
    """Las trampas se leen de CSV como texto; el indice del corpus es numerico."""
    trampas = [{"row_id": str(r), "instance": "C3"} for r in range(0, 3000, 2)]
    protegidas = {str(r) for r in range(1, 400, 2)}
    _, ledger = inject(eevv, [B8, B3], traps=trampas, run_label="t", registro=registro, protegidas=protegidas)
    tocadas = {str(e.row_id) for e in ledger.corruptions}
    assert tocadas.isdisjoint({t["row_id"] for t in trampas})
    assert tocadas.isdisjoint(protegidas)
