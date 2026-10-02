"""El paso de Bronze a Silver, con Spark y DQX reales.

Son las pruebas mas caras de la suite y las unicas que levantan Spark, por eso
van marcadas: `pytest -m "not spark"` las salta. Valen lo que cuestan, porque el
enrutamiento y la cuarentena solo se pueden dar por buenos viendo a DQX aplicar
un contrato de verdad sobre filas de verdad.
"""

from pathlib import Path

import pytest

from dcgov.contrato import cargar, enriquecer, reglas_dqx
from dcgov.operacion import (
    COLUMNAS_INCUMPLIMIENTO,
    Ejecucion,
    SinClaveDeFila,
    clave_de_fila,
    comprobar_esquema,
    detalle_por_regla,
    escribir_tabla,
    fusionar,
    metricas,
    no_evaluables_por_regla,
    separar,
)

pytestmark = pytest.mark.spark

RAIZ = Path(__file__).resolve().parents[1]
CONTRATO = RAIZ / "contratos/eevv_2023/ejemplo_lenguaje.odcs.yaml"


@pytest.fixture(scope="module")
def spark():
    pyspark = pytest.importorskip("pyspark")
    sesion = (
        pyspark.sql.SparkSession.builder.master("local[1]")
        .appName("dcgov-pruebas")
        .config("spark.ui.enabled", "false")
        .config("spark.sql.shuffle.partitions", "1")
        .getOrCreate()
    )
    yield sesion
    sesion.stop()


@pytest.fixture(scope="module")
def contrato():
    return cargar(CONTRATO)


@pytest.fixture
def ejecucion():
    return Ejecucion(
        fuente="eevv_2023",
        contrato_id="urn-dcgov-eevv-nacimientos-2023-ejemplo",
        contrato_version="0.1.0",
        contrato_huella="a" * 64,
        id="eevv_2023-prueba",
    )


@pytest.fixture
def carga(spark):
    """Cinco filas: tres conformes y dos que incumplen una regla del contrato.

    La fila 4 viola la regla del parto (cesarea + partera + domicilio) y la 5 el
    dominio del mes, de modo que la cuarentena debe recibir dos filas distintas
    por dos reglas distintas.
    """
    columnas = "row_id string, tipo_parto string, aten_par string, sit_parto string, mes string"
    return spark.createDataFrame(
        [
            ("1", "1", "1", "1", "3"),
            ("2", "2", "1", "1", "7"),
            ("3", "1", "5", "2", "12"),
            ("4", "2", "5", "2", "6"),
            ("5", "1", "1", "1", "77"),
        ],
        columnas,
    )


@pytest.fixture
def resultado(spark, carga, contrato):
    """La carga pasada por DQX con las reglas del contrato, ya enriquecidas."""
    from unittest.mock import MagicMock

    from databricks.labs.dqx.engine import DQEngine

    reglas = [r for r in enriquecer(reglas_dqx(contrato), contrato) if r["name"] != "dcgov_r002"]
    return DQEngine(workspace_client=MagicMock(), spark=spark).apply_checks_by_metadata(carga, reglas)


def test_el_enrutamiento_separa_por_criticidad(resultado, ejecucion):
    conformes, cuarentena = separar(resultado, ejecucion)
    assert sorted(f.row_id for f in conformes.collect()) == ["1", "2", "3"]
    assert sorted({f.row_id for f in cuarentena.collect()}) == ["4", "5"]
    assert "_errors" not in conformes.columns


def test_cada_fila_desviada_remite_a_su_regla_y_a_su_fuente(resultado, ejecucion):
    """Lo que distingue a esta cuarentena: la fila lleva su regla y su documento."""
    _, cuarentena = separar(resultado, ejecucion)
    por_fila = {f.row_id: f for f in cuarentena.collect()}

    parto = por_fila["4"]
    assert parto.dcgov_regla == "dcgov_r001"
    assert parto.dcgov_localizadores == "V1794,V1790,V1783"
    assert set(parto.dcgov_columnas.split(",")) == {"tipo_parto", "aten_par", "sit_parto"}
    assert por_fila["5"].dcgov_regla == "dcgov_r003"
    assert all(
        f.dcgov_version_contrato == "0.1.0" and f.dcgov_ejecucion == "eevv_2023-prueba"
        for f in por_fila.values()
    )


