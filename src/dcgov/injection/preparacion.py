"""Preparacion del corpus antes de inyectar.

Tres operaciones que el experimento necesita y que no son inyeccion:

1. `verificar_campos`: toda instancia del registro nombra campos que existen
   en el esquema real de la fuente. Sin esto, una instancia con un campo mal
   escrito devuelve "no evaluable" en todas las filas y la cobertura se mide
   contra una regla que nunca corrio.
2. `censo_de_instancias`: por instancia, cuantas filas son evaluables y
   cuantas ya la violan en los datos oficiales. Las que ya violan se retiran
   del experimento: si entraran, la deteccion de un fallo real se contaria
   como falso positivo. Se reportan aparte, como hallazgo.
   Una instancia fundamentada con demasiadas violaciones nativas se marca
   para revision: tener localizador no prueba que la regla sea cierta. Es lo
   que ocurrio con B8 en la sesion 3.
3. `seleccionar_trampas`: el bloque C. Registros reales, raros y legitimos,
   que ninguna instancia debe marcar. Su criterio de seleccion esta declarado
   en el docstring de la funcion y su tamano, en `dcgov.injection.control`.
"""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass
from pathlib import Path

import pandas as pd

from ..seeds import rng
from ..taxonomy import Registro
from .control import CUPO_POR_FAMILIA
from .ledger import ROW_LEVEL, Entry

UMBRAL_REVISION_NATIVA = 0.01
"""Fraccion de filas evaluables que ya violan una instancia fundamentada a partir
de la cual la instancia vuelve a revision. Provisional: lo fija el autor."""


def verificar_campos(registro: Registro, columnas: Iterable[str]) -> list[str]:
    """Defectos: campos declarados por instancias o trampas que la fuente no tiene."""
    disponibles = set(columnas)
    errores = []
    for inst in registro.instancias:
        for campo in inst.campos:
            if campo != "*" and campo not in disponibles:
                errores.append(f"[{inst.id}] el campo {campo!r} no existe en la fuente")
    for caso in registro.casos_legitimos:
        for campo in caso.ejemplo:
            if campo not in disponibles:
                errores.append(f"[{caso.id}] el campo {campo!r} no existe en la fuente")
    return errores


def normalizar(frame: pd.DataFrame) -> pd.DataFrame:
    """Nombres en minuscula y codigos como texto entero, sin ceros ni decimales.

    `pyreadstat` lee los codigos como float64 (`5.0`). Los predicados los
    convierten con `int()`, pero el corpus que reciben las lineas base debe
    tener una sola representacion, o una herramienta podria fallar por el
    formato y no por el contenido.
    """
    salida = frame.copy()
    salida.columns = [c.lower() for c in salida.columns]
    for col in salida.columns:
        salida[col] = pd.Series([como_texto(v) for v in salida[col]], index=salida.index, dtype=object)
    return salida


def como_texto(valor) -> str | None:
    """La representacion de una celda en el corpus, y por tanto el formato que
    cualquier regla sobre esa celda tiene que hablar.

    Es publica porque la usa tambien `contrato_desde_ddi`: el codigo que el DDI
    escribe `05` se almacena `5`, y una regla construida con el codigo del
    documento marcaria todos los registros de ese codigo por un artefacto del
    preprocesamiento. Con una sola funcion, el contrato y el corpus no pueden
    discrepar en silencio.
    """
    if valor is None or (isinstance(valor, float) and pd.isna(valor)):
        return None
    if isinstance(valor, float) and valor.is_integer():
        return str(int(valor))
    texto = str(valor).strip()
    if texto == "":
        return None
    if texto.isdigit():
        return str(int(texto))
    return texto


@dataclass
class Censo:
    resumen: pd.DataFrame
    """Por instancia: evaluables, conformes, violaciones nativas, no evaluables."""
    nativas: pd.DataFrame
    """Pares (row_id, instance) que ya violan en los datos oficiales."""

    @property
    def filas_nativas(self) -> set:
        return set(self.nativas["row_id"])


def censo_de_instancias(
    frame: pd.DataFrame,
    registro: Registro,
    ctx: dict | None = None,
    umbral_revision: float = UMBRAL_REVISION_NATIVA,
) -> Censo:
    ctx = dict(ctx or {})
    resumen, nativas = [], []
    for inst in registro.instancias:
        faltan = [c for c in inst.requiere_contexto if c not in ctx]
        if inst.predicado_fila is None:
            columnas = [c for c in frame.columns if c not in ("row_id", "id_fila")]
            repetidas = frame.index[frame.duplicated(subset=columnas, keep="first")]
            evaluables, violan = len(frame), list(repetidas)
            no_eval = 0
        elif faltan:
            resumen.append(
                dict(
                    instance=inst.id,
                    fundamentada=inst.fundamentado,
                    evaluables=0,
                    conformes=0,
                    violaciones_nativas=0,
                    no_evaluables=len(frame),
                    nota=f"falta contexto: {','.join(faltan)}",
                )
            )
            continue
        else:
            campos = list(inst.campos)
            evaluables, no_eval, violan = 0, 0, []
            for row_id, *valores in frame[campos].itertuples(index=True, name=None):
                estado = inst.evaluar(dict(zip(campos, valores)), ctx)
                if estado is None:
                    no_eval += 1
                    continue
                evaluables += 1
                if estado is True:
                    violan.append(row_id)
        nativas.extend((r, inst.id) for r in violan)
        resumen.append(
            dict(
                instance=inst.id,
                fundamentada=inst.fundamentado,
                evaluables=evaluables,
                conformes=evaluables - len(violan),
                violaciones_nativas=len(violan),
                no_evaluables=no_eval,
                nota="",
            )
        )
    tabla = pd.DataFrame(resumen)
    evaluables = tabla["evaluables"].where(tabla["evaluables"] > 0)
    tabla["tasa_nativa"] = (tabla["violaciones_nativas"] / evaluables).fillna(0.0)
    tabla["revisar"] = tabla["fundamentada"] & (tabla["tasa_nativa"] > umbral_revision)
    return Censo(tabla, pd.DataFrame(nativas, columns=["row_id", "instance"]))


