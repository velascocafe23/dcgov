"""La superficie de autoria: contexto, filtro de forma, censo, revision y contrato.

Las pruebas que importan son las negativas. El valor del proceso esta en lo que
rechaza, asi que cada forma conocida de colar una regla sin procedencia tiene su
caso: citas inventadas, columnas que no existen, expresiones que no son
condiciones, reglas que el censo refuta y aceptaciones que se saltan el censo.
"""

import textwrap
from pathlib import Path

import pandas as pd
import pytest

from dcgov.autoria import (
    EXIGENCIA_PROCEDENCIA,
    INSTRUCCION_BASE,
    ProponenteFijo,
    Superficie,
    aplicador_duckdb,
    censar,
    contexto_desde_ddi,
    decidir,
    parsear,
)
from dcgov.contrato import cargar, reglas_dqx, validar
from dcgov.lineas_base.spark import INSTRUCCION_L5

RAIZ = Path(__file__).resolve().parents[1]
DDI = RAIZ / "docs/fuentes/COL-DANE-EEVV-2023.xml"
COLUMNAS = ("tipo_parto", "aten_par", "sit_parto", "n_hijosv", "n_emb", "mul_parto", "mes", "sexo")
LOCALIZADORES = {"V1794", "V1790", "V1783", "V1809", "V1811", "V1795", "V1789"}

BUENA = """
- descripcion: Un parto por cesarea no puede haber sido atendido por una partera en un domicilio.
  dimension: consistency
  columnas: [tipo_parto, aten_par, sit_parto]
  citas:
    - localizador: V1794
      texto: "Tipo de parto de este nacimiento: 2 = Cesarea"
    - localizador: V1790
      texto: "El parto fue atendido por: 5 = Partera"
    - localizador: V1783
      texto: "Sitio de la Parto: 2 = Domicilio"
  expresion: "NOT (tipo_parto = '2' AND aten_par = '5' AND sit_parto = '2')"
"""


@pytest.fixture
def corpus():
    """Corpus limpio en miniatura: ninguna fila viola la regla buena."""
    return pd.DataFrame(
        {
            "tipo_parto": ["1", "2", "1", "2", "1"],
            "aten_par": ["1", "1", "5", "1", "5"],
            "sit_parto": ["1", "1", "2", "1", "2"],
            "n_hijosv": ["1", "2", "1", "3", "1"],
            "n_emb": ["1", "2", "1", "3", "1"],
            "mul_parto": ["1", "1", "1", "1", "1"],
            "mes": ["1", "6", "12", "3", "9"],
            "sexo": ["1", "2", "1", "2", "1"],
        }
    )


@pytest.fixture
def contexto():
    return contexto_desde_ddi(DDI, "F35", COLUMNAS)


def _una(texto, columnas=COLUMNAS, locs=LOCALIZADORES):
    return parsear(textwrap.dedent(texto), columnas, locs)[0]


# -- el contexto base: lo unico que ve el proponente -------------------------------


def test_el_contexto_entrega_la_documentacion_y_el_esquema_y_nada_mas(contexto):
    prompt = contexto.prompt()
    assert "n_hijosv" in prompt and "Numero de hijos nacidos vivos" in prompt.replace("ú", "u")
    assert len(contexto.huella_entrada) == 64
    prohibidas = ("taxonom", "instancia", "ledger", "inyec", "corromp", "trampa", "oracul", "B8", "F12")
    assert not any(p in prompt.lower() for p in prohibidas)


def test_l4_y_l5_comparten_el_enunciado_del_problema(contexto):
    """Si el encabezado difiere, la diferencia medida podria venir del enunciado."""
    assert INSTRUCCION_L5 == INSTRUCCION_BASE
    assert contexto.prompt(con_procedencia=False).startswith(INSTRUCCION_BASE)
    solo_en_l4 = contexto.prompt().replace(contexto.prompt(con_procedencia=False), "")
    assert solo_en_l4.strip() == EXIGENCIA_PROCEDENCIA.strip()


