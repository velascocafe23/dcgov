"""La traduccion de resultados de terceros a pares (fila, columna)."""

import importlib

import pytest

from dcgov.lineas_base.extraccion import contrato_desde_esquema, detecciones_dqx, detecciones_gx


def _res(nombre, columnas, **extra):
    return {"name": nombre, "message": "m", "columns": columnas, "function": "f", **extra}


def test_dqx_extrae_una_deteccion_por_columna_reportada():
    filas = [
        {"row_id": "1", "_errors": [_res("sexo_in_list", ["sexo"])], "_warnings": None},
        {"row_id": "2", "_errors": [], "_warnings": [_res("par", ["tipo_parto", "aten_par"])]},
    ]
    ext = detecciones_dqx(filas)
    assert ext.detecciones == [("1", "sexo"), ("2", "tipo_parto"), ("2", "aten_par")]
    assert ext.por_regla == {"sexo_in_list": 1, "par": 1}


def test_dqx_acepta_los_dos_nombres_de_columna_documentados():
    ext = detecciones_dqx([{"row_id": 7, "_error": [_res("r", ["mes"])], "_warning": []}])
    assert ext.detecciones == [(7, "mes")]


def test_dqx_separa_fallas_sin_columnas_y_reglas_omitidas():
    filas = [
        {
            "row_id": "1",
            "_errors": [_res("esquema", []), _res("rota", ["x"], skipped=True), _res("ok", ["sexo"])],
        }
    ]
    ext = detecciones_dqx(filas)
    assert ext.detecciones == [("1", "sexo")]
    assert ext.sin_columnas == 1 and ext.omitidas == 1


def test_dqx_no_duplica_pares_repetidos_por_varias_reglas():
    filas = [{"row_id": "1", "_errors": [_res("a", ["sexo"]), _res("b", ["sexo"])]}]
    assert detecciones_dqx(filas).detecciones == [("1", "sexo")]


def test_gx_extrae_filas_de_unexpected_index_list():
    resultados = [
        {
            "expectation_config": {"type": "expect_column_values_to_be_in_set", "kwargs": {"column": "sexo"}},
            "result": {"unexpected_index_list": [{"row_id": "4", "sexo": "7"}, {"row_id": "9", "sexo": "8"}]},
            "exception_info": {"raised_exception": False},
        },
        {
            "expectation_config": {
                "type": "expect_column_pair_values_a_to_be_greater_than_b",
                "kwargs": {"column_A": "n_emb", "column_B": "n_hijosv"},
            },
            "result": {"unexpected_index_list": [{"row_id": "5"}]},
        },
    ]
    ext = detecciones_gx(resultados)
    assert ext.detecciones == [("4", "sexo"), ("9", "sexo"), ("5", "n_emb"), ("5", "n_hijosv")]


def test_gx_cuenta_como_omitida_la_expectativa_que_fallo_al_ejecutarse():
    r = [
        {
            "expectation_config": {"type": "x", "kwargs": {"column": "a"}},
            "result": {},
            "exception_info": {"raised_exception": True},
        }
    ]
    ext = detecciones_gx(r)
    assert ext.detecciones == [] and ext.omitidas == 1


def test_contrato_l3_declara_solo_esquema_incluido_row_id():
    """Sin row_id, la verificacion estricta de esquema fallaba en todas las filas."""
    c = contrato_desde_esquema("eevv_2023", ["row_id", "sexo", "mes"])
    props = c["schema"][0]["properties"]
    assert [p["name"] for p in props] == ["row_id", "sexo", "mes"]
    assert all(p["physicalType"] == "STRING" and not p["required"] for p in props)
    assert c["apiVersion"] == "v3.1.0" and "quality" not in c["schema"][0]


def test_el_modulo_spark_se_importa_sin_dependencias_de_databricks():
    modulo = importlib.import_module("dcgov.lineas_base.spark")
    assert callable(modulo.aplicar_dqx) and callable(modulo.aplicar_gx)


def test_ddi_como_texto_cubre_las_39_variables_y_es_determinista():
    from pathlib import Path

    from dcgov.fuentes import ddi_como_texto, huella_texto

    ddi = Path(__file__).resolve().parents[1] / "docs/fuentes/COL-DANE-EEVV-2023.xml"
    a, b = ddi_como_texto(ddi, "F35"), ddi_como_texto(ddi, "F35")
    assert huella_texto(a) == huella_texto(b)
    assert a.count("\n## ") + a.startswith("## ") == 39
    assert "incluido el presente" in a
    assert "reserva estad" not in a.lower()
    assert "mas no listadas" in a


def test_la_entrada_de_l5_no_filtra_nada_del_experimento():
    """La independencia de L5 depende de lo que recibe: nada de taxonomia ni ledger."""
    from dcgov.lineas_base.spark import INSTRUCCION_L5

    prohibidas = ("instancia", "taxonom", "ledger", "inyec", "corromp", "trampa", "B8", "F12", "oracul")
    assert not any(p.lower() in INSTRUCCION_L5.lower() for p in prohibidas)