def test_la_cuarentena_conserva_el_esquema_de_la_fuente(carga, resultado, ejecucion):
    """Una tabla por fuente: las columnas originales siguen ahi, legibles."""
    _, cuarentena = separar(resultado, ejecucion)
    assert cuarentena.columns == [*carga.columns, *COLUMNAS_INCUMPLIMIENTO]
    assert por_valor(cuarentena, "4", "tipo_parto") == "2"


def por_valor(df, row_id, columna):
    return df.filter(df.row_id == row_id).select(columna).first()[0]


def test_las_metricas_miden_la_ejecucion(resultado, ejecucion):
    conformes, cuarentena = separar(resultado, ejecucion)
    m = metricas(resultado, conformes, cuarentena, ejecucion)
    assert (m["filas_entrada"], m["filas_conformes"], m["filas_cuarentena"]) == (5, 3, 2)
    assert m["tasa_cuarentena"] == 0.4
    assert m["contrato_version"] == "0.1.0"
    assert m["filas_con_advertencia"] == 0  # las advertencias se cuentan aunque no desvien


def test_el_detalle_por_regla_lleva_la_version_del_contrato(resultado, ejecucion):
    """Sin esa dimension, un cambio en los datos y uno en las reglas se confunden."""
    _, cuarentena = separar(resultado, ejecucion)
    filas = {f.dcgov_regla: f for f in detalle_por_regla(cuarentena, ejecucion).collect()}
    assert filas["dcgov_r001"].filas == 1 and filas["dcgov_r003"].filas == 1
    assert all(f.contrato_version == "0.1.0" for f in filas.values())


def test_una_carga_sin_incumplimientos_no_abre_cuarentena(spark, contrato, ejecucion):
    from unittest.mock import MagicMock

    from databricks.labs.dqx.engine import DQEngine

    limpia = spark.createDataFrame(
        [("1", "1", "1", "1", "3")],
        "row_id string, tipo_parto string, aten_par string, sit_parto string, mes string",
    )
    reglas = [r for r in enriquecer(reglas_dqx(contrato), contrato) if r["name"] != "dcgov_r002"]
    res = DQEngine(workspace_client=MagicMock(), spark=spark).apply_checks_by_metadata(limpia, reglas)
    conformes, cuarentena = separar(res, ejecucion)
    assert conformes.count() == 1 and cuarentena.count() == 0


def test_la_ejecucion_fija_el_contrato_para_toda_la_carga():
    """La version se resuelve al inicio: una carga no se valida con dos versiones."""
    e = Ejecucion(fuente="eevv_2023", contrato_id="urn-x", contrato_version="1.2.0", contrato_huella="b" * 64)
    assert e.id.startswith("eevv_2023-") and len(e.id) > len("eevv_2023-")
    assert e.propiedades_tabla["dcgov.contrato.version"] == "1.2.0"
    assert e.propiedades_tabla["dcgov.ejecucion"] == e.id


# -- lo que la ronda 1 del comite encontro -----------------------------------------


def test_una_carga_sin_clave_de_fila_falla_en_vez_de_contar_cero(spark, contrato, ejecucion):
    """El hallazgo T-07 del revisor tecnico, aislado.

    Antes, `metricas` devolvia cero filas en cuarentena cuando faltaba la columna
    que identifica la fila. El tablero mostraba una carga limpia con la cuarentena
    llena y la alerta del orquestador no disparaba nunca: un fallo silencioso en
    la pieza cuyo proposito es que nada falle en silencio.
    """
    from unittest.mock import MagicMock

    from databricks.labs.dqx.engine import DQEngine

    sin_clave = spark.createDataFrame(
        [("2", "5", "2", "6")], "tipo_parto string, aten_par string, sit_parto string, mes string"
    )
    reglas = [r for r in enriquecer(reglas_dqx(contrato), contrato) if r["name"] != "dcgov_r002"]
    res = DQEngine(workspace_client=MagicMock(), spark=spark).apply_checks_by_metadata(sin_clave, reglas)
    with pytest.raises(SinClaveDeFila, match="row_id"):
        separar(res, ejecucion)


