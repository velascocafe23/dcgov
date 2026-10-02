"""El lenguaje de contratos: ODCS v3.1.0 con perfil de procedencia."""

import copy
import json
from pathlib import Path

import pytest

from dcgov.contrato import PERFIL, cargar, construir_regla, enriquecer, reglas_dqx, validar

RAIZ = Path(__file__).resolve().parents[1]
DDI = RAIZ / "docs/fuentes/COL-DANE-EEVV-2023.xml"
EJEMPLO = RAIZ / "contratos/eevv_2023/ejemplo_lenguaje.odcs.yaml"
DQX_REAL = RAIZ / "tests/fixtures/dqx_0_16_ejemplo_lenguaje.json"


@pytest.fixture
def contrato():
    return cargar(EJEMPLO)


def _regla(c, rid):
    for esquema in c["schema"]:
        for r in esquema.get("quality") or []:
            if r.get("id") == rid:
                return r
        for p in esquema["properties"]:
            for r in p.get("quality") or []:
                if r.get("id") == rid:
                    return r
    raise KeyError(rid)


def _prop(regla, nombre):
    return next(cp for cp in regla["customProperties"] if cp["property"] == nombre)


def test_el_ejemplo_es_odcs_valido_y_cumple_el_perfil(contrato):
    assert validar(contrato, DDI) == []


def test_la_compilacion_local_es_identica_a_la_de_dqx(contrato):
    """Salida real de DQX 0.16 guardada en la sesion 5: CI no necesita Databricks."""
    real = json.loads(DQX_REAL.read_text(encoding="utf-8"))
    norm = lambda rs: sorted(json.dumps(r, sort_keys=True, ensure_ascii=False) for r in rs)  # noqa: E731
    assert norm(reglas_dqx(contrato)) == norm(real)


def test_enriquecer_lleva_la_procedencia_a_los_resultados(contrato):
    real = json.loads(DQX_REAL.read_text(encoding="utf-8"))
    enriquecidas = {r["name"]: r["user_metadata"] for r in enriquecer(real, contrato)}
    assert enriquecidas["dcgov_r002"]["dcgov_rule_id"] == "dcgov-R002"
    assert enriquecidas["dcgov_r002"]["dcgov_localizadores"] == "V1809,V1811,V1795"
    assert enriquecidas["dcgov_r002"]["contract_id"] == contrato["id"]
    assert all(m["dcgov_perfil"] == PERFIL for m in enriquecidas.values())


def test_no_se_ejecuta_una_regla_sin_procedencia(contrato):
    with pytest.raises(ValueError, match="sin contraparte"):
        enriquecer([{"name": "regla_huerfana", "check": {}}], contrato)


@pytest.mark.parametrize(
    "romper,esperado",
    [
        (lambda r: r.pop("authoritativeDefinitions"), "authoritativeDefinitions"),
        (lambda r: _prop(r, "dcgovLocalizadores").__setitem__("value", ["V9999"]), "no existe en el fichero"),
        (lambda r: _prop(r, "dcgovCenso")["value"].__setitem__("violacionesNativas", 300), "no cuadra"),
        (lambda r: _prop(r, "dcgovRevision")["value"].__setitem__("decision", "rechazada"), "solo entran"),
        (lambda r: r["implementation"].__setitem__("name", "otra_cosa"), "implementation"),
        (lambda r: r.__setitem__("fuente", "inventada"), "ODCS"),
    ],
)
def test_cada_forma_de_romper_la_procedencia_se_detecta(contrato, romper, esperado):
    romper(_regla(contrato, "dcgov-R002"))
    errores = validar(contrato, DDI)
    assert any(esperado in e for e in errores), errores


def test_aceptada_pese_a_un_censo_que_la_devuelve_a_revision(contrato):
    """El caso de B8 original: 615 de 49.534 (1,24 %) supera el umbral del 1 %."""
    censo = _prop(_regla(contrato, "dcgov-R002"), "dcgovCenso")["value"]
    censo.update(evaluables=49534, violacionesNativas=615, tasa=round(615 / 49534, 6), veredicto="revisar")
    assert any("aceptada con un censo" in e for e in validar(contrato, DDI))


def test_la_cita_debe_ser_de_la_version_del_documento(contrato):
    fuente = next(cp for cp in contrato["customProperties"] if cp["property"] == "dcgovFuente")
    fuente["value"]["huella"] = "0" * 64
    assert any("otra version" in e for e in validar(contrato, DDI))


def test_identificadores_repetidos(contrato):
    otra = copy.deepcopy(_regla(contrato, "dcgov-R001"))
    contrato["schema"][0]["quality"].append(otra)
    assert any("repetido" in e for e in validar(contrato, DDI))


def test_contrato_sin_perfil_o_sin_reglas():
    vacio = {"apiVersion": "v3.1.0", "kind": "DataContract", "id": "x", "version": "1.0.0", "status": "draft"}
    errores = validar(vacio)
    assert any("dcgovPerfil" in e for e in errores)
    assert any("no tiene reglas" in e for e in errores)


APGAR = [str(i) for i in range(1, 11)] + ["99"]


