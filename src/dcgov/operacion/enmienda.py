"""Que el contrato se entere de que envejecio, y que la cuarentena se vacie.

Dos piezas pequenas que la ronda 4 del comite identifico como lo minimo -no lo
ideal- para que el artefacto sirva a una cartera de fuentes y no a una sola. El
revisor lo dijo asi: «lo que hoy me frena no es que falte gobierno fino; es que el
artefacto no tiene forma de enterarse de que envejecio, ni de que alguien atendio lo
que desvio».

**El recenso.** Un contrato se escribe contra un corpus y se aplica contra los que
vengan despues. Cuando la fuente cambia -el instituto publica otro ano, cambia una
categoria, deja de usar un codigo- alguna de sus reglas deja de describir el dominio,
y hoy nadie se entera hasta que la tasa de cuarentena se dispara y alguien interpreta
el tablero a mano. El recenso vuelve a correr el censo que ya existe, pero contra la
carga entrante en vez del corpus original, y devuelve **que reglas dejaron de
describir la fuente**. No propone la enmienda ni la aplica: eso sigue siendo una
decision humana. Solo hace que la decision llegue a tiempo y acotada: tres reglas que
revisar en vez de treinta y seis.

**La remediacion.** La cuarentena lleva una columna de estado desde la ronda 1, y
hasta ahora nadie la movia. Una cuarentena que no se vacia no es una cola de trabajo:
es una tabla que nadie abre a los dos meses. `remediar` marca filas como atendidas,
deja constancia de quien y cuando, y permite devolverlas a la carga siguiente.
"""

from __future__ import annotations

import datetime as dt
from dataclasses import dataclass
from typing import Any

try:  # el paquete se importa sin Spark (la mesa de gobierno, el CLI sobre CSV)
    from pyspark.errors import AnalysisException
except ImportError:  # pragma: no cover - solo sin pyspark

    class AnalysisException(Exception):  # type: ignore[no-redef]
        """Marcador: sin pyspark no hay sesion que la levante."""


from ..autoria.censo import COBERTURA_MINIMA, UMBRAL, aplicador_spark
from ..contrato.perfil import _es_de_dcgov, _prop, _reglas, veredicto_de_censo


def _expresion_equivalente(regla: dict) -> str | None:
    """La condicion que hay que evaluar para recensar una regla.

    Las reglas escritas como expresion la traen consigo. Las predefinidas de DQX
    -el dominio de una columna, la obligatoriedad- no, y recensar solo las
    primeras dejaria fuera justo las que mas envejecen: un catalogo al que el
    productor agrega una categoria es el caso tipico de regla que deja de
    describir la fuente. De ahi que aqui se derive su equivalente.
    """
    verificacion = (regla.get("implementation") or {}).get("check") or {}
    argumentos = verificacion.get("arguments", {})
    if argumentos.get("expression"):
        return argumentos["expression"]
    funcion = verificacion.get("function")
    columna = argumentos.get("column")
    if not columna:
        return None
    if funcion == "is_in_list":
        from .pipeline import _literal

        valores = ", ".join("'" + _literal(v) + "'" for v in argumentos.get("allowed", []))
        return f"{columna} IN ({valores})" if valores else None
    if funcion == "is_not_null":
        return f"{columna} IS NOT NULL"
    if funcion == "is_not_null_and_not_empty":
        return f"{columna} IS NOT NULL AND {columna} <> ''"
    return None


@dataclass(frozen=True)
class Desviacion:
    """Una regla del contrato vigente que ya no describe la carga que llega."""

    regla: str
    descripcion: str
    localizadores: str
    tasa_original: float
    tasa_ahora: float
    cobertura_ahora: float
    motivo: str

    @property
    def agravamiento(self) -> float:
        """Cuanto empeoro respecto del censo con que se publico la regla."""
        return round(self.tasa_ahora - self.tasa_original, 6)


def _solo_esta_regla(regla: str) -> Any:
    """Condicion: la fila no incumple ninguna regla salvo, quiza, la que se recensa.

    Es el denominador correcto **de la tasa**, y no el corpus entero. El censo
    original corre sobre el corpus *limpio*; la carga que llega es cruda y trae
    errores reales, de modo que comparar una tasa con la otra mide dos cosas
    distintas. Sin este aislamiento, un lote con un incidente de calidad enciende
    todas las reglas a la vez -justo cuando menos ruido se quiere- y el recenso se
    vuelve una segunda alarma de tasa de cuarentena en vez de un detector de
    envejecimiento.

    El criterio es el que distingue una cosa de la otra: una fila que falla *solo*
    esta regla hace sospechar de la regla; una que falla varias hace sospechar del
    dato.

    No es, en cambio, el denominador de la cobertura. Sobre cuanto de la carga
    decide una regla no depende de que otras reglas fallen, y medirlo aqui hacia
    caer la cobertura aparente de reglas intactas cuando llegaba un lote sucio
    (ronda 6). La cobertura se mide sobre la carga entera; es la razon de que esto
    sea una condicion y ya no un filtro sobre el DataFrame.
    """
    from pyspark.sql import functions as F

    otros = F.filter(F.coalesce(F.col("_errors"), F.array()), lambda e: e["name"] != F.lit(regla))
    return F.size(otros) == 0


