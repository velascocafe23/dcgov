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
    "ceros a la izquierda: el codigo que el DDI escribe 05 aparece como 5. Un "
    "valor ausente aparece como NULL o como cadena vacia. Las fechas viajan como "
    "texto, normalmente con la forma dd/MM/yyyy.\n\n"
    "Las expresiones se ejecutan en Spark SQL de Databricks con el modo ANSI "
    "activo, y por eso:\n"
    "- Para leer un numero o una fecha desde el texto usa TRY_CAST(columna AS INT) "
    "o TRY_TO_DATE(columna, 'dd/MM/yyyy'). CAST y :: se descartan: un valor no "
    "convertible aborta la ejecucion completa.\n"
    "- Para expresiones regulares usa columna RLIKE 'patron'. El operador ~ no existe.\n"
    "- Escribe cada condicion de modo que un registro al que la regla no aplica la "
    "CUMPLA: antepon las salvedades, por ejemplo columna IS NULL OR columna = '' "
    "OR columna = 'codigo de sin informacion' OR (...). Una condicion que devuelve "
    "NULL sobre muchos registros no se puede evaluar y se descarta.\n"
    "- Solo funciones estandar de Spark SQL, sin subconsultas ni otras tablas.\n\n"
)
"""Encabezado comun a L4 y L5. Describe la tarea y las decisiones de
preprocesamiento y de ejecucion del proyecto, no del productor: el formato de
almacenamiento y el dialecto en que las reglas van a correr. No menciona la
taxonomia, los tipos de fallo, las instancias ni columnas concretas: la unica
diferencia entre ambas lineas debe ser el proceso, no el enunciado del problema.

La parte del dialecto la anade la Enmienda 4 (2026-10-08). En la sesion 8 el
encabezado decia solo «expresion SQL», y nueve de 44 propuestas murieron en la
compuerta de forma por `CAST` desnudo y por el operador `~` de PostgreSQL, dos de
ellas entre campos. Declarar el motor no es una pista sobre el experimento; es
decirle al modelo donde va a correr lo que escriba."""

