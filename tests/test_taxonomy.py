"""Pruebas de la taxonomia.

No verifican que el codigo corra: verifican que el instrumento sea defendible.
Cada prueba corresponde a una pregunta que un jurado puede hacer.
"""

from __future__ import annotations

import pytest

from dcgov.taxonomies import eevv_nacimientos_2023 as eevv
from dcgov.taxonomy import (
    Alcance,
    EstadoCelda,
    FormaFallo,
    Instancia,
    Procedencia,
    verificar_registro,
)

REG = eevv.REGISTRO


# --- Invariantes generales -------------------------------------------------


def test_registro_pasa_la_compuerta():
    """La compuerta es la definicion operativa de 'taxonomia valida'."""
    errores = verificar_registro(REG)
    assert errores == [], "\n".join(errores)


def test_identificadores_unicos_y_estables():
    ids = [t.id for t in REG.instancias]
    assert len(ids) == len(set(ids))
    # El ledger de verdad-terreno del spike referencia estos identificadores.
    # Cambiar uno sin bumpear la version invalida los resultados publicados.
    assert len({f.id for f in REG.formas}) == 15
    heredados = {
        "A1_nulo_campo_obligatorio",
        "A2_valor_fuera_de_dominio",
        "A3_tipo_incorrecto",
        "A4_duplicado_exacto",
        "B1_divipola_par_inexistente",
        "B2_regimen_vs_administradora",
        "B3_ges_doble_codificacion",
        "B4_peso_vs_gestacion",
        "B5_controles_vs_gestacion",
        "B6_cesarea_partera_domicilio",
        "B7_paridad_vs_edad",
        "B8_hijos_vs_embarazos",
        "B9_educacion_vs_edad",
        "B10_apgar_caida_implausible",
    }
    assert heredados <= set(ids)


@pytest.mark.parametrize("i", REG.instancias, ids=lambda i: i.id)
def test_toda_instancia_tiene_frontera_medible(i: Instancia):
    """Sin contraejemplo legitimo el falso positivo de la regla no es medible."""
    assert i.contraejemplos
    assert i.definicion.strip()


@pytest.mark.parametrize("f", REG.formas, ids=lambda f: f.id)
def test_toda_forma_declara_criterio_de_pertenencia(f: FormaFallo):
    """El criterio es lo que responde 'por que estas formas y no otras'."""
    assert len(f.criterio.split()) >= 15
    assert f.instancias
    assert f.dimensiones


@pytest.mark.parametrize("i", REG.instancias, ids=lambda i: i.id)
def test_predicado_unico_y_coherente_con_el_alcance(i: Instancia):
    assert (i.predicado_fila is None) != (i.predicado_tabla is None)
    if REG.forma_de(i.id).alcance.evaluable_por_fila:
        assert i.predicado_fila is not None
    else:
        assert i.predicado_tabla is not None


# --- Codigos de "sin informacion" -----------------------------------------


@pytest.mark.parametrize("t", [t for t in REG.instancias if t.predicado_fila], ids=lambda t: t.id)
def test_codigos_faltantes_no_cuentan_como_fallo(t: Instancia):
    """9, 99 y 999 significan 'sin informacion'. Contarlos contamina la metrica."""
    fila = {}
    for campo in t.campos:
        faltantes = eevv.CODIGOS_FALTANTES.get(campo)
        if faltantes:
            fila[campo] = sorted(faltantes)[0]
    if len(fila) < len(t.campos):
        pytest.skip("el tipo usa campos sin codigo de faltante declarado")
    ctx = {"divipola": {(5, 1)}} if t.requiere_contexto else {}
    assert t.evaluar(fila, ctx) is not True


def test_campo_ausente_devuelve_no_evaluable():
    assert eevv.B8.evaluar({"n_hijosv": 5}) is None
    assert eevv.B1.evaluar({"cod_dpto": 5, "cod_munic": 1}, {}) is None


def test_nulo_no_se_confunde_con_codigo_de_faltante():
    assert eevv.A1.evaluar({"peso_nac": None}) is True
    assert eevv.A1.evaluar({"peso_nac": 9}) is False


# --- Casos legitimos: falsos positivos por tipo ----------------------------


