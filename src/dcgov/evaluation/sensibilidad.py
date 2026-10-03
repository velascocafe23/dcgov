"""Analisis de sensibilidad del criterio de acierto.

El criterio publicado (sesion 4, documentado en `metrics`) cuenta acertada una
instancia multicolumna si la herramienta marca esa fila por cualquiera de las
columnas que la instancia declara. Un revisor externo objeto que esa relajacion
no es neutral entre lineas base: una instancia con tres campos tiene el triple
de superficie para que su deteccion cuente que una de un solo campo, y las
instancias multicolumna son justamente las que produce la linea que el trabajo
propone. La objecion no se responde discutiendola: se responde midiendo las dos
cosas y publicando ambas columnas junto a su diferencia.

Este modulo no decide cual criterio es el bueno. Entrega, para cada cifra
publicada, su valor bajo los dos criterios y cuanto se mueve entre ellos, de
modo que el lector pueda rehacer la lectura con el criterio que prefiera.

NO REIMPLEMENTA `evaluate`. Llama a la misma funcion dos veces, con
`campos=campos` y con `campos=None`. Una pieza que reimplementa lo que mide
hereda de ello los supuestos equivocados y los confirma: en la ronda 7 de
revision ese modo de fallo aparecio tres veces (dos verificadores y un
recontador que repetian el bug que debian descubrir). Mientras las dos ramas
salgan de la misma funcion, cualquier defecto de `evaluate` afecta por igual a
las dos columnas y la diferencia sigue significando lo que dice significar.

Invariantes que esto garantiza y que las pruebas vigilan:

- El denominador no cambia. Las unidades de verdad-terreno son los pares
  (fila, instancia) del ledger, y `campos` solo altera que columnas admite cada
  unidad, no cuantas unidades hay. Por eso los dos recall son comparables.
- El relajado nunca acierta menos que el estricto, porque el conjunto de
  columnas admitidas del relajado contiene al del estricto. La contencion se
  rompe solo si el ledger anota una corrupcion en una columna que la instancia
  no declara; eso es un defecto del registro o del plan, no del criterio, y
  `campos_no_declarados` lo reporta antes de que la tabla lo disimule.
- Las anotaciones de fila completa (columna `*`: duplicados y trampas) no se
  mueven: no tienen celda culpable bajo ninguno de los dos criterios.
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from dataclasses import dataclass

import pandas as pd

from ..injection.ledger import ROW_LEVEL, Ledger
from .metrics import Result, evaluate

COLUMNAS_RESUMEN = ["metrica", "relajado", "estricto", "delta"]

COLUMNAS_POR_INSTANCIA = [
    "tipo",
    "estrategias",
    "campos_declarados",
    "n_injected",
    "aciertos_relajado",
    "aciertos_estricto",
    "recall_relajado",
    "recall_estricto",
    "delta_aciertos",
    "delta_recall",
    "cubierta_relajado",
    "cubierta_estricto",
]

# Orden de publicacion: el mismo de `comparison_table`, mas los dos
# denominadores. Un lector que ve "Unidades de verdad-terreno" con delta cero
# ya sabe que los dos recall se dividen por lo mismo.
_METRICAS = (
    ("Recall", lambda r: r.recall),
    ("Precision", lambda r: r.precision),
    ("FP (filas limpias)", lambda r: r.false_positive_rate),
    ("FP sobre trampas", lambda r: r.trap_false_positive_rate),
    ("Instancias cubiertas", lambda r: float(r.types_covered)),
    ("Instancias evaluadas", lambda r: float(r.types_total)),
    ("Detecciones", lambda r: float(r.n_detections)),
    (
        "Unidades de verdad-terreno",
        lambda r: float(r.per_type["n_injected"].sum()) if len(r.per_type) else 0.0,
    ),
)


def campos_declarados(campos: Mapping[str, Iterable[str]] | None, instancia: str) -> int:
    """Superficie que una instancia le ofrece al criterio relajado.

    Es el numero que el revisor senalo: con un campo los dos criterios
    coinciden, con tres hay tres columnas por las que la deteccion puede
    entrar. Se publica como columna para que la relacion entre superficie y
    desplazamiento se pueda leer, en vez de argumentarse.
    """
    return len(set((campos or {}).get(instancia, ())) - {ROW_LEVEL})


def campos_no_declarados(ledger: Ledger, campos: Mapping[str, Iterable[str]] | None) -> list[tuple[str, str]]:
    """Pares (instancia, columna) corrompidos fuera de los campos de la instancia.

    Es la unica condicion bajo la que el relajado puede acertar menos que el
    estricto, porque entonces el conjunto admitido del relajado deja fuera la
    celda que el estricto exige. No se corrige en silencio: si aparece, el
    registro declara mal sus campos o el plan inyecta donde no debe, y la tabla
    de sensibilidad se publicaria sobre una verdad-terreno incoherente.
    """
    fuera = set()
    for e in ledger.corruptions:
        if not e.instance or e.column == ROW_LEVEL:
            continue
        declaradas = set((campos or {}).get(e.instance, ())) - {ROW_LEVEL}
        if declaradas and e.column not in declaradas:
            fuera.add((e.instance, e.column))
    return sorted(fuera)


@dataclass
class Sensibilidad:
    """Las dos lecturas de una misma linea base, lado a lado.

    `relajado` es la cifra publicada; `estricto` es la misma medicion con el
    acierto por celda exacta (fila y columna). Nada se recalcula aqui: las dos
    son resultados de `evaluate`.
    """

    tool: str
    relajado: Result
    estricto: Result
    campos: Mapping[str, Iterable[str]] | None = None

    def resumen(self) -> pd.DataFrame:
        """Toda cifra publicada bajo los dos criterios, con su diferencia."""
        filas = []
        for nombre, leer in _METRICAS:
            rel, est = leer(self.relajado), leer(self.estricto)
            filas.append({"metrica": nombre, "relajado": rel, "estricto": est, "delta": rel - est})
        return pd.DataFrame(filas, columns=COLUMNAS_RESUMEN)

    def por_instancia(self) -> pd.DataFrame:
        """Detalle por instancia, con cuanto se mueve cada una entre criterios.

        El merge es externo a proposito: si una instancia apareciera en una sola
        de las dos tablas, el denominador habria cambiado y la comparacion no
        seria valida. Preferimos verlo como un NaN en la tabla que no verlo.
        """
        rel, est = self.relajado.per_type, self.estricto.per_type
        if rel.empty and est.empty:
            return pd.DataFrame(columns=COLUMNAS_POR_INSTANCIA)
        tabla = rel.merge(
            est[["tipo", "n_detected", "recall", "covered"]],
            on="tipo",
            how="outer",
            suffixes=("_relajado", "_estricto"),
        ).rename(
            columns={
                "n_detected_relajado": "aciertos_relajado",
                "n_detected_estricto": "aciertos_estricto",
                "covered_relajado": "cubierta_relajado",
                "covered_estricto": "cubierta_estricto",
            }
        )
        tabla["campos_declarados"] = [campos_declarados(self.campos, t) for t in tabla["tipo"]]
        tabla["delta_aciertos"] = tabla["aciertos_relajado"] - tabla["aciertos_estricto"]
        tabla["delta_recall"] = tabla["recall_relajado"] - tabla["recall_estricto"]
        return tabla[COLUMNAS_POR_INSTANCIA].sort_values(
            ["delta_aciertos", "tipo"], ascending=[False, True], ignore_index=True
        )

    def linea(self) -> str:
        """Una linea para el log: lo que se mueve y lo que no."""
        delta = self.relajado.recall - self.estricto.recall
        return (
            f"{self.tool}: recall {self.relajado.recall:.1%} relajado vs "
            f"{self.estricto.recall:.1%} estricto (delta {delta:+.1%}), "
            f"cobertura {self.relajado.types_covered} vs {self.estricto.types_covered} "
            f"de {self.relajado.types_total}"
        )


def comparar(
    ledger: Ledger,
    detections: Iterable,
    tool: str,
    n_rows: int,
    campos: Mapping[str, Iterable[str]] | None,
    coverage_threshold: float = 0.5,
    excluidas: Iterable | None = None,
) -> Sensibilidad:
    """Evalua la misma linea base con los dos criterios de acierto.

    `campos` es obligatorio y puede ser None: con None las dos ramas coinciden
    y el analisis resulta trivialmente vacio, que es la respuesta correcta para
    un ledger sin instancias declaradas. Hacerlo posicional evita el descuido
    de pedir sensibilidad y recibir dos veces el criterio estricto.

    Las detecciones se materializan antes de usarse: `evaluate` las consume, y
    pasar un generador dos veces dejaba la segunda rama con cero detecciones y
    una diferencia enorme que no existia.
    """
    pares = list(detections)
    comunes = dict(
        ledger=ledger,
        tool=tool,
        n_rows=n_rows,
        coverage_threshold=coverage_threshold,
        excluidas=excluidas,
    )
    return Sensibilidad(
        tool=tool,
        relajado=evaluate(detections=pares, campos=campos, **comunes),
        estricto=evaluate(detections=pares, campos=None, **comunes),
        campos=campos,
    )


def tabla_resumen(sensibilidades: Iterable[Sensibilidad]) -> pd.DataFrame:
    """Resumen de varias lineas base en una sola tabla, con la herramienta al frente."""
    partes = []
    for s in sensibilidades:
        parte = s.resumen()
        parte.insert(0, "Herramienta", s.tool)
        partes.append(parte)
    if not partes:
        return pd.DataFrame(columns=["Herramienta", *COLUMNAS_RESUMEN])
    return pd.concat(partes, ignore_index=True)


def tabla_por_instancia(sensibilidades: Iterable[Sensibilidad]) -> pd.DataFrame:
    """Detalle por instancia de varias lineas base, apilado."""
    partes = []
    for s in sensibilidades:
        parte = s.por_instancia()
        parte.insert(0, "Herramienta", s.tool)
        partes.append(parte)
    if not partes:
        return pd.DataFrame(columns=["Herramienta", *COLUMNAS_POR_INSTANCIA])
    return pd.concat(partes, ignore_index=True)


# ------------------------------------------------------- la cota que no necesita el ledger


@dataclass(frozen=True)
class Cota:
    """Lo que se puede afirmar del criterio **sin volver a medir**.

    El criterio relajado y el estricto solo pueden diferir en una unidad de
    verdad-terreno cuya instancia declare **dos o mas campos**: con uno solo, el
    conjunto admitido es el mismo por los dos caminos. Y una unidad con cero
    aciertos bajo el relajado tiene cero bajo el estricto, porque el admitido
    relajado contiene al estricto.

    De ahi se sigue una cota que se calcula con lo que ya esta versionado -el
    `por_instancia_<linea>.csv` de la corrida y el registro de la taxonomia- y
    sin el ledger, que no se versiona: **si ninguna instancia multicampo tiene
    aciertos, los dos criterios dan exactamente lo mismo**, y la objecion del
    revisor tiene efecto nulo sobre esa corrida.

    Importa que exista esta vía y no solo la medición completa. La medición
    exige el `.sav` del DANE, y mientras no se corra, la pregunta «¿el criterio
    relajado favorece a la linea que usted propone?» se queda sin respuesta. La
    cota la responde hoy, para las lineas ya medidas, con una desigualdad y no
    con una promesa.
    """

    linea: str
    instancias: int
    multicampo: int
    multicampo_con_aciertos: int
    aciertos_en_multicampo: int

    @property
    def delta_posible(self) -> bool:
        """¿Puede el criterio mover alguna cifra de esta linea?"""
        return self.multicampo_con_aciertos > 0

    def __str__(self) -> str:
        if not self.delta_posible:
            return (
                f"{self.linea}: los dos criterios coinciden. De {self.instancias} instancias, "
                f"{self.multicampo} relacionan dos o mas campos y ninguna tiene aciertos, "
                "de modo que no hay unidad en la que el criterio pueda diferir."
            )
        return (
            f"{self.linea}: el criterio PUEDE mover cifras. {self.multicampo_con_aciertos} de las "
            f"{self.multicampo} instancias multicampo tienen aciertos "
            f"({self.aciertos_en_multicampo} en total), y ahi los dos criterios pueden diferir. "
            "Hace falta la medicion completa."
        )


def cota_desde_corrida(
    por_instancia: pd.DataFrame,
    campos: Mapping[str, Iterable[str]] | None,
    linea: str = "?",
) -> Cota:
    """La cota de una linea, desde su `por_instancia_<linea>.csv` y el registro.

    `por_instancia` tiene que traer `tipo` y `n_detected`, que es lo que el
    cuaderno de lineas base escribe. No se toca el ledger ni el corpus.
    """
    faltan = {"tipo", "n_detected"} - set(por_instancia.columns)
    if faltan:
        raise ValueError(f"la tabla por instancia no trae {sorted(faltan)}")
    multi = [
        fila
        for fila in por_instancia.itertuples(index=False)
        if campos_declarados(campos, str(fila.tipo)) >= 2
    ]
    con_aciertos = [f for f in multi if int(f.n_detected) > 0]
    return Cota(
        linea=linea,
        instancias=len(por_instancia),
        multicampo=len(multi),
        multicampo_con_aciertos=len(con_aciertos),
        aciertos_en_multicampo=sum(int(f.n_detected) for f in con_aciertos),
    )


def tabla_de_cotas(cotas: Iterable[Cota]) -> pd.DataFrame:
    return pd.DataFrame(
        [
            {
                "linea": c.linea,
                "instancias": c.instancias,
                "multicampo": c.multicampo,
                "multicampo_con_aciertos": c.multicampo_con_aciertos,
                "aciertos_en_multicampo": c.aciertos_en_multicampo,
                "criterio_puede_mover_cifras": c.delta_posible,
            }
            for c in cotas
        ]
    )


# ------------------------------------------------- la premisa de la que depende la cota


class FormaDesconocida(ValueError):
    """Un bloque del plan cuyas columnas no se pueden determinar.

    Se levanta en vez de devolver un conjunto incompleto: la premisa de la cota
    existe para no suponer nada, y suponer que un bloque ilegible no corrompe
    nada es exactamente la suposicion que la invalida."""


CLAVES_DE_COLUMNA = ("column", "condition_column")
"""Claves del plan de inyeccion que nombran una columna que se corrompe."""


def columnas_del_bloque(bloque: Mapping) -> set[str]:
    """Las columnas que un bloque del plan puede anotar en el ledger.

    Un bloque anota la columna que corrompe. Las estrategias de combinacion
    declaran varias en `combinaciones`, y de ahi puede salir cualquiera de sus
    claves.
    """
    columnas = {str(bloque[c]) for c in CLAVES_DE_COLUMNA if bloque.get(c)}
    for combinacion in bloque.get("combinaciones") or ():
        # `E02` construye su propuesta con `dict(...)`, y `dict()` acepta tanto un
        # mapa como una lista de pares. Mirar solo el mapa dejaba pasar la
        # segunda forma: una auditoria construyo con ella un plan valido para el
        # motor e invisible para esta comprobacion, con un delta real de -100 %
        # sobre una instancia de un solo campo. Se admiten las dos, y lo que no
        # sea ninguna de las dos **no se da por bueno**.
        if isinstance(combinacion, Mapping):
            columnas |= {str(k) for k in combinacion}
        elif isinstance(combinacion, (list, tuple)):
            for par in combinacion:
                if isinstance(par, (list, tuple)) and len(par) == 2:
                    columnas |= {str(par[0])}
                else:
                    raise FormaDesconocida(
                        f"la combinacion {combinacion!r} no es un mapa ni una lista de pares: "
                        "no se puede saber que columnas corrompe, y darla por buena seria "
                        "declarar comprobada una premisa que no se comprobo"
                    )
        else:
            raise FormaDesconocida(f"la combinacion {combinacion!r} no tiene forma conocida; ver arriba")
    return columnas


def premisa_de_la_cota(plan: Iterable[Mapping], campos: Mapping[str, Iterable[str]] | None) -> list[str]:
    """Donde el plan corrompe una columna que su instancia no declara.

    **Esta es la premisa de la que depende `cota_desde_corrida`, y por eso se
    comprueba en vez de suponerse.**

    El argumento de la cota es que el conjunto admitido por el criterio relajado
    contiene al del estricto, de donde cero aciertos bajo el relajado implica
    cero bajo el estricto. Esa contencion **no es un teorema**: en
    `metrics.clasificar` el relajado admite `campos[instancia]` y el estricto
    admite `{columna anotada}`, de modo que la contencion se cumple si y solo si
    toda columna que el plan corrompe esta entre las que su instancia declara.

    Si no se cumple, la cota miente, y miente en el peor sitio: declara que los
    dos criterios coinciden cuando difieren, **incluso en instancias de un solo
    campo**, que la cota ni siquiera cuenta. Una auditoria externa lo midio: con
    la contencion, cero mentiras en veinte mil casos; sin ella, un 13,8 %.

    Se comprueba contra artefactos versionados -el plan de inyeccion y el
    registro de la taxonomia- y no contra el ledger, que no se versiona. Es
    justo lo que hace falta para que la cota no dependa de lo que promete no
    necesitar.
    """
    faltas = []
    for bloque in plan:
        if bloque.get("excluir"):
            continue
        instancia = str(bloque.get("instance") or "")
        declaradas = {str(c) for c in (campos or {}).get(instancia, ())} - {ROW_LEVEL}
        if not declaradas:
            # Sin campos declarados, `clasificar` usa la columna anotada por los
            # dos caminos: los criterios coinciden y no hay nada que exigir.
            continue
        ajenas = columnas_del_bloque(bloque) - declaradas
        if ajenas:
            faltas.append(
                f"{instancia}: el plan corrompe {', '.join(sorted(ajenas))}, "
                f"que la instancia no declara ({', '.join(sorted(declaradas))})"
            )
    return faltas