def test_la_huella_cambia_si_cambia_lo_que_recibe_el_modelo(contexto):
    otro = contexto_desde_ddi(DDI, "F35", (*COLUMNAS, "peso_nac"))
    assert contexto.huella_entrada != otro.huella_entrada
    assert contexto.huella_documento == otro.huella_documento


# -- filtro de forma: se descarta, no se enmienda -----------------------------------


def test_una_propuesta_bien_formada_pasa_el_filtro():
    p = _una(BUENA)
    assert p.viable and p.multicampo
    assert p.localizadores == ["V1794", "V1790", "V1783"]


@pytest.mark.parametrize(
    "viejo,nuevo,motivo",
    [
        ("localizador: V1794", "localizador: V9999", "localizadores inexistentes"),
        ("columnas: [tipo_parto, aten_par, sit_parto]", "columnas: [no_existe]", "columnas inexistentes"),
        ("dimension: consistency", "dimension: exactitud", "fuera del estándar"),
        ('texto: "Tipo de parto de este nacimiento: 2 = Cesarea"', 'texto: "x"', "cita sin texto"),
        ("citas:", "citas_omitidas:", "sin cita del documento"),
    ],
)
def test_una_propuesta_sin_procedencia_se_descarta(viejo, nuevo, motivo):
    p = _una(BUENA.replace(viejo, nuevo))
    assert not p.viable
    assert motivo in p.descarte


def test_la_expresion_debe_ser_una_condicion_sobre_la_fila():
    """Una expresion que consulta o modifica no es una regla de calidad."""
    p = _una(BUENA.replace('"NOT (tipo_parto', '"(SELECT 1) = 1 OR NOT (tipo_parto'))
    assert not p.viable and "condición sobre la fila" in p.descarte


def test_la_expresion_no_puede_usar_columnas_que_no_declara():
    """Sin esto, la evaluacion por fila no sabria que columnas mira la regla."""
    p = _una(BUENA.replace("columnas: [tipo_parto, aten_par, sit_parto]", "columnas: [tipo_parto]"))
    assert not p.viable and "no declaradas" in p.descarte


def test_el_yaml_envuelto_en_una_valla_de_codigo_se_entiende():
    assert parsear(f"Aqui van:\n```yaml\n{BUENA}```\n", COLUMNAS, LOCALIZADORES)[0].viable


def test_una_frase_antes_del_yaml_sin_valla_no_lo_invalida():
    """Así murió la primera autoría con respuesta de la sesión 8: una frase de
    cortesía, y debajo la lista, sin valla de código."""
    assert parsear(f"Aquí están las reglas propuestas:\n{BUENA}", COLUMNAS, LOCALIZADORES)[0].viable
    assert parsear(f"Claro.\n\nreglas:\n{BUENA}", COLUMNAS, LOCALIZADORES)[0].viable


def test_una_respuesta_que_no_es_yaml_falla_con_su_motivo():
    with pytest.raises(ValueError, match="no es YAML|no es una lista"):
        parsear("lo siento, no puedo ayudarte con eso", COLUMNAS, LOCALIZADORES)


# -- el censo: el documento propone y los datos refutan -----------------------------


def test_el_censo_avala_una_regla_que_los_datos_sostienen(corpus):
    p = _una(BUENA)
    c = censar(p, aplicador_duckdb(corpus), "corpus de prueba")
    assert (c["evaluables"], c["violacionesNativas"], c["veredicto"]) == (5, 0, "aceptada")