EXIGENCIA_PROCEDENCIA = """
Cada regla debe cumplir tres condiciones, y una regla que no las cumpla sera descartada:

1. Relacionar el contenido de la tabla con lo que declara el documento. Son preferibles
   las reglas que relacionan dos o mas variables entre si, porque el documento define
   que combinaciones admite el instrumento.
2. Citar el documento. Por cada variable que la regla invoca, el identificador de esa
   variable en el documento que la sustenta (el identificador V del DDI, o el
   localizador propio de un documento adicional si lo hay) y la frase textual de ese
   documento. No inventes identificadores ni parafrasees las citas: copialas del
   documento.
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

PETICION_DE_PARES = """
Ya se han propuesto reglas sobre variables individuales. Ahora propon UNICAMENTE
reglas que relacionen dos o mas variables entre si: combinaciones de valores que el
documento declara imposibles o exigidas, y condiciones bajo las que una variable
debe o no debe tener valor segun otra. No repitas reglas de dominio de una sola
variable. Cada regla debe citar, por cada variable que invoca, el identificador y la
frase textual del documento que sostiene la relacion. Si el documento no sostiene
ninguna relacion para un par de variables, no la propongas.
"""
"""La pasada de pares de la Enmienda 4 (2026-10-08). Va DESPUES del documento y
de la exigencia de procedencia, en una segunda llamada con el mismo documento.
No nombra ninguna variable ni ningun tipo de fallo: pide la clase de regla que la
exigencia ya declaraba preferible y que el modelo, en una sola llamada, dejo en
cinco de cuarenta y cuatro. Es parte del proceso, y L5 no la recibe."""

PETICION_DE_REESCRITURA = """
Las siguientes reglas que propusiste fueron descartadas por su forma, con el motivo
que se indica. Reescribe cada una de modo que cumpla el motivo, sin cambiar lo que
afirma ni sus citas. Si una no se puede reescribir sin cambiar lo que afirma,
omitela. Responde con la misma lista YAML, solo con las reglas reescritas.
"""
"""La autocritica de la Enmienda 4. El modelo recibe sus propuestas descartadas y
el motivo sintactico del descarte, y nada mas: ni datos, ni censo, ni que paso con
las demas. La compuerta vuelve a decidir sobre lo reescrito."""


def instruccion_eevv(tabla: str) -> str:
    """El encabezado comun con el nombre de la tabla cambiado, y nada mas.

    `INSTRUCCION_BASE` nombra la tabla de nacimientos porque ese fue el primer
    caso de estudio. El segundo caso (defunciones) recibe exactamente el mismo
    texto con esa palabra cambiada, de modo que entre los dos casos cambia el
    documento y no la instruccion. Una fuente adoptada usa `instruccion_para`."""
    return INSTRUCCION_BASE.replace("tabla de nacimientos", f"tabla de {tabla}")


@dataclass(frozen=True)
class DocumentoAdicional:
    """Un documento mas del productor, con localizadores de prefijo propio."""

    nombre: str
    """Nombre del fichero versionado en docs/fuentes (el texto extraido)."""
    titulo: str
    texto: str
    huella: str
    """SHA-256 del fichero original (el PDF), que es lo que el inventario registra."""
    prefijo: str = "R"
    localizadores: tuple[str, ...] = ()
    """Los localizadores que el documento declara (R1 a R41 en el certificado de
    nacido vivo del manual; D1 a D58 en el de defuncion)."""


def manual_ruaf(ruta_txt: str | Path, ruta_pdf: str | Path | None = None) -> DocumentoAdicional:
    """El manual del RUAF-ND como documento adicional, desde el texto versionado.

    El texto sale de `docs/fuentes/extraer_manual.py` y se versiona; la huella
    es la del PDF, que es lo que el inventario de fuentes registra."""
    import re

    ruta_txt = Path(ruta_txt)
    texto = ruta_txt.read_text(encoding="utf8")
    pdf = Path(ruta_pdf) if ruta_pdf else ruta_txt.with_name("MINSALUD-RUAF-ND.pdf")
    huella = hashlib.sha256(pdf.read_bytes()).hexdigest() if pdf.exists() else huella_texto(texto)
    # El prefijo lo declara el propio texto: R en nacimientos, D en defunciones.
    localizadores = tuple(re.findall(r"^## ([A-Z]\d+) ", texto, flags=re.M))
    prefijo = localizadores[0][0] if localizadores else "R"
    return DocumentoAdicional(
        nombre=ruta_txt.name,
        titulo=(
            "Manual de usuarios del modulo de nacimientos y defunciones RUAF-ND, V3.0 "
            "(Ministerio de Salud y Proteccion Social)"
        ),
        texto=texto,
        huella=huella,
        prefijo=prefijo,
        localizadores=localizadores,
    )


@dataclass(frozen=True)
class ContextoBase:
    """Lo que el proponente recibe, y nada mas."""

    documento: str
    fichero: str
    texto_ddi: str
    columnas: tuple[str, ...]
    huella_documento: str
    instruccion: str = INSTRUCCION_BASE
    adicionales: tuple = ()
    """Documentos ademas del DDI (Enmienda 5): una tupla de `DocumentoAdicional`.

    Cada uno viaja completo tras el DDI, con sus localizadores de prefijo propio,
    y el contrato lo declara con su huella. L4 y L5 reciben los mismos: es
    documento, no proceso."""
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

    def texto_documentos(self) -> str:
        """El DDI y, tras el, cada documento adicional con su encabezado."""
        partes = [self.texto_ddi]
        for d in self.adicionales:
            partes.append(
                f"\n\n==== DOCUMENTO ADICIONAL: {d.titulo} ====\n"
                f"Sus localizadores empiezan por {d.prefijo}. Cita este documento con ellos.\n\n" + d.texto
            )
        return "".join(partes)

    def documentos(self) -> dict[str, str]:
        """Texto de cada documento por prefijo de localizador: V para el DDI."""
        salida = {"V": self.texto_ddi}
        for d in self.adicionales:
            salida[d.prefijo] = d.texto
        return salida

    def prompt(self, con_procedencia: bool = True) -> str:
        esquema = "\n\nColumnas de la tabla: " + ", ".join(self.columnas) + ".\n"
        exigencia = EXIGENCIA_PROCEDENCIA if con_procedencia else ""
        return self.instruccion + self.texto_documentos() + esquema + exigencia

    def prompt_de_pares(self) -> str:
        """La segunda llamada: el mismo documento, y la peticion de relaciones."""
        return self.prompt(con_procedencia=True) + PETICION_DE_PARES

    def prompt_de_reescritura(self, descartadas: list[tuple[str, str]]) -> str:
        """La autocritica: el documento, las descartadas y el motivo de cada una."""
        lista = "".join(
            f"\n- descartada por: {motivo}\n  regla:\n{_sangrar(texto)}\n" for texto, motivo in descartadas
        )
        return self.prompt(con_procedencia=True) + PETICION_DE_REESCRITURA + lista


def _sangrar(texto: str, n: int = 4) -> str:
    return "\n".join(" " * n + linea for linea in texto.strip().splitlines())


def contexto_desde_ddi(
    ddi: str | Path, fichero: str, columnas, adicionales=(), instruccion: str = INSTRUCCION_BASE
) -> ContextoBase:
    ruta = Path(ddi)
    return ContextoBase(
        documento=ruta.name,
        fichero=fichero,
        texto_ddi=ddi_como_texto(ruta, fichero),
        columnas=tuple(c for c in columnas if c != "row_id"),
        huella_documento=hashlib.sha256(ruta.read_bytes()).hexdigest(),
        instruccion=instruccion,
        adicionales=tuple(adicionales),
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
    llamadas: list = field(default_factory=list)
    tope_tokens: int | None = None
    """Tope de salida por llamada, si el proponente lo tiene. Va al acta porque
    una respuesta cortada por el tope es un defecto del instrumento y no del
    modelo, y las iteraciones 2 y 3 lo sufrieron sin que el acta lo dijera."""
    """Una entrada por llamada al modelo: paso, huella de la entrada, caracteres,
    segundos y cuantas propuestas trajo. La Enmienda 4 hace de la autoria varias
    llamadas, y la huella de cada una es lo que permite reproducirla."""

    def registrar(self, paso: str, entrada: str, segundos: float, propuestas: int) -> None:
        self.llamadas.append(
            {
                "paso": paso,
                "huella_entrada": huella_texto(entrada),
                "caracteres_entrada": len(entrada),
                "segundos": round(segundos, 1),
                "propuestas": propuestas,
            }
        )

    def resumen(self) -> dict:
        salida = {
            "documento": self.contexto.documento,
            "fichero": self.contexto.fichero,
            "huella_documento": self.contexto.huella_documento,
            "documentos_adicionales": [
                {
                    "documento": d.nombre,
                    "huella": d.huella,
                    "prefijo": d.prefijo,
                    "localizadores": len(d.localizadores),
                }
                for d in self.contexto.adicionales
            ],
            "huella_entrada": self.contexto.huella_entrada,
            "caracteres_entrada": len(self.contexto.prompt()),
            "modelo": self.modelo,
            "tope_tokens": self.tope_tokens,
            "propuestas": len(self.propuestas),
            "segundos": round(self.segundos, 1),
        }
        if self.llamadas:
            salida["llamadas"] = list(self.llamadas)
            salida["huella_conjunto"] = huella_texto("".join(x["huella_entrada"] for x in self.llamadas))
        return salida
