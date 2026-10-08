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
    paso: str = "individual"
    """En que llamada nacio: individual, pares o reescrita (Enmienda 4)."""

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


def expresion_normalizada(expresion: str) -> str:
    """La expresion en una forma comparable: minusculas, espacios colapsados,
    sin parentesis redundantes en los extremos y sin comillas dobles alrededor
    de identificadores."""
    e = " ".join(str(expresion or "").lower().split())
    e = re.sub(r"\s*([=<>!(),])\s*", r"\1", e)
    e = e.replace('"', "")
    while e.startswith("(") and e.endswith(")") and _balanceada(e[1:-1]):
        e = e[1:-1]
    return e


def _balanceada(e: str) -> bool:
    n = 0
    for c in e:
        if c == "(":
            n += 1
        elif c == ")":
            n -= 1
            if n < 0:
                return False
    return n == 0


_ATOMO = re.compile(r"^\s*(\w+)\s*(=|!=|<>)\s*('[^']*'|\w+)\s*$")


def es_vacua(expresion: str) -> bool:
    """Una expresion de la forma `X OR NOT X`, escrita como sea.

    La propuesta 43 de la sesion 8 decia `n_hijosv != '1' OR n_hijosv = '1'`: se
    cumple en toda fila, pasa el censo con cero violaciones y entra al contrato
    sin afirmar nada. Un censo sobre corpus limpio no la distingue de una regla
    correcta; esta comprobacion si. Reconoce disyunciones de atomos sobre la
    misma columna y el mismo literal con comparadores opuestos, y disyunciones
    `col IS NULL OR col IS NOT NULL`. No pretende decidir tautologias en
    general: lo que no reconoce, lo deja pasar."""
    e = expresion_normalizada(expresion)
    partes = [x.strip() for x in re.split(r"\bor\b", e)]
    if len(partes) < 2:
        return False
    vistos: set[tuple] = set()
    for parte in partes:
        parte = parte.strip("()")
        m = re.match(r"^(\w+) is (not )?null$", parte)
        if m:
            clave = (m.group(1), "null", bool(m.group(2)))
            if (m.group(1), "null", not clave[2]) in vistos:
                return True
            vistos.add(clave)
            continue
        m = _ATOMO.match(parte)
        if m:
            col, op, lit = m.groups()
            igual = op == "="
            if (col, lit, not igual) in vistos:
                return True
            vistos.add((col, lit, igual))
    return False


def _documento_de(localizador: str, documento) -> str:
    """El texto contra el que se coteja una cita: el del documento de su localizador.

    `documento` es un texto (un solo documento) o un diccionario prefijo -> texto
    (Enmienda 5: el DDI bajo V y el manual bajo R). Una cita del manual no se
    coteja contra el DDI ni al reves: la frase tiene que estar en el documento
    que el localizador nombra, o no es procedencia de ese documento."""
    if isinstance(documento, str):
        return documento
    prefijo = re.match(r"^[A-Za-z]+", str(localizador or ""))
    clave = prefijo.group(0).upper() if prefijo else ""
    return documento.get(clave) or documento.get("V") or ""


def _validar(p: Propuesta, columnas: set[str], localizadores: set[str], documento="") -> str | None:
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
        inventadas = [
            c["texto"]
            for c in p.citas
            if not _cita_en_documento(c["texto"], _documento_de(c["localizador"], documento))
        ]
        if inventadas:
            return f"cita que no aparece en el documento: {inventadas[0][:80]!r}"
    sin_declarar = _columnas_usadas(p.expresion, columnas) - set(p.columnas)
    if sin_declarar:
        return f"la expresión usa columnas no declaradas: {', '.join(sorted(sin_declarar))}"
    if es_vacua(p.expresion):
        return "la expresión se cumple en toda fila (X o no X): no afirma nada"
    return None


def descartar_duplicadas(propuestas: list) -> int:
    """Marca como descartada toda propuesta viable cuya expresion normalizada
    repita la de otra viable anterior. Devuelve cuantas marco.

    Las propuestas 37 y 42 de la sesion 8 repetian la 15 y la 13 con otro
    nombre; cada una pasaba el censo por su cuenta y entraba al contrato dos
    veces. La primera aparicion se queda; las siguientes se descartan con el
    numero de la que repiten, para que el acta lo diga."""
    vistas: dict[str, int] = {}
    n = 0
    for i, p in enumerate(propuestas, 1):
        if not p.viable:
            continue
        clave = expresion_normalizada(p.expresion)
        if clave in vistas:
            p.descarte = f"repite la expresión de la propuesta {vistas[clave]}"
            n += 1
        else:
            vistas[clave] = i
    return n


_ARRANQUE_YAML = re.compile(r"^[ \t]*(?:(?:reglas|rules)[ \t]*:[ \t]*$|-[ \t]+\w+[ \t]*:)", re.M)


def _leer_yaml(respuesta: str):
    """El YAML que viene dentro de la respuesta, venga como venga.

    El modelo suele envolverlo en una valla de codigo, y a veces lo precede de
    una frase sin valla: «Aqui estan las reglas:» y debajo la lista. YAML lee esa
    frase como un escalar y la primera clave de la lista como una continuacion,
    y falla con «mapping values are not allowed here» en la linea 2. Asi murio
    la primera autoria de la sesion 8 que llego a tener respuesta (8 de octubre
    de 2026), con la propuesta entera ya escrita. No se enmienda la respuesta:
    se busca donde empieza el YAML y se lee desde ahi, y lo que hay antes se
    ignora, que es lo mismo que haria quien lo leyera.
    """
    bloque = respuesta.strip()
    # En orden de confianza: la valla de codigo, el texto desde donde arranca
    # el YAML, y por ultimo el bloque entero. El bloque entero va el ultimo y
    # no el primero porque «Aqui estan las reglas:» seguido de la lista NO
    # falla al leerse: YAML lo entiende como un diccionario con esa frase por
    # clave y la lista por valor, y la propuesta saldria vacia sin que nadie
    # supiera por que.
    candidatos = []
    if "```" in bloque:
        candidatos += re.findall(r"```(?:ya?ml)?[ \t]*\n(.*?)```", bloque, flags=re.S) or [
            bloque.replace("```", "")
        ]
    m = _ARRANQUE_YAML.search(bloque)
    if m and m.start() > 0:
        candidatos.append(bloque[m.start() :])
    candidatos.append(bloque)

    ultimo: Exception | None = None
    primero_leido = None
    for c in candidatos:
        try:
            crudo = yaml.safe_load(c)
        except yaml.YAMLError as exc:
            ultimo = exc
            continue
        if isinstance(crudo, dict) and (crudo.get("reglas") or crudo.get("rules")):
            return crudo.get("reglas") or crudo.get("rules")
        if isinstance(crudo, list):
            return crudo
        if primero_leido is None:
            primero_leido = crudo
    if primero_leido is not None:
        return [primero_leido] if isinstance(primero_leido, dict) else primero_leido
    raise ValueError(f"la respuesta no es YAML valido: {str(ultimo)[:200]}") from ultimo


def parsear(respuesta: str, columnas, localizadores, documento="") -> list[Propuesta]:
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
    crudo = _leer_yaml(respuesta)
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
    descartar_duplicadas(salida)
    return salida
