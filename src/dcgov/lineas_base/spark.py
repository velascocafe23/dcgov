"""Ejecucion de las lineas base en Databricks.

Importa pyspark, DQX y Great Expectations de forma perezosa: el modulo se
puede importar en CI sin esas dependencias, y solo falla si se ejecuta fuera
de Databricks.

Decision de diseno: L1 y L2 perfilan el corpus LIMPIO y sus reglas se aplican
al corrompido, como en produccion, donde las reglas se aprenden de cargas
previas y se aplican a la nueva. Perfilar el corrompido meteria los valores
inyectados en el dominio observado y perjudicaria al perfilador por un defecto
del diseno experimental.
"""

from __future__ import annotations

from typing import Any

from .extraccion import COLUMNAS_RESULTADO_DQX, Extraccion, detecciones_dqx, detecciones_gx

ID = "row_id"


def _expresion_vacia(check: dict) -> bool:
    impl = check.get("check") or {}
    if impl.get("function") != "sql_expression":
        return False
    return not str((impl.get("arguments") or {}).get("expression") or "").strip()


def aplicables(ws: Any, df: Any, checks: list[dict]) -> tuple[list[dict], list[str]]:
    """Las reglas que el motor acepta, y el motivo de cada una que no.

    El modelo de L2 y de L5 puede devolver una regla que DQX admite como
    metadato y Spark no sabe compilar: la segunda corrida de L5 de la sesion 8
    trajo una `sql_expression` vacia y `PARSE_EMPTY_STATEMENT` tumbo las dos
    lineas a la vez, con las reglas ya generadas. Lo que se hace aqui es lo
    mismo que haria quien use esa linea base en serio: retirar lo que no compila
    y seguir. Se retira con su motivo, que va a las notas de la corrida, porque
    una linea base que esconde sus reglas rotas parece mejor de lo que es.

    Primero se filtra lo que se sabe roto sin preguntarle a Spark; si aun asi el
    lote entero falla, se prueba regla a regla sobre un `limit(1)`, que es lo
    bastante barato para cien reglas y lo bastante real para que Spark compile.
    """
    from databricks.labs.dqx.engine import DQEngine

    motor = DQEngine(ws)
    buenas, malas = [], []
    for c in checks:
        if _expresion_vacia(c):
            malas.append(f"{c.get('name') or '(sin nombre)'}: sql_expression vacia")
        else:
            buenas.append(c)
    try:
        motor.apply_checks_by_metadata(df.limit(1), buenas).collect()
        return buenas, malas
    except Exception:  # noqa: BLE001 - el lote falla: se busca cual
        pass
    aceptadas = []
    muestra = df.limit(1)
    for c in buenas:
        try:
            motor.apply_checks_by_metadata(muestra, [c]).collect()
            aceptadas.append(c)
        except Exception as exc:  # noqa: BLE001
            malas.append(f"{c.get('name') or '(sin nombre)'}: {type(exc).__name__}: {str(exc)[:160]}")
    return aceptadas, malas


def _extraer(salida: Any) -> Extraccion:
    columnas = [c for c in COLUMNAS_RESULTADO_DQX if c in salida.columns]
    if not columnas:
        return Extraccion()
    condicion = " OR ".join(f"size({c}) > 0" for c in columnas)
    filas = salida.select(ID, *columnas).where(condicion).toLocalIterator()
    return detecciones_dqx(r.asDict(recursive=True) for r in filas)


def _juntar(partes: list[Extraccion]) -> Extraccion:
    """Una extraccion con la union de las detecciones de varias, sin repetir pares."""
    total = Extraccion()
    vistos: set = set()
    for parte in partes:
        for par in parte.detecciones:
            if par not in vistos:
                vistos.add(par)
                total.detecciones.append(par)
        total.sin_columnas += parte.sin_columnas
        total.omitidas += parte.omitidas
        for regla, n in parte.por_regla.items():
            total.por_regla[regla] = total.por_regla.get(regla, 0) + n
    return total


