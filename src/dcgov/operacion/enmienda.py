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
        valores = ", ".join("'" + str(v).replace("'", "\\'") + "'" for v in argumentos.get("allowed", []))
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


def recensar(
    df: Any,
    contrato: dict,
    umbral: float = UMBRAL,
    cobertura_minima: float = COBERTURA_MINIMA,
) -> list[Desviacion]:
    """Reglas del contrato que la carga nueva ya no sostiene.

    Devuelve solo las que cambiaron de veredicto: las que el censo original avalo
    y que ahora violarian demasiados registros, o que decidirian sobre demasiado
    pocos. Una regla que sigue avalada no aparece, porque una lista que incluye
    todo no es una alerta.
    """
    aplicar = aplicador_spark(df)
    desviadas: list[Desviacion] = []
    for _tabla, _columna, regla in _reglas(contrato):
        if not _es_de_dcgov(regla):
            continue
        expresion = _expresion_equivalente(regla)
        if not expresion:
            continue  # una regla cuya condicion no se puede derivar no se recensa
        try:
            filas, evaluables, violaciones = aplicar(expresion)
        except Exception as exc:  # noqa: BLE001 - la carga nueva puede no tener la columna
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
        censo = {
            "evaluables": evaluables,
            "violacionesNativas": violaciones,
            "coberturaEvaluable": round(evaluables / filas, 6) if filas else 0.0,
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
            for d in sorted(desviadas, key=lambda d: -d.agravamiento)
        ],
    }


ESTADOS_REMEDIACION = ("remediada", "descartada")


def remediar(
    spark: Any,
    tabla: str,
    clave: str,
    filas,
    estado: str,
    quien: str,
    nota: str = "",
) -> int:
    """Marca filas de la cuarentena como atendidas, y deja constancia de quien.

    No las borra. Una fila desviada que se remedia sigue siendo evidencia de que
    la fuente tuvo ese problema, y borrarla perderia la serie que el tablero usa
    para responder si una version del contrato detecto mas o solo molesto mas.
    """
    if estado not in ESTADOS_REMEDIACION:
        raise ValueError(f"estado {estado!r}; se admite {' o '.join(ESTADOS_REMEDIACION)}")
    if not quien:
        raise ValueError("la remediacion la decide alguien: 'quien' no puede quedar vacio")
    claves = ", ".join("'" + str(f).replace("'", "\\'") + "'" for f in filas)
    if not claves:
        return 0
    columnas = (
        "dcgov_remediado_por STRING, dcgov_remediado_en TIMESTAMP, dcgov_nota_remediacion STRING"
    )
    spark.sql(f"ALTER TABLE {tabla} ADD COLUMNS ({columnas})")
    spark.sql(
        f"UPDATE {tabla} SET dcgov_estado = '{estado}', dcgov_remediado_por = '{quien}', "
        f"dcgov_remediado_en = current_timestamp(), dcgov_nota_remediacion = '{nota}' "
        f"WHERE {clave} IN ({claves}) AND dcgov_estado = 'pendiente'"
    )
    return spark.sql(
        f"SELECT count(*) AS n FROM {tabla} WHERE {clave} IN ({claves}) AND dcgov_estado = '{estado}'"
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