def test_la_clave_de_fila_se_declara_en_el_contrato(contrato):
    assert clave_de_fila(contrato) == "row_id"
    propio = {**contrato, "customProperties": [{"property": "dcgovClaveFila", "value": "id_registro"}]}
    assert clave_de_fila(propio) == "id_registro"


def test_silver_no_se_puede_sobrescribir(spark, ejecucion):
    """Sobrescribir Silver en cada carga borra el historico: el modo no se admite."""
    df = spark.createDataFrame([("1",)], "row_id string")
    with pytest.raises(ValueError, match="overwrite"):
        escribir_tabla(df, "no_importa", ejecucion, modo="overwrite")


def test_la_cuarentena_lleva_estado_y_momento(resultado, ejecucion):
    """Sin estado, la cola de remediacion crece sin fin y el ciclo no se cierra."""
    _, cuarentena = separar(resultado, ejecucion)
    filas = cuarentena.collect()
    assert {f.dcgov_estado for f in filas} == {"pendiente"}
    assert all(f.dcgov_detectado_en is not None for f in filas)


def test_las_filas_conformes_llevan_la_ejecucion_que_las_aprobo(resultado, ejecucion):
    """Una fila en Silver tiene que poder remitir a la corrida que la dejo pasar."""
    conformes, _ = separar(resultado, ejecucion)
    assert {f.dcgov_ejecucion for f in conformes.collect()} == {ejecucion.id}


def test_el_cambio_de_esquema_se_detecta_en_vez_de_absorberse(spark, contrato):
    """El informe nombra el cambio de esquema no controlado como causa del problema."""
    df = spark.createDataFrame([("1", "3", "x")], "row_id string, mes string, columna_nueva string")
    avisos = comprobar_esquema(df, contrato, tabla="eevv_2023")
    assert any("no declara" in a and "columna_nueva" in a for a in avisos)
    assert any("no trae" in a for a in avisos)


# -- lo que la ronda 2 del comite encontro en las correcciones de la ronda 1 --------


def test_dos_corridas_de_la_misma_carga_comparten_identificador():
    """Hallazgo N-01: el MERGE no emparejaba porque el identificador cambiaba.

    El identificador salia del reloj, de modo que un reintento producia otro y la
    condicion del MERGE no casaba nunca: la escritura que se habia anadido para
    no duplicar se comportaba exactamente como un append.
    """
    comun = dict(fuente="f", contrato_id="x", contrato_version="1.0.0", contrato_huella="a" * 64)
    a = Ejecucion(**comun, carga="corrupto.parquet@v7")
    b = Ejecucion(**comun, carga="corrupto.parquet@v7")
    assert a.id == b.id and a.reproducible
    assert Ejecucion(**comun, carga="corrupto.parquet@v8").id != a.id


def test_una_ejecucion_sin_carga_declarada_no_puede_fusionar(spark):
    """Si el identificador sale del reloj, fusionar mentiria: se niega."""
    e = Ejecucion(fuente="f", contrato_id="x", contrato_version="1.0.0", contrato_huella="a" * 64)
    assert not e.reproducible
    with pytest.raises(ValueError, match="que carga"):
        fusionar(spark.createDataFrame([("1",)], "row_id string"), "t", e)


def test_la_llave_de_fusion_no_lleva_el_identificador_de_la_ejecucion(resultado, ejecucion):
    """Lo que identifica una fila es la fila, no la corrida que la produjo."""
    import inspect

    from dcgov.operacion import pipeline

    fuente = inspect.getsource(pipeline.fusionar)
    assert '"dcgov_ejecucion"' not in fuente