# ------------------------------------------------- L3 desde los metadatos del DDI


def _variable(nombre, **extra):
    from dcgov.fuentes import VariableDDI

    base = {"id": "V1", "nombre": nombre, "etiqueta": "", "categorias": ()}
    return VariableDDI(**{**base, **extra})


def test_el_rango_declarado_se_describe_exacto_como_expresion():
    """La comprobacion que importa: la expresion acepta el rango y nada mas.

    El corpus se guarda como texto, de modo que el rango valido del DDI no se
    puede comparar como numero sin convertir, y convertir sobre una columna de
    cadenas aborta la carga en Spark estricto. Expresado como patron se verifica
    sin convertir, pero solo sirve si el patron es exacto: uno que acepte de mas
    deja pasar fallos, y uno que acepte de menos inventa falsos positivos.
    """
    import re

    from dcgov.lineas_base.extraccion import patron_de_rango

    # Los dos rangos que empiezan en cero son `ultcurmad` y `ultcurpad` (0-99) y
    # son los que el caso general no cubria: el tramo (0, 99) tiene extremos de
    # distinta anchura, y al recorrerlos en paralelo el patron quedaba ^([0-9])$
    # y rechazaba del 10 al 99 en todas las filas limpias.
    for desde, hasta in ((1, 9), (1, 20), (1, 99), (5, 37), (1900, 2026), (10, 10), (0, 99), (0, 9)):
        patron = re.compile(patron_de_rango(desde, hasta))
        for n in range(0, 2100):
            assert bool(patron.fullmatch(str(n))) is (desde <= n <= hasta), (desde, hasta, n)


def test_el_dominio_declarado_viaja_como_patron_y_escapa_sus_codigos():
    import re

    from dcgov.lineas_base.extraccion import patron_de_dominio

    patron = re.compile(patron_de_dominio(["1", "2", "9", "A.B"]))
    assert patron.fullmatch("1") and patron.fullmatch("A.B")
    assert not patron.fullmatch("3") and not patron.fullmatch("AXB"), "el punto no es comodin"


def test_el_dominio_se_escribe_en_el_formato_en_que_el_corpus_guarda_los_codigos():
    """El DDI escribe `05`; el corpus guarda `5`. El patron tiene que decir `5`.

    Es el mismo hecho de formato que `INSTRUCCION_L5` le declara al modelo, y
    sin aplicarlo tambien aqui L3 rechaza todos los registros de todo codigo que
    el documento escribio con cero a la izquierda. Sobre EEVV son nueve columnas
    y `mes` es una de ellas, de modo que la linea base rechazaria la mayor parte
    del corpus limpio por un artefacto del preprocesamiento y no por un fallo.
    """
    import re

    from dcgov.lineas_base.extraccion import patron_de_dominio

    patron = re.compile(patron_de_dominio(["01", "02", "10", "11", "12"]))
    assert patron.fullmatch("1") and patron.fullmatch("2") and patron.fullmatch("12")
    assert not patron.fullmatch("01"), "el corpus nunca almacena el cero a la izquierda"
    assert not patron.fullmatch("13")


def test_l3_toma_del_ddi_obligatoriedad_dominio_rango_y_ancho():
    from dcgov.lineas_base.extraccion import contrato_desde_ddi

    variables = [
        _variable("areanac", categorias=(("1", "a"), ("2", "b")), tipo="character", ancho=1, invalidos=0),
        _variable("n_hijosv", tipo="numeric", rango=("1", "99"), ancho=2, invalidos=0),
        _variable(
            "otro_sit",
            categorias=tuple((str(i), "x") for i in range(200)),
            tipo="character",
            ancho=30,
            invalidos=7,
        ),
    ]
    c = contrato_desde_ddi("eevv", variables, ["row_id", "areanac", "n_hijosv", "otro_sit"])
    props = {p["name"]: p for p in c["schema"][0]["properties"]}

    assert props["row_id"]["required"] and props["row_id"]["unique"]
    assert props["areanac"]["logicalTypeOptions"]["pattern"] == "^(1|2)$"
    assert props["areanac"]["logicalTypeOptions"]["maxLength"] == 1
    assert props["n_hijosv"]["logicalTypeOptions"]["pattern"].startswith("^(1|2|3")
    # El documento declara siete registros sin valor: la columna no es obligatoria.
    assert props["otro_sit"]["required"] is False
    # Y su lista de doscientas cadenas es un catalogo abierto, no un dominio:
    # convertirla en regla produciria un rechazo por cada texto no listado.
    assert "pattern" not in props["otro_sit"].get("logicalTypeOptions", {})


