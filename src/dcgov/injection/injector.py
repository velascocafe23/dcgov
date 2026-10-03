"""Motor de inyeccion de errores, agnostico al dataset.

Dos capas separadas (ADR-002):

- La **estrategia** es un mecanismo de corrupcion. No sabe nada del dominio:
  recibe una fila y parametros, y propone cambios. Vive aqui.
- La **instancia** es una expectativa con procedencia documental. Vive en el
  registro del dominio (`dcgov.taxonomies`) y el motor la recibe de forma
  explicita, nunca la resuelve contra un registro global.

Cuando un bloque del plan declara instancia, el motor la usa como oraculo en
dos puntos. Antes de corromper, exige que la fila original sea evaluable y NO
viole la instancia: asi ninguna violacion nativa de los datos oficiales entra
al ledger como si fuera inyectada. Despues de corromper, exige que la fila SI
la viole: asi toda anotacion del ledger es, por construccion, una violacion
real de la expectativa que dice violar. Una propuesta que no la viola se
descarta y se reintenta.

El oraculo garantiza la validez de la verdad-terreno, no la del detector. El
detector evaluado es otro artefacto (el contrato compilado, DQX, GX) y se mide
despues, con `dcgov.evaluation`.

Anadir una estrategia es escribir una funcion y decorarla. Correr sobre un
dataset nuevo es escribir un YAML y un registro, no tocar este archivo.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Any, Callable, Optional

import numpy as np
import pandas as pd

from ..seeds import rng
from ..taxonomy import Instancia, Registro
from .control import auditar
from .ledger import ROW_LEVEL, Entry, Ledger

Fila = dict
Propuesta = Optional[dict]
"""Cambios propuestos {columna: valor}, o None si la estrategia no aplica a la fila."""

ProponerFila = Callable[[Fila, dict, np.random.Generator], Propuesta]

INTENTOS_POR_DEFECTO = 10

_ID_ESTRATEGIA = re.compile(r"E\d{2}_[a-z0-9_]+$")


@dataclass(frozen=True)
class Estrategia:
    id: str
    proponer: ProponerFila
    agrega_fila: bool = False
    """Si True, la propuesta no modifica la fila: crea una fila nueva (duplicados)."""


_REGISTRY: dict[str, Estrategia] = {}


def _validar_id_estrategia(error_id: str) -> None:
    """Las estrategias son mecanismos de corrupcion, no tipos de un dominio.

    Deliberadamente NO se validan contra un registro de taxonomia: el arnes
    debe correr sobre cualquier dataset. La union entre estrategia e instancia
    la declara el plan del experimento.
    """
    if not _ID_ESTRATEGIA.match(error_id):
        raise ValueError(f"identificador de estrategia invalido: {error_id!r}")


def strategy(error_id: str, agrega_fila: bool = False) -> Callable[[ProponerFila], ProponerFila]:
    """Registra una estrategia de corrupcion."""
    _validar_id_estrategia(error_id)

    def decorator(fn: ProponerFila) -> ProponerFila:
        _REGISTRY[error_id] = Estrategia(error_id, fn, agrega_fila)
        return fn

    return decorator


def registered() -> list[str]:
    return sorted(_REGISTRY)


# --------------------------------------------------------------------------
# Utilidades de las estrategias
# --------------------------------------------------------------------------


def _elegir(valores: list, generator: np.random.Generator) -> Any:
    return valores[int(generator.integers(len(valores)))]


def _numero(valor: Any) -> float | None:
    if valor is None:
        return None
    try:
        num = float(valor)
    except (TypeError, ValueError):
        return None
    return None if np.isnan(num) else num


def _como_original(nuevo: float, original: Any) -> Any:
    """Devuelve el numero con la representacion del valor original.

    Si la columna guarda texto ("3"), el valor inyectado tambien es texto; si
    guarda enteros, entero. Un cambio de representacion seria un segundo fallo
    no declarado, del tipo que detecta F3, y contaminaria la medicion.
    """
    entero = float(nuevo).is_integer()
    if isinstance(original, str):
        return str(int(nuevo)) if entero else str(nuevo)
    if isinstance(original, (int, np.integer)) and entero:
        return int(nuevo)
    return nuevo


def _dominio(cfg: dict) -> list:
    dominio = cfg.get("domain")
    if dominio is None:
        dominio = cfg.get("_observado", [])
    return list(dominio)


# --------------------------------------------------------------------------
# Las diez estrategias. Cada una documenta el mecanismo, no el dominio.
# --------------------------------------------------------------------------


@strategy("E01_valor_fuera_de_dominio")
def fuera_de_dominio(fila: Fila, cfg: dict, g: np.random.Generator) -> Propuesta:
    """Sustituye el valor por uno que no pertenece al catalogo declarado.

    Parametros: `column`, `sentinel` (valor fijo) o `sentinels` (lista).
    """
    candidatos = cfg.get("sentinels") or [cfg.get("sentinel", "99")]
    return {cfg["column"]: _elegir(list(candidatos), g)}


@strategy("E02_contradiccion_entre_campos")
def contradiccion(fila: Fila, cfg: dict, g: np.random.Generator) -> Propuesta:
    """Fija varios campos a una combinacion que el plan declara excluyente.

    Parametros: `combinaciones`, lista de {columna: valor}. Se elige una.
    Cada valor, por separado, pertenece a su dominio.
    """
    return dict(_elegir(list(cfg["combinaciones"]), g))


@strategy("E03_incoherencia_aritmetica")
def incoherencia_aritmetica(fila: Fila, cfg: dict, g: np.random.Generator) -> Propuesta:
    """Rompe una relacion de orden entre dos cantidades del registro.

    Fija `column` = `referencia` + d (o - d si `sentido: menor`), con d entero
    en [1, `delta_max`]. Parametros: `column`, `referencia`, `sentido`,
    `delta_max` (3 por defecto).
    """
    ref = _numero(fila.get(cfg["referencia"]))
    if ref is None:
        return None
    d = int(g.integers(1, int(cfg.get("delta_max", 3)) + 1))
    nuevo = ref - d if cfg.get("sentido", "mayor") == "menor" else ref + d
    return {cfg["column"]: _como_original(nuevo, fila.get(cfg["column"]))}


@strategy("E04_codigo_invalido_estructura_valida")
def codigo_invalido(fila: Fila, cfg: dict, g: np.random.Generator) -> Propuesta:
    """Sustituye un codigo por otro de identico formato tomado de un pool.

    El pool por defecto son los codigos observados en la propia columna: cada
    uno es estructuralmente valido y existe en algun contexto, lo que el
    oraculo usa para quedarse solo con los que no existen en ESTE contexto
    (por ejemplo, un municipio valido en otro departamento).
    Parametros: `column`, `pool` opcional.
    """
    actual = fila.get(cfg["column"])
    pool = [v for v in (cfg.get("pool") or cfg.get("_observado", [])) if str(v) != str(actual)]
    return {cfg["column"]: _elegir(pool, g)} if pool else None


@strategy("E05_relacion_temporal_imposible")
def relacion_temporal(fila: Fila, cfg: dict, g: np.random.Generator) -> Propuesta:
    """Invierte la precedencia entre dos marcas de tiempo del registro.

    Fija `column` en un instante posterior (o anterior, `orden: antes`) a
    `referencia`, desplazado entre 1 y `desfase_max` unidades. Acepta marcas
    numericas u ordinales (unidad = 1) y fechas (unidad = 1 dia).
    """
    base = fila.get(cfg["referencia"])
    k = int(g.integers(1, int(cfg.get("desfase_max", 3)) + 1))
    signo = -1 if cfg.get("orden", "despues") == "antes" else 1
    num = _numero(base)
    if num is not None:
        return {cfg["column"]: _como_original(num + signo * k, fila.get(cfg["column"]))}
    try:
        fecha = pd.Timestamp(base)
    except (TypeError, ValueError):
        return None
    if pd.isna(fecha):
        return None
    return {cfg["column"]: (fecha + pd.Timedelta(days=signo * k)).date().isoformat()}


@strategy("E06_desplazamiento_de_categoria")
def desplazamiento_categoria(fila: Fila, cfg: dict, g: np.random.Generator) -> Propuesta:
    """Sustituye por otro valor del mismo catalogo: valido pero incorrecto.

    Es el mecanismo que ningun perfilador puede detectar, porque el valor
    resultante pertenece al dominio observado. Parametros: `column`, `domain`
    opcional (por defecto, el dominio observado).
    """
    actual = fila.get(cfg["column"])
    alternativas = [v for v in _dominio(cfg) if str(v) != str(actual)]
    return {cfg["column"]: _elegir(alternativas, g)} if alternativas else None


@strategy("E07_nulo_semantico_enmascarado")
def nulo_enmascarado(fila: Fila, cfg: dict, g: np.random.Generator) -> Propuesta:
    """Reemplaza el valor real por un valor de relleno que parece legitimo.

    Simula el sistema fuente que, ante un dato ausente, escribe un valor por
    defecto del catalogo en lugar de nulo. Por defecto el relleno es la moda
    observada de la columna, que es el caso mas dificil de distinguir.
    Parametros: `column`, `relleno` opcional.
    """
    relleno = cfg.get("relleno", cfg.get("_moda"))
    if relleno is None or str(relleno) == str(fila.get(cfg["column"])):
        return None
    return {cfg["column"]: relleno}


@strategy("E08_violacion_de_dependencia_condicional")
def dependencia_condicional(fila: Fila, cfg: dict, g: np.random.Generator) -> Propuesta:
    """Fija un valor prohibido dado el valor de otra columna del registro.

    Parametros: `column`, `condition_column`, `condition_value` (o lista),
    `forbidden_value` (o lista). No aplica a filas que no cumplen la condicion.
    """
    condiciones = cfg["condition_value"]
    condiciones = condiciones if isinstance(condiciones, list) else [condiciones]
    if str(fila.get(cfg["condition_column"])) not in {str(c) for c in condiciones}:
        return None
    prohibidos = cfg["forbidden_value"]
    prohibidos = prohibidos if isinstance(prohibidos, list) else [prohibidos]
    return {cfg["column"]: _elegir(prohibidos, g)}


@strategy("E09_duplicado_semantico", agrega_fila=True)
def duplicado_semantico(fila: Fila, cfg: dict, g: np.random.Generator) -> Propuesta:
    """Emite una copia del registro, opcionalmente con campos perturbados.

    Sin `perturbar`, la copia es exacta. Con `perturbar: [col, ...]`, cada
    columna listada se desplaza a otro valor de su dominio observado, de modo
    que la copia describe la misma entidad sin coincidir byte a byte.
    Devuelve la fila completa nueva, no un diff.
    """
    nueva = dict(fila)
    for col in cfg.get("perturbar", []):
        dominio = [v for v in cfg.get("_observados", {}).get(col, []) if str(v) != str(fila.get(col))]
        if not dominio:
            return None
        nueva[col] = _elegir(dominio, g)
    return nueva


@strategy("E10_unidad_o_escala_incorrecta")
def escala_incorrecta(fila: Fila, cfg: dict, g: np.random.Generator) -> Propuesta:
    """Expresa el valor en otra unidad multiplicandolo por `factor` (1000).

    Solo aplica a magnitudes numericas. Sobre una variable categorica
    codificada no produce un fallo de escala sino un codigo fuera de dominio,
    y por eso el plan no debe usarla alli.
    """
    num = _numero(fila.get(cfg["column"]))
    if num is None:
        return None
    return {cfg["column"]: _como_original(num * float(cfg.get("factor", 1000)), fila.get(cfg["column"]))}


@strategy("E11_anulacion_de_valor")
def anulacion(fila: Fila, cfg: dict, g: np.random.Generator) -> Propuesta:
    """Borra el valor: la celda queda nula.

    Se anadio en la sesion 3 porque ninguna de las diez estrategias originales
    producia un nulo, y sin ella la instancia de control A1 era inalcanzable.
    Parametros: `column`. No aplica si la celda ya es nula.
    """
    return None if fila.get(cfg["column"]) is None else {cfg["column"]: None}


# --------------------------------------------------------------------------
# Oraculo
# --------------------------------------------------------------------------


def _mismo_valor(a: Any, b: Any) -> bool:
    if a is None or b is None:
        return a is None and b is None
    return str(a) == str(b)


def _sin_id(fila: Fila) -> Fila:
    return {k: v for k, v in fila.items() if k not in ("row_id", "id_fila")}


def _estado(inst: Instancia, fila: Fila, ctx: dict) -> bool | None:
    """True si viola, False si es evaluable y conforme, None si no evaluable."""
    return inst.evaluar(fila, ctx)


def _viola_tabla(inst: Instancia, original: Fila, nueva: Fila, ctx: dict) -> bool:
    return 1 in inst.evaluar_tabla([_sin_id(original), _sin_id(nueva)], ctx)


# --------------------------------------------------------------------------
# Motor
# --------------------------------------------------------------------------


def _resolver_instancia(block: dict, registro: Registro | None) -> Instancia | None:
    id_inst = block.get("instance")
    if not id_inst:
        return None
    if registro is None:
        raise ValueError(
            f"el bloque declara la instancia {id_inst!r} pero no se entrego registro: "
            "el motor no resuelve instancias contra un registro global"
        )
    objetivo = registro[id_inst]
    if not isinstance(objetivo, Instancia):
        raise ValueError(f"{id_inst!r} es una forma, no una instancia: el ledger mide instancias")
    return objetivo


def _n_objetivo(block: dict, n_filas: int) -> int:
    if "n" in block:
        return int(block["n"])
    return int(round(n_filas * float(block["rate"])))


def _nuevo_id(frame: pd.DataFrame, k: int) -> Any:
    if pd.api.types.is_integer_dtype(frame.index):
        return int(frame.index.max()) + 1 + k
    return f"dup{k}"


def inject(
    frame: pd.DataFrame,
    plan: list[dict],
    traps: list[Entry] | list[dict] | None = None,
    run_label: str = "default",
    registro: Registro | None = None,
    ctx: dict | None = None,
    protegidas: set | None = None,
) -> tuple[pd.DataFrame, Ledger]:
    """Aplica un plan de inyeccion y devuelve el frame corrupto y su ledger.

    Args:
        frame: datos limpios. No se modifica in situ. El indice es el row_id.
        plan: bloques {strategy, instance?, n | rate, intentos?, ...params}.
        traps: bloque C, ya seleccionado (ver `preparacion.seleccionar_trampas`).
            Sus filas quedan protegidas: nunca se corrompen.
        run_label: etiqueta que determina las semillas derivadas de la corrida.
        registro: registro del dominio del que se toman las instancias.
        ctx: contexto de los predicados referenciales (p. ej. DIVIPOLA).
        protegidas: filas que ningun bloque puede tocar, p. ej. las que ya
            violan alguna instancia en los datos oficiales.
    """
    ctx = dict(ctx or {})
    corrupted = frame.copy()
    trap_entries = [_como_entry_trampa(t) for t in (traps or [])]
    # Los identificadores se comparan como texto. Las trampas llegan de un CSV
    # (row_id "123") y el indice del corpus es numerico (123): comparados en
    # crudo nunca coincidian y las trampas quedaban sin proteccion.
    touched: set = {str(r) for r in (protegidas or set())} | {str(e.row_id) for e in trap_entries}
    ledger = Ledger(metadata={"run_label": run_label, "n_rows": len(frame), "bloques": []})
    nuevas: list[dict] = []

    for block in plan:
        if "error_type" in block:
            raise ValueError("el plan usa 'error_type' (esquema v1): renombrar a 'strategy' (ADR-002)")
        sid = block["strategy"]
        if sid not in _REGISTRY:
            raise NotImplementedError(f"Sin estrategia registrada para {sid}. Registradas: {registered()}")
        est = _REGISTRY[sid]
        inst = _resolver_instancia(block, registro)
        cfg = _preparar_cfg(block, frame)
        etiqueta = f"{run_label}:{sid}:{block.get('instance', '')}:{block.get('column', '')}"
        generator = rng(etiqueta)
        objetivo = _n_objetivo(block, len(frame))
        intentos = int(block.get("intentos", INTENTOS_POR_DEFECTO if inst else 1))
        stats = dict(
            strategy=sid,
            instance=block.get("instance", ""),
            solicitadas=objetivo,
            aplicadas=0,
            examinadas=0,
            no_evaluables=0,
            ya_violaban=0,
            no_aplica=0,
            rechazos_oraculo=0,
        )

        candidatas = np.array([i for i in corrupted.index if str(i) not in touched], dtype=object)
        orden = generator.permutation(len(candidatas)) if len(candidatas) else []
        for pos in orden:
            if stats["aplicadas"] >= objetivo:
                break
            row_id = candidatas[pos]
            fila = corrupted.loc[row_id].to_dict()
            stats["examinadas"] += 1
            if inst is not None and not est.agrega_fila and inst.predicado_fila is not None:
                estado = _estado(inst, fila, ctx)
                if estado is None:
                    stats["no_evaluables"] += 1
                    continue
                if estado is True:
                    stats["ya_violaban"] += 1
                    continue

            aceptada = None
            for _ in range(intentos):
                propuesta = est.proponer(fila, cfg, generator)
                if propuesta is None:
                    break
                if est.agrega_fila:
                    ok = inst is None or _viola_tabla(inst, fila, propuesta, ctx)
                else:
                    cambios = {c: v for c, v in propuesta.items() if not _mismo_valor(v, fila.get(c))}
                    if not cambios:
                        continue
                    ok = inst is None or _estado(inst, {**fila, **cambios}, ctx) is True
                    propuesta = cambios
                if ok:
                    aceptada = propuesta
                    break
                stats["rechazos_oraculo"] += 1
            if aceptada is None:
                if propuesta is None:
                    stats["no_aplica"] += 1
                continue

            if est.agrega_fila:
                nuevo = _nuevo_id(frame, len(nuevas))
                if "row_id" in aceptada:
                    # La copia hereda el row_id de la original; si no se
                    # reescribe, toda deteccion sobre ella se atribuye a la
                    # fila original y A4 se mide contra el identificador errado.
                    aceptada = {**aceptada, "row_id": nuevo}
                nuevas.append({"_row_id": nuevo, **aceptada})
                ledger.add(
                    Entry(
                        row_id=nuevo,
                        column=ROW_LEVEL,
                        strategy=sid,
                        instance=block.get("instance", ""),
                        rationale=f"copia de {row_id}",
                    )
                )
                touched.add(str(row_id))
            else:
                for col, valor in aceptada.items():
                    if corrupted[col].dtype != object:
                        corrupted[col] = corrupted[col].astype(object)
                    ledger.add(
                        Entry(
                            row_id=row_id,
                            column=col,
                            strategy=sid,
                            instance=block.get("instance", ""),
                            original_value=fila.get(col),
                            injected_value=valor,
                            rationale=_rationale(block),
                        )
                    )
                    corrupted.at[row_id, col] = valor
                touched.add(str(row_id))
            stats["aplicadas"] += 1

        ledger.metadata["bloques"].append(stats)

    if nuevas:
        extra = pd.DataFrame(nuevas).set_index("_row_id")
        extra.index.name = corrupted.index.name
        corrupted = pd.concat([corrupted.astype(object), extra[corrupted.columns].astype(object)])

    ledger.extend(trap_entries)
    # La corrida audita su propio bloque de control y deja el veredicto en la
    # metadata del ledger. Un bloque degradado tiene que viajar con el artefacto
    # que contamina, no depender de que alguien se acuerde de revisarlo.
    ledger.metadata["bloque_control"] = auditar(frame, corrupted, ledger).a_dict()
    return corrupted, ledger


def _preparar_cfg(block: dict, frame: pd.DataFrame) -> dict:
    """Parametros del bloque mas el dominio observado, calculado sobre datos limpios."""
    cfg = dict(block)
    col = block.get("column")
    if col is not None and col in frame.columns:
        serie = frame[col].dropna()
        cfg["_observado"] = sorted(serie.unique().tolist(), key=str)
        cfg["_moda"] = serie.mode().sort_values(key=lambda s: s.astype(str)).iloc[0] if len(serie) else None
    if block.get("perturbar"):
        cfg["_observados"] = {
            c: sorted(frame[c].dropna().unique().tolist(), key=str) for c in block["perturbar"]
        }
    return cfg


def _rationale(block: dict) -> str:
    if "condition_column" in block:
        return f"{block['condition_column']}={block['condition_value']}"
    if "referencia" in block:
        return f"respecto de {block['referencia']}"
    return ""


def _como_entry_trampa(t: Entry | dict) -> Entry:
    if isinstance(t, Entry):
        return t
    return Entry(
        row_id=t["row_id"],
        column=t.get("column", ROW_LEVEL),
        strategy="",
        instance=t.get("instance", t.get("caso", "")),
        is_trap=True,
        rationale=t.get("rationale", ""),
    )
