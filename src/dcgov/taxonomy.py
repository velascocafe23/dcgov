"""Marco formal de la taxonomia de fallos de calidad en la frontera Bronze-Silver.

Este modulo NO contiene tipos de fallo concretos. Contiene el instrumento con el
que se declaran: las tres facetas de clasificacion, la definicion operativa que
todo tipo debe satisfacer, los invariantes que hacen la taxonomia auditable y la
matriz de cierre que sostiene la afirmacion de exhaustividad.

Los registros concretos viven en `dcgov.taxonomies`. El primero es
`eevv_nacimientos_2023`. Que el marco sea independiente del registro es lo que
permite instanciar un segundo dominio (Sesion 12) sin tocar este archivo: si el
segundo registro entra sin ampliar las facetas, hay evidencia de generalidad; si
exige ampliarlas, la ampliacion queda versionada y se reporta como resultado.

AFIRMACION DE EXHAUSTIVIDAD
---------------------------
No se afirma cobertura del espacio de fallos posibles: seria indefendible. Se
afirman dos cosas, ambas verificables por un tercero:

1. Cierre facetado. El plano `Procedencia x Alcance` (20 celdas) esta declarado
   celda por celda como POBLADA, VACIA_JUSTIFICADA o IMPOSIBLE. Una celda vacia
   con justificacion escrita es un hallazgo, no un olvido. `Dimension` queda
   como atributo descriptivo y no entra en el cierre, porque las dimensiones de
   calidad no particionan: un mismo fallo viola varias a la vez.
2. Saturacion documental. Cada tipo se rastrea a un localizador concreto de la
   documentacion instrumental de la fuente, y el registro declara que variables
   del codebook fueron recorridas. Exhaustividad relativa a una fuente
   declarada, con procedimiento replicable.

CONGELAMIENTO
-------------
`VERSION_MARCO` y la version de cada registro se congelan cuando pasan la
compuerta de `verificar_registro`. Mientras la version lleve sufijo `rc` o `dev`
se admiten fuentes pendientes; una version final sin sufijo exige procedencia
documental completa en todos los tipos. El ledger de verdad-terreno referencia
`huella()`, de modo que alterar una definicion despues de publicar resultados
rompe la verificacion en vez de pasar inadvertido.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, field
from enum import Enum
from itertools import product
from typing import Callable, Dict, List, Mapping, Optional, Sequence, Tuple

VERSION_MARCO = "1.0.0"

Fila = Mapping[str, object]
Contexto = Mapping[str, object]

# --------------------------------------------------------------------------
# Facetas
# --------------------------------------------------------------------------


class Procedencia(Enum):
    """De donde debe salir la expectativa para que el fallo sea enunciable.

    Es la faceta principal y la contribucion del trabajo. Ordena los tipos por
    la evidencia que hace falta para poder escribir la regla, no por lo que la
    regla protege. De ella se deriva una prediccion falsable: un mecanismo que
    induce reglas de la distribucion observada solo puede alcanzar DISTRIBUCION.
    """

    DISTRIBUCION = ("P0", "Inducible de la distribucion observada")
    DEFINICION_VARIABLE = ("P1", "Requiere la definicion instrumental de la variable")
    CATALOGO_EXTERNO = ("P2", "Requiere un catalogo de autoridad externa")
    DEFINICIONES_CRUZADAS = ("P3", "Requiere confrontar dos definiciones del mismo hecho")

    def __init__(self, codigo: str, glosa: str) -> None:
        self.codigo = codigo
        self.glosa = glosa

    @property
    def alcanzable_por_perfilador(self) -> bool:
        """Solo P0 es alcanzable sin documentacion externa a los datos."""
        return self is Procedencia.DISTRIBUCION


class Alcance(Enum):
    """Sobre que se evalua el predicado. Determina la capacidad exigida al motor."""

    UNIVARIADO = ("A0", "Un solo campo de una fila")
    INTRAFILA = ("A1", "Varios campos de la misma fila")
    INTRATABLA = ("A2", "Relacion entre filas de la misma tabla")
    REFERENCIAL = ("A3", "Contraste contra una tabla o catalogo externo")
    TEMPORAL = ("A4", "Contraste entre la carga actual y cargas anteriores")

    def __init__(self, codigo: str, glosa: str) -> None:
        self.codigo = codigo
        self.glosa = glosa

    @property
    def evaluable_por_fila(self) -> bool:
        return self in (Alcance.UNIVARIADO, Alcance.INTRAFILA, Alcance.REFERENCIAL)


class Dimension(Enum):
    """Dimension de calidad afectada (Wang & Strong, 1996; DAMA International, 2017).

    Descriptiva: ancla la taxonomia en la literatura y le habla al lector, pero
    no participa del cierre porque las dimensiones se solapan.
    """

    EXACTITUD = "exactitud"
    COMPLETITUD = "completitud"
    CONSISTENCIA = "consistencia"
    VALIDEZ = "validez"
    UNICIDAD = "unicidad"
    OPORTUNIDAD = "oportunidad"


class EstadoCelda(Enum):
    POBLADA = "poblada"
    VACIA_JUSTIFICADA = "vacia_justificada"
    IMPOSIBLE = "imposible"


# --------------------------------------------------------------------------
# Procedencia documental
# --------------------------------------------------------------------------


@dataclass(frozen=True)
class Fuente:
    """Localizador verificable de la definicion que fundamenta un tipo.

    `localizador` debe permitir que un tercero llegue al mismo parrafo: nombre de
    variable en el DDI, numero de seccion o pagina. "el diccionario del DANE" no
    es un localizador.
    """

    documento: str
    version: str
    localizador: str
    fecha_consulta: str
    cita: str = ""

    def __post_init__(self) -> None:
        for campo in ("documento", "version", "localizador", "fecha_consulta"):
            if not str(getattr(self, campo)).strip():
                raise ValueError(f"Fuente incompleta: '{campo}' vacio")


@dataclass(frozen=True)
class CasoLegitimo:
    """Caso raro pero valido que ningun tipo debe marcar como fallo.

    Es el complemento de la taxonomia: define el falso positivo por tipo y no
    solo en agregado. Corresponde al bloque C del arnes de inyeccion.
    """

    id: str
    nombre: str
    descripcion: str
    ejemplo: Dict[str, object]
    tipos_que_no_debe_disparar: Tuple[str, ...]
    fuente: Optional[Fuente] = None


# --------------------------------------------------------------------------
# Tipo de fallo
# --------------------------------------------------------------------------


@dataclass(frozen=True)
class TipoFallo:
    """Definicion operativa de un tipo de fallo.

    Un tipo solo es admisible si un tercero puede decidir, sin consultar al
    autor, si un registro pertenece o no. Por eso el test de pertenencia es
    codigo ejecutable y no prosa, y por eso todo tipo exige un ejemplo positivo
    y al menos un contraejemplo legitimo: sin contraejemplo, la regla no tiene
    frontera y el falso positivo no es medible.

    Exactamente uno de `predicado_fila` o `predicado_tabla` debe estar definido,
    y cual de los dos lo determina `alcance`. El predicado devuelve None cuando
    la fila no es evaluable (codigos de "sin informacion", campos ausentes); None
    nunca cuenta como fallo ni como acierto.
    """

    id: str
    nombre: str
    definicion: str
    procedencia: Procedencia
    alcance: Alcance
    dimensiones: Tuple[Dimension, ...]
    campos: Tuple[str, ...]
    ejemplo: Dict[str, object]
    contraejemplos: Tuple[Dict[str, object], ...]
    predicado_fila: Optional[Callable[[Fila, Contexto], Optional[bool]]] = None
    predicado_tabla: Optional[Callable[[Sequence[Fila], Contexto], List[int]]] = None
    fuente: Optional[Fuente] = None
    requiere_contexto: Tuple[str, ...] = ()
    nota: str = ""

    def evaluar(self, fila: Fila, ctx: Optional[Contexto] = None) -> Optional[bool]:
        if self.predicado_fila is None:
            raise TypeError(f"{self.id} es de alcance {self.alcance.codigo}: use evaluar_tabla")
        return self.predicado_fila(fila, ctx or {})

    def evaluar_tabla(self, filas: Sequence[Fila], ctx: Optional[Contexto] = None) -> List[int]:
        if self.predicado_tabla is not None:
            return self.predicado_tabla(filas, ctx or {})
        return [i for i, f in enumerate(filas) if self.evaluar(f, ctx) is True]

    @property
    def fundamentado(self) -> bool:
        return self.fuente is not None

    # --- Atributos heredados del borrador 0.1.0 (ver puente al final) ---

    @property
    def dimension(self) -> Dimension:
        """Dimension principal. El campo canonico es `dimensiones`."""
        return self.dimensiones[0]

    @property
    def detectable_por_esquema(self) -> bool:
        """Heredado. Equivale a `procedencia.alcanzable_por_perfilador`."""
        return self.procedencia.alcanzable_por_perfilador

    @property
    def fuente_autoritativa(self) -> str:
        if self.fuente is None:
            return ""
        return f"{self.fuente.documento} ({self.fuente.version}), {self.fuente.localizador}"

    def a_dict(self) -> Dict[str, object]:
        """Serializacion canonica. Excluye los predicados: se versionan por Git."""
        return {
            "id": self.id,
            "nombre": self.nombre,
            "definicion": self.definicion,
            "procedencia": self.procedencia.codigo,
            "alcance": self.alcance.codigo,
            "dimensiones": sorted(d.value for d in self.dimensiones),
            "campos": list(self.campos),
            "fuente": None if self.fuente is None else {
                "documento": self.fuente.documento,
                "version": self.fuente.version,
                "localizador": self.fuente.localizador,
            },
        }


# --------------------------------------------------------------------------
# Registro
# --------------------------------------------------------------------------


@dataclass(frozen=True)
class Celda:
    estado: EstadoCelda
    justificacion: str = ""


@dataclass
class Registro:
    """Instancia de la taxonomia para un dominio concreto."""

    dominio: str
    version: str
    tipos: Tuple[TipoFallo, ...]
    casos_legitimos: Tuple[CasoLegitimo, ...]
    cierre: Dict[Tuple[Procedencia, Alcance], Celda]
    variables_revisadas: Tuple[str, ...] = ()
    fuentes_recorridas: Tuple[Fuente, ...] = ()
    notas: str = ""

    _indice: Dict[str, TipoFallo] = field(default_factory=dict, repr=False)

    def __post_init__(self) -> None:
        self._indice = {t.id: t for t in self.tipos}

    def __getitem__(self, id_tipo: str) -> TipoFallo:
        return self._indice[id_tipo]

    @property
    def congelado(self) -> bool:
        return not any(s in self.version for s in ("rc", "dev", "draft"))

    def por_procedencia(self, p: Procedencia) -> List[TipoFallo]:
        return [t for t in self.tipos if t.procedencia is p]

    def alcanzables_por_perfilador(self) -> List[TipoFallo]:
        """Prediccion del marco: lo maximo que puede ver un inductor de reglas."""
        return [t for t in self.tipos if t.procedencia.alcanzable_por_perfilador]

    def pendientes_de_fuente(self) -> List[str]:
        return [t.id for t in self.tipos if not t.fundamentado]

    def celdas_sin_declarar(self) -> List[Tuple[str, str]]:
        return [
            (p.codigo, a.codigo)
            for p, a in product(Procedencia, Alcance)
            if (p, a) not in self.cierre
        ]

    def incoherencias_de_cierre(self) -> List[str]:
        """Celda declarada vacia que sin embargo tiene tipos, y viceversa."""
        ocupadas = {(t.procedencia, t.alcance) for t in self.tipos}
        problemas = []
        for (p, a), celda in self.cierre.items():
            hay = (p, a) in ocupadas
            if hay and celda.estado is not EstadoCelda.POBLADA:
                problemas.append(f"{p.codigo}x{a.codigo}: declarada {celda.estado.value} pero tiene tipos")
            if not hay and celda.estado is EstadoCelda.POBLADA:
                problemas.append(f"{p.codigo}x{a.codigo}: declarada poblada pero sin tipos")
            if celda.estado is not EstadoCelda.POBLADA and not celda.justificacion.strip():
                problemas.append(f"{p.codigo}x{a.codigo}: {celda.estado.value} sin justificacion")
        return problemas

    def matriz_cierre(self) -> List[List[str]]:
        """Matriz legible Procedencia x Alcance para el documento."""
        cab = [""] + [a.codigo for a in Alcance]
        filas = [cab]
        for p in Procedencia:
            fila = [p.codigo]
            for a in Alcance:
                celda = self.cierre.get((p, a))
                if celda is None:
                    fila.append("?")
                elif celda.estado is EstadoCelda.POBLADA:
                    ids = [t.id for t in self.tipos if t.procedencia is p and t.alcance is a]
                    fila.append(",".join(sorted(ids)))
                elif celda.estado is EstadoCelda.IMPOSIBLE:
                    fila.append("--")
                else:
                    fila.append("(vacia)")
            filas.append(fila)
        return filas

    def a_dict(self) -> Dict[str, object]:
        return {
            "marco": VERSION_MARCO,
            "dominio": self.dominio,
            "version": self.version,
            "tipos": [t.a_dict() for t in self.tipos],
            "casos_legitimos": [
                {"id": c.id, "nombre": c.nombre, "no_dispara": list(c.tipos_que_no_debe_disparar)}
                for c in self.casos_legitimos
            ],
            "cierre": {
                f"{p.codigo}x{a.codigo}": c.estado.value
                for (p, a), c in sorted(self.cierre.items(), key=lambda kv: (kv[0][0].codigo, kv[0][1].codigo))
            },
            "variables_revisadas": list(self.variables_revisadas),
        }

    def huella(self) -> str:
        """SHA-256 de la serializacion canonica. El ledger la referencia."""
        payload = json.dumps(self.a_dict(), sort_keys=True, ensure_ascii=True).encode()
        return hashlib.sha256(payload).hexdigest()


# --------------------------------------------------------------------------
# Compuerta de verificacion
# --------------------------------------------------------------------------


def verificar_registro(reg: Registro) -> List[str]:
    """Devuelve la lista de defectos. Vacia significa que el registro es congelable.

    Se ejecuta en CI. Es la definicion operativa de "taxonomia v1.0 congelada":
    no una afirmacion en prosa sino una compuerta que pasa o no pasa.
    """
    errores: List[str] = []

    ids = [t.id for t in reg.tipos]
    if len(ids) != len(set(ids)):
        errores.append("identificadores de tipo duplicados")

    for t in reg.tipos:
        pref = f"[{t.id}]"
        if not t.definicion.strip():
            errores.append(f"{pref} sin definicion operativa")
        if not t.campos:
            errores.append(f"{pref} no declara campos")
        if not t.dimensiones:
            errores.append(f"{pref} no declara dimension de calidad")
        if not t.contraejemplos:
            errores.append(f"{pref} sin contraejemplo legitimo: la frontera no es medible")

        tiene_fila = t.predicado_fila is not None
        tiene_tabla = t.predicado_tabla is not None
        if tiene_fila == tiene_tabla:
            errores.append(f"{pref} debe definir exactamente un predicado")
        if t.alcance.evaluable_por_fila and not tiene_fila:
            errores.append(f"{pref} alcance {t.alcance.codigo} exige predicado_fila")
        if not t.alcance.evaluable_por_fila and not tiene_tabla:
            errores.append(f"{pref} alcance {t.alcance.codigo} exige predicado_tabla")

        # El ejemplo debe instanciar el tipo y el contraejemplo no.
        ctx = {k: v for k, v in _CONTEXTO_PRUEBA.items() if k in t.requiere_contexto}
        try:
            if tiene_fila:
                if t.evaluar(t.ejemplo, ctx) is not True:
                    errores.append(f"{pref} el ejemplo no satisface su propio predicado")
                for i, ce in enumerate(t.contraejemplos):
                    if t.evaluar(ce, ctx) is True:
                        errores.append(f"{pref} el contraejemplo {i} se marca como fallo")
            else:
                filas_ej = t.ejemplo.get("_filas")
                if not isinstance(filas_ej, list):
                    errores.append(f"{pref} alcance de tabla: el ejemplo debe traer '_filas'")
                elif not t.evaluar_tabla(filas_ej, ctx):
                    errores.append(f"{pref} el ejemplo no satisface su propio predicado")
                for i, ce in enumerate(t.contraejemplos):
                    filas_ce = ce.get("_filas")
                    if isinstance(filas_ce, list) and t.evaluar_tabla(filas_ce, ctx):
                        errores.append(f"{pref} el contraejemplo {i} se marca como fallo")
        except Exception as exc:  # noqa: BLE001
            errores.append(f"{pref} el predicado lanzo excepcion: {exc!r}")

        if reg.congelado and not t.fundamentado:
            errores.append(f"{pref} version congelada sin procedencia documental")

    for c in reg.casos_legitimos:
        for id_tipo in c.tipos_que_no_debe_disparar:
            if id_tipo not in {t.id for t in reg.tipos}:
                errores.append(f"[{c.id}] referencia el tipo inexistente {id_tipo}")
                continue
            t = reg[id_tipo]
            if t.predicado_fila is None:
                continue
            ctx = {k: v for k, v in _CONTEXTO_PRUEBA.items() if k in t.requiere_contexto}
            try:
                if t.evaluar(c.ejemplo, ctx) is True:
                    errores.append(f"[{c.id}] falso positivo sobre {id_tipo}")
            except Exception as exc:  # noqa: BLE001
                errores.append(f"[{c.id}] excepcion evaluando {id_tipo}: {exc!r}")

    faltantes = reg.celdas_sin_declarar()
    if faltantes:
        errores.append(f"celdas del cierre sin declarar: {faltantes}")
    errores.extend(reg.incoherencias_de_cierre())

    if reg.congelado and not reg.variables_revisadas:
        errores.append("version congelada sin declarar las variables recorridas del codebook")

    return errores


# Contexto minimo para que la compuerta pueda ejecutar predicados referenciales.
# Cada registro lo sobreescribe con `registrar_contexto_prueba`.
_CONTEXTO_PRUEBA: Dict[str, object] = {}


def registrar_contexto_prueba(**kwargs: object) -> None:
    _CONTEXTO_PRUEBA.update(kwargs)


# --------------------------------------------------------------------------
# Compatibilidad con el borrador 0.1.0 de la Sesion 1
# --------------------------------------------------------------------------
# El inyector y el ledger fueron escritos contra `taxonomy.get(id)` y contra
# los atributos planos del `ErrorType` original. Este puente los mantiene
# funcionando sin tocarlos. Se retira en la Sesion 3, cuando el inyector pase a
# recibir el `TipoFallo` de forma explicita y deje de depender de un registro
# global: un arnes dataset-agnostico no puede resolver identificadores contra
# un dominio fijo.

TAXONOMY_VERSION = VERSION_MARCO

_REGISTRO_POR_DEFECTO: Optional[Registro] = None


def registro_por_defecto() -> Registro:
    """Registro que resuelve los identificadores del ledger heredado."""
    global _REGISTRO_POR_DEFECTO
    if _REGISTRO_POR_DEFECTO is None:
        from dcgov.taxonomies.eevv_nacimientos_2023 import REGISTRO

        _REGISTRO_POR_DEFECTO = REGISTRO
    return _REGISTRO_POR_DEFECTO


def fijar_registro_por_defecto(reg: Registro) -> None:
    global _REGISTRO_POR_DEFECTO
    _REGISTRO_POR_DEFECTO = reg


def get(id_tipo: str) -> TipoFallo:
    """API heredada: resuelve un identificador contra el registro por defecto."""
    try:
        return registro_por_defecto()[id_tipo]
    except KeyError:
        raise KeyError(
            f"tipo de fallo desconocido: {id_tipo!r}. "
            f"Disponibles: {sorted(t.id for t in registro_por_defecto().tipos)}"
        ) from None


def all_ids() -> List[str]:
    return sorted(t.id for t in registro_por_defecto().tipos)