def test_ninguna_regla_de_l3_puede_mirar_dos_columnas():
    """La prediccion de la taxonomia, comprobada sobre el mecanismo y no sobre el dato.

    L3 recibe todo lo que del documento se extrae sin leerlo. Lo que se verifica
    aqui es anterior a cualquier medicion: de ese material no sale **ninguna**
    regla que relacione dos campos, porque ningun metadato estructural describe
    una relacion entre columnas. Con la L3 anterior esta prueba no significaba
    nada, porque el contrato no producia ninguna regla.
    """
    import pathlib
    import tempfile
    from unittest.mock import MagicMock

    import yaml

    # El generador nativo de DQX solo esta en el job de Spark de la integracion continua.
    dqx = pytest.importorskip("databricks.labs.dqx.datacontract.contract_rules_generator")
    DataContractRulesGenerator = dqx.DataContractRulesGenerator

    from dcgov.fuentes import variables_ddi
    from dcgov.lineas_base.extraccion import contrato_desde_ddi

    ddi = pathlib.Path("docs/fuentes/COL-DANE-EEVV-2023.xml")
    if not ddi.exists():  # pragma: no cover - el DDI va versionado, pero por si acaso

        pytest.skip("falta el DDI versionado")

    variables = variables_ddi(ddi, "F35")
    columnas = ["row_id"] + [v.nombre for v in variables]
    ruta = pathlib.Path(tempfile.mkdtemp()) / "l3.yaml"
    ruta.write_text(yaml.safe_dump(contrato_desde_ddi("eevv", variables, columnas), allow_unicode=True))

    reglas = DataContractRulesGenerator(workspace_client=MagicMock()).generate_rules_from_contract(
        contract_file=str(ruta),
        generate_predefined_rules=True,
        process_text_rules=False,
        generate_schema_validation=False,
    )

    def columnas_de(regla):
        args = regla["check"].get("arguments", {})
        return set(args.get("columns") or ([args["column"]] if args.get("column") else []))

    assert len(reglas) > 80, "una linea base que no produce reglas no es una linea base"
    assert all(len(columnas_de(r)) <= 1 for r in reglas)
    # Las siete columnas que el documento declara opcionales quedan sin dominio
    # y sin obligatoriedad: estructuralmente no hay nada que exigirles.
    sin_gobierno = set(columnas) - {c for r in reglas for c in columnas_de(r)}
    assert sin_gobierno == {
        "otro_sit",
        "codpres",
        "codptore",
        "codmunre",
        "area_res",
        "idclasadmi",
        "profesion",
        # La unica variable sin recuento de invalidos en el documento, y por tanto
        # opcional por la misma lectura.
        "fecha_nacm",
    }, "solo las columnas que el DDI declara opcionales quedan sin regla"


def test_la_obligatoriedad_sale_de_la_categoria_de_blanco_y_no_del_recuento():
    """Hallazgo bloqueante de la auditoria: `required` constante-izaba.

    El DDI declara cero registros invalidos en treinta y ocho de las treinta y
    nueve variables, porque el faltante no se cuenta como invalido sino que viaja
    como una categoria cuyo codigo es la comilla. Leyendo solo el recuento, el
    contrato exigia no-nulo en las siete variables donde el propio documento
    admite la celda vacia, y marcaba cuatro de cada cinco filas limpias.

    Lo que esta prueba fija es que la opcionalidad se lee de donde el documento la
    declara, y que el codigo de blanco tampoco entra al dominio: no es un valor,
    es la ausencia de valor.
    """
    from dcgov.lineas_base.extraccion import contrato_desde_ddi

    variables = [
        _variable("sin_blanco", categorias=(("1", "a"), ("9", "sin informacion")), invalidos=0),
        _variable("con_blanco", categorias=(("1", "a"), ('"', "")), invalidos=0),
    ]
    props = {
        p["name"]: p
        for p in contrato_desde_ddi("eevv", variables, ["sin_blanco", "con_blanco"])["schema"][0][
            "properties"
        ]
    }

    assert props["sin_blanco"]["required"] is True
    assert props["con_blanco"]["required"] is False
    # Y no lleva dominio: el `regex_match` del generador marca el nulo como fallo,
    # de modo que dominio y opcionalidad no caben en la misma columna.
    assert "logicalTypeOptions" not in props["con_blanco"]


def test_sobre_el_ddi_real_la_correccion_libera_siete_columnas():
    """Las siete, nombradas, y el conteo que el preregistro tiene que citar."""
    from dcgov.fuentes import variables_ddi
    from dcgov.lineas_base.extraccion import contrato_desde_ddi

    variables = variables_ddi("docs/fuentes/COL-DANE-EEVV-2023.xml", "F35")
    columnas = ["row_id"] + [v.nombre for v in variables]
    props = contrato_desde_ddi("eevv", variables, columnas)["schema"][0]["properties"]
    opcionales = {p["name"] for p in props if not p["required"]}

    assert opcionales == {
        "otro_sit",
        "codpres",
        "codptore",
        "codmunre",
        "area_res",
        "idclasadmi",
        "profesion",
        "fecha_nacm",
    }, "fecha_nacm es la unica sin recuento de invalidos; las otras siete declaran el blanco"
