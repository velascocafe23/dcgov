"""L3 aplicada de verdad: Spark local, DQX real y el contrato que sale del DDI.

La medicion de L3 corre en Databricks sobre un corpus que no esta en el
repositorio, de modo que la unica forma de saber si una corrida va a medir lo que
dice medir es ejecutar el mecanismo completo aqui: parsear el DDI versionado,
construir el contrato, compilarlo con el generador nativo de DQX y aplicar las
reglas resultantes sobre filas reales de Spark.

Lo que estas pruebas cuidan, en orden de importancia:

1. **Que L3 no marque lo que no debe.** Sobre un corpus construido con los
   propios metadatos del DDI la tasa de deteccion tiene que ser cero. Una linea
   base que rechaza registros validos no se queda corta: arruina la precision y
   el bloque de control, y convierte la comparativa de la sustentacion en una
   comparacion de artefactos del preprocesamiento. Dos defectos que esta prueba
   encontro marcaban, entre los dos, las 400 filas de un corpus limpio.
2. **Que detecte lo que su material describe.** Un valor fuera del dominio
   declarado, un nulo en columna obligatoria, un valor fuera del rango, una
   longitud excedida y una clave duplicada: cinco fallos, uno por cada clase de
   regla que el generador deriva del contrato.
3. **Que los hechos de la plataforma en los que el contrato se apoya sigan
   siendo ciertos.** Si DQX cambia la semantica de `regex_match` o de los nulos,
   la suite lo nota en la corrida siguiente y no en la sustentacion.

El corpus se construye desde `docs/fuentes/COL-DANE-EEVV-2023.xml` y no a mano:
asi la prueba sigue valiendo si el documento cambia.
"""

from __future__ import annotations

import pathlib
import tempfile
from unittest.mock import MagicMock

import pandas as pd
import pytest
import yaml

from dcgov.fuentes import variables_ddi
from dcgov.injection.preparacion import como_texto
from dcgov.lineas_base import spark as lb
from dcgov.lineas_base.extraccion import CODIGOS_DE_BLANCO, _blanco_declarado, contrato_desde_ddi
from dcgov.seeds import rng

pytestmark = pytest.mark.spark

DDI = pathlib.Path(__file__).resolve().parents[1] / "docs/fuentes/COL-DANE-EEVV-2023.xml"
FICHERO = "F35"
FILAS = 200

# Fecha dentro del ancho declarado de fecha_nacm (10). El DDI no da categorias
# para esa variable, de modo que su unica regla es la de longitud y es la que
# permite aislarla de las demas.
FECHA = "01/01/2023"


@pytest.fixture(scope="module")
def variables():
    if not DDI.exists():  # pragma: no cover - el DDI va versionado
        pytest.skip("falta el DDI versionado")
    return variables_ddi(DDI, FICHERO)


@pytest.fixture(scope="module")
def sesion():
    pyspark = pytest.importorskip("pyspark")
    s = (
        pyspark.sql.SparkSession.builder.master("local[1]")
        .appName("dcgov-lineas-base")
        .config("spark.ui.enabled", "false")
        .config("spark.sql.shuffle.partitions", "1")
        .getOrCreate()
    )
    yield s
    s.stop()


def corpus_limpio(variables, n: int = FILAS, etiqueta: str = "pruebas:l3:limpio") -> pd.DataFrame:
    """Un corpus que satisface los metadatos del DDI por construccion.

    Cada columna se puebla con lo que el documento declara valido para ella -un
    entero del rango si es numerica, un codigo de su lista si es de caracter- y
    en el formato en que el corpus del experimento los almacena, que es el que
    `como_texto` define. Construirlo asi, y no a mano, es lo que hace que la
    prueba siga valiendo cuando el DDI cambie: una variable nueva entra en el
    corpus y en el contrato por la misma lectura del documento.

    La celda en blanco va como **nulo**, que es como la escribe el preprocesamiento
    del experimento, y no como el caracter con que el DDI la codifica. La version
    anterior de este generador metia ese caracter en el corpus como si fuera un
    codigo mas, de modo que corpus y contrato coincidian por construccion y la
    prueba no podia ver si la obligatoriedad estaba bien leida. La auditoria lo
    llamo por su nombre: ahi no habia cobertura, habia un espejo.
    """
    g = rng(etiqueta)
    datos: dict = {"row_id": [str(i) for i in range(n)]}
    for var in variables:
        if var.tipo == "numeric" and var.rango:
            desde, hasta = int(var.rango[0]), int(var.rango[1])
            datos[var.nombre] = [str(v) for v in g.integers(desde, hasta + 1, size=n)]
            continue
        codigos = sorted(
            {como_texto(c) for c, _ in var.categorias if c.strip() not in CODIGOS_DE_BLANCO} - {None}
        )
        if not codigos:
            datos[var.nombre] = [FECHA] * n
            continue
        valores = list(g.choice(codigos, size=n))
        if _blanco_declarado(var):
            # Donde el documento admite la celda vacia, el corpus la trae vacia:
            # es el caso que el contrato tiene que dejar pasar y el que la version
            # anterior de esta prueba no podia ejercer.
            en_blanco = g.random(n) < 0.3
            valores = [None if vacia else v for v, vacia in zip(valores, en_blanco)]
        datos[var.nombre] = valores
    return pd.DataFrame(datos)