def test_el_censo_devuelve_a_revision_la_regla_que_los_datos_refutan(corpus):
    """El caso B8: la regla parece obvia, cita el documento y es falsa."""
    p = _una(
        """
        - descripcion: Los hijos nacidos vivos no pueden superar al numero de embarazos.
          dimension: consistency
          columnas: [n_hijosv, n_emb]
          citas:
            - localizador: V1809
              texto: "Numero de hijos nacidos vivos que ha tenido la madre, incluido el presente"
            - localizador: V1811
              texto: "Numero de embarazos, incluido el presente"
          expresion: "TRY_CAST(n_hijosv AS INT) <= TRY_CAST(n_emb AS INT)"
        """
    )
    gemelos = corpus.copy()
    gemelos.loc[0, ["n_hijosv", "n_emb", "mul_parto"]] = ["2", "1", "2"]
    c = censar(p, aplicador_duckdb(gemelos), "corpus con un parto multiple")
    assert c["violacionesNativas"] == 1 and c["veredicto"] == "revisar"


def test_una_expresion_que_el_motor_rechaza_descarta_la_propuesta(corpus):
    p = _una(BUENA.replace('"NOT (tipo_parto', '"NOT (tipo_parto ?? '))
    censar(p, aplicador_duckdb(corpus), "m")
    assert not p.viable and "no se puede ejecutar" in p.descarte


def test_una_regla_que_ningun_registro_puede_evaluar_no_sirve(corpus):
    p = _una(BUENA.replace('"NOT (tipo_parto', '"NULL IS NULL AND NULL AND NOT (tipo_parto'))
    c = censar(p, aplicador_duckdb(corpus), "m")
    assert c["evaluables"] == 0 and not p.viable


def test_el_censo_cuenta_como_dqx_marca(corpus):
    """DQX falla la fila cuando la expresion es FALSE y la ignora cuando es NULL.

    El corpus tiene tres filas con sexo 1 y dos con sexo 2: la expresion es nula
    en las primeras, que no son evaluables, y falsa en las segundas, que violan.
    """
    p = _una(
        """
        - descripcion: Expresion de prueba de la logica de tres valores del censo.
          dimension: consistency
          columnas: [sexo]
          citas:
            - localizador: V1789
              texto: "Mes de la ocurrencia"
          expresion: "CASE WHEN sexo = '1' THEN NULL ELSE false END"
        """
    )
    c = censar(p, aplicador_duckdb(corpus), "m")
    assert (c["evaluables"], c["violacionesNativas"]) == (2, 2)


def test_el_censo_devuelve_a_revision_una_regla_que_casi_no_mira_nada(corpus):
    """La regla que gobierna poco y lo dice con una tasa de cero (hallazgo T-07).

    La expresion solo decide sobre las dos filas con sexo 2, y en ellas se
    cumple: su tasa de violacion es cero y antes de la ronda 1 del comite habria
    pasado la compuerta. Las otras tres pasarian a Silver sin que regla alguna
    las mirara, y ninguna metrica lo registraria.
    """
    p = _una(
        """
        - descripcion: Expresion que solo decide sobre una parte pequena del corpus.
          dimension: consistency
          columnas: [sexo]
          citas:
            - localizador: V1789
              texto: "Mes de la ocurrencia"
          expresion: "CASE WHEN sexo = '1' THEN NULL ELSE true END"
        """
    )
    c = censar(p, aplicador_duckdb(corpus), "m")
    assert c["tasa"] == 0.0, "la tasa de violacion no delata el problema: por eso hace falta la cobertura"
    assert c["coberturaEvaluable"] < 0.5
    assert c["noEvaluables"] == c["filas"] - c["evaluables"] > 0
    assert c["veredicto"] == "revisar"
    assert "sin ser mirado" in c["motivo"]


def test_el_censo_avala_la_regla_que_decide_sobre_todo_el_corpus(corpus):
    """La otra cara: una cobertura completa no debe penalizarse."""
    p = _una(BUENA)
    c = censar(p, aplicador_duckdb(corpus), "m")
    assert c["coberturaEvaluable"] == 1.0
    assert c["noEvaluables"] == 0
    assert c["veredicto"] == "aceptada" and c["motivo"] == ""


# -- la revision: nada entra sin decision ------------------------------------------