def recensar(
    df: Any,
    contrato: dict,
    umbral: float = UMBRAL,
    cobertura_minima: float = COBERTURA_MINIMA,
    resultado: Any = None,
) -> list[Desviacion]:
    """Reglas del contrato que la carga nueva ya no sostiene.

    Devuelve solo las que cambiaron de veredicto: las que el censo original avalo
    y que ahora violarian demasiados registros, o que decidirian sobre demasiado
    pocos. Una regla que sigue avalada no aparece, porque una lista que incluye
    todo no es una alerta.

    `resultado` es la salida de DQX sobre la misma carga. Cuando se entrega, la
    **tasa** de cada regla se mide sobre las filas que no incumplen ninguna otra,
    que es lo que separa «la fuente cambio» de «el lote vino sucio», mientras la
    **cobertura** se sigue midiendo sobre la carga entera, porque sobre cuanto
    decide una regla no depende de que otras fallen. Sin `resultado`, el recenso
    corre sobre la carga entera y su tasa hay que leerla como lo que es: la
    proporcion de lo que llega que la regla rechaza.
    """
    aplicar = aplicador_spark(df)
    desviadas: list[Desviacion] = []
    for _tabla, _columna, regla in _reglas(contrato):
        if not _es_de_dcgov(regla):
            continue
        expresion = _expresion_equivalente(regla)
        if not expresion:
            continue  # una regla cuya condicion no se puede derivar no se recensa
        nombre = ((regla.get("implementation") or {}).get("name")) or ""
        if resultado is not None and nombre:
            aplicar_regla = aplicador_spark(resultado, aislar=_solo_esta_regla(nombre))
        else:
            aplicar_regla = aplicar
        try:
            conteo = aplicar_regla(expresion)
        except AnalysisException as exc:  # la carga nueva puede no traer la columna
            desviadas.append(
                Desviacion(
                    regla=regla.get("id", "?"),
                    descripcion=regla.get("description", ""),
                    localizadores=",".join(_prop(regla, "dcgovLocalizadores") or []),
                    tasa_original=(_prop(regla, "dcgovCenso") or {}).get("tasa", 0.0),
                    tasa_ahora=float("nan"),
                    cobertura_ahora=0.0,
                    motivo=f"la regla no se puede evaluar sobre la carga nueva: {type(exc).__name__}",
                )
            )
            continue
        # La cobertura sobre la carga entera; la tasa sobre las filas aisladas.
        # Son dos preguntas distintas y antes compartian denominador (ronda 6).
        cobertura = round(conteo.evaluables / conteo.filas, 6) if conteo.filas else 0.0
        if conteo.evaluables_aisladas is None:
            evaluables, violaciones = conteo.evaluables, conteo.violaciones
        else:
            evaluables, violaciones = conteo.evaluables_aisladas, conteo.violaciones_aisladas
        censo = {
            "evaluables": evaluables,
            "violacionesNativas": violaciones,
            "coberturaEvaluable": cobertura,
            "coberturaMinima": cobertura_minima,
            "umbral": umbral,
        }
        veredicto, motivo = veredicto_de_censo(censo)
        if veredicto == "aceptada":
            continue
        original = _prop(regla, "dcgovCenso") or {}
        desviadas.append(
            Desviacion(
                regla=regla.get("id", "?"),
                descripcion=regla.get("description", ""),
                localizadores=",".join(_prop(regla, "dcgovLocalizadores") or []),
                tasa_original=original.get("tasa", 0.0),
                tasa_ahora=round(violaciones / evaluables, 6) if evaluables else 0.0,
                cobertura_ahora=censo["coberturaEvaluable"],
                motivo=motivo,
            )
        )
    return desviadas


def _urgencia(d: Desviacion) -> tuple[int, float]:
    """Lo que no se puede evaluar va primero; lo demas, por cuanto empeoro."""
    agravamiento = d.agravamiento
    indefinido = agravamiento != agravamiento  # NaN
    return (0 if indefinido else 1, 0.0 if indefinido else -agravamiento)


