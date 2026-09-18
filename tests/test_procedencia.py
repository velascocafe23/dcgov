"""El registro contra la documentacion versionada. Corre en CI sin microdatos."""

import pytest
from conftest import DDI

from dcgov.fuentes import esquema_declarado, variables_ddi
from dcgov.injection.preparacion import normalizar, verificar_campos
from dcgov.taxonomies import eevv_nacimientos_2023 as eevv

F35 = {v.nombre: v for v in variables_ddi(DDI, "F35")}


def _codigos(var: str) -> set:
    return {int(c) for c, _ in F35[var].categorias if c.isdigit()}


def test_el_fichero_f35_declara_39_variables():
    assert len(F35) == 39


def test_todo_campo_del_registro_existe_en_el_esquema_real():
    assert verificar_campos(eevv.REGISTRO, esquema_declarado(DDI, "F35")) == []


def test_verificar_campos_detecta_un_campo_inexistente():
    from dataclasses import replace

    forma = eevv.REGISTRO.formas[0]
    mal_escrita = replace(forma.instancias[0], id="Z1_mal_escrita", campos=("pesonac",))
    reg = replace(eevv.REGISTRO, formas=(replace(forma, instancias=(mal_escrita,)),), casos_legitimos=())
    errores = verificar_campos(reg, esquema_declarado(DDI, "F35"))
    assert errores == ["[Z1_mal_escrita] el campo 'pesonac' no existe en la fuente"]


@pytest.mark.parametrize("var,faltantes", sorted(eevv.CODIGOS_FALTANTES.items()))
def test_codigos_de_faltante_estan_declarados_en_el_ddi(var, faltantes):
    assert var in F35, f"{var} no esta en F35"
    declarados = _codigos(var)
    assert faltantes <= declarados, f"{var}: {faltantes - declarados} no figura en el DDI"


def test_dominio_de_sexo_es_el_declarado():
    assert eevv.DOMINIO_SEXO == _codigos("sexo")


def test_pares_de_gestacion_usan_codigos_declarados():
    usados_t = {a for a, _ in eevv.PARES_GES_VALIDOS}
    usados_c = {b for _, b in eevv.PARES_GES_VALIDOS}
    assert usados_t <= _codigos("t_ges") and usados_c <= _codigos("t_ges_agru_cie")


def test_niveles_de_posgrado_son_maestria_y_doctorado():
    etiquetas = {int(c): e for c, e in F35["niv_edum"].categorias if c.isdigit()}
    assert {etiquetas[n] for n in eevv.NIVELES_POSGRADO} == {"Maestría", "Doctorado"}


def test_tope_de_consultas_coincide_con_el_ddi():
    validos = _codigos("numconsul") - eevv.CODIGOS_FALTANTES["numconsul"]
    assert max(validos) == eevv.MAX_CONSULTAS_DOCUMENTADO


def test_normalizar_unifica_representacion():
    import pandas as pd

    crudo = pd.DataFrame({"PESO_NAC": [5.0, None], "COD_DPTO": ["05", "11"]})
    limpio = normalizar(crudo)
    assert list(limpio.columns) == ["peso_nac", "cod_dpto"]
    assert limpio["peso_nac"].tolist() == ["5", None]
    assert limpio["cod_dpto"].tolist() == ["5", "11"]


@pytest.mark.parametrize("var", sorted(eevv.DOMINIOS_DECLARADOS))
def test_dominio_declarado_es_exactamente_el_del_ddi(var):
    """F12 afirma leer el dominio del instrumento: debe ser el del instrumento, ni mas ni menos."""
    assert eevv.DOMINIOS_DECLARADOS[var] == _codigos(var)


def test_localizadores_de_dominio_apuntan_a_la_variable_correcta():
    for inst in eevv.F12.instancias:
        if inst.id.endswith("_dominio_declarado"):
            campo = inst.campos[0]
            assert F35[campo].id in inst.fuente.localizador, inst.id