def _poner(marco: pd.DataFrame, fila: str, columna: str, valor) -> None:
    """Escribe una celda reconstruyendo la columna entera.

    `marco.loc[mascara, columna] = None` sobre una columna de objetos no deja
    None: pandas lo convierte en NaN y `createDataFrame` lo lleva a Spark como
    la **cadena** "NaN", de modo que la regla de obligatoriedad no lo ve y las
    de dominio y longitud marcan un fallo que no es el inyectado. La prueba que
    probara el nulo con `.loc` daria por detectado un nulo que nunca existio.
    """
    posicion = marco.index[marco["row_id"] == fila][0]
    columna_nueva = list(marco[columna])
    columna_nueva[marco.index.get_loc(posicion)] = valor
    marco[columna] = pd.Series(columna_nueva, index=marco.index, dtype=object)


def compilar(variables, columnas, sesion) -> list[dict]:
    """El contrato de L3 compilado por el mismo camino que usa el cuaderno."""
    ruta = pathlib.Path(tempfile.mkdtemp()) / "contrato_l3.yaml"
    ruta.write_text(
        yaml.safe_dump(contrato_desde_ddi("eevv_2023", variables, columnas), allow_unicode=True),
        encoding="utf-8",
    )
    return lb.reglas_contrato(MagicMock(), sesion, str(ruta))


@pytest.fixture(scope="module")
def reglas(variables, sesion):
    columnas = ["row_id"] + [v.nombre for v in variables]
    return compilar(variables, columnas, sesion)


def test_el_corpus_limpio_del_ddi_no_dispara_ninguna_regla_de_l3(variables, sesion, reglas):
    """La prueba que mas importa: cero detecciones sobre registros validos.

    Dos defectos la hacian fallar, ambos medidos sobre 400 filas de este mismo
    corpus antes de corregirlos:

    - los codigos del DDI viajaban con sus ceros a la izquierda mientras el
      corpus los almacena sin ellos (`05` frente a `5`), y las nueve columnas
      afectadas -`mes`, `apgar1`, `apgar2`, `niv_edum`, `niv_edup`,
      `numconsul`, `cod_dpto`, `codpres`, `codptore`- producian 1742
      detecciones sobre las 400 filas, todas ellas falsas;
    - `patron_de_rango(0, 99)` colapsaba a `^([0-9])$` y rechazaba del 10 al 99,
      lo que marcaba 394 de las 400 filas por `ultcurmad` y `ultcurpad`.

    Ninguno de los dos era visible desde el conteo de reglas compiladas, que es
    lo unico que se podia comprobar sin aplicarlas.
    """
    marco = corpus_limpio(variables)
    extraccion = lb.aplicar_dqx(MagicMock(), sesion.createDataFrame(marco), reglas)

    assert extraccion.detecciones == [], "L3 marca registros que el DDI declara validos"
    assert extraccion.omitidas == 0, "una regla que no se pudo evaluar no mide nada"
    # Una deteccion sin columnas no se puede atribuir y la funcion de evaluacion
    # la descarta: si aparece, la corrida esta perdiendo informacion en silencio.
    assert extraccion.sin_columnas == 0


def test_l3_detecta_los_cinco_fallos_que_sus_reglas_describen(variables, sesion):
    """Un fallo por clase de regla, y ninguna deteccion de mas.

    La igualdad es exacta a proposito: comprobar solo que los cinco aparecen
    dejaria pasar una linea base que marca medio corpus y acierta por volumen,
    que es justo el modo de fallo que la precision del experimento mide.

    Los cinco se eligen para que cada uno active una sola regla y la atribucion
    sea inequivoca: `cod_munic` excede su ancho pero su lista es un catalogo abierto y no tiene dominio,
    y `edad_padre` cae fuera del rango sin cambiar de longitud.
    """
    marco = corpus_limpio(variables)
    _poner(marco, "10", "mes", "13")  # fuera del dominio declarado (01-12)
    _poner(marco, "20", "sexo", None)  # nulo en columna obligatoria
    _poner(marco, "30", "edad_padre", "7")  # fuera del rango declarado (13-999)
    # El ancho se prueba sobre una columna OBLIGATORIA: `fecha_nacm` es la unica
    # que el DDI deja sin recuento de invalidos, de modo que sale opcional y una
    # columna opcional no lleva ninguna regla (ni dominio ni longitud).
    _poner(marco, "40", "cod_munic", "0001")  # excede el ancho declarado (3)
    # La clave duplicada: una copia entera de la primera fila. Es la unica regla
    # de L3 que mira la fila y no la celda.
    marco = pd.concat([marco, marco[marco["row_id"] == "0"]], ignore_index=True)

    reglas = compilar(variables, list(marco.columns), sesion)
    extraccion = lb.aplicar_dqx(MagicMock(), sesion.createDataFrame(marco), reglas)

    assert sorted(extraccion.detecciones) == [
        ("0", "row_id"),
        ("10", "mes"),
        ("20", "sexo"),
        ("30", "edad_padre"),
        ("40", "cod_munic"),
    ]
    # Y cada uno por la regla que le corresponde, no por otra que coincidio.
    assert set(extraccion.por_regla) == {
        "row_id_not_unique",
        "mes_invalid_pattern",
        "sexo_is_null",
        "edad_padre_invalid_pattern",
        "cod_munic_too_long",
    }
    assert extraccion.sin_columnas == 0 and extraccion.omitidas == 0


