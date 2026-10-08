"""Censo de una propuesta contra datos reales.

La compuerta del proceso. La sesion 3 mostro que una regla puede tener
localizador en el documento y aun asi ser falsa: la version original de B8
fallaba en 615 registros oficiales porque ignoraba los partos multiples, y la
candidata K15 leia el DDI literalmente y la muestra la contradecia en el 96 %.
De ahi la regla de trabajo: el documento propone y los datos refutan.

El censo ejecuta la expresion de la propuesta sobre el corpus limpio con la
misma semantica de tres valores que DQX usa en Spark (una fila pasa si la
expresion es TRUE, falla si es FALSE y no es evaluable si es NULL), y mide que
proporcion de los registros evaluables ya la violan antes de inyectar nada.
Una tasa por encima del umbral no prueba que los datos esten mal: casi siempre
senala que la regla esta mal formulada, y por eso vuelve a revision.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Protocol

from ..contrato.perfil import veredicto_de_censo

UMBRAL = 0.01
"""Presupuesto de violaciones nativas POR CELDA por encima del cual una propuesta
vuelve a revision. Con 1 %, la version original de B8 (1,24 %) dispara y la
reformulada (0,18 %) no.

Desde la Enmienda 5 (2026-10-08) el umbral efectivo de una regla es este
presupuesto dividido por el numero de columnas que la regla declara: una regla
de una columna sigue con el 1 %, una de dos con el 0,5 %. La sesion 9 enseno por
que: dos familias de reglas de dos columnas con 0,72 % y 0,93 % de violaciones
nativas pasaron el censo y, sobre el corpus corrompido, marcaron dos celdas por
fila; el presupuesto de falsos positivos del experimento es por celda y el
umbral era por fila, y con reglas de dos columnas las dos cosas dejan de
coincidir. Ver `umbral_efectivo`."""


def umbral_efectivo(propuesta, umbral: float = UMBRAL) -> float:
    """El umbral de una regla: el presupuesto por celda entre sus columnas."""
    columnas = max(1, len(getattr(propuesta, "columnas", None) or []))
    return round(umbral / columnas, 6)


COBERTURA_MINIMA = 0.5
"""Proporcion minima del corpus sobre la que la regla tiene que decidir algo.

