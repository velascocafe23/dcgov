"""Pruebas del registro del segundo caso de estudio: EEVV Defunciones no fetales 2023.

Lo que un jurado puede preguntar del segundo caso y no del primero: que la
taxonomia sea la misma (las formas se importan, no se copian), que lo nuevo
este declarado como nuevo (F16), y que las reglas de presencia condicional que
solo el manual enuncia hagan lo que dicen.
"""

from __future__ import annotations

import pytest

from dcgov.taxonomies import eevv_defunciones_2023 as defun
from dcgov.taxonomies import eevv_nacimientos_2023 as nac
from dcgov.taxonomy import Alcance, EstadoCelda, Procedencia, verificar_registro

REG = defun.REGISTRO
CTX = {"divipola": {(5, 1), (11, 1)}, "iso": {170, 862, 218}}


def test_registro_pasa_la_compuerta():
    errores = verificar_registro(REG)
    assert errores == [], "\n".join(errores)


def test_esta_congelado_y_toda_instancia_tiene_fuente():
    """El segundo caso nace con procedencia completa: no hay rc que levantar."""
    assert REG.congelado
    assert REG.pendientes_de_fuente() == []


def test_las_formas_son_las_del_primer_caso_mas_una():
    """La taxonomia es una. Las formas compartidas son el mismo objeto salvo las
    instancias; la unica forma nueva es F16 y esta declarada como hallazgo."""
    primeras = {f.id: f for f in nac.REGISTRO.formas}
    nuevas = []
    for f in REG.formas:
        if f.id not in primeras:
            nuevas.append(f.id)
            continue
        original = primeras[f.id]
        assert (f.nombre, f.definicion, f.criterio, f.procedencia, f.alcance, f.dimensiones) == (
            original.nombre,
            original.definicion,
            original.criterio,
            original.procedencia,
            original.alcance,
            original.dimensiones,
        )
    assert nuevas == ["F16_rango_condicionado_por_otro_campo"]
    assert "segundo caso" in defun.F16.nota


def test_formas_del_primer_caso_sin_instancia_en_defunciones():
    """F7, F8, F10 y F14 no tienen instancia en F38; que falten es una decision, no un olvido."""
    presentes = {f.id for f in REG.formas}
    ausentes = {f.id for f in nac.REGISTRO.formas} - presentes
    assert ausentes == {
        "F7_relacion_de_contencion_entre_conteos",
        "F8_conteo_excede_la_ventana_temporal",
        "F10_trayectoria_inadmisible_entre_medidas_repetidas",
        "F14_orden_temporal_inadmisible",
    }


def test_identificadores_de_instancia_contiguos():
    ids = [i.id for i in REG.instancias]
    assert len(ids) == len(set(ids))
    numeros = sorted(int(i[1:].split("_")[0]) for i in ids if i.startswith("B"))
    assert numeros == list(range(1, 40))


def test_cierre_poblado_en_las_mismas_siete_celdas_que_el_primer_caso():
    pobladas = {(p.codigo, a.codigo) for (p, a), c in REG.cierre.items() if c.estado is EstadoCelda.POBLADA}
    primeras = {
        (p.codigo, a.codigo) for (p, a), c in nac.REGISTRO.cierre.items() if c.estado is EstadoCelda.POBLADA
    }
    assert pobladas == primeras


def test_procedencia_por_documento():
    """Lo que el DDI no declara y el manual si: la mitad de las instancias semanticas citan el manual."""
    por_doc = {}
    for i in REG.instancias:
        clave = (
            "manual"
            if "RUAF-ND" in i.fuente.documento
            else "metodologia"
            if "Metodologia" in i.fuente.documento
            else "ddi"
        )
        por_doc.setdefault(clave, []).append(i.id)
    assert len(por_doc["manual"]) >= 12
    assert por_doc["metodologia"] == ["B9_peso_vs_gestacion"]
    # Todo lo que cita el manual es presencia condicional o rango condicionado o la contradiccion D6/D26.
    formas = {i.id: f.id for f in REG.formas for i in f.instancias}
    assert {formas[i] for i in por_doc["manual"]} <= {
        "F13_presencia_condicional",
        "F16_rango_condicionado_por_otro_campo",
        "F6_categorias_mutuamente_excluyentes",
    }


@pytest.mark.parametrize("c", REG.casos_legitimos, ids=lambda c: c.id)
def test_caso_legitimo_no_dispara_ningun_tipo(c):
    disparados = [
        i.id for i in REG.instancias if i.predicado_fila is not None and i.evaluar(c.ejemplo, CTX) is True
    ]
    assert disparados == [], f"{c.id} produce falso positivo en {disparados}"


@pytest.mark.parametrize(
    ("gru_ed1", "gru_ed2", "esperado"),
    [
        (0, 1, False),
        (6, 1, False),
        (7, 2, False),
        (7, 1, True),
        (16, 4, False),
        (17, 4, True),
        (28, 6, False),
        (29, 7, None),
    ],
)
def test_b7_agrupaciones_de_edad_anidadas(gru_ed1, gru_ed2, esperado):
    assert REG["B7_edad_doble_codificacion"].evaluar({"gru_ed1": gru_ed1, "gru_ed2": gru_ed2}, {}) is esperado