def informe_de_recenso(desviadas: list[Desviacion], fuente: str, contrato_version: str) -> dict:
    """El recenso en una forma publicable junto a las metricas de la ejecucion."""
    return {
        "fuente": fuente,
        "contrato_version": contrato_version,
        "momento": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
        "reglas_desviadas": len(desviadas),
        "detalle": [
            {
                "regla": d.regla,
                "localizadores": d.localizadores,
                "tasa_original": d.tasa_original,
                "tasa_ahora": d.tasa_ahora,
                "cobertura_ahora": d.cobertura_ahora,
                "agravamiento": d.agravamiento,
                "motivo": d.motivo,
            }
            # Primero lo que no se puede evaluar -una columna que desaparecio es la
            # senal mas urgente- y despues lo que mas empeoro. Ordenar por el
            # agravamiento a secas dejaba los NaN en un lugar indefinido (ronda 5).
            for d in sorted(desviadas, key=_urgencia)
        ],
    }


def filas_de_recenso(informe: dict) -> list[dict]:
    """El informe de recenso como filas de tabla, que es lo que el tablero puede leer.

    Hasta la ronda 6 el recenso se publicaba como una sola columna con el JSON del
    informe. Eso lo dejaba fuera del tablero -ninguna vista puede agrupar por regla
    dentro de una cadena- y con el, fuera de la vista, la unica senal que avisa de
    que el contrato envejecio.

    Cuando no hay reglas desviadas devuelve igualmente una fila, con `regla` nula.
    Sin ella, «el recenso corrio y no encontro nada» y «el recenso no corrio» se
    ven iguales en el tablero, y son lo contrario una de la otra.
    """
    comun = {
        "fuente": informe["fuente"],
        "contrato_version": informe["contrato_version"],
        "momento": informe["momento"],
        "reglas_desviadas": informe["reglas_desviadas"],
    }
    if not informe["detalle"]:
        return [
            {
                **comun,
                "regla": None,
                "localizadores": None,
                "tasa_original": None,
                "tasa_ahora": None,
                "cobertura_ahora": None,
                "agravamiento": None,
                "motivo": None,
            }
        ]
    return [{**comun, **d} for d in informe["detalle"]]


ESTADOS_REMEDIACION = ("remediada", "descartada")


def remediar(
    spark: Any,
    tabla: str,
    clave: str,
    filas,
    estado: str,
    quien: str,
    nota: str = "",
    regla: str | None = None,
) -> int:
    """Marca filas de la cuarentena como atendidas, y deja constancia de quien.

    Con `regla`, solo los incumplimientos de esa regla en esas filas: una fila
    con dos reglas incumplidas puede estar bien para una y mal para la otra, y la
    mesa de gobierno decide por (fila, regla).

    No las borra. Una fila desviada que se remedia sigue siendo evidencia de que
    la fuente tuvo ese problema, y borrarla perderia la serie que el tablero usa
    para responder si una version del contrato detecto mas o solo molesto mas.
    """
    if estado not in ESTADOS_REMEDIACION:
        raise ValueError(f"estado {estado!r}; se admite {' o '.join(ESTADOS_REMEDIACION)}")
    if not quien:
        raise ValueError("la remediacion la decide alguien: 'quien' no puede quedar vacio")
    from .pipeline import _literal

    claves = ", ".join("'" + _literal(f) + "'" for f in filas)
    if not claves:
        return 0
    por_regla = f" AND dcgov_regla = '{_literal(regla)}'" if regla else ""
    spark.sql(
        f"UPDATE {tabla} SET dcgov_estado = '{estado}', dcgov_remediado_por = '{_literal(quien)}', "
        f"dcgov_remediado_en = current_timestamp(), dcgov_nota_remediacion = '{_literal(nota)}' "
        f"WHERE {clave} IN ({claves}) AND dcgov_estado = 'pendiente'{por_regla}"
    )
    return spark.sql(
        f"SELECT count(*) AS n FROM {tabla} WHERE {clave} IN ({claves}) "
        f"AND dcgov_estado = '{estado}'{por_regla}"
    ).first()["n"]


def para_reproceso(spark: Any, cuarentena: str, bronce: str, clave: str) -> Any:
    """Las filas remediadas que vuelven a la carga siguiente.

    El informe dice que el reingreso a Silver ocurre por reproceso; esta es la
    consulta que lo hace posible, y hasta la ronda 4 no existia en ninguna parte.
    """
    return spark.sql(
        f"SELECT b.* FROM {bronce} b WHERE b.{clave} IN "
        f"(SELECT DISTINCT {clave} FROM {cuarentena} WHERE dcgov_estado = 'remediada')"
    )