def test_se_cuentan_las_filas_sobre_las_que_una_regla_no_decide(spark):
    """Hallazgo N-01/T-07: una fila no evaluable pasa a Silver sin que nada la cuente."""
    df = spark.createDataFrame(
        [("1", "1"), ("2", "1"), ("3", "2"), ("4", "2"), ("5", "2")], "row_id string, sexo string"
    )
    reglas = [
        {
            "name": "regla_parcial",
            "check": {
                "function": "sql_expression",
                "arguments": {"expression": "CASE WHEN sexo = '1' THEN NULL ELSE true END"},
            },
        }
    ]
    assert no_evaluables_por_regla(df, reglas) == {"regla_parcial": 2}


def test_la_separacion_delega_en_el_split_nativo_y_coincide(spark, carga, contrato, ejecucion):
    """Hallazgo D-04: el reparto lo hace la biblioteca; lo propio es lo que viene despues.

    La prueba exige las dos cosas a la vez. Que delegar en el `split` nativo
    produzca exactamente el mismo reparto que hacerlo a mano -si no, la delegacion
    cambiaria resultados y no seria una simplificacion-, y que lo que el framework
    anade siga estando: una fila por incumplimiento, con el localizador del
    documento que sustenta la regla, que es lo que la biblioteca no puede dar
    porque no sabe de procedencia.
    """
    from unittest.mock import MagicMock

    from databricks.labs.dqx.engine import DQEngine

    motor = DQEngine(workspace_client=MagicMock(), spark=spark)
    reglas = [r for r in enriquecer(reglas_dqx(contrato), contrato) if r["name"] != "dcgov_r002"]
    resultado = motor.apply_checks_by_metadata(carga, reglas)

    a_mano, cuarentena_a_mano = separar(resultado, ejecucion)
    nativo, cuarentena_nativa = separar(carga, ejecucion, motor=motor, reglas=reglas)

    assert sorted(f.row_id for f in nativo.collect()) == sorted(f.row_id for f in a_mano.collect())
    assert {(f.row_id, f.dcgov_regla) for f in cuarentena_nativa.collect()} == {
        (f.row_id, f.dcgov_regla) for f in cuarentena_a_mano.collect()
    }
    por_fila = {f.row_id: f for f in cuarentena_nativa.collect()}
    assert por_fila["4"].dcgov_localizadores == "V1794,V1790,V1783"
    assert por_fila["4"].dcgov_estado == "pendiente"


def test_el_recenso_avisa_de_la_regla_que_dejo_de_describir_la_fuente(spark, contrato, ejecucion):
    """Hallazgo D-08: hoy nadie se entera de que una regla envejecio.

    La carga nueva viola masivamente la regla del mes. El recenso tiene que
    nombrarla y no nombrar a las que siguen describiendo la fuente: una lista que
    incluye todo no es una alerta.
    """
    from dcgov.operacion import recensar

    esquema = (
        "row_id string, tipo_parto string, aten_par string, sit_parto string, mes string, "
        "n_hijosv string, n_emb string, mul_parto string"
    )
    nueva = spark.createDataFrame(
        [
            ("1", "1", "1", "1", "77", "1", "1", "1"),
            ("2", "1", "1", "1", "88", "1", "1", "1"),
            ("3", "1", "1", "1", "99", "1", "1", "1"),
        ],
        esquema,
    )
    desviadas = {d.regla: d for d in recensar(nueva, contrato)}
    assert "dcgov-R003" in desviadas, "la regla del mes dejo de describir la carga y nadie lo dijo"
    assert desviadas["dcgov-R003"].tasa_ahora == 1.0
    assert desviadas["dcgov-R003"].localizadores == "V1789"
    assert "dcgov-R001" not in desviadas, "la regla del parto sigue describiendo la fuente"