def aplicar_dqx(ws: Any, df: Any, checks: list[dict]) -> Extraccion:
    """Aplica reglas en formato metadata y extrae los pares (fila, columna).

    Primero el lote entero, que es lo barato. Si el lote falla EN EJECUCION
    -no al compilar, que eso lo filtra `aplicables`- se aplica regla a regla
    sobre el corpus completo y la que falle se retira con su motivo. El caso
    que obligo a esto: una regla de L2 o L5 compara una columna de texto con un
    numero, Spark con el modo ANSI intenta convertir y el valor 'N/D' no se
    convierte, de modo que `CAST_INVALID_INPUT` tumbaba la linea entera con
    las demas reglas sanas. Es exactamente el fallo que la compuerta de dcgov
    rechaza antes de ejecutar (`_CAST_DESNUDO`); una linea base no tiene esa
    compuerta, y lo justo es que su regla rota cuente como rota y no como
    tumba de todas las demas.
    """
    from databricks.labs.dqx.engine import DQEngine

    checks, inaplicables = aplicables(ws, df, checks)
    if not checks:
        return Extraccion(inaplicables=inaplicables)
    motor = DQEngine(ws)
    try:
        extraccion = _extraer(motor.apply_checks_by_metadata(df, checks))
    except Exception:  # noqa: BLE001 - el lote falla en ejecucion: se busca cual
        partes = []
        for c in checks:
            try:
                partes.append(_extraer(motor.apply_checks_by_metadata(df, [c])))
            except Exception as exc:  # noqa: BLE001
                inaplicables.append(
                    f"{c.get('name') or '(sin nombre)'}: en ejecucion, {type(exc).__name__}: {str(exc)[:160]}"
                )
        extraccion = _juntar(partes)
    extraccion.inaplicables = inaplicables
    return extraccion


MAX_TOKENS_SALIDA = 16000
"""Tope de tokens de la respuesta del modelo, para L2 y L5.

DQX 0.16 trae `LLMModelConfig.max_tokens = 1000` por omision. Con treinta y nueve
columnas, la respuesta del modelo es bastante mas larga que eso: la primera corrida
de L5 (sesion 8, 8 de octubre de 2026) se corto a mitad de la lista JSON y el
adaptador de DSPy no pudo leerla, de modo que la linea quedo sin reglas y el
cuaderno sin tabla. Subir el tope no cambia lo que el modelo recibe -la huella de
entrada es la misma- sino cuanto se le deja decir; y la tesis compara lo que el
modelo propone, no lo que cabe en mil tokens."""

TIEMPO_LIMITE = 600.0
"""Segundos por llamada. Los 30 por omision no alcanzan para una respuesta larga."""


def _generador(ws: Any, spark: Any, modelo: str | None = None, tope_tokens: int = MAX_TOKENS_SALIDA):
    from databricks.labs.dqx.profiler.generator import DQGenerator

    if modelo is None:
        return DQGenerator(workspace_client=ws, spark=spark)
    from databricks.labs.dqx.config import LLMModelConfig

    config = LLMModelConfig(model_name=modelo, max_tokens=tope_tokens, timeout=TIEMPO_LIMITE)
    return DQGenerator(workspace_client=ws, spark=spark, llm_model_config=config)


def perfilar(ws: Any, spark: Any, limpio: Any) -> tuple[Any, Any, dict]:
    """Perfil del corpus limpio completo, sin muestreo.

    Los valores por defecto del perfilador muestrean una fraccion y limitan
    las filas; se anulan para que L1 y L2 vean el mismo corpus que el resto.
    """
    from databricks.labs.dqx.profiler.profiler import DQProfiler

    datos = limpio.drop(ID)
    # llm_primary_key_detection apagado: L1 representa reglas inducidas solo
    # de los datos. DQX 0.16 lo activa por defecto si el extra [llm] esta
    # instalado, lo que metia un modelo de lenguaje dentro del perfilador.
    opciones = {"sample_fraction": 1.0, "limit": datos.count(), "llm_primary_key_detection": False}
    stats, perfiles = DQProfiler(workspace_client=ws, spark=spark).profile(datos, options=opciones)
    return stats, perfiles, opciones


