"""El bloque de control y la verificacion de que sigue siendo un control.

El bloque de control son registros reales, legitimos y raros que el inyector no
toca. Sostiene una variable dependiente del preregistro -la tasa de deteccion
sobre casos legitimos- y la prediccion que la acompana. De ahi se siguen las dos
cosas que hace este modulo.

TAMANO. `CUPO_POR_FAMILIA` fija cuantos registros se muestrean por familia y
ADR-008 argumenta el numero. El cupo es uniforme a proposito: si cada familia
llevara el suyo, el peso relativo de cada una en la tasa agregada seria una
decision del autor tomada despues de ver las poblaciones.

INTEGRIDAD. Un bloque de control que se degrada en silencio no controla nada: si
una de sus filas recibe corrupcion, la corrupcion se mide como falso positivo de
la herramienta y la tasa reportada no es la de la herramienta sino la del
instrumento. `auditar` busca esa degradacion por los tres caminos por los que el
motor puede alterar una fila, y no por la causa concreta que la produjo una vez:

1. el ledger anota una corrupcion sobre la fila;
2. alguna celda de la fila cambia entre el corpus limpio y el corrupto;
3. una fila nueva de la corrida reproduce el contenido de la fila, con lo que el
   registro de control pasa a ser un duplicado exacto que nadie anoto.

El tercer camino no deja rastro en la fila de control ni en su anotacion, y es
el que distingue una auditoria de la propiedad de una prueba del defecto del
dia: la copia que E09 agrega lleva su propio identificador.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import pandas as pd

from .ledger import Ledger

CUPO_POR_FAMILIA = 300
"""Registros por familia del bloque de control (ADR-008).

Con cero detecciones sobre una familia, la cota superior de su tasa al 95 % por
una sola cola es 1 - 0.05 ** (1/n). El menor n que la deja por debajo del 1 %
que fija el preregistro es 299 (0.997 %), y 300 es ese numero redondeado al alza
(0.994 %). Con el cupo anterior de 150 la cota era 1.98 %: una familia limpia no
podia sostener la afirmacion ni una sucia refutarla. El umbral de 1 % lo fija el
preregistro, no este modulo; `cota_superior_sin_detecciones` calcula la cota.
"""

_COLUMNAS_ID = ("row_id", "id_fila")


def _clave(row_id: object) -> str:
    """Identificador normalizado a texto.

    Las trampas viajan por CSV y vuelven como texto; el indice del corpus es
    numerico y a veces flotante. Comparar sin normalizar no produce un error
    sino una falsa tranquilidad: ninguna fila coincide y el bloque parece
    intacto cuando esta roto.
    """
    if isinstance(row_id, float) and row_id.is_integer():
        return str(int(row_id))
    return str(row_id)


def _celda(valor: object) -> object:
    if valor is None or (isinstance(valor, float) and pd.isna(valor)):
        return None
    return str(valor)


def _contenido(fila: dict, columnas: list[str]) -> tuple:
    return tuple(_celda(fila.get(c)) for c in columnas if c not in _COLUMNAS_ID)


@dataclass(frozen=True)
class Auditoria:
    """Estado del bloque de control en una corrida."""

    casos: int
    familias: dict[str, int]
    sin_proteccion: tuple[str, ...] = ()
    motivos: dict[str, str] = field(default_factory=dict)

    @property
    def intacto(self) -> bool:
        return not self.sin_proteccion

    def a_dict(self) -> dict:
        """Forma serializable, para la metadata del ledger.

        Las familias conservan el orden en que el registro las declara, que es
        el orden en que se adjudican las filas que pertenecen a dos: ordenarlas
        alfabeticamente pondria C10 antes de C2 y esconderia esa prioridad.
        """
        return {
            "casos": self.casos,
            "familias": dict(self.familias),
            "sin_proteccion": len(self.sin_proteccion),
            "filas_sin_proteccion": list(self.sin_proteccion[:20]),
            "motivos": dict(list(self.motivos.items())[:20]),
        }

    def resumen(self) -> str:
        familias = ", ".join(f"{c}={n}" for c, n in self.familias.items())
        estado = "intacto" if self.intacto else f"DEGRADADO: {len(self.sin_proteccion)} sin proteccion"
        return (
            f"bloque de control: {self.casos} casos en {len(self.familias)} familias [{estado}]\n  {familias}"
        )


def familias(ledger: Ledger) -> dict[str, int]:
    """Casos por familia, leidos de las anotaciones de trampa del ledger."""
    conteo: dict[str, int] = {}
    for entrada in ledger.traps:
        conteo[entrada.instance or "sin_familia"] = conteo.get(entrada.instance or "sin_familia", 0) + 1
    return conteo


def auditar(limpio: pd.DataFrame, corrupto: pd.DataFrame, ledger: Ledger) -> Auditoria:
    """Verifica que ningun registro del bloque de control recibio corrupcion.

    Args:
        limpio: corpus antes de inyectar, indexado por row_id.
        corrupto: corpus devuelto por `inject`, con las filas agregadas.
        ledger: verdad-terreno de la corrida, con sus anotaciones de trampa.

    La propiedad que verifica no menciona ninguna causa, de modo que un fallo
    nuevo del motor la rompe igual que el que se corrigio.
    """
    control = {_clave(e.row_id) for e in ledger.traps}
    motivos: dict[str, str] = {}

    for entrada in ledger.corruptions:
        clave = _clave(entrada.row_id)
        if clave in control:
            motivos.setdefault(clave, f"anotada en el ledger: {entrada.strategy or entrada.instance}")

    columnas = [c for c in limpio.columns if c not in _COLUMNAS_ID]
    indice_limpio = {_clave(i): i for i in limpio.index}
    indice_corrupto = {_clave(i): i for i in corrupto.index}
    for clave in control & set(indice_limpio) & set(indice_corrupto):
        antes = limpio.loc[indice_limpio[clave]]
        despues = corrupto.loc[indice_corrupto[clave]]
        cambiadas = [c for c in columnas if c in despues and _celda(antes[c]) != _celda(despues[c])]
        if cambiadas:
            motivos.setdefault(clave, f"celdas alteradas: {','.join(sorted(cambiadas)[:4])}")

    # Camino 3: una copia agregada que reproduce el contenido de un caso de
    # control lo convierte en duplicado sin tocar ninguna de sus celdas.
    agregadas = [k for k in indice_corrupto if k not in indice_limpio]
    if agregadas:
        por_contenido: dict[tuple, str] = {}
        for clave in control & set(indice_limpio):
            por_contenido[_contenido(limpio.loc[indice_limpio[clave]].to_dict(), columnas)] = clave
        for nueva in agregadas:
            contenido = _contenido(corrupto.loc[indice_corrupto[nueva]].to_dict(), columnas)
            gemela = por_contenido.get(contenido)
            if gemela is not None:
                motivos.setdefault(gemela, f"duplicada por la fila agregada {nueva}")

    return Auditoria(
        casos=len(control),
        familias=familias(ledger),
        sin_proteccion=tuple(sorted(motivos)),
        motivos=motivos,
    )