def test_no_se_acepta_una_propuesta_que_el_censo_devuelve_a_revision(corpus):
    p = _una(BUENA)
    censar(p, aplicador_duckdb(corpus), "m")
    p.censo["veredicto"] = "revisar"
    with pytest.raises(ValueError, match="devuelve a revision"):
        decidir(p, "aceptada", "r", "la quiero igual")


def test_no_se_acepta_una_propuesta_descartada_por_forma():
    p = _una(BUENA.replace("localizador: V1794", "localizador: V9999"))
    with pytest.raises(ValueError, match="descartada"):
        decidir(p, "aceptada", "r", "la quiero igual")


def test_la_revision_exige_justificacion_escrita(corpus):
    p = _una(BUENA)
    censar(p, aplicador_duckdb(corpus), "m")
    with pytest.raises(ValueError, match="justificacion"):
        decidir(p, "aceptada", "r", "ok")


# -- el recorrido completo ----------------------------------------------------------


def _superficie(contexto, corpus, respuesta=BUENA):
    s = Superficie(
        contexto, ProponenteFijo(textwrap.dedent(respuesta)), aplicador_duckdb(corpus), muestra="prueba"
    )
    return s.proponer(localizadores=LOCALIZADORES).censar()


def test_el_recorrido_completo_produce_un_contrato_valido(contexto, corpus, tmp_path):
    s = _superficie(contexto, corpus).revisar_automatico(
        "Sebastián Velasco Ardila", "Censo sin violaciones nativas."
    )
    contrato = s.publicar("eevv_2023", "urn-dcgov-prueba", "Prueba")
    assert validar(contrato, DDI) == []

    regla = contrato["schema"][0]["quality"][0]
    assert regla["id"] == "dcgov-R001"
    citas = {c["url"].split("#")[-1] for c in regla["authoritativeDefinitions"]}
    assert citas == {"V1794", "V1790", "V1783"}
    autoria = next(c for c in regla["customProperties"] if c["property"] == "dcgovAutoria")
    assert autoria["value"]["huellaEntrada"] == contexto.huella_entrada

    compiladas = reglas_dqx(contrato)
    assert compiladas[0]["check"]["arguments"]["columns"] == ["tipo_parto", "aten_par", "sit_parto"]


def test_el_contrato_publicado_se_relee_igual(contexto, corpus, tmp_path):
    from dcgov.autoria import escribir

    s = _superficie(contexto, corpus).revisar_automatico("r", "Censo sin violaciones nativas.")
    ruta = escribir(s.publicar("eevv_2023", "urn-dcgov-prueba", "Prueba"), tmp_path / "c.yaml")
    assert validar(cargar(ruta), DDI) == []


def test_una_regla_de_una_sola_columna_va_al_nivel_de_la_columna(contexto, corpus):
    s = _superficie(
        contexto,
        corpus,
        """
        - descripcion: El mes de ocurrencia debe ser uno de los doce meses del instrumento.
          dimension: conformity
          columnas: [mes]
          citas:
            - localizador: V1789
              texto: "Mes de la ocurrencia"
          expresion: "TRY_CAST(mes AS INT) BETWEEN 1 AND 12"
        """,
    ).revisar_automatico("r", "Dominio declarado por el instrumento.")
    contrato = s.publicar("eevv_2023", "urn-dcgov-prueba", "Prueba")
    assert "quality" not in contrato["schema"][0]
    mes = next(p for p in contrato["schema"][0]["properties"] if p["name"] == "mes")
    assert mes["quality"][0]["id"] == "dcgov-R001"
    assert validar(contrato, DDI) == []


def test_lo_rechazado_queda_en_el_acta_y_fuera_del_contrato(contexto, corpus):
    respuesta = BUENA + BUENA.replace("localizador: V1794", "localizador: V9999")
    s = _superficie(contexto, corpus, respuesta).revisar_automatico("r", "Revision automatica por censo.")
    assert s.conteo() == {"aceptada": 1, "revisar": 0, "descartada": 1}
    contrato = s.publicar("eevv_2023", "urn-dcgov-prueba", "Prueba")
    assert len(contrato["schema"][0]["quality"]) == 1

    acta = s.acta()
    assert len(acta["propuestas"]) == 2
    rechazada = acta["propuestas"][1]
    assert rechazada["revision"]["decision"] == "rechazada"
    assert "V9999" in rechazada["descarte"]
    assert acta["corrida"]["huella_entrada"] == contexto.huella_entrada