def test_construir_regla_produce_una_regla_valida(contrato):
    nueva = construir_regla(
        4,
        "El Apgar a los cinco minutos debe estar entre 1 y 10 o ser 99.",
        "conformity",
        {
            "function": "is_in_list",
            "arguments": {"column": "apgar2", "allowed": APGAR},
        },
        [("docs/fuentes/COL-DANE-EEVV-2023.xml#V1797", "Apgar a los cinco minutos: 01 a 10, 99")],
        ["V1797"],
        {
            "muestra": "m",
            "evaluables": 100,
            "violacionesNativas": 0,
            "tasa": 0.0,
            "umbral": 0.01,
            "veredicto": "aceptada",
        },
        {"decision": "aceptada", "revisor": "r", "fecha": "2026-09-18", "justificacion": "dominio declarado"},
        {"origen": "llm", "modelo": "databricks/databricks-claude-sonnet-4-5", "huellaEntrada": "a" * 64},
    )
    contrato["schema"][0]["quality"].append(nueva)
    assert validar(contrato, DDI) == []


def test_cli_valida_el_ejemplo_y_rechaza_uno_roto(tmp_path, capsys):
    import yaml

    from dcgov import cli

    assert cli.main(["validar-contrato", str(EJEMPLO), "--ddi", str(DDI)]) == 0
    roto = cargar(EJEMPLO)
    _regla(roto, "dcgov-R001").pop("authoritativeDefinitions")
    ruta = tmp_path / "roto.yaml"
    ruta.write_text(yaml.safe_dump(roto, allow_unicode=True), encoding="utf-8")
    assert cli.main(["validar-contrato", str(ruta)]) == 1
    assert "defectos" in capsys.readouterr().out


# -- lo que la ronda 1 del comite encontro -----------------------------------------


def test_una_regla_con_cast_desnudo_no_pasa_la_validacion(contrato):
    """Hallazgo T-05: con ANSI activo, un CAST sin TRY_ aborta la carga entera.

    Spark 4 y DBR 17 traen el modo ANSI por defecto. Sobre un microdato
    administrativo, donde los codigos llegan como texto y los centinelas no
    siempre estan declarados, un valor no convertible deja de ser una fila
    desviada y pasa a ser un trabajo caido.
    """
    roto = copy.deepcopy(contrato)
    regla = _regla(roto, "dcgov-R002")
    regla["implementation"]["check"]["arguments"]["expression"] = (
        "CAST(n_hijosv AS INT) <= CAST(n_emb AS INT)"
    )
    defectos = validar(roto)
    assert any("sin TRY_CAST" in d for d in defectos)


@pytest.mark.parametrize(
    "expresion",
    [
        "CAST(n_hijosv AS INT) <= CAST(n_emb AS INT)",
        "n_hijosv::INT <= n_emb::INT",
        "int(n_hijosv) <= int(n_emb)",
        "double(n_hijosv) <= double(n_emb)",
    ],
)
def test_la_guarda_no_se_evita_cambiando_la_sintaxis_de_conversion(contrato, expresion):
    """Hallazgo de la ronda 2: la guarda solo miraba CAST(, y hay tres formas mas."""
    roto = copy.deepcopy(contrato)
    _regla(roto, "dcgov-R002")["implementation"]["check"]["arguments"]["expression"] = expresion
    assert any("sin TRY_CAST" in d for d in validar(roto))


def test_el_ejemplo_usa_try_cast(contrato):
    regla = _regla(contrato, "dcgov-R002")
    expresion = regla["implementation"]["check"]["arguments"]["expression"]
    assert "TRY_CAST" in expresion and "AND CAST(" not in expresion


@pytest.mark.spark
def test_la_compilacion_local_coincide_con_dqx_0_16_de_verdad(contrato):
    """La misma comparacion que la prueba del fixture, pero contra DQX ejecutado.

    El fixture existe para que CI no necesite Databricks, pero un fixture solo
    prueba que alguien lo genero alguna vez. Esta prueba lo regenera: si DQX
    cambia su compilacion, la suite lo nota en la corrida siguiente y no en la
    sustentacion. El comite senalo en la ronda 1 (T-06) que el entorno publicado
    traia DQX 0.13 mientras el informe afirmaba haber verificado contra 0.16.
    """
    from unittest.mock import MagicMock

    pytest.importorskip("pyspark")
    from databricks.labs.dqx.profiler.generator import DQGenerator
    from pyspark.sql import SparkSession

    sesion = (
        SparkSession.builder.master("local[1]")
        .appName("dcgov-dqx")
        .config("spark.ui.enabled", "false")
        .getOrCreate()
    )
    try:
        compiladas = DQGenerator(workspace_client=MagicMock(), spark=sesion).generate_rules_from_contract(
            contract_file=str(EJEMPLO),
            generate_predefined_rules=True,
            process_text_rules=False,
            generate_schema_validation=False,
        )
    finally:
        sesion.stop()

    nombres = {r["name"] for r in reglas_dqx(contrato)}
    reales = [r for r in compiladas if r["name"] in nombres]
    norm = lambda rs: sorted(json.dumps(r, sort_keys=True, ensure_ascii=False) for r in rs)  # noqa: E731
    assert norm(reales) == norm(json.loads(DQX_REAL.read_text(encoding="utf-8")))
    assert norm(reales) == norm(reglas_dqx(contrato))