def test_el_patron_anclado_es_lo_que_hace_exacto_el_dominio_en_dqx(sesion):
    """`regex_match` de DQX es de coincidencia parcial, no total.

    De ahi que `patron_de_dominio` y `patron_de_rango` anclen con `^...$`. Sin
    los anclajes la misma alternancia acepta cualquier cadena que contenga un
    codigo valido: `13` pasaria como mes porque contiene `1`, y las veinticuatro
    instancias de dominio declarado del plan quedarian sin detectar mientras el
    conteo de reglas compiladas seguiria siendo 114.
    """
    df = sesion.createDataFrame([("a", "13"), ("b", "7")], "row_id string, mes string")
    alternancia = "|".join(str(m) for m in range(1, 13))
    reglas = [
        {
            "name": nombre,
            "criticality": "error",
            "check": {"function": "regex_match", "arguments": {"column": "mes", "regex": patron}},
        }
        for nombre, patron in (("anclado", f"^({alternancia})$"), ("sin_anclar", f"({alternancia})"))
    ]
    extraccion = lb.aplicar_dqx(MagicMock(), df, reglas)

    assert extraccion.detecciones == [("a", "mes")], "el mes 13 solo lo rechaza el patron anclado"
    assert extraccion.por_regla == {"anclado": 1}


def test_un_nulo_lo_ve_solo_la_obligatoriedad_y_una_cadena_vacia_no(sesion):
    """Como reparte DQX un nulo y una cadena vacia entre las tres reglas.

    Importa para que la deteccion sea atribuible a la instancia inyectada:

    - un nulo lo marca `is_not_null` y **solo** esa regla; ni el patron ni la
      longitud deciden sobre el, de modo que el nulo del bloque de control A1 no
      se cuenta tres veces;
    - una cadena vacia es lo contrario: `is_not_null` no la ve -no es nula- y en
      cambio el patron la rechaza. Un corpus que guardara "" en vez de nulo
      mediria una violacion de dominio donde hay una de completitud, y en una
      columna sin dominio declarado no mediria nada. Por eso `normalizar` y
      `cli._como_texto` convierten la cadena vacia en nulo antes de escribir el
      corpus, y por eso esta prueba fija la semantica que esa conversion supone.
    """
    df = sesion.createDataFrame([("nulo", None), ("vacia", ""), ("buena", "1")], "row_id string, sexo string")
    reglas = [
        {
            "name": "sexo_is_null",
            "criticality": "error",
            "check": {"function": "is_not_null", "arguments": {"column": "sexo"}},
        },
        {
            "name": "sexo_invalid_pattern",
            "criticality": "error",
            "check": {"function": "regex_match", "arguments": {"column": "sexo", "regex": "^(1|2|3)$"}},
        },
        {
            "name": "sexo_too_long",
            "criticality": "error",
            "check": {
                "function": "sql_expression",
                "arguments": {"expression": "LENGTH(sexo) <= 1", "columns": ["sexo"]},
            },
        },
    ]
    extraccion = lb.aplicar_dqx(MagicMock(), df, reglas)

    assert sorted(extraccion.detecciones) == [("nulo", "sexo"), ("vacia", "sexo")]
    assert extraccion.por_regla == {"sexo_is_null": 1, "sexo_invalid_pattern": 1}


def test_la_compilacion_de_produccion_no_trae_la_regla_de_esquema(variables, sesion, reglas):
    """`generate_schema_validation` viene en True y hay que apagarlo.

    La regla que anade, `has_valid_schema`, es la unica del contrato que mira la
    tabla entera, y cuando falla DQX le atribuye el fallo a **todas** las
    columnas de la fila: una sola discrepancia de esquema -el `row_id` escrito
    como entero, por ejemplo, que es como lo deja `prepare.py` en el corpus
    limpio- marcaria las cuarenta columnas de todas las filas y L3 saldria con
    recall perfecto sin haber visto un solo fallo.

    Esta prueba comprueba las dos mitades del hecho: que el camino de produccion
    no genera la regla, y que si se generara se comportaria como se describe.
    """
    assert len(reglas) == 94
    assert not [r for r in reglas if r["check"]["function"] == "has_valid_schema"]

    df = sesion.createDataFrame([("1", "3")], "row_id string, mes string")
    fallo = [
        {
            "name": "esquema",
            "criticality": "error",
            "check": {
                "function": "has_valid_schema",
                "arguments": {"expected_schema": "row_id STRING, mes STRING, ausente STRING"},
            },
        }
    ]
    extraccion = lb.aplicar_dqx(MagicMock(), df, fallo)
    assert sorted(extraccion.detecciones) == [("1", "mes"), ("1", "row_id")]