def test_el_proponente_recibe_el_contexto_base_y_nada_mas(contexto, corpus):
    s = _superficie(contexto, corpus)
    assert s.proponente.recibido == contexto.prompt()


def test_sin_datos_no_hay_compuerta(contexto):
    """El censo no es opcional: sin aplicador, el proceso se detiene."""
    s = Superficie(contexto, ProponenteFijo(BUENA), muestra="m")
    s.proponer(localizadores=LOCALIZADORES)
    with pytest.raises(ValueError, match="sin datos reales"):
        s.censar()


# -- procedencia real: la cita tiene que estar en el documento ----------------------


def test_una_cita_que_el_documento_no_dice_descarta_la_propuesta(contexto):
    """El fallo que dejaria sin sentido al proceso: procedencia bien formada e inventada."""
    inventada = BUENA.replace(
        '"Tipo de parto de este nacimiento: 2 = Cesarea"',
        '"El DANE prohibe expresamente los partos en domicilio desde 1998"',
    )
    p = parsear(textwrap.dedent(inventada), COLUMNAS, LOCALIZADORES, contexto.texto_ddi)[0]
    assert not p.viable and "no aparece en el documento" in p.descarte


def test_una_cita_literal_del_documento_pasa(contexto):
    p = parsear(textwrap.dedent(BUENA), COLUMNAS, LOCALIZADORES, contexto.texto_ddi)[0]
    assert p.viable, p.descarte


def test_la_cita_tolera_tildes_y_puntuacion_pero_no_contenido(contexto):
    """Una tilde cambiada no invalida una cita; una afirmacion distinta si."""
    sin_tildes = BUENA.replace(
        '"El parto fue atendido por: 5 = Partera"', '"el parto fue atendido por, 5 = partera"'
    )
    assert parsear(textwrap.dedent(sin_tildes), COLUMNAS, LOCALIZADORES, contexto.texto_ddi)[0].viable


def test_cada_columna_que_la_regla_relaciona_necesita_su_sustento():
    """Tres columnas y una sola cita: dos variables entrarian sin procedencia."""
    una_sola = (
        BUENA.split("    - localizador: V1790")[0]
        + "  expresion: \"NOT (tipo_parto = '2' AND aten_par = '5' AND sit_parto = '2')\""
    )
    p = _una(una_sola)
    assert not p.viable and "cada una necesita su sustento" in p.descarte


def test_la_columna_no_declarada_se_detecta_sin_importar_mayusculas():
    """Los motores SQL no distinguen mayusculas; el filtro tampoco puede."""
    p = _una(BUENA.replace('"NOT (tipo_parto', "\"SEXO = '1' AND NOT (tipo_parto"))
    assert not p.viable and "sexo" in p.descarte


def test_un_valor_entre_comillas_no_es_una_columna():
    """Sin esto, comparar contra el literal 'mes' se leeria como usar la columna mes."""
    p = _una(BUENA.replace('"NOT (tipo_parto', "\"sit_parto <> 'mes' AND NOT (tipo_parto"))
    assert p.viable, p.descarte


def test_el_censo_exige_una_condicion_booleana(corpus):
    """Una expresion que no decide nada no es una regla."""
    p = _una(
        """
        - descripcion: Expresion que devuelve un numero en vez de una condicion.
          dimension: conformity
          columnas: [mes]
          citas:
            - localizador: V1789
              texto: "Mes de la ocurrencia"
          expresion: "CAST(mes AS INT)"
        """
    )
    censar(p, aplicador_duckdb(corpus), "m")
    assert not p.viable and "booleana" in p.descarte


# -- Enmienda 4: vacuidad, duplicados, pasada de pares y autocritica ---------------