def test_el_recenso_calla_cuando_la_carga_sigue_sosteniendo_el_contrato(spark, contrato):
    """Si avisa siempre, nadie lo mira."""
    from dcgov.operacion import recensar

    esquema = (
        "row_id string, tipo_parto string, aten_par string, sit_parto string, mes string, "
        "n_hijosv string, n_emb string, mul_parto string"
    )
    limpia = spark.createDataFrame(
        [("1", "1", "1", "1", "3", "1", "1", "1"), ("2", "2", "1", "1", "7", "2", "2", "1")],
        esquema,
    )
    assert recensar(limpia, contrato) == []


def test_la_remediacion_exige_saber_quien_decidio(spark):
    """Una fila no se remedia sola: alguien decide, y queda escrito."""
    from dcgov.operacion import remediar

    with pytest.raises(ValueError, match="quien"):
        remediar(spark, "t", "row_id", ["1"], "remediada", quien="")
    with pytest.raises(ValueError, match="estado"):
        remediar(spark, "t", "row_id", ["1"], "borrada", quien="gobierno")


def test_el_recenso_distingue_la_fuente_que_cambio_del_lote_que_vino_sucio(spark, contrato, ejecucion):
    """Hallazgo (b) de la ronda 5: el denominador del recenso no era el suyo.

    El censo original corre sobre el corpus limpio; la carga que llega es cruda.
    Sin aislar, un lote con un incidente de calidad enciende todas las reglas a la
    vez, justo cuando menos ruido se quiere, y el recenso se vuelve una segunda
    alarma de cuarentena en vez de un detector de envejecimiento del contrato.

    Aqui el lote trae un incidente en la regla del parto -diez filas con la terna
    prohibida- y la regla del mes sigue describiendo la fuente. El recenso con el
    resultado a la vista no debe acusar a la del mes por el incidente de la otra.
    """
    from unittest.mock import MagicMock

    from databricks.labs.dqx.engine import DQEngine

    from dcgov.operacion import recensar

    esquema = (
        "row_id string, tipo_parto string, aten_par string, sit_parto string, mes string, "
        "n_hijosv string, n_emb string, mul_parto string"
    )
    filas = [(str(i), "2", "5", "2", "3", "1", "1", "1") for i in range(10)]
    filas += [(str(100 + i), "1", "1", "1", "6", "1", "1", "1") for i in range(10)]
    lote = spark.createDataFrame(filas, esquema)

    reglas = enriquecer(reglas_dqx(contrato), contrato)
    marcado = DQEngine(workspace_client=MagicMock(), spark=spark).apply_checks_by_metadata(lote, reglas)

    aislado = {d.regla for d in recensar(lote, contrato, resultado=marcado)}
    assert "dcgov-R003" not in aislado, "la regla del mes se acuso por el incidente de otra"


def test_las_metricas_rechazan_una_carga_sin_validar(spark, ejecucion):
    """Hallazgo (a): devolver cero advertencias en silencio perdia las reglas warn."""
    cruda = spark.createDataFrame([("1",)], "row_id string")
    with pytest.raises(ValueError, match="resultado marcado"):
        metricas(cruda, cruda, cruda, ejecucion)


def test_el_reparto_devuelve_la_carga_marcada_de_una_sola_pasada(spark, carga, contrato, ejecucion):
    """Hallazgo (h) de la ronda 6: el cuaderno validaba cada carga dos veces.

    Las metricas necesitan contar advertencias y el recenso necesita saber que
    otras reglas incumple cada fila; las dos cosas viven en la carga entera con
    sus columnas de resultado, que ni las conformes ni la cuarentena conservan. El
    cuaderno la obtenia aplicando el contrato otra vez, de modo que las cifras
    salian de una pasada distinta de la que produjo las dos salidas.

    Lo que se exige aqui es que el reparto la entregue: con sus dos columnas de
    resultado y con *todas* las filas de la carga, no solo las desviadas.
    """
    from unittest.mock import MagicMock

    from databricks.labs.dqx.engine import DQEngine

    motor = DQEngine(workspace_client=MagicMock(), spark=spark)
    reglas = [r for r in enriquecer(reglas_dqx(contrato), contrato) if r["name"] != "dcgov_r002"]

    reparto = separar(carga, ejecucion, motor=motor, reglas=reglas)

    assert "_errors" in reparto.marcadas.columns
    assert "_warnings" in reparto.marcadas.columns
    assert reparto.marcadas.count() == carga.count()
    # Y sigue desempaquetandose como el par de siempre.
    conformes, cuarentena = reparto
    assert conformes is reparto.conformes and cuarentena is reparto.cuarentena
    # Las metricas, que antes necesitaban una segunda aplicacion, salen de ella.
    assert metricas(reparto.marcadas, conformes, cuarentena, ejecucion)["filas_entrada"] == carga.count()


