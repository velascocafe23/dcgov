"""La mesa de gobierno: lo que alguien decidió sobre la cuarentena, aplicado.

La cuarentena no se vacía sola (ADR-005): cada fila desviada espera que alguien
decida si el dato está mal o si la que está mal es la regla, y esa decisión
queda escrita con quién y cuándo. `docs/portal/gobierno.html` es donde se decide
(en el navegador, sobre la cuarentena exportada, sin servidor); este módulo es lo
que aplica lo decidido, en la tabla de cuarentena si hay Spark o sobre el CSV
exportado si no lo hay, y lo que saca de ahí las reglas que deben volver a
revisión.

El fichero de decisiones es un CSV con estas columnas, en este orden:

    clave_columna, clave, regla, estado, motivo, quien, nota, decidido_en

- `estado` es uno de los dos estados de remediación de la cuarentena
  (`remediada`, `descartada`); `pendiente` no es una decisión.
- `motivo` dice por qué, con el vocabulario de MOTIVOS: es lo que convierte una
  cola de filas en una señal sobre el contrato. `regla_a_revision` significa que
  la fila es legítima y la que falla es la regla: esa regla vuelve a la cola de
  revisión del contrato, y `reglas_a_revision` la lista.
- `quien` no puede ir vacío, por la misma razón que en `remediar`.
"""

from __future__ import annotations

import csv
from collections.abc import Iterable
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from .enmienda import ESTADOS_REMEDIACION, remediar

COLUMNAS_DECISION = ("clave_columna", "clave", "regla", "estado", "motivo", "quien", "nota", "decidido_en")

MOTIVOS = {
    "dato_erroneo": ("remediada", "El dato estaba mal y se corrigió en la fuente; la fila se reprocesa."),
    "reprocesar": (
        "remediada",
        "La fila vuelve a Bronze tal cual: el incumplimiento fue de la carga, no del dato.",
    ),
    "regla_a_revision": (
        "descartada",
        "El dato es legítimo: la que falla es la regla, que vuelve a revisión del contrato.",
    ),
    "no_aplica": (
        "descartada",
        "La regla no aplica a esta fila (caso que el documento admite y la regla no contempla).",
    ),
    "duplicado": ("descartada", "La fila ya está atendida por otra decisión o es un duplicado de carga."),
}
"""Por qué se decide lo que se decide. El estado sale del motivo, y no al revés:
quien decide dice qué pasó, y de ahí se sigue si la fila queda remediada o
descartada."""


@dataclass(frozen=True)
class Decision:
    clave_columna: str
    clave: str
    regla: str
    estado: str
    motivo: str
    quien: str
    nota: str = ""
    decidido_en: str = ""


class DecisionInvalida(ValueError):
    """Una fila del fichero de decisiones que no se puede aplicar, y por qué."""


def leer_decisiones(ruta: str | Path) -> list[Decision]:
    """Las decisiones del CSV, validadas una por una antes de tocar nada."""
    with Path(ruta).open(newline="", encoding="utf8") as f:
        lector = csv.DictReader(f)
        faltan = [c for c in COLUMNAS_DECISION if c not in (lector.fieldnames or [])]
        if faltan:
            raise DecisionInvalida(f"al fichero de decisiones le faltan columnas: {', '.join(faltan)}")
        decisiones = []
        for n, fila in enumerate(lector, start=2):
            d = Decision(**{c: (fila.get(c) or "").strip() for c in COLUMNAS_DECISION})
            if not d.clave or not d.regla or not d.clave_columna:
                raise DecisionInvalida(f"línea {n}: clave_columna, clave y regla no pueden ir vacías")
            if d.motivo not in MOTIVOS:
                raise DecisionInvalida(f"línea {n}: motivo {d.motivo!r}; se admite {', '.join(MOTIVOS)}")
            if d.estado not in ESTADOS_REMEDIACION:
                raise DecisionInvalida(
                    f"línea {n}: estado {d.estado!r}; se admite {' o '.join(ESTADOS_REMEDIACION)}"
                )
            if d.estado != MOTIVOS[d.motivo][0]:
                raise DecisionInvalida(
                    f"línea {n}: el motivo {d.motivo} implica el estado {MOTIVOS[d.motivo][0]}, no {d.estado}"
                )
            if not d.quien:
                raise DecisionInvalida(
                    f"línea {n}: la decisión la toma alguien; 'quien' no puede quedar vacío"
                )
            decisiones.append(d)
    return decisiones


def reglas_a_revision(decisiones: Iterable[Decision]) -> dict[str, int]:
    """Las reglas que al menos una decisión devuelve a revisión, con cuántas filas lo piden."""
    cuenta: dict[str, int] = {}
    for d in decisiones:
        if d.motivo == "regla_a_revision":
            cuenta[d.regla] = cuenta.get(d.regla, 0) + 1
    return dict(sorted(cuenta.items(), key=lambda kv: (-kv[1], kv[0])))


def _nota(d: Decision) -> str:
    return f"[{d.motivo}] {d.nota}".strip()


def aplicar_a_tabla(spark: Any, tabla: str, decisiones: list[Decision]) -> dict[str, int]:
    """Aplica las decisiones sobre la tabla de cuarentena, con `remediar`.

    Una llamada por grupo (clave de fila, regla, estado, quien, nota), que es lo
    que `remediar` sabe escribir de una vez. Devuelve cuántas filas quedaron en
    cada estado.
    """
    aplicadas: dict[str, int] = {}
    grupos: dict[tuple, list[str]] = {}
    for d in decisiones:
        grupos.setdefault((d.clave_columna, d.regla, d.estado, d.quien, _nota(d)), []).append(d.clave)
    for (clave_columna, regla, estado, quien, nota), claves in grupos.items():
        n = remediar(spark, tabla, clave_columna, claves, estado, quien=quien, nota=nota, regla=regla)
        aplicadas[estado] = aplicadas.get(estado, 0) + n
    return aplicadas


def aplicar_a_csv(cuarentena: str | Path, decisiones: list[Decision], salida: str | Path) -> dict[str, int]:
    """Lo mismo, sobre la cuarentena exportada a CSV: para la demostración y
    para quien gobierna sin Spark a mano. Escribe el CSV con las mismas columnas
    y las filas decididas marcadas; las demás quedan tal cual."""
    import pandas as pd

    frame = pd.read_csv(cuarentena, dtype=str, keep_default_na=False)
    for columna in ("dcgov_estado", "dcgov_remediado_por", "dcgov_remediado_en", "dcgov_nota_remediacion"):
        if columna not in frame.columns:
            frame[columna] = ""
    aplicadas: dict[str, int] = {}
    ahora = datetime.now(timezone.utc).isoformat(timespec="seconds")
    for d in decisiones:
        if d.clave_columna not in frame.columns:
            raise DecisionInvalida(f"la cuarentena no tiene la columna de clave {d.clave_columna!r}")
        mascara = (
            (frame[d.clave_columna] == d.clave)
            & (frame["dcgov_regla"] == d.regla)
            & (frame["dcgov_estado"].isin(["", "pendiente"]))
        )
        n = int(mascara.sum())
        if n:
            frame.loc[mascara, "dcgov_estado"] = d.estado
            frame.loc[mascara, "dcgov_remediado_por"] = d.quien
            frame.loc[mascara, "dcgov_remediado_en"] = d.decidido_en or ahora
            frame.loc[mascara, "dcgov_nota_remediacion"] = _nota(d)
            aplicadas[d.estado] = aplicadas.get(d.estado, 0) + n
    frame.to_csv(salida, index=False)
    return aplicadas
