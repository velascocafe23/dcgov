"""Propuestas de regla: lo que devuelve el proponente antes de ser juzgado.

Una propuesta no es todavia una regla del contrato. Le falta atravesar el censo
contra datos reales y la revision humana. El tipo existe para que esa distincion
sea explicita en el codigo: `Propuesta` -> censo -> revision -> regla ODCS.
"""

from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass, field

import yaml

DIMENSIONES = {
    "accuracy",
    "completeness",
    "conformity",
    "consistency",
    "coverage",
    "timeliness",
    "uniqueness",
}

_CAST_DESNUDO = re.compile(
    r"(?<!try_)\bcast\s*\(|::\s*\w|\b(?:int|bigint|smallint|tinyint|double|float|decimal|numeric)\s*\(",
    re.I,
)
"""`CAST` sin `TRY_`. Con el modo ANSI que Spark 4 y DBR 17 traen activo, un
valor que no se puede convertir no da nulo: lanza `CAST_INVALID_INPUT` y tumba la
carga entera. Sobre un microdato administrativo, donde los codigos llegan como
texto y los centinelas no siempre estan declarados, una regla asi convierte una
fila mal escrita en un trabajo caido. Se bloquea en la compuerta y no al validar
el contrato, porque es aqui donde todavia se puede devolver la propuesta."""

# Una expresion de regla describe filas; no consulta otras tablas ni modifica nada.
_PROHIBIDO = re.compile(
    r"\b(select|insert|update|delete|drop|create|alter|merge|grant|revoke|copy|"
    r"truncate|call|describe|show|use|set)\b|;|--|/\*",
    re.I,
)


@dataclass
class Propuesta:
    """Una regla candidata, con su procedencia declarada pero sin verificar."""

    descripcion: str
    dimension: str
    columnas: list[str]
    expresion: str
    citas: list[dict] = field(default_factory=list)
    censo: dict | None = None
    decision: dict | None = None
    descarte: str | None = None

    @property
    def localizadores(self) -> list[str]:
        return [c["localizador"] for c in self.citas]

    @property
    def viable(self) -> bool:
        return self.descarte is None

    @property
    def multicampo(self) -> bool:
        return len(self.columnas) > 1


def _texto(valor) -> str:
    return " ".join(str(valor or "").split())


def _normalizar(texto: str) -> str:
    """Minusculas, sin acentos y sin puntuacion, para comparar citas con el documento.

    Una cita no deja de serlo porque el modelo haya cambiado una tilde o una
    coma; deja de serlo cuando afirma algo que el documento no dice.
    """
    plano = unicodedata.normalize("NFKD", texto.lower())
    plano = "".join(c for c in plano if not unicodedata.combining(c))
    return " ".join(re.sub(r"[^\w\s]", " ", plano).split())


def _cita_en_documento(cita: str, documento: str) -> bool:
    """La cita aparece en el documento, con tolerancia de formato pero no de contenido.

    Se admite que el modelo una fragmentos de una misma definicion con un
    separador propio -la etiqueta de la variable y sus categorias, por ejemplo-,
    de modo que cada fragmento se busca por separado.
    """
    plano = _normalizar(documento)
    fragmentos = [f for f in re.split(r"[:;.,]|\s[-–]\s", cita) if len(_normalizar(f)) >= 8]
    partes = fragmentos or [cita]
    return all(_normalizar(parte) in plano for parte in partes)


def _columnas_usadas(expresion: str, columnas: set[str]) -> set[str]:
    """Columnas que la expresion menciona fuera de los literales de cadena.

    Los motores SQL resuelven identificadores sin distinguir mayusculas, asi que
    la busqueda tampoco distingue; y lo que va entre comillas simples es un
    valor, no una columna.
    """
    sin_literales = re.sub(r"'[^']*'", "''", expresion)
    return {c for c in columnas if re.search(rf"\b{re.escape(c)}\b", sin_literales, re.I)}