PARES = """
- descripcion: Si hay un solo hijo nacido vivo, no puede haber mas embarazos que uno.
  dimension: consistency
  columnas: [n_hijosv, n_emb]
  citas:
    - localizador: V1809
      texto: "Numero de hijos nacidos vivos que ha tenido la madre, incluido el presente"
    - localizador: V1811
      texto: "Numero de embarazos"
  expresion: "n_hijosv IS NULL OR n_emb IS NULL OR TRY_CAST(n_hijosv AS INT) <= TRY_CAST(n_emb AS INT)"
"""

VACUA = BUENA.replace(
    "\"NOT (tipo_parto = '2' AND aten_par = '5' AND sit_parto = '2')\"",
    "\"tipo_parto != '2' OR tipo_parto = '2'\"",
)


def test_una_expresion_que_se_cumple_en_toda_fila_no_entra():
    """La propuesta 43 de la sesión 8: una tautología que el censo no distingue
    de una regla correcta."""
    from dcgov.autoria.propuesta import es_vacua

    assert es_vacua("n_hijosv != '1' OR n_hijosv = '1'")
    assert es_vacua("(n_emb IS NULL) OR (n_emb IS NOT NULL)")
    assert not es_vacua("n_hijosv = '1' OR n_hijosv = '2'")
    assert not es_vacua("NOT (tipo_parto = '2' AND aten_par = '5')")
    p = _una(VACUA)
    assert not p.viable and "toda fila" in p.descarte


def test_una_propuesta_que_repite_la_expresion_de_otra_se_descarta():
    """Las propuestas 37 y 42 de la sesión 8 repetían la 15 y la 13 con otro nombre."""
    dos = BUENA + BUENA.replace("Un parto por cesarea", "Cesarea con partera en casa")
    props = parsear(dos, COLUMNAS, LOCALIZADORES)
    assert props[0].viable
    assert not props[1].viable and "repite la expresión de la propuesta 1" in props[1].descarte


def test_la_pasada_de_pares_pide_relaciones_sin_nombrar_variables(contexto):
    from dcgov.autoria.contexto import PETICION_DE_PARES

    texto = contexto.prompt_de_pares()
    assert texto.startswith(contexto.prompt()) and texto.endswith(PETICION_DE_PARES)
    prohibidas = ("instancia", "taxonom", "ledger", "inyec", "corromp", "trampa", "B8", "oracul")
    assert not any(x.lower() in PETICION_DE_PARES.lower() for x in prohibidas)
    for col in COLUMNAS:
        assert col not in PETICION_DE_PARES


def test_la_pasada_de_pares_incorpora_y_registra_su_huella(contexto, corpus):
    s = Superficie(contexto, ProponenteFijo(BUENA, PARES), aplicador_duckdb(corpus), muestra="prueba")
    s.proponer(localizadores=LOCALIZADORES).proponer_pares().censar()
    assert [p.paso for p in s.propuestas] == ["individual", "pares"]
    assert all(p.viable for p in s.propuestas)
    llamadas = s.corrida.resumen()["llamadas"]
    assert [x["paso"] for x in llamadas] == ["individual", "pares"]
    assert llamadas[0]["huella_entrada"] != llamadas[1]["huella_entrada"]
    assert "huella_conjunto" in s.corrida.resumen()


