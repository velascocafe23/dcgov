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


def aplicar_dqx(ws: Any, df: Any, checks: list[dict]) -> Extraccion:
    """Aplica reglas en formato metadata y extrae los pares (fila, columna)."""
    from databricks.labs.dqx.engine import DQEngine

    salida = DQEngine(ws).apply_checks_by_metadata(df, checks)
    columnas = [c for c in COLUMNAS_RESULTADO_DQX if c in salida.columns]
    if not columnas:
        return Extraccion()
    condicion = " OR ".join(f"size({c}) > 0" for c in columnas)
    filas = salida.select(ID, *columnas).where(condicion).toLocalIterator()
    return detecciones_dqx(r.asDict(recursive=True) for r in filas)


def _generador(ws: Any, spark: Any, modelo: str | None = None):
    from databricks.labs.dqx.profiler.generator import DQGenerator

    if modelo is None:
        return DQGenerator(workspace_client=ws, spark=spark)
    from databricks.labs.dqx.config import LLMModelConfig

    return DQGenerator(workspace_client=ws, spark=spark, llm_model_config=LLMModelConfig(model_name=modelo))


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


def reglas_l2(ws: Any, spark: Any, stats: Any, modelo: str) -> list[dict]:
    """Sin contexto de negocio: el LLM infiere reglas solo de las estadisticas."""
    return _generador(ws, spark, modelo).generate_dq_rules_ai_assisted(summary_stats=stats)


def reglas_contrato(ws: Any, spark: Any, ruta_contrato: str) -> list[dict]:
    """L3 y L4: compilacion del contrato con el generador nativo de DQX."""
    return _generador(ws, spark).generate_rules_from_contract(
        contract_file=ruta_contrato,
        generate_predefined_rules=True,
        process_text_rules=False,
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