def _validar(p: Propuesta, columnas: set[str], localizadores: set[str], documento: str = "") -> str | None:
    """Por que se descarta una propuesta, o None si pasa el filtro de forma.

    Es el primer filtro del proceso y no juzga si la regla es cierta -eso lo hace
    el censo-, sino que este bien formada, que sea ejecutable sin efectos y, por
    encima de todo, que su procedencia sea real: que el documento diga lo que la
    cita afirma y que cada variable que la regla invoca este sustentada.
    """
    if not p.expresion:
        return "sin expresión ejecutable"
    if _PROHIBIDO.search(p.expresion):
        return "la expresión no es una condición sobre la fila"
    if _CAST_DESNUDO.search(p.expresion):
        return (
            "la expresión convierte tipos sin TRY_CAST: con el modo ANSI "
            "un valor no convertible tumba la carga"
        )
    if len(p.descripcion) < 20:
        return "sin descripción en lenguaje natural"
    if p.dimension not in DIMENSIONES:
        return f"dimensión {p.dimension!r} fuera del estándar"
    if not p.citas:
        return "sin cita del documento fuente"
    faltan = [c for c in p.columnas if c not in columnas]
    if faltan or not p.columnas:
        return f"columnas inexistentes: {', '.join(faltan) or '(ninguna declarada)'}"
    invalidos = [loc for loc in p.localizadores if loc not in localizadores]
    if invalidos:
        return f"localizadores inexistentes en el documento: {', '.join(invalidos)}"
    if any(len(_texto(c.get("texto"))) < 10 for c in p.citas):
        return "cita sin texto del documento"
    if len(set(p.localizadores)) < len(p.columnas):
        return (
            f"la regla relaciona {len(p.columnas)} columnas y cita {len(set(p.localizadores))} "
            "variables: cada una necesita su sustento"
        )
    if documento:
        inventadas = [c["texto"] for c in p.citas if not _cita_en_documento(c["texto"], documento)]
        if inventadas:
            return f"cita que no aparece en el documento: {inventadas[0][:80]!r}"
    sin_declarar = _columnas_usadas(p.expresion, columnas) - set(p.columnas)
    if sin_declarar:
        return f"la expresión usa columnas no declaradas: {', '.join(sorted(sin_declarar))}"
    return None


def parsear(respuesta: str, columnas, localizadores, documento: str = "") -> list[Propuesta]:
    """Propuestas que vienen en la respuesta del proponente.

    Lo mal formado se descarta con su motivo, no se corrige: enmendar aqui la
    salida del modelo trasladaria al contrato el criterio de quien escribe este
    codigo, que es justo lo que el experimento no puede permitirse.

    `documento` es el texto de la fuente. Cuando se entrega, cada cita se
    verifica contra el: sin esa comprobacion, una cita bien formada pero
    inventada entraria al contrato como procedencia, que es la unica forma de
    fallo que dejaria sin sentido a todo el proceso.
    """
    columnas, localizadores = set(columnas), set(localizadores)
    bloque = respuesta.strip()
    if "```" in bloque:  # el modelo suele envolver el YAML en una valla de codigo
        partes = re.findall(r"```(?:ya?ml)?\s*\n(.*?)```", bloque, flags=re.S)
        bloque = partes[0] if partes else bloque.replace("```", "")
    try:
        crudo = yaml.safe_load(bloque)
    except yaml.YAMLError as exc:
        raise ValueError(f"la respuesta no es YAML valido: {str(exc)[:200]}") from exc
    if isinstance(crudo, dict):
        crudo = crudo.get("reglas") or crudo.get("rules") or [crudo]
    if not isinstance(crudo, list):
        raise ValueError("la respuesta no es una lista de reglas")

    salida = []
    for item in crudo:
        if not isinstance(item, dict):
            continue
        citas = [c for c in (item.get("citas") or []) if isinstance(c, dict)]
        p = Propuesta(
            descripcion=_texto(item.get("descripcion") or item.get("description")),
            dimension=_texto(item.get("dimension")).lower(),
            columnas=[_texto(c) for c in (item.get("columnas") or item.get("columns") or [])],
            expresion=_texto(item.get("expresion") or item.get("expression")),
            citas=[
                {"localizador": _texto(c.get("localizador")), "texto": _texto(c.get("texto"))} for c in citas
            ],
        )
        p.descarte = _validar(p, columnas, localizadores, documento)
        salida.append(p)
    return salida