def seleccionar_trampas(
    frame: pd.DataFrame,
    registro: Registro,
    cupo: int = CUPO_POR_FAMILIA,
    run_label: str = "default",
    excluir: set | None = None,
) -> tuple[list[Entry], pd.DataFrame]:
    """Muestrea, por caso legitimo, hasta `cupo` registros reales que lo realizan.

    El criterio de seleccion es el que un jurado puede repetir, y son cuatro
    reglas, ninguna de ellas a juicio del operador:

    1. **Pertenencia.** La fila entra en una familia si su selector la reconoce.
       El selector esta en el registro del dominio y cita el localizador del DDI
       que admite la combinacion.
    2. **Legitimidad respecto de todo el registro.** Se excluyen las filas con
       violaciones nativas (`excluir`). Una trampa debe ser legitima respecto de
       todas las instancias, no solo de las que su familia nombra.
    3. **Cupo uniforme.** Hasta `cupo` filas por familia, el mismo numero para
       todas. Una familia con menos poblacion aporta la que tiene y el conteo lo
       declara en `suficiente`: queda por debajo del cupo, nunca se completa con
       filas de otra.
    4. **Exclusividad por orden de declaracion.** Una fila ya elegida no vuelve
       a ofrecerse, de modo que la prioridad entre familias que se solapan la da
       el orden en que el registro las declara. Asi el bloque no cuenta dos
       veces el mismo registro al desglosar la tasa por familia.

    El muestreo dentro de cada familia es una permutacion de `dcgov.seeds`
    sembrada con la etiqueta de la corrida y el identificador de la familia: la
    misma semilla da exactamente el mismo bloque, y dos familias no comparten
    estado de azar.

    Devuelve las anotaciones del bloque C y el conteo por familia, que decide si
    el intervalo de la tasa de falsos positivos es interpretable.
    """
    excluir = set(excluir or set())
    entradas: list[Entry] = []
    conteo = []
    usadas: set = set()
    for caso in registro.casos_legitimos:
        campos = [c for c in frame.columns if c not in ("row_id", "id_fila")]
        candidatas = [
            row_id
            for row_id, *valores in frame[campos].itertuples(index=True, name=None)
            if row_id not in excluir and row_id not in usadas and caso.selecciona(dict(zip(campos, valores)))
        ]
        g = rng(f"{run_label}:trampa:{caso.id}")
        orden = sorted(g.permutation(len(candidatas))[:cupo]) if candidatas else []
        elegidas = [candidatas[i] for i in orden]
        usadas |= set(elegidas)
        entradas.extend(
            Entry(
                row_id=r,
                column=ROW_LEVEL,
                strategy="",
                instance=caso.id,
                is_trap=True,
                rationale="no debe disparar: " + ",".join(caso.tipos_que_no_debe_disparar),
            )
            for r in elegidas
        )
        conteo.append(
            dict(
                caso=caso.id,
                poblacion=len(candidatas),
                seleccionadas=len(elegidas),
                cupo=cupo,
                suficiente=len(elegidas) >= cupo,
                cota_95=cota_superior_sin_detecciones(len(elegidas)),
            )
        )
    return entradas, pd.DataFrame(conteo)


def cota_superior_sin_detecciones(n: int, confianza: float = 0.95) -> float:
    """Cota superior de la tasa que sostiene una familia con cero detecciones.

    Es la regla de tres exacta para una binomial sin exitos: con `n` casos y
    ninguna deteccion, la tasa verdadera no supera 1 - (1 - c)^(1/n) al nivel
    de confianza `c` por una sola cola. Va en el conteo porque es el numero que
    decide si la familia puede sostener la afirmacion del preregistro, y una
    familia que encogio deja de poder sostenerla sin que nada mas lo delate.
    """
    return 1.0 if n <= 0 else 1.0 - (1.0 - confianza) ** (1.0 / n)


def cargar_contexto(divipola: str | Path | None = None) -> dict:
    """Catalogos externos que exigen las instancias referenciales.

    Devuelve solo lo que encuentra: una instancia cuyo catalogo falta queda no
    evaluable y el censo lo reporta, en lugar de fallar o de inventarlo.
    """
    ctx: dict = {}
    if divipola is not None and Path(divipola).exists():
        tabla = pd.read_csv(divipola, dtype=str)
        ctx["divipola"] = {(int(d), int(m)) for d, m in zip(tabla["cod_dpto"], tabla["cod_munic"])}
        ctx["departamentos"] = {d for d, _ in ctx["divipola"]}
    try:
        import pycountry

        ctx["iso"] = {int(c.numeric) for c in pycountry.countries}
    except ImportError:
        pass
    return ctx
