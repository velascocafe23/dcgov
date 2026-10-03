"""Contexto base que recibe la superficie de autoria.

Es lo unico que ve el proponente: la documentacion instrumental de la fuente y
el esquema de la tabla. Ni la taxonomia, ni el ledger, ni el corpus corrompido.
La independencia del contrato evaluado no descansa en una instruccion al
modelo sino en lo que esta clase entrega, y queda registrada con su huella
SHA-256 en cada corrida (seccion 5.1.6 del informe, ADR-006).
"""

from __future__ import annotations

import hashlib
from dataclasses import dataclass, field
from pathlib import Path

from ..fuentes import ddi_como_texto, huella_texto

INSTRUCCION_BASE = (
    "Genera reglas de calidad de datos para la tabla de nacimientos descrita a "
    "continuacion, a partir de su documentacion oficial (DDI del DANE). La "
    "tabla almacena todos los valores como texto, y los codigos numericos sin "
    "ceros a la izquierda: el codigo que el DDI escribe 05 aparece como 5.\n\n"
)
"""Encabezado comun a L4 y L5. Describe la tarea y una decision de
preprocesamiento del proyecto, no del productor. No menciona la taxonomia, los
tipos de fallo ni el experimento: la unica diferencia entre ambas lineas debe
ser el proceso, no el enunciado del problema."""

EXIGENCIA_PROCEDENCIA = """
Cada regla debe cumplir tres condiciones, y una regla que no las cumpla sera descartada:

1. Relacionar el contenido de la tabla con lo que declara el documento. Son preferibles
   las reglas que relacionan dos o mas variables entre si, porque el documento define
   que combinaciones admite el instrumento.
2. Citar el documento. Por cada variable que la regla invoca, el identificador de esa
   variable y la frase textual del documento que la sustenta. No inventes identificadores
   ni parafrasees las citas: copialas del documento.
3. Ser ejecutable como una expresion SQL sobre la tabla, escrita como la condicion que
   un registro valido CUMPLE. Un registro que la incumple es el que se detecta.

Responde unicamente con una lista YAML, sin texto antes ni despues, con esta forma:

- descripcion: la regla en una frase, como la defenderia una persona
  dimension: una de accuracy, completeness, conformity, consistency, coverage, timeliness, uniqueness
  columnas: [nombres de las columnas que la regla relaciona]
  citas:
    - localizador: identificador de la variable en el documento
      texto: la frase textual del documento
  expresion: la condicion SQL que cumple un registro valido
"""
"""Lo que se agrega al contexto base en L4 y no en L5. La diferencia medible
entre ambas lineas es este proceso: citas obligatorias, censo y revision."""


@dataclass(frozen=True)
class ContextoBase:
    """Lo que el proponente recibe, y nada mas."""

    documento: str
    fichero: str
    texto_ddi: str
    columnas: tuple[str, ...]
    huella_documento: str
    instruccion: str = INSTRUCCION_BASE
    """El encabezado que describe la tarea.

    Es un campo y no una constante del modulo porque `INSTRUCCION_BASE` nombra
    nacimientos y una decision de preprocesamiento de este proyecto. Una
    organizacion que adopte dcgov sobre su propia fuente necesita decir de que
    tabla se trata y que convenciones tiene, y no puede hacerlo editando el
    paquete. El valor por omision es el de EEVV, de modo que L4 y L5 siguen
    recibiendo el mismo enunciado palabra por palabra.
    """

    @property
    def huella_entrada(self) -> str:
        """SHA-256 del texto exacto que recibe el modelo."""
        return huella_texto(self.prompt())

    def prompt(self, con_procedencia: bool = True) -> str:
        esquema = "\n\nColumnas de la tabla: " + ", ".join(self.columnas) + ".\n"
        exigencia = EXIGENCIA_PROCEDENCIA if con_procedencia else ""
        return self.instruccion + self.texto_ddi + esquema + exigencia


def contexto_desde_ddi(ddi: str | Path, fichero: str, columnas) -> ContextoBase:
    ruta = Path(ddi)
    return ContextoBase(
        documento=ruta.name,
        fichero=fichero,
        texto_ddi=ddi_como_texto(ruta, fichero),
        columnas=tuple(c for c in columnas if c != "row_id"),
        huella_documento=hashlib.sha256(ruta.read_bytes()).hexdigest(),
    )


def instruccion_para(tabla: str, convenciones: str = "") -> str:
    """El encabezado de la tarea para una fuente cualquiera.

    `convenciones` es donde van las decisiones de preprocesamiento de quien
    adopta -«todos los valores viajan como texto», «las fechas en ISO-8601»-.
    Importan mas de lo que parece: una regla correcta sobre la tabla que el
    documento describe puede ser falsa sobre la tabla que de verdad existe, y
    esa diferencia la introduce el preprocesamiento, no el documento.
    """
    base = (
        f"Genera reglas de calidad de datos para la tabla {tabla}, descrita a "
        "continuacion a partir de su documentacion oficial."
    )
    return f"{base} {convenciones.strip()}\n\n" if convenciones.strip() else f"{base}\n\n"


def contexto_desde_texto(
    documento: str,
    texto: str,
    columnas,
    *,
    instruccion: str,
    fichero: str = "",
) -> ContextoBase:
    """Contexto para una fuente documentada en algo que no es un DDI.

    La via de adopcion: cualquier organizacion tiene documentacion de sus
    fuentes y casi ninguna la tiene en DDI. Lo que la superficie de autoria
    necesita del documento es texto con localizadores estables a los que una
    cita pueda apuntar, no un formato concreto. Un diccionario de datos, una
    norma interna o una ficha tecnica sirven; un PDF escaneado sin texto, no.
    """
    return ContextoBase(
        documento=documento,
        fichero=fichero,
        texto_ddi=texto,
        columnas=tuple(c for c in columnas if c != "row_id"),
        huella_documento=hashlib.sha256(texto.encode("utf-8")).hexdigest(),
        instruccion=instruccion,
    )


@dataclass
class Corrida:
    """Lo que queda registrado de una sesion de autoria, para el anexo."""

    contexto: ContextoBase
    modelo: str
    propuestas: list = field(default_factory=list)
    segundos: float = 0.0

    def resumen(self) -> dict:
        return {
            "documento": self.contexto.documento,
            "fichero": self.contexto.fichero,
            "huella_documento": self.contexto.huella_documento,
            "huella_entrada": self.contexto.huella_entrada,
            "caracteres_entrada": len(self.contexto.prompt()),
            "modelo": self.modelo,
            "propuestas": len(self.propuestas),
            "segundos": round(self.segundos, 1),
        }