def test_separar_rechaza_una_carga_sin_validar(spark, carga, ejecucion):
    """Sin motor ni columnas de resultado, el reparto mandaria todo a Silver."""
    with pytest.raises(ValueError, match="ya marcada"):
        separar(carga, ejecucion)


def test_la_cobertura_del_recenso_no_se_encoge_con_los_fallos_de_otras_reglas(spark, contrato, ejecucion):
    """Hallazgo (i) de la ronda 6: la cobertura compartia denominador con la tasa.

    Aislar las filas que no incumplen ninguna otra regla es el denominador
    correcto de la *tasa*. No lo es de la cobertura: sobre cuanto de la carga
    decide una regla no depende de que otras reglas fallen. Midiendo las dos sobre
    el subconjunto aislado, un lote sucio hacia caer la cobertura aparente de
    reglas intactas y podia devolverlas a revision por un motivo falso.

    El lote de aqui trae la mitad de sus filas incumpliendo la regla del parto. La
    cobertura de la regla del mes, que las evalua todas, tiene que seguir siendo 1.
    """
    from unittest.mock import MagicMock

    from databricks.labs.dqx.engine import DQEngine

    from dcgov.autoria.censo import aplicador_spark
    from dcgov.operacion.enmienda import _solo_esta_regla

    esquema = (
        "row_id string, tipo_parto string, aten_par string, sit_parto string, mes string, "
        "n_hijosv string, n_emb string, mul_parto string"
    )
    filas = [(str(i), "2", "5", "2", "3", "1", "1", "1") for i in range(10)]
    filas += [(str(100 + i), "1", "1", "1", "6", "1", "1", "1") for i in range(10)]
    lote = spark.createDataFrame(filas, esquema)
    reglas = enriquecer(reglas_dqx(contrato), contrato)
    marcado = DQEngine(workspace_client=MagicMock(), spark=spark).apply_checks_by_metadata(lote, reglas)

    conteo = aplicador_spark(marcado, aislar=_solo_esta_regla("dcgov_r003"))("mes BETWEEN 1 AND 12")

    assert conteo.filas == 20, "la cobertura se mide sobre la carga entera"
    assert conteo.evaluables == 20
    assert conteo.filas_aisladas == 10, "la tasa se mide sobre las filas sin otros incumplimientos"
    assert conteo.evaluables_aisladas == 10
    assert conteo.violaciones_aisladas == 0


def test_el_recenso_se_publica_como_filas_y_no_como_una_cadena():
    """Hallazgo (j): escrito como JSON, el recenso quedaba fuera del tablero.

    Y el caso que importa es el vacio: «corrio y no encontro nada» y «no corrio»
    no pueden verse iguales en el tablero.
    """
    from dcgov.operacion import filas_de_recenso, informe_de_recenso
    from dcgov.operacion.enmienda import Desviacion

    vacio = filas_de_recenso(informe_de_recenso([], "eevv", "1.0.0"))
    assert len(vacio) == 1 and vacio[0]["regla"] is None and vacio[0]["reglas_desviadas"] == 0

    una = Desviacion("dcgov-R001", "d", "V1", 0.001, 0.4, 0.9, "tasa por encima del umbral")
    filas = filas_de_recenso(informe_de_recenso([una], "eevv", "1.1.0"))
    assert [f["regla"] for f in filas] == ["dcgov-R001"]
    assert filas[0]["contrato_version"] == "1.1.0" and filas[0]["agravamiento"] == 0.399