def reglas_l1(ws: Any, spark: Any, perfiles: Any) -> list[dict]:
    return _generador(ws, spark).generate_dq_rules(perfiles)


def reglas_l2(
    ws: Any, spark: Any, stats: Any, modelo: str, tope_tokens: int = MAX_TOKENS_SALIDA
) -> list[dict]:
    """Sin contexto de negocio: el LLM infiere reglas solo de las estadisticas."""
    return _generador(ws, spark, modelo, tope_tokens).generate_dq_rules_ai_assisted(summary_stats=stats)


def reglas_contrato(ws: Any, spark: Any, ruta_contrato: str) -> list[dict]:
    """L3 y L4: compilacion del contrato con el generador nativo de DQX.

    `generate_schema_validation` viene en True por defecto en DQX 0.16 y hay que
    apagarlo, por dos razones de medicion y no de gusto. La regla que anade,
    `has_valid_schema`, es la unica del contrato que mira la tabla entera; y
    cuando falla, DQX atribuye el fallo a **todas** las columnas de la fila, de
    modo que una sola discrepancia de esquema -el `row_id` leido como BIGINT,
    por ejemplo- marcaria las cuarenta columnas de las cincuenta mil filas y la
    linea base saldria con recall perfecto sin haber visto un solo fallo.

    Apagarla es tambien lo que sostiene el hecho registrado en el preregistro,
    que L3 compila 94 reglas y que ninguna mira mas de una columna. La deriva
    de esquema no es cosa de las lineas base: la vigila `operacion.comprobar_esquema`.
    """
    return _generador(ws, spark).generate_rules_from_contract(
        contract_file=ruta_contrato,
        generate_predefined_rules=True,
        process_text_rules=False,
        generate_schema_validation=False,
    )


def aplicar_gx(df: Any, reglas: list[dict]) -> tuple[Extraccion, list[dict]]:
    """L5. `reglas` es una lista de {expectativa: NombreDeClase, kwargs: {...}}."""
    import great_expectations as gx

    contexto = gx.get_context(mode="ephemeral")
    fuente = contexto.data_sources.add_spark(name="dcgov")
    activo = fuente.add_dataframe_asset(name="eevv")
    definicion = activo.add_batch_definition_whole_dataframe("completo")
    lote = definicion.get_batch(batch_parameters={"dataframe": df})
    formato = {"result_format": "COMPLETE", "unexpected_index_column_names": [ID]}
    resultados = []
    for regla in reglas:
        expectativa = getattr(gx.expectations, regla["expectativa"])(**regla["kwargs"])
        resultados.append(lote.validate(expectativa, result_format=formato).to_json_dict())
    return detecciones_gx(resultados), resultados


from ..autoria.contexto import INSTRUCCION_BASE as INSTRUCCION_L5  # noqa: E402

"""Encabezado fijo del texto que recibe L5: EL MISMO objeto que recibe L4, y no
una copia. La version anterior eran dos literales iguales en dos ficheros, con
una prueba que vigilaba que no se separaran; desde la Enmienda 4 es una sola
constante, de modo que un cambio de dialecto llega a las dos lineas o a ninguna.
No menciona la taxonomia, los tipos de fallo ni el experimento."""


def reglas_l5(
    ws: Any,
    spark: Any,
    texto_ddi: str,
    ruta_limpio: str,
    modelo: str,
    instruccion: str = INSTRUCCION_L5,
    tope_tokens: int = MAX_TOKENS_SALIDA,
) -> list[dict]:
    """Ablacion de L4: mismo modelo y mismo DDI, sin el proceso de dcgov.

    Sin localizadores obligatorios, sin censo contra datos reales y sin
    revision humana. El agente recibe solo el texto del DDI y el esquema de la
    tabla limpia, que DQX lee de la ruta. La independencia la garantiza lo que
    esta funcion le entrega, no una instruccion.
    """
    from databricks.labs.dqx.config import InputConfig

    return _generador(ws, spark, modelo, tope_tokens).generate_dq_rules_ai_assisted(
        user_input=instruccion + texto_ddi,
        input_config=InputConfig(location=ruta_limpio, format="parquet"),
    )