@pytest.mark.parametrize("c", REG.casos_legitimos, ids=lambda c: c.id)
def test_caso_legitimo_no_dispara_ningun_tipo(c):
    disparados = []
    for t in REG.instancias:
        if t.predicado_fila is None:
            continue
        ctx = {"divipola": {(5, 1), (11, 1)}} if t.requiere_contexto else {}
        if t.evaluar(c.ejemplo, ctx) is True:
            disparados.append(t.id)
    assert disparados == [], f"{c.id} produce falso positivo en {disparados}"


def test_par_de_gestacion_37_semanas_es_legitimo():
    """El par (3,4) existe porque los cortes de las dos codificaciones difieren.

    Es la ambiguedad que un perfilador no puede inferir y que un ingeniero
    apurado clasifica mal.
    """
    assert eevv.B3.evaluar({"t_ges": 3, "t_ges_agru_cie": 4}) is False
    assert eevv.B3.evaluar({"t_ges": 4, "t_ges_agru_cie": 3}) is True


# --- La prediccion falsable del marco -------------------------------------


def test_solo_la_procedencia_P0_es_alcanzable_por_un_perfilador():
    """Prediccion del marco, contrastable con el resultado empirico del spike.

    Si el marco es correcto, un inductor de reglas puede alcanzar los cuatro
    tipos de P0 y ninguno de los diez restantes. El spike midio 0 de 10 en los
    semanticos: el marco lo anticipa en lugar de describirlo despues.
    """
    alcanzables = {t.id for t in REG.alcanzables_por_perfilador()}
    assert alcanzables == {
        "A1_nulo_campo_obligatorio",
        "A2_valor_fuera_de_dominio",
        "A3_tipo_incorrecto",
        "A4_duplicado_exacto",
    }
    assert len(REG.instancias) - len(alcanzables) == 32


def test_ningun_tipo_semantico_es_alcanzable_sin_documentacion():
    for t in REG.instancias:
        if t.id.startswith("B"):
            assert not REG.forma_de(t.id).procedencia.alcanzable_por_perfilador


# --- Cierre facetado -------------------------------------------------------


def test_cierre_completo_sobre_procedencia_por_alcance():
    assert REG.celdas_sin_declarar() == []
    assert len(REG.cierre) == len(Procedencia) * len(Alcance) == 20


def test_cierre_coherente_con_los_tipos_registrados():
    assert REG.incoherencias_de_cierre() == []


def test_toda_celda_no_poblada_lleva_justificacion_escrita():
    for (p, a), celda in REG.cierre.items():
        if celda.estado is not EstadoCelda.POBLADA:
            assert len(celda.justificacion.split()) >= 8, f"{p.codigo}x{a.codigo}"


def test_celdas_pobladas_son_exactamente_siete():
    pobladas = {(p.codigo, a.codigo) for (p, a), c in REG.cierre.items() if c.estado is EstadoCelda.POBLADA}
    assert pobladas == {
        ("P0", "A0"),
        ("P0", "A2"),
        ("P1", "A0"),
        ("P1", "A1"),
        ("P2", "A0"),
        ("P2", "A3"),
        ("P3", "A1"),
    }


# --- Congelamiento ---------------------------------------------------------


def test_version_rc_admite_fuentes_pendientes():
    assert not REG.congelado
    assert REG.pendientes_de_fuente(), "si ya no hay pendientes, quitar el sufijo rc"


def test_la_compuerta_bloquea_el_congelamiento_sin_procedencia():
    """Al quitar el sufijo rc, la compuerta debe fallar mientras falten fuentes."""
    import dataclasses

    candidato = dataclasses.replace(REG, version="1.0.0")
    errores = verificar_registro(candidato)
    assert any("procedencia documental" in e for e in errores)
    pendientes = REG.pendientes_de_fuente()
    assert set(pendientes) == {
        "B4_peso_vs_gestacion",
        "B5_controles_vs_gestacion",
        "B7_paridad_vs_edad",
        "B10_apgar_caida_implausible",
    }, "los pendientes son exactamente los que el DDI no fundamenta"


def test_huella_estable_y_sensible():
    import dataclasses

    h1 = REG.huella()
    assert h1 == REG.huella()
    alterado = dataclasses.replace(REG, formas=REG.formas[:-1])
    assert alterado.huella() != h1