def test_las_secciones_condicionales_del_certificado():
    """D26 a D40 solo para menores de un ano; D41 solo para mujeres de 10 a 54; D45 solo para muertes
    no naturales."""
    b27 = REG["B27_peso_al_nacer_en_mayor_de_un_ano"]
    assert b27.evaluar({"gru_ed2": 6, "peso_nac": 5}, {}) is True
    assert b27.evaluar({"gru_ed2": 1, "peso_nac": 5}, {}) is False
    assert b27.evaluar({"gru_ed2": 6, "peso_nac": float("nan")}, {}) is False
    b29 = REG["B29_embarazo_en_fallecido_masculino"]
    assert b29.evaluar({"sexo": 1, "emb_fal": 2}, {}) is True
    assert b29.evaluar({"sexo": 2, "emb_fal": 2}, {}) is False
    b30 = REG["B30_embarazo_fuera_de_edad_fertil"]
    assert b30.evaluar({"gru_ed1": 9, "emb_fal": 2}, {}) is True  # 5 a 9 anos
    assert b30.evaluar({"gru_ed1": 10, "emb_fal": 2}, {}) is False  # 10 a 14
    assert b30.evaluar({"gru_ed1": 18, "emb_fal": 2}, {}) is False  # 50 a 54
    assert b30.evaluar({"gru_ed1": 19, "emb_fal": 2}, {}) is True  # 55 a 59
    b32 = REG["B32_lugar_del_hecho_en_muerte_natural"]
    assert b32.evaluar({"p_pman_iris": 0, "codocur": 11}, {}) is True
    assert b32.evaluar({"p_pman_iris": 1, "codocur": 11}, {}) is False


def test_b31_la_cascada_de_la_pregunta_41():
    b31 = REG["B31_embarazada_al_morir_con_pregunta_posterior"]
    assert b31.evaluar({"emb_fal": 1, "emb_sem": 2}, {}) is True
    assert b31.evaluar({"emb_fal": 1, "emb_sem": None}, {}) is False
    assert b31.evaluar({"emb_fal": 9, "emb_sem": 2}, {}) is None


def test_b35_hora_obligatoria_solo_en_institucion():
    b35 = REG["B35_hora_ausente_en_institucion_de_salud"]
    assert b35.evaluar({"sit_defun": 1, "hora": None}, {}) is True
    assert b35.evaluar({"sit_defun": 2, "hora": float("nan")}, {}) is True
    assert b35.evaluar({"sit_defun": 3, "hora": None}, {}) is False
    assert b35.evaluar({"sit_defun": 1, "hora": 14}, {}) is False
    assert b35.evaluar({"sit_defun": 9, "hora": None}, {}) is None


@pytest.mark.parametrize(
    ("nivel", "grado", "esperado"),
    [
        (2, 5, False),
        (2, 6, True),
        (3, 5, True),
        (3, 9, False),
        (6, 13, False),
        (9, 7, True),
        (13, 0, None),
        (99, 5, None),
    ],
)
def test_f16_rango_del_grado_segun_el_nivel(nivel, grado, esperado):
    assert (
        REG["B38_grado_fuera_del_rango_del_nivel"].evaluar({"nivel_edu": nivel, "ultcurfal": grado}, {})
        is esperado
    )


def test_f16_es_definicion_de_variable_intrafila():
    assert defun.F16.procedencia is Procedencia.DEFINICION_VARIABLE
    assert defun.F16.alcance is Alcance.INTRAFILA


def test_codigos_de_faltante_no_cuentan_como_fallo():
    assert REG["B7_edad_doble_codificacion"].evaluar({"gru_ed1": 29, "gru_ed2": 7}, {}) is None
    assert REG["B20_hora_dominio_declarado"].evaluar({"hora": 98}, {}) is False
    assert REG["B20_hora_dominio_declarado"].evaluar({"hora": 24}, {}) is True
    assert REG["B16_p_pman_iris_dominio_declarado"].evaluar({"p_pman_iris": 7}, {}) is True


def test_b6_lee_dos_definiciones_del_manual():
    b6 = REG["B6_no_fetal_muerta_antes_del_parto"]
    assert b6.evaluar({"tipo_defun": 2, "mu_parto": 1}, {}) is True
    assert b6.evaluar({"tipo_defun": 2, "mu_parto": 3}, {}) is False
    assert b6.evaluar({"tipo_defun": 2, "mu_parto": 4}, {}) is None  # ignorado
    assert "D6" in b6.fuente.localizador and "D26" in b6.fuente.localizador


def test_variables_revisadas_son_las_59_del_fichero():
    from dcgov.fuentes import variables_ddi

    declaradas = {v.nombre.lower() for v in variables_ddi("docs/fuentes/COL-DANE-EEVV-2023.xml", "F38")}
    assert set(REG.variables_revisadas) == declaradas
    assert len(REG.variables_revisadas) == 59


def test_la_instruccion_del_segundo_caso_solo_cambia_la_palabra():
    from dcgov.autoria.contexto import INSTRUCCION_BASE, instruccion_eevv

    assert instruccion_eevv("nacimientos") == INSTRUCCION_BASE
    assert instruccion_eevv("defunciones") == INSTRUCCION_BASE.replace(
        "tabla de nacimientos", "tabla de defunciones"
    )
    assert instruccion_eevv("defunciones") != INSTRUCCION_BASE


def test_el_manual_de_defunciones_declara_localizadores_d():
    from dcgov.autoria.contexto import manual_ruaf

    doc = manual_ruaf("docs/fuentes/MINSALUD-RUAF-ND.defunciones.txt")
    assert doc.prefijo == "D"
    assert doc.localizadores[0] == "D1" and doc.localizadores[-1] == "D58" and len(doc.localizadores) == 58
    nac_doc = manual_ruaf("docs/fuentes/MINSALUD-RUAF-ND.nacimientos.txt")
    assert nac_doc.prefijo == "R" and len(nac_doc.localizadores) == 41