Una expresion que devuelve NULL no marca la fila: en DQX la fila pasa a Silver
como conforme. Una regla evaluable en el 5 % del corpus puede entonces exhibir
una tasa de violacion de cero y pasar la compuerta gobernando casi nada, mientras
el 95 % restante entra sin que ninguna metrica lo registre. El comite de revision
senalo este modo de fallo silencioso en la ronda 1 (T-07), y esta cota lo cierra:
por debajo de ella la propuesta vuelve a revision aunque su tasa sea cero."""


@dataclass(frozen=True)
class Conteo:
    """Lo que una expresion deja al pasar sobre un corpus.

    Las tres primeras cifras y no dos: sin el total no se puede saber sobre que
    parte del corpus decide la regla, que es justo lo que distingue una regla que
    no encuentra violaciones de una que no mira casi nada.

    Las tres ultimas solo las trae el recenso, y responden una pregunta distinta
    de la del censo. Al recensar un contrato contra una carga cruda hay que medir
    dos cosas sobre denominadores distintos: **cuanto de la carga gobierna la
    regla**, que se mide sobre la carga entera porque no se encoge porque otras
    reglas fallen, y **que proporcion de lo que gobierna viola**, que se mide
    aislando las filas que no incumplen ninguna otra regla para no confundir «la
    fuente cambio» con «el lote vino sucio». Antes de la ronda 6 las dos se
    median sobre el subconjunto aislado, de modo que un lote con un incidente de
    calidad hacia caer la cobertura aparente de reglas intactas.

    Se desempaqueta como la terna de siempre, que es lo que el censo usa.
    """

    filas: int
    evaluables: int
    violaciones: int
    filas_aisladas: int | None = None
    evaluables_aisladas: int | None = None
    violaciones_aisladas: int | None = None

    def __iter__(self):
        return iter((self.filas, self.evaluables, self.violaciones))


class Aplicador(Protocol):
    """Cuenta filas, evaluables y violaciones de una expresion sobre el corpus limpio."""

    def __call__(self, expresion: str) -> Conteo: ...


def aplicador_duckdb(frame) -> Aplicador:
    """Aplicador local sobre un DataFrame de pandas, con SQL real.

    DuckDB y Spark comparten la logica de tres valores del SQL estandar, pero no
    todo: ante una division por cero DuckDB devuelve infinito y Spark devuelve
    nulo o lanza un error segun su modo ANSI. Por eso el censo local exige que la
    expresion sea booleana y envuelve su evaluacion, de modo que lo que aqui no
    se puede juzgar quede como no evaluable en vez de contarse como cumplido. El
    censo que entra al contrato es el que corre sobre Spark con el corpus
    completo; este sostiene las pruebas y el trabajo local.
    """
    import duckdb

    conexion = duckdb.connect()
    conexion.register("corpus", frame)

    def aplicar(expresion: str) -> tuple[int, int, int]:
        tipo = conexion.execute(f"SELECT typeof(TRY(({expresion}))) FROM corpus LIMIT 1").fetchone()
        if tipo and tipo[0] != "BOOLEAN":
            raise TypeError(f"la expresion no es una condicion booleana sino {tipo[0]}")
        consulta = (
            "SELECT count(*), count(*) FILTER (WHERE c IS NOT NULL), count(*) FILTER (WHERE c IS FALSE) "
            f"FROM (SELECT TRY(({expresion})) AS c FROM corpus)"
        )
        filas, evaluables, violaciones = conexion.execute(consulta).fetchone()
        return Conteo(int(filas), int(evaluables), int(violaciones))

    return aplicar


def aplicador_spark(df, aislar: Any = None) -> Aplicador:
    """Aplicador sobre un DataFrame de Spark, para el corpus completo en Databricks.

    Es el censo que vale: el contrato se publica con lo que cuenta aqui. Exige
    tambien una condicion booleana, de modo que una expresion que el motor
    acepta pero que no decide nada no pueda colarse como regla.

    `aislar` es una condicion sobre la fila que el recenso usa para medir la tasa
    sobre un subconjunto sin alterar el denominador de la cobertura. Las seis
    cifras salen de una sola pasada: filtrar el DataFrame y aplicar dos veces
    costaria dos barridos por regla.
    """
    from pyspark.sql import functions as F
    from pyspark.sql.types import BooleanType

    def aplicar(expresion: str) -> Conteo:
        condicion = F.expr(expresion)
        tipo = df.select(condicion.alias("c")).schema["c"].dataType
        if not isinstance(tipo, BooleanType):
            raise TypeError(f"la expresion no es una condicion booleana sino {tipo.simpleString()}")
        cuentas = [
            F.count(F.lit(1)).alias("n"),
            F.count(F.when(condicion.isNotNull(), 1)).alias("ev"),
            F.count(F.when(condicion == F.lit(False), 1)).alias("vi"),
        ]
        if aislar is not None:
            cuentas += [
                F.count(F.when(aislar, 1)).alias("n_a"),
                F.count(F.when(aislar & condicion.isNotNull(), 1)).alias("ev_a"),
                F.count(F.when(aislar & (condicion == F.lit(False)), 1)).alias("vi_a"),
            ]
        fila = df.select(*cuentas).first()
        if aislar is None:
            return Conteo(int(fila["n"]), int(fila["ev"]), int(fila["vi"]))
        return Conteo(
            int(fila["n"]),
            int(fila["ev"]),
            int(fila["vi"]),
            int(fila["n_a"]),
            int(fila["ev_a"]),
            int(fila["vi_a"]),
        )

    return aplicar


def censar(
    propuesta,
    aplicar: Aplicador,
    muestra: str,
    umbral: float = UMBRAL,
    cobertura_minima: float = COBERTURA_MINIMA,
) -> dict:
    """Contrasta una propuesta con los datos y devuelve su censo.

    Dos cosas devuelven una propuesta a revision, y conviene no confundirlas:
    que viole demasiados registros oficiales -la regla describe mal el dominio- o
    que decida sobre demasiado pocos -la regla gobierna casi nada y su tasa de
    cero no significa lo que parece-. El censo distingue las dos y dice cual fue.

    El veredicto `revisar` no rechaza la regla: la devuelve a la persona que
    gobierna, con la evidencia a la vista.
    """
    umbral = umbral_efectivo(propuesta, umbral)
    try:
        filas, evaluables, violaciones = aplicar(propuesta.expresion)
    except Exception as exc:  # noqa: BLE001 - el motor SQL rechaza la expresion
        propuesta.descarte = f"la expresion no se puede ejecutar: {type(exc).__name__}: {str(exc)[:160]}"
        return {}

    tasa = round(violaciones / evaluables, 6) if evaluables else 0.0
    cobertura = round(evaluables / filas, 6) if filas else 0.0
    if not evaluables:
        propuesta.descarte = "ningun registro de la muestra es evaluable para esta regla"
    # El veredicto lo decide una sola funcion, compartida con el validador del
    # contrato: tenerlo dos veces los hacia contradecirse (N-02, ronda 2).
    veredicto, motivo = veredicto_de_censo(
        {
            "evaluables": evaluables,
            "violacionesNativas": violaciones,
            "coberturaEvaluable": cobertura,
            "coberturaMinima": cobertura_minima,
            "umbral": umbral,
        }
    )
    propuesta.censo = {
        "muestra": muestra,
        "filas": filas,
        "evaluables": evaluables,
        "noEvaluables": filas - evaluables,
        "coberturaEvaluable": cobertura,
        "coberturaMinima": cobertura_minima,
        "violacionesNativas": violaciones,
        "tasa": tasa,
        "umbral": umbral,
        "veredicto": veredicto,
        "motivo": motivo,
    }
    return propuesta.censo


def censar_todas(
    propuestas,
    aplicar: Aplicador,
    muestra: str,
    umbral: float = UMBRAL,
    cobertura_minima: float = COBERTURA_MINIMA,
) -> list:
    """Censa las propuestas que superaron el filtro de forma."""
    for p in propuestas:
        if p.viable:
            censar(p, aplicar, muestra, umbral, cobertura_minima)
    return propuestas


def resumen(propuestas) -> list[dict]:
    """Tabla de la cola de revision: una fila por propuesta, con su evidencia."""
    filas = []
    for i, p in enumerate(propuestas, 1):
        censo = p.censo or {}
        filas.append(
            {
                "n": i,
                "descripcion": p.descripcion,
                "columnas": ",".join(p.columnas),
                "localizadores": ",".join(p.localizadores),
                "evaluables": censo.get("evaluables", 0),
                "noEvaluables": censo.get("noEvaluables", 0),
                "cobertura": censo.get("coberturaEvaluable", 0.0),
                "violaciones": censo.get("violacionesNativas", 0),
                "tasa": censo.get("tasa", 0.0),
                "veredicto": p.descarte or censo.get("veredicto", "sin censar"),
                "motivo": p.descarte or censo.get("motivo", ""),
            }
        )
    return filas


def contar(propuestas) -> dict[str, int]:
    estados = {"aceptada": 0, "revisar": 0, "descartada": 0}
    for p in propuestas:
        if not p.viable:
            estados["descartada"] += 1
        else:
            estados[(p.censo or {}).get("veredicto", "revisar")] += 1
    return estados


__all__ = [
    "COBERTURA_MINIMA",
    "UMBRAL",
    "Aplicador",
    "Conteo",
    "aplicador_duckdb",
    "aplicador_spark",
    "censar",
    "censar_todas",
    "contar",
    "resumen",
]