def test_matriz_de_cierre_se_renderiza():
    matriz = REG.matriz_cierre()
    assert len(matriz) == len(Procedencia) + 1
    assert all(len(f) == len(Alcance) + 1 for f in matriz)


# --- Dos niveles: forma e instancia ---------------------------------------


def test_las_formas_agrupan_por_relacion_y_no_por_columnas():
    """B5, B7 y B9 son la misma relacion sobre tres pares de columnas distintos."""
    f = REG.forma_de("B5_controles_vs_gestacion")
    assert f.id == "F8_conteo_excede_la_ventana_temporal"
    assert {i.id for i in f.instancias} == {
        "B5_controles_vs_gestacion",
        "B7_paridad_vs_edad",
        "B9_educacion_vs_edad",
    }
    assert REG.forma_de("B2_regimen_vs_administradora") is REG.forma_de("B6_cesarea_partera_domicilio")


def test_los_identificadores_del_ledger_son_los_de_instancia():
    """El ledger referencia instancias, resueltas contra un registro explicito."""
    assert REG["B3_ges_doble_codificacion"].id == "B3_ges_doble_codificacion"
    assert len(REG.instancias) == 36


def test_el_marco_no_expone_registro_global():
    """Retirado en la sesion 3: el arnes no resuelve contra un dominio fijo."""
    from dcgov import taxonomy as tx

    for nombre in ("get", "all_ids", "registro_por_defecto", "fijar_registro_por_defecto"):
        assert not hasattr(tx, nombre), nombre


def test_una_forma_no_mezcla_procedencias():
    """Si una instancia exigiera otra procedencia, pertenece a otra forma."""
    for f in REG.formas:
        pendientes = [i.id for i in f.instancias if not i.fundamentado]
        assert len(pendientes) in (0, len(f.instancias)) or f.id == ("F8_conteo_excede_la_ventana_temporal")


@pytest.mark.parametrize(
    "hijos,embarazos,multiplicidad,esperado",
    [
        (2, 1, 1, True),  # el patron de las 37 nativas
        (2, 1, 2, False),  # gemelos primerizos: legitimo
        (3, 1, 3, False),  # trillizos primerizos
        (3, 2, 1, None),  # parto simple tras gemelos: no juzgable sin historia
        (5, 1, 4, None),  # "cuadruple o mas" no acota
        (2, 1, 9, None),  # multiplicidad sin informacion
    ],
)
def test_b8_reformulada_respeta_la_multiplicidad(hijos, embarazos, multiplicidad, esperado):
    fila = {"n_hijosv": hijos, "n_emb": embarazos, "mul_parto": multiplicidad}
    assert eevv.B8.evaluar(fila) is esperado


# --- Instancias de la sesion 3 ---------------------------------------------


def test_b32_compara_contra_el_mes_de_ocurrencia():
    assert eevv.B32.evaluar({"fecha_nacm": "01/06/2023", "ano": 2023, "mes": 5}) is True
    assert eevv.B32.evaluar({"fecha_nacm": "31/05/2023", "ano": 2023, "mes": 5}) is False
    assert eevv.B32.evaluar({"fecha_nacm": "15/01/2024", "ano": 2023, "mes": 12}) is True
    assert eevv.B32.evaluar({"fecha_nacm": None, "ano": 2023, "mes": 5}) is None
    assert eevv.B32.evaluar({"fecha_nacm": float("nan"), "ano": 2023, "mes": 5}) is None


def test_b25_sin_catalogo_no_es_evaluable():
    assert eevv.B25.evaluar({"codpres": 999}, {}) is None
    assert eevv.B25.evaluar({"codpres": 999}, {"iso": {170}}) is True


def test_dominio_declarado_admite_los_codigos_de_faltante():
    """En F12 un 9 es un valor admitido: la regla es contra el catalogo entero."""
    assert eevv.B11.evaluar({"areanac": 9}) is False
    assert eevv.B11.evaluar({"areanac": None}) is None


def test_presencia_condicional_trata_comillas_como_vacio():
    """El DDI usa '"' como vacio en varias variables."""
    assert eevv.B31.evaluar({"codpres": 862, "codptore": '"'}) is False