def test_la_autocritica_devuelve_solo_los_descartes_de_forma_y_la_compuerta_vuelve_a_decidir(
    contexto, corpus
):
    """El modelo ve su regla y el motivo sintáctico, nada más; y lo reescrito
    pasa por la misma compuerta."""
    con_cast = BUENA.replace(
        "\"NOT (tipo_parto = '2' AND aten_par = '5' AND sit_parto = '2')\"",
        "\"CAST(tipo_parto AS INT) <> 2 OR aten_par <> '5' OR sit_parto <> '2'\"",
    )
    inventada = BUENA.replace(
        "Sitio de la Parto: 2 = Domicilio", "el manual prohibe partos en casa con partera"
    )
    reescrita = BUENA.replace(
        "\"NOT (tipo_parto = '2' AND aten_par = '5' AND sit_parto = '2')\"",
        "\"TRY_CAST(tipo_parto AS INT) <> 2 OR aten_par <> '5' OR sit_parto <> '2'\"",
    )
    prop = ProponenteFijo(con_cast + inventada, reescrita)
    s = Superficie(contexto, prop, aplicador_duckdb(corpus), muestra="prueba")
    s.proponer(localizadores=LOCALIZADORES).reescribir_descartadas().censar()

    pasos = [(p.paso, p.viable) for p in s.propuestas]
    assert pasos == [("individual", False), ("individual", False), ("reescrita", True)]
    pedido = prop.recibidos[-1]
    assert "TRY_CAST" in pedido and "CAST(tipo_parto" in pedido, (
        "la descartada por forma vuelve con su motivo"
    )
    assert "partos en casa con partera" not in pedido, "la cita inventada NO se devuelve al modelo"
    assert "censo" not in pedido.lower().split("reescribe")[-1]


def test_sin_descartes_de_forma_la_autocritica_no_llama_al_modelo(contexto, corpus):
    prop = ProponenteFijo(BUENA)
    s = Superficie(contexto, prop, aplicador_duckdb(corpus), muestra="prueba")
    s.proponer(localizadores=LOCALIZADORES).reescribir_descartadas()
    assert len(prop.recibidos) == 1
    assert s.corrida.resumen()["llamadas"][-1] == {
        "paso": "reescritura",
        "huella_entrada": s.corrida.resumen()["llamadas"][-1]["huella_entrada"],
        "caracteres_entrada": 0,
        "segundos": 0.0,
        "propuestas": 0,
    }


# -- Enmienda 5: el umbral es por celda ------------------------------------------


def test_el_umbral_del_censo_se_reparte_entre_las_columnas_de_la_regla():
    from types import SimpleNamespace

    from dcgov.autoria.censo import UMBRAL, umbral_efectivo

    assert umbral_efectivo(SimpleNamespace(columnas=["a"])) == UMBRAL
    assert umbral_efectivo(SimpleNamespace(columnas=["a", "b"])) == UMBRAL / 2
    assert umbral_efectivo(SimpleNamespace(columnas=[])) == UMBRAL


def test_una_regla_de_dos_columnas_con_0_7_por_ciento_vuelve_a_revision(contexto):
    """La familia n_hijosv × fecha_nacm de la sesión 9: 0,72 % de violaciones
    nativas, por debajo del 1 % y por encima del 0,5 % que le corresponde."""
    import pandas as pd

    from dcgov.autoria import aplicador_duckdb

    n = 1000
    datos = pd.DataFrame(
        {
            "tipo_parto": ["1"] * n,
            "aten_par": ["1"] * n,
            "sit_parto": ["1"] * n,
            "n_hijosv": ["2"] * n,
            "n_emb": ["2"] * 993 + ["1"] * 7,  # 7 de 1000 = 0,7 %
            "mul_parto": ["1"] * n,
            "mes": ["1"] * n,
            "sexo": ["1"] * n,
        }
    )
    dos = BUENA.replace("columnas: [tipo_parto, aten_par, sit_parto]", "columnas: [n_hijosv, n_emb]").replace(
        "\"NOT (tipo_parto = '2' AND aten_par = '5' AND sit_parto = '2')\"",
        '"TRY_CAST(n_emb AS INT) >= TRY_CAST(n_hijosv AS INT)"',
    )
    s = Superficie(contexto, ProponenteFijo(dos), aplicador_duckdb(datos), muestra="prueba")
    s.proponer(localizadores=LOCALIZADORES).censar()
    p = s.propuestas[0]
    assert p.viable and p.censo["umbral"] == 0.005
    assert p.censo["veredicto"] == "revisar", p.censo


# -- Enmienda 5: el manual del RUAF-ND como segundo documento --------------------

