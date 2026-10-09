"""La aridad de la regla: cuantas columnas mira, y cuando no se puede saber.

Dos clases de prueba conviven aqui y conviene no confundirlas.

Las que se ejercen sobre `docs/resultados/sesion4/reglas_L*.yaml` comprueban una
afirmacion del trabajo contra el artefacto publicado: que las lineas base que
inducen reglas de los datos no escriben ninguna regla que mire dos columnas. Esa
afirmacion sostiene el capitulo de resultados y hasta ahora nadie la verificaba;
si alguna vez falla, lo que cambia es el documento, no la prueba.

Las demas usan reglas de prueba, nombradas como tales, y comprueban que la
medicion no confunda «no pude leer la regla» con «la regla mira una columna».
Ninguna cifra de esas corresponde a una corrida del experimento.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import pytest

from dcgov.cli import campos_por_instancia
from dcgov.contrato import cargar
from dcgov.contrato.perfil import reglas_dqx
from dcgov.evaluation.adjudicacion import reglas_por_columna
from dcgov.evaluation.aridad import (
    DESCONOCIDO,
    ENTRE_COLUMNAS,
    ORIGEN_ESQUEMA,
    POR_COLUMNA,
    PROCEDENCIA_DECLARADA,
    PROCEDENCIA_OBSERVADA,
    UNA_COLUMNA,
    AridadDeRegla,
    ColumnaNoResuelta,
    LedgerAjeno,
    _columnas_de_ddl,
    _main,
    analizar,
    analizar_corrida,
    aridad_de_regla,
    aridad_de_reglas,
    columnas_declaradas,
    columnas_observadas,
    cruzar,
    indice_por_columna,
    instancias_cubiertas,
    resumen,
    tabla_de_aridad,
    tabla_de_reglas,
)
from dcgov.evaluation.metrics import clasificar
from dcgov.fuentes import esquema_declarado
from dcgov.injection.ledger import Entry, Ledger

RAIZ = Path(__file__).resolve().parents[1]
SESION4 = RAIZ / "docs/resultados/sesion4"
DDI = RAIZ / "docs/fuentes/COL-DANE-EEVV-2023.xml"
CONTRATO = RAIZ / "contratos/eevv_2023/ejemplo_lenguaje.odcs.yaml"


@pytest.fixture(scope="module")
def columnas():
    return esquema_declarado(DDI, "F35")


def regla_de_prueba(funcion: str, argumentos: dict, nombre: str = "PR_prueba", **extra) -> dict:
    return {
        "name": nombre,
        "criticality": "error",
        "check": {"function": funcion, "arguments": argumentos},
        **extra,
    }


# ------------------------------------------------------------------ los YAML publicados


def reglas_publicadas(linea: str) -> list[dict]:
    import yaml

    return yaml.safe_load((SESION4 / f"reglas_{linea}.yaml").read_text(encoding="utf-8"))


def test_ninguna_regla_de_l1_mira_mas_de_una_columna(columnas):
    """La afirmacion central del trabajo, verificada sobre el artefacto publicado.

    L1 es el perfilador de DQX: induce sus reglas de la distribucion observada.
    El trabajo afirma que un mecanismo asi no alcanza los fallos que relacionan
    campos, y la razon por la que no los alcanza es que no escribe ninguna regla
    que mire dos. Eso es lo que se comprueba aqui, regla por regla.
    """
    aridades = aridad_de_reglas(reglas_publicadas("L1"), columnas)
    assert aridades, "reglas_L1.yaml quedo vacio: la prueba pasaria sin comprobar nada"

    anchas = [a for a in aridades if a.aridad is None or a.aridad > 1]
    assert anchas == [], f"L1 tiene reglas de mas de una columna o ilegibles: {anchas}"
    assert {a.aridad for a in aridades} == {1}
    assert {a.alcance for a in aridades} == {UNA_COLUMNA}
    assert all(a.multicampo is False for a in aridades)


def test_l1_no_depende_del_esquema_para_medirse():
    """Las reglas de L1 declaran su columna en el argumento, no en una expresion.

    Importa para la honestidad del resultado anterior: si L1 necesitara el
    esquema del DDI para medirse, el 1 de cada regla seria una lectura
    condicionada a un documento, y la prueba de arriba estaria comprobando que
    se cargo bien el DDI y no que el perfilador escribe reglas univariadas.
    """
    aridades = aridad_de_reglas(reglas_publicadas("L1"), ())
    assert {a.aridad for a in aridades} == {1}


def test_ninguna_regla_de_l2_mira_mas_de_una_columna(columnas):
    aridades = aridad_de_reglas(reglas_publicadas("L2"), columnas)
    assert len(aridades) == 8
    assert {a.aridad for a in aridades} == {1}
    # La unica con limites: is_in_range(mes, 1, 12). Los limites son literales y
    # no columnas, y por eso la regla mide 1 y no 3.
    rango = [a for a in aridades if a.funcion == "is_in_range"]
    assert [a.columnas for a in rango] == [("mes",)]


def test_la_verificacion_de_esquema_de_l3_no_cuenta_como_regla_entre_columnas(columnas):
    """L3 nombra todas las variables del fichero y no relaciona ninguna.

    `has_valid_schema` compara cada columna con su tipo declarado, una por una.
    Contarla como una regla de treinta y nueve campos convertiria a L3 en la
    linea mas multicampo del experimento, que es lo contrario de lo que hace: es
    el error simetrico al de contar una regla ilegible como univariada.

    Son **39** y no 40: el esquema de la regla nombra ademas `row_id`, que es el
    indice posicional que pone este proyecto y no una variable de la fuente. La
    primera version de esta prueba fijaba el 40, y fijaba el numero equivocado.
    """
    (aridad,) = aridad_de_reglas(reglas_publicadas("L3"), columnas)
    assert aridad.funcion == "has_valid_schema"
    assert aridad.aridad == 39
    assert "row_id" in aridad.motivo
    assert aridad.origen == ORIGEN_ESQUEMA
    assert aridad.alcance == POR_COLUMNA
    assert aridad.multicampo is False


def test_la_corrida_publicada_no_cubre_ninguna_instancia_con_una_regla_multicampo(columnas, registro):
    """El cruce sobre la corrida publicada, que es la respuesta al revisor.

    Se afirma sobre el resumen y no sobre un numero suelto para que el dia en que
    entre L4 -que si trae reglas entre campos- la prueba falle y haya que
    actualizarla a conciencia en vez de que el cambio pase inadvertido.
    """
    campos = campos_por_instancia(registro)
    analisis = {a.linea: a for a in analizar_corrida(SESION4, columnas, campos)}
    assert sorted(analisis) == ["L1", "L2", "L3"]

    for linea, a in analisis.items():
        r = a.resumen
        assert r["reglas_multicampo"] == 0, linea
        assert r["reglas_con_aridad_desconocida"] == 0, linea
        assert r["con_relacion_entre_columnas"] == 0, linea
        assert r["multicampo"] == 0, linea
        assert r["sin_juzgar"] == 0, linea

    assert analisis["L1"].resumen["instancias_cubiertas"] == 11
    assert analisis["L2"].resumen["instancias_cubiertas"] == 3
    assert analisis["L3"].resumen["instancias_cubiertas"] == 0


def test_indice_por_columna_concuerda_con_el_de_la_ficha(columnas):
    """La resolucion de aridad ve todas las columnas que la ficha ya indexaba."""
    reglas = reglas_publicadas("L1")
    indice = indice_por_columna(reglas, aridad_de_reglas(reglas, columnas))
    assert set(reglas_por_columna(reglas)) <= set(indice)
    assert len(indice["sexo"]) == 2


def test_indice_por_columna_levanta_si_las_dos_mitades_discrepan():
    reglas = reglas_publicadas("L2")
    with pytest.raises(ColumnaNoResuelta, match="resolucion de aridad"):
        indice_por_columna(reglas, [])


# ------------------------------------------------------------------ expresiones SQL


def test_una_expresion_sql_resuelve_sus_columnas_contra_el_esquema(columnas):
    reglas = reglas_dqx(cargar(CONTRATO))
    por_nombre = {a.nombre: a for a in aridad_de_reglas(reglas, columnas)}

    cesarea = por_nombre["dcgov_r001"]
    assert cesarea.columnas == ("aten_par", "sit_parto", "tipo_parto")
    assert cesarea.aridad == 3
    assert cesarea.alcance == ENTRE_COLUMNAS
    assert cesarea.multicampo is True

    # La expresion de R002 lleva TRY_CAST(n_hijosv AS INT) > TRY_CAST(mul_parto
    # AS INT): los tres nombres salen de la expresion, no de un literal.
    assert por_nombre["dcgov_r002"].columnas == ("mul_parto", "n_emb", "n_hijosv")
    assert por_nombre["dcgov_r003"].aridad == 1


def test_sin_esquema_una_expresion_sql_sale_desconocida_y_no_con_aridad_uno():
    """La honestidad obligatoria, en su caso mas directo.

    Sin las columnas reales de la tabla no hay forma de separar un identificador
    de una funcion o de un literal. La medida sale desconocida: devolver 1 seria
    afirmar que la regla mira una sola columna, que es justo lo que favorece a la
    tesis y lo que nadie midio.
    """
    regla = regla_de_prueba(
        "sql_expression",
        {"expression": "NOT (tipo_parto = '2' AND aten_par = '5')"},
    )
    aridad = aridad_de_regla(regla, ())
    assert aridad.aridad is None
    assert aridad.alcance == DESCONOCIDO
    assert "esquema de la tabla" in aridad.motivo


def test_una_expresion_que_no_menciona_ninguna_columna_del_esquema_queda_desconocida(columnas):
    regla = regla_de_prueba("sql_expression", {"expression": "NOT (columna_que_no_existe = 1)"})
    aridad = aridad_de_regla(regla, columnas)
    assert aridad.aridad is None
    assert aridad.alcance == DESCONOCIDO
    assert "no menciona ninguna columna" in aridad.motivo


def test_un_nombre_de_columna_dentro_de_un_literal_no_cuenta(columnas):
    """Lo que va entre comillas simples es un valor y no una columna."""
    regla = regla_de_prueba("sql_expression", {"expression": "sexo <> 'edad_madre'"})
    assert aridad_de_regla(regla, columnas).columnas == ("sexo",)


# ------------------------------------------------------------------ argumentos de DQX


def test_dos_columnas_en_argumentos_distintos_de_column(columnas):
    """`column1`/`column2` es una regla de dos campos que `column` no ve."""
    regla = regla_de_prueba(
        "is_older_than_col2_for_n_days",
        {"column1": "fecha_nacm", "column2": "ano", "days": 1},
    )
    aridad = aridad_de_regla(regla, columnas)
    assert aridad.columnas == ("ano", "fecha_nacm")
    assert aridad.aridad == 2
    assert aridad.alcance == ENTRE_COLUMNAS


def test_un_limite_que_es_una_columna_suma_a_la_aridad(columnas):
    regla = regla_de_prueba("is_not_greater_than", {"column": "apgar1", "limit": "apgar2"})
    aridad = aridad_de_regla(regla, columnas)
    assert aridad.aridad == 2
    assert aridad.alcance == ENTRE_COLUMNAS


def test_un_limite_literal_no_suma_a_la_aridad(columnas):
    numerico = aridad_de_regla(regla_de_prueba("is_in_range", {"column": "mes", "min_limit": 1}), columnas)
    assert numerico.aridad == 1
    fecha = aridad_de_regla(
        regla_de_prueba("is_not_greater_than", {"column": "fecha_nacm", "limit": "2023-12-31"}), columnas
    )
    assert fecha.aridad == 1


def test_sin_esquema_un_limite_no_numerico_queda_desconocido():
    regla = regla_de_prueba("is_not_greater_than", {"column": "apgar1", "limit": "apgar2"})
    aridad = aridad_de_regla(regla, ())
    assert aridad.aridad is None
    assert "limite" in aridad.motivo


def test_las_columnas_de_la_tabla_de_referencia_no_suman(columnas):
    """`ref_columns` nombra la tabla de referencia, no la que la regla juzga."""
    regla = regla_de_prueba(
        "foreign_key",
        {"columns": ["cod_munic"], "ref_columns": ["codigo"], "ref_table": "divipola"},
    )
    aridad = aridad_de_regla(regla, columnas)
    assert aridad.columnas == ("cod_munic",)
    assert aridad.aridad == 1


def test_un_filtro_que_mira_otra_columna_suma_a_la_aridad(columnas):
    """Un filtro vuelve condicional una regla de una sola columna."""
    regla = regla_de_prueba("is_not_null", {"column": "otro_sit"}, filter="sit_parto = '3'")
    aridad = aridad_de_regla(regla, columnas)
    assert aridad.columnas == ("otro_sit", "sit_parto")
    assert aridad.aridad == 2
    assert aridad.alcance == ENTRE_COLUMNAS


def test_sin_esquema_un_filtro_deja_la_aridad_desconocida():
    regla = regla_de_prueba("is_not_null", {"column": "otro_sit"}, filter="sit_parto = '3'")
    assert aridad_de_regla(regla, ()).aridad is None


def test_un_argumento_no_reconocido_que_nombra_una_columna_deja_la_aridad_desconocida(columnas):
    """La alarma conservadora: si no se entiende el argumento, no se cuenta.

    Un argumento que este modulo no conoce y cuyo valor es el nombre desnudo de
    una columna real puede estar haciendo que la regla mire esa columna. La
    aridad queda desconocida con el argumento nombrado, porque la alternativa
    silenciosa -seguir contando- devuelve una aridad menor que la real.
    """
    regla = regla_de_prueba("regla_futura_de_dqx", {"column": "sexo", "pivote": "edad_madre"})
    aridad = aridad_de_regla(regla, columnas)
    assert aridad.aridad is None
    assert "'pivote'" in aridad.motivo
    assert "edad_madre" in aridad.motivo


def test_un_dominio_declarado_no_dispara_la_alarma(columnas):
    """El control de la prueba anterior: `allowed` lleva valores, no columnas."""
    regla = regla_de_prueba("is_in_list", {"column": "sexo", "allowed": ["'1'", "'2'"], "trim_strings": True})
    assert aridad_de_regla(regla, columnas).aridad == 1


def test_una_verificacion_sin_columnas_no_tiene_aridad_uno():
    aridad = aridad_de_regla(regla_de_prueba("is_not_null", {}), ())
    assert aridad.aridad is None
    assert "no declara ninguna columna" in aridad.motivo


def test_un_esquema_esperado_ilegible_no_se_cuenta_a_medias(columnas):
    """Un DDL que no cierra sus delimitadores no da una cuenta aproximada."""
    roto = aridad_de_regla(
        regla_de_prueba("has_valid_schema", {"expected_schema": "a STRUCT<b: INT, c STRING"}), columnas
    )
    assert roto.aridad is None
    sin_tipo = aridad_de_regla(
        regla_de_prueba("has_valid_schema", {"expected_schema": "sexo, ano"}), columnas
    )
    assert sin_tipo.aridad is None


def test_un_esquema_esperado_con_tipos_anidados_se_lee_entero(columnas):
    """Las comas de un STRUCT no separan columnas.

    El lector se comprueba aparte del recuento porque son dos cosas: leer el DDL
    entero, y despues contar contra las columnas que la tabla declara de verdad.
    """
    assert _columnas_de_ddl("sexo STRING, nido STRUCT<a: INT, b: INT>, ano STRING") == {
        "sexo",
        "nido",
        "ano",
    }


def test_un_esquema_que_nombra_columnas_ajenas_lo_dice_y_no_las_suma(columnas):
    """`nido` no esta en la tabla. Sumarla inflaria la aridad con algo que no es
    una columna de la fuente, que es como el 40 de L3 incluia `row_id`."""
    aridad = aridad_de_regla(
        regla_de_prueba(
            "has_valid_schema",
            {"expected_schema": "sexo STRING, nido STRUCT<a: INT, b: INT>, ano STRING"},
        ),
        columnas,
    )
    assert aridad.columnas == ("ano", "sexo")
    assert "nido" in aridad.motivo
    assert aridad.alcance == POR_COLUMNA


# ------------------------------------------------------------------ el cruce


UNIVARIADAS_DE_PRUEBA = [
    regla_de_prueba("is_in_list", {"column": "tipo_parto", "allowed": ["'1'"]}, "PR_tipo_parto"),
    regla_de_prueba("is_not_null", {"column": "aten_par"}, "PR_aten_par"),
    regla_de_prueba("is_not_null", {"column": "sit_parto"}, "PR_sit_parto"),
]
"""Tres reglas de prueba de una columna sobre los tres campos de B6."""


def test_una_instancia_multicampo_cubierta_por_reglas_de_una_columna(columnas, registro):
    """El defecto que el entregable mide, en su forma pura.

    B6 relaciona `tipo_parto`, `aten_par` y `sit_parto`. Una herramienta con tres
    reglas de una sola columna sobre esos tres campos puede marcar la fila y la
    cobertura por instancia la daria por cubierta. El cruce dice lo que esa cifra
    no decia: la cubrio con aridad 1, no expreso la relacion.
    """
    campos = campos_por_instancia(registro)
    a = analizar(
        "LP",
        UNIVARIADAS_DE_PRUEBA,
        columnas,
        columnas_declaradas(["B6_cesarea_partera_domicilio"], campos),
        campos,
    )
    (cobertura,) = a.coberturas
    assert cobertura.procedencia == PROCEDENCIA_DECLARADA
    assert cobertura.aridad_instancia == 3
    assert cobertura.multicampo_instancia is True
    assert cobertura.aridad_regla == 1
    assert cobertura.alcance_regla == UNA_COLUMNA
    assert cobertura.relacion_entre_columnas is False
    assert a.resumen["proporcion_multicampo_con_relacion"] == 0.0


def test_una_candidata_ilegible_deja_el_cruce_desconocido_y_no_en_falso(columnas, registro):
    """Lo que no se pudo leer no cuenta como «no relaciona columnas».

    Con una candidata de aridad desconocida sobre una de las columnas de la
    instancia, el renglon no puede afirmar que la cobertura vino de una regla
    univariada: la ilegible podria ser precisamente la que relaciona campos.
    """
    campos = campos_por_instancia(registro)
    reglas = [
        *UNIVARIADAS_DE_PRUEBA,
        regla_de_prueba("regla_futura_de_dqx", {"column": "aten_par", "eje": "sexo"}),
    ]
    a = analizar(
        "LP", reglas, columnas, columnas_declaradas(["B6_cesarea_partera_domicilio"], campos), campos
    )
    (cobertura,) = a.coberturas
    assert cobertura.alcance_regla == DESCONOCIDO
    assert cobertura.relacion_entre_columnas is None
    assert "aridad desconocida" in cobertura.motivo
    assert a.resumen["sin_juzgar"] == 1
    assert a.resumen["proporcion_con_relacion"] is None


def test_una_regla_entre_columnas_gana_a_las_ilegibles(columnas, registro):
    """Una candidata que si relaciona columnas cierra la pregunta.

    Con una regla conocida de tres campos sobre esas columnas, la respuesta es
    «si» por mucho que otra candidata sea ilegible: lo desconocido solo impide
    concluir cuando la conclusion seria «no».
    """
    campos = campos_por_instancia(registro)
    reglas = [
        *reglas_dqx(cargar(CONTRATO)),
        regla_de_prueba("regla_futura_de_dqx", {"column": "aten_par", "eje": "sexo"}),
    ]
    a = analizar(
        "LP", reglas, columnas, columnas_declaradas(["B6_cesarea_partera_domicilio"], campos), campos
    )
    (cobertura,) = a.coberturas
    assert cobertura.alcance_regla == ENTRE_COLUMNAS
    assert cobertura.relacion_entre_columnas is True
    assert cobertura.aridad_regla == 3


def test_una_instancia_sin_reglas_candidatas_no_se_cuenta_para_ningun_lado(columnas, registro):
    campos = campos_por_instancia(registro)
    a = analizar(
        "LP", UNIVARIADAS_DE_PRUEBA, columnas, columnas_declaradas(["B7_paridad_vs_edad"], campos), campos
    )
    (cobertura,) = a.coberturas
    assert cobertura.reglas == ()
    assert cobertura.alcance_regla == DESCONOCIDO
    assert "no se puede atribuir a una regla" in cobertura.motivo


def test_una_anotacion_de_fila_completa_no_tiene_aridad_cero(registro):
    """Un duplicado no es un fallo de un campo: su aridad no esta definida."""
    campos = {"PA_fila_de_prueba": ("*",)}
    (cobertura,) = cruzar({"PA_fila_de_prueba": set()}, {}, campos)
    assert cobertura.aridad_instancia is None
    assert cobertura.multicampo_instancia is None
    assert "fila completa" in cobertura.motivo


def test_una_unidad_que_la_taxonomia_no_declara_no_tiene_aridad_cero():
    """El ledger anota la estrategia cuando no hay instancia (ADR-002).

    De `E02_contradiccion_entre_campos` no se sigue cuantos campos relaciona el
    fallo concreto. Cero la metaria en el cubo de las univariadas, que es la
    mitad que favorece a la tesis.
    """
    (cobertura,) = cruzar({"E02_estrategia_de_prueba": {"sexo"}}, {}, {})
    assert cobertura.aridad_instancia is None
    assert "no declara campos" in cobertura.motivo


# ------------------------------------------------------------------ columnas observadas

LEDGER_DE_PRUEBA = Ledger(
    [
        Entry(
            1,
            "tipo_parto",
            "E02_contradiccion_entre_campos",
            "1",
            "2",
            instance="B6_cesarea_partera_domicilio",
        ),
        Entry(
            2,
            "tipo_parto",
            "E02_contradiccion_entre_campos",
            "1",
            "2",
            instance="B6_cesarea_partera_domicilio",
        ),
    ]
)


def test_las_columnas_observadas_son_mas_estrechas_que_las_declaradas(registro):
    """La via con ledger descarta las reglas que miran columnas nunca marcadas.

    B6 declara tres campos, pero si la herramienta solo marco `sit_parto`, las
    reglas sobre `tipo_parto` no pudieron producir esa cobertura. La via
    declarada las admite -es una cota superior-; la observada no.
    """
    campos = campos_por_instancia(registro)
    clas = clasificar(LEDGER_DE_PRUEBA, [(1, "sit_parto"), (2, "sit_parto")], campos=campos)
    observadas = columnas_observadas(clas)
    assert observadas == {"B6_cesarea_partera_domicilio": {"sit_parto"}}

    declaradas = columnas_declaradas(observadas, campos)
    assert declaradas["B6_cesarea_partera_domicilio"] == {"tipo_parto", "aten_par", "sit_parto"}


def test_el_cruce_observado_declara_su_procedencia(columnas, registro):
    campos = campos_por_instancia(registro)
    clas = clasificar(LEDGER_DE_PRUEBA, [(1, "sit_parto"), (2, "sit_parto")], campos=campos)
    a = analizar(
        "LP",
        UNIVARIADAS_DE_PRUEBA,
        columnas,
        columnas_observadas(clas),
        campos,
        procedencia=PROCEDENCIA_OBSERVADA,
    )
    (cobertura,) = a.coberturas
    assert cobertura.procedencia == PROCEDENCIA_OBSERVADA
    assert cobertura.columnas == ("sit_parto",)
    assert cobertura.reglas == ("PR_sit_parto",)
    assert cobertura.relacion_entre_columnas is False


# ------------------------------------------------------------------ tablas y resumen


def test_la_tabla_de_aridad_cruza_las_dos_aridades(columnas, registro):
    campos = campos_por_instancia(registro)
    a = analizar(
        "LP",
        UNIVARIADAS_DE_PRUEBA,
        columnas,
        columnas_declaradas(["B6_cesarea_partera_domicilio", "B12_sit_parto_dominio_declarado"], campos),
        campos,
    )
    tabla = a.cruce
    assert list(tabla.columns)[:3] == ["instancia", "aridad_instancia", "multicampo_instancia"]
    assert "aridad_regla" in tabla.columns
    assert tabla.set_index("instancia").loc["B6_cesarea_partera_domicilio", "aridad_instancia"] == 3
    assert tabla.set_index("instancia").loc["B6_cesarea_partera_domicilio", "aridad_regla"] == 1


def test_una_aridad_desconocida_no_se_escribe_como_cero():
    """En una tabla de conteos, `NaN` se lee como cero. `<NA>` no."""
    desconocida = AridadDeRegla("PR", "f", (), None, DESCONOCIDO, "indeterminado", "motivo de prueba")
    tabla = tabla_de_reglas([desconocida, AridadDeRegla("PR2", "f", ("sexo",), 1, UNA_COLUMNA, "argumento")])
    assert str(tabla["aridad"].dtype) == "Int64"
    assert pd.isna(tabla.loc[0, "aridad"])
    assert tabla.loc[1, "aridad"] == 1


def test_el_resumen_deja_lo_desconocido_fuera_del_denominador():
    def regla(alcance):
        aridad = None if alcance == DESCONOCIDO else (1 if alcance == UNA_COLUMNA else 2)
        return AridadDeRegla("PR", "f", ("sexo", "ano"), aridad, alcance, "argumento", "motivo de prueba")

    def cobertura(alcance):
        (hecha,) = cruzar({"PB_prueba": {"sexo"}}, {"sexo": [regla(alcance)]}, {"PB_prueba": ("sexo", "ano")})
        return hecha

    datos = resumen([cobertura(ENTRE_COLUMNAS), cobertura(UNA_COLUMNA), cobertura(DESCONOCIDO)])
    assert datos["instancias_cubiertas"] == 3
    assert datos["multicampo"] == 3
    assert datos["con_relacion_entre_columnas"] == 1
    assert datos["sin_juzgar"] == 1
    assert datos["proporcion_multicampo_con_relacion"] == 0.5
    # 1 de 2 juzgables, no 1 de 3: la desconocida no se cuenta como «sin relacion».
    assert datos["proporcion_con_relacion"] == 0.5


def test_la_tabla_de_aridad_vacia_conserva_sus_columnas():
    assert tabla_de_aridad([]).empty
    assert "relacion_entre_columnas" in tabla_de_aridad([]).columns
    assert "aridad" in tabla_de_reglas([]).columns


# ------------------------------------------------------------------ carga y linea de comandos


def test_instancias_cubiertas_lee_la_columna_covered():
    cubiertas = instancias_cubiertas(SESION4 / "por_instancia_L1.csv")
    assert len(cubiertas) == 11
    assert "B25_codpres_iso3166" in cubiertas
    # Vista una vez de cien, no cubierta: el criterio publicado es `covered`.
    assert "A4_duplicado_exacto" not in cubiertas


def test_la_linea_de_comandos_escribe_las_tablas_de_la_corrida(tmp_path, capsys):
    codigo = _main(
        [
            "--corrida",
            str(SESION4),
            "--ddi",
            str(DDI),
            "--registro",
            "dcgov.taxonomies.eevv_nacimientos_2023",
            "--salida",
            str(tmp_path),
        ]
    )
    assert codigo == 0
    for linea in ("L1", "L2", "L3"):
        assert (tmp_path / f"aridad_reglas_{linea}.csv").exists()
        assert (tmp_path / f"aridad_por_instancia_{linea}.csv").exists()
    assert (tmp_path / "aridad_resumen.json").exists()
    assert "aridad" in capsys.readouterr().out


def test_sin_ddi_la_linea_de_comandos_avisa(tmp_path, capsys):
    assert _main(["--corrida", str(SESION4)]) == 0
    assert "sin --ddi" in capsys.readouterr().err


def test_sin_ledger_la_linea_de_comandos_declara_que_mide_una_cota_superior(capsys):
    """La cota superior se dice, no se deja deducir del nombre de una columna."""
    assert _main(["--corrida", str(SESION4), "--registro", "dcgov.taxonomies.eevv_nacimientos_2023"]) == 0
    assert "cota superior" in capsys.readouterr().err


def test_una_corrida_sin_reglas_es_un_error(tmp_path):
    assert _main(["--corrida", str(tmp_path)]) == 2


# ------------------------------------------------------------------ corrida con ledger


def corrida_de_prueba(destino: Path, notas: dict | None = None) -> Path:
    """Una corrida minima en disco: una linea con tres reglas y sus detecciones."""
    import json

    import yaml

    destino.mkdir(parents=True, exist_ok=True)
    (destino / "reglas_LP.yaml").write_text(
        yaml.safe_dump(UNIVARIADAS_DE_PRUEBA, allow_unicode=True), encoding="utf-8"
    )
    pd.DataFrame([{"row_id": "1", "column": "sit_parto"}, {"row_id": "2", "column": "sit_parto"}]).to_csv(
        destino / "detecciones_LP.csv", index=False
    )
    if notas is not None:
        (destino / "notas.json").write_text(json.dumps(notas), encoding="utf-8")
    return destino


def test_con_ledger_la_corrida_se_mide_por_las_columnas_observadas(tmp_path, columnas, registro):
    campos = campos_por_instancia(registro)
    corrida = corrida_de_prueba(tmp_path / "corrida")
    (analisis,) = analizar_corrida(corrida, columnas, campos, ledger=LEDGER_DE_PRUEBA)
    (cobertura,) = analisis.coberturas
    assert cobertura.procedencia == PROCEDENCIA_OBSERVADA
    assert cobertura.instancia == "B6_cesarea_partera_domicilio"
    # Declarada admitiria las tres columnas de B6; observada, solo la marcada.
    assert cobertura.columnas == ("sit_parto",)
    assert cobertura.aridad_instancia == 3
    assert cobertura.relacion_entre_columnas is False


def test_un_ledger_que_no_es_el_de_la_corrida_se_levanta(tmp_path):
    corrida = corrida_de_prueba(tmp_path / "corrida", notas={"ledger_checksum": "0" * 64})
    with pytest.raises(LedgerAjeno, match="no es el ledger con el que se midio"):
        analizar_corrida(corrida, ledger=LEDGER_DE_PRUEBA)


def test_un_ledger_que_coincide_con_las_notas_pasa(tmp_path, columnas, registro):
    corrida = corrida_de_prueba(tmp_path / "corrida", notas={"ledger_checksum": LEDGER_DE_PRUEBA.checksum()})
    campos = campos_por_instancia(registro)
    (analisis,) = analizar_corrida(corrida, columnas, campos, ledger=LEDGER_DE_PRUEBA)
    assert analisis.resumen["instancias_cubiertas"] == 1


def test_la_linea_de_comandos_acepta_un_ledger(tmp_path, columnas):
    corrida = corrida_de_prueba(tmp_path / "corrida")
    ruta = tmp_path / "ledger.csv"
    LEDGER_DE_PRUEBA.save(ruta)
    codigo = _main(
        [
            "--corrida",
            str(corrida),
            "--ddi",
            str(DDI),
            "--registro",
            "dcgov.taxonomies.eevv_nacimientos_2023",
            "--ledger",
            str(ruta),
            "--salida",
            str(tmp_path / "salida"),
        ]
    )
    assert codigo == 0
    tabla = pd.read_csv(tmp_path / "salida" / "aridad_por_instancia_LP.csv")
    assert list(tabla["procedencia_columnas"]) == [PROCEDENCIA_OBSERVADA]


def test_sin_esquema_de_la_tabla_la_aridad_de_un_esquema_esperado_es_desconocida(columnas):
    """La regresion del 40, que es la prueba mas barata que faltaba.

    Una auditoria la pidio tres veces: con `if False:` en la rama que intersecta,
    el 40 volvia y las 655 pruebas seguian en verde. El numero que este trabajo
    señala como el error de contar sin contrastar no tenia prueba de regresion.
    """
    regla = reglas_publicadas("L3")[0]
    sin_esquema = aridad_de_regla(regla, ())
    assert sin_esquema.aridad is None, "sin esquema no hay contraste y la aridad no se sabe"
    assert "expected_schema" in sin_esquema.motivo
    assert sin_esquema.alcance == DESCONOCIDO

    con_esquema = aridad_de_regla(regla, columnas)
    assert con_esquema.aridad == 39, "con el esquema del DDI, las treinta y nueve variables"