MANUAL_TXT = RAIZ / "docs/fuentes/MINSALUD-RUAF-ND.nacimientos.txt"

CON_MANUAL = """
- descripcion: Si la madre ha tenido un solo hijo nacido vivo, no hay fecha de un hijo anterior.
  dimension: consistency
  columnas: [n_hijosv, mes]
  citas:
    - localizador: R30
      texto: "Este dato solo se registra si en la variable número de hijos nacidos vivos es mayor a 1"
    - localizador: V1789
      texto: "Mes de la ocurrencia"
  expresion: "n_hijosv IS NULL OR n_hijosv = '' OR n_hijosv != '1' OR mes IS NOT NULL"
"""


@pytest.fixture
def contexto_con_manual():
    from dcgov.autoria.contexto import manual_ruaf

    return contexto_desde_ddi(DDI, "F35", COLUMNAS, adicionales=[manual_ruaf(MANUAL_TXT)])


def test_el_manual_viaja_tras_el_ddi_con_sus_localizadores(contexto_con_manual, contexto):
    texto = contexto_con_manual.prompt()
    assert texto.startswith(contexto.prompt()[: len(INSTRUCCION_BASE) + 100])
    assert "DOCUMENTO ADICIONAL" in texto and "## R30 ·" in texto
    assert contexto_con_manual.adicionales[0].localizadores[:3] == ("R1", "R2", "R3")
    assert len(contexto_con_manual.adicionales[0].localizadores) == 41
    assert contexto_con_manual.huella_entrada != contexto.huella_entrada


def test_una_cita_del_manual_se_coteja_contra_el_manual_y_no_contra_el_ddi(contexto_con_manual, corpus):
    s = Superficie(
        contexto_con_manual, ProponenteFijo(CON_MANUAL), aplicador_duckdb(corpus), muestra="prueba"
    )
    s.proponer(localizadores=LOCALIZADORES).censar()
    p = s.propuestas[0]
    assert p.viable, p.descarte
    # La misma cita con localizador del DDI es una procedencia falsa: la frase no esta en el DDI.
    s2 = Superficie(
        contexto_con_manual,
        ProponenteFijo(CON_MANUAL.replace("localizador: R30", "localizador: V1809")),
        aplicador_duckdb(corpus),
        muestra="prueba",
    )
    s2.proponer(localizadores=LOCALIZADORES)
    assert not s2.propuestas[0].viable and "no aparece en el documento" in s2.propuestas[0].descarte


def test_el_contrato_con_manual_declara_la_fuente_y_valida(contexto_con_manual, corpus):
    from dcgov.contrato import validar

    s = Superficie(
        contexto_con_manual, ProponenteFijo(CON_MANUAL), aplicador_duckdb(corpus), muestra="prueba"
    )
    s.proponer(localizadores=LOCALIZADORES).censar().revisar_automatico(
        revisor="prueba",
        justificacion="protocolo de evaluacion, acepta lo que el censo avala",
        modo="evaluacion",
    )
    contrato = s.publicar(tabla="t", identificador="urn-t", nombre="t")
    fuentes = next(
        cp["value"] for cp in contrato["customProperties"] if cp["property"] == "dcgovFuentesAdicionales"
    )
    assert fuentes[0]["documento"] == "MINSALUD-RUAF-ND.nacimientos.txt" and fuentes[0]["prefijo"] == "R"
    regla = contrato["schema"][0]["quality"][0]
    urls = [d["url"] for d in regla["authoritativeDefinitions"]]
    assert "docs/fuentes/MINSALUD-RUAF-ND.nacimientos.txt#R30" in urls
    assert "docs/fuentes/COL-DANE-EEVV-2023.xml#V1789" in urls
    assert validar(contrato, DDI) == []
    # Un localizador R que el manual no tiene lo rechaza el validador.
    regla["customProperties"][0]["value"] = ["R99", "V1789"]
    assert any("R99" in d for d in validar(contrato, DDI))
