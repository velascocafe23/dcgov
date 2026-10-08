"""Contratos ODCS v3.1.0 con el perfil de procedencia de dcgov.

Un contrato de dcgov es un contrato ODCS valido. El perfil no agrega campos al
estandar: exige que cada regla ejecutable declare, con campos que ODCS ya
tiene, de donde sale y como se verifico.

    id                        identificador estable dcgov-R###
    description               la regla en lenguaje natural
    authoritativeDefinitions  la fuente documental y la cita textual
    customProperties
      dcgovLocalizadores      variables del documento que sustentan la regla
      dcgovCenso              contraste con datos reales antes de aceptarla
      dcgovRevision           decision humana, quien y cuando
      dcgovAutoria            si la propuso un modelo de lenguaje o una persona
    implementation            la verificacion que ejecuta DQX

La validacion tiene dos capas. La estructural usa el JSON Schema oficial de
ODCS v3.1.0 y el del perfil. La semantica verifica lo que un esquema no puede:
que los localizadores existan en el documento citado, que la tasa del censo
cuadre con sus conteos y que ninguna regla aceptada tenga un censo que la
devuelva a revision.
"""

from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path
from typing import Any

import yaml

PERFIL = "procedencia/1.0"
_ESQUEMAS = Path(__file__).parent / "esquemas"
TOLERANCIA_TASA = 1e-4


def _esquema(nombre: str) -> dict:
    return json.loads((_ESQUEMAS / nombre).read_text(encoding="utf-8"))


def cargar(ruta: str | Path) -> dict:
    return yaml.safe_load(Path(ruta).read_text(encoding="utf-8"))


def _prop(regla: dict, nombre: str) -> Any:
    for cp in regla.get("customProperties") or []:
        if cp.get("property") == nombre:
            return cp.get("value")
    return None


def _reglas(contrato: dict):
    """Cada regla de calidad del contrato con su ubicacion (esquema, campo)."""
    for esquema in contrato.get("schema") or []:
        for regla in esquema.get("quality") or []:
            yield esquema.get("name"), None, regla
        for prop in esquema.get("properties") or []:
            for regla in prop.get("quality") or []:
                yield esquema.get("name"), prop.get("name"), regla


def _es_de_dcgov(regla: dict) -> bool:
    return regla.get("type") == "custom" and regla.get("engine") == "dqx"


_CAST_DESNUDO = re.compile(r"(?<!try_)\bcast\s*\(", re.I)
"""`CAST` sin `TRY_`. Spark 4 y DBR 17 traen el modo ANSI activo por defecto, y
con el un `CAST` sobre un valor que no se puede convertir no devuelve nulo: lanza
`CAST_INVALID_INPUT` y aborta la carga entera. Una regla de calidad que tumba el
trabajo en vez de desviar la fila es lo contrario de lo que el contrato promete,
y en un microdato administrativo -donde los codigos llegan como texto y los
centinelas no siempre estan declarados- es cuestion de tiempo. `TRY_CAST`
devuelve nulo, la expresion queda no evaluable y la fila sigue su camino.

El comite de revision lo encontro en la ronda 1 (T-05) y se comprobo sobre la
version local de Spark antes de corregirlo."""


UMBRAL_CENSO = 0.01
COBERTURA_MINIMA_CENSO = 0.5


def veredicto_de_censo(censo: dict) -> tuple[str, str]:
    """El veredicto que corresponde a un censo, y el motivo.

    Vive aqui y no en `dcgov.autoria.censo` porque lo necesitan los dos lados: el
    censo lo calcula al proponer y el validador lo vuelve a calcular al admitir el
    contrato. Tenerlo dos veces fue justo el defecto que la ronda 2 del comite
    encontro (N-02): el censo empezo a devolver a revision por cobertura
    insuficiente y el validador, que seguia mirando solo la tasa, declaraba que
    esa propuesta correspondia aceptarla. Dos mitades de la misma regla que se
    contradecian, y un contrato legitimo que dejaba de validar.
    """
    evaluables = censo.get("evaluables", 0)
    if not evaluables:
        return "revisar", "sin registros evaluables"
    cobertura = censo.get("coberturaEvaluable")
    minima = censo.get("coberturaMinima", COBERTURA_MINIMA_CENSO)
    if cobertura is not None and cobertura < minima:
        return "revisar", f"decide sobre el {cobertura:.1%} del corpus; el resto pasaria sin ser mirado"
    tasa = censo.get("violacionesNativas", 0) / evaluables
    umbral = censo.get("umbral", UMBRAL_CENSO)
    if tasa > umbral:
        return "revisar", f"viola el {tasa:.2%} de los registros oficiales"
    return "aceptada", ""


_CONVERSION_INSEGURA = re.compile(
    r"(?<!try_)\bcast\s*\(|::\s*\w|\b(?:int|bigint|smallint|tinyint|double|float|decimal|numeric)\s*\(",
    re.I,
)
"""Toda forma de convertir un tipo que, con el modo ANSI, lanza en vez de dar nulo.

No basta con `CAST(`: Databricks admite tambien la sintaxis `columna::INT` y las
funciones de conversion con el nombre del tipo, y las tres se comportan igual bajo
ANSI. La ronda 2 del comite senalo que la guarda anterior era evitable escribiendo
la misma conversion de otra manera."""


def _defectos_de_expresion(expresion: str) -> list[str]:
    """Lo que una expresion de regla no puede hacer, por mucho que el motor lo acepte."""
    if not expresion:
        return []
    avisos = []
    if _CONVERSION_INSEGURA.search(expresion):
        avisos.append(
            "la expresion convierte tipos sin TRY_CAST: con el modo ANSI de Spark 4 un valor "
            "no convertible aborta la carga en vez de desviar la fila. Use TRY_CAST."
        )
    return avisos


def validar(contrato: dict, ddi: str | Path | None = None) -> list[str]:
    """Defectos del contrato. Lista vacia: valido como ODCS y como perfil."""
    from jsonschema import Draft201909Validator

    errores: list[str] = []
    odcs = Draft201909Validator(_esquema("odcs-json-schema-v3.1.0.json"))
    for e in sorted(odcs.iter_errors(contrato), key=lambda e: list(e.path)):
        ruta = "/".join(str(p) for p in e.path) or "(raiz)"
        errores.append(f"ODCS {ruta}: {e.message[:200]}")

    if _prop(contrato, "dcgovPerfil") != PERFIL:
        errores.append(f"falta customProperties dcgovPerfil = {PERFIL!r} en la raiz")
    fuente = _prop(contrato, "dcgovFuente") or {}
    for campo in ("documento", "fichero", "huella"):
        if not fuente.get(campo):
            errores.append(f"dcgovFuente sin {campo!r}")
    # Enmienda 5: documentos adicionales, cada uno con documento, huella y prefijo.
    adicionales = _prop(contrato, "dcgovFuentesAdicionales") or []
    for i, ad in enumerate(adicionales):
        for campo in ("documento", "huella", "prefijo"):
            if not (ad or {}).get(campo):
                errores.append(f"dcgovFuentesAdicionales[{i}] sin {campo!r}")

    variables_ddi = None
    if ddi is not None:
        huella = hashlib.sha256(Path(ddi).read_bytes()).hexdigest()
        if fuente.get("huella") and fuente["huella"] != huella:
            errores.append(
                "dcgovFuente.huella no coincide con el documento entregado: el contrato cita otra version"
            )
        variables_ddi = _localizadores_del_documento(ddi, fuente.get("fichero", ""))

    perfil = Draft201909Validator(_esquema("perfil-procedencia-1.0.json"))
    vistos: set = set()
    n_reglas = 0
    for _tabla, _columna, regla in _reglas(contrato):
        if not _es_de_dcgov(regla):
            continue
        n_reglas += 1
        rid = regla.get("id", "?")
        for e in perfil.iter_errors(regla):
            ruta = "/".join(str(p) for p in e.path) or "(regla)"
            errores.append(f"[{rid}] perfil {ruta}: {e.message[:200]}")
        if rid in vistos:
            errores.append(f"[{rid}] identificador repetido")
        vistos.add(rid)

        nombre = (regla.get("implementation") or {}).get("name")
        if nombre and rid != "?" and nombre != rid.lower().replace("-", "_"):
            errores.append(f"[{rid}] implementation.name debe ser {rid.lower().replace('-', '_')!r}")

        censo = _prop(regla, "dcgovCenso") or {}
        if censo:
            ev, nat = censo.get("evaluables", 0), censo.get("violacionesNativas", 0)
            if ev == 0:
                errores.append(f"[{rid}] el censo no encontro poblacion evaluable")
            elif abs(nat / ev - censo.get("tasa", -1)) > TOLERANCIA_TASA:
                errores.append(f"[{rid}] la tasa del censo no cuadra con sus conteos ({nat}/{ev})")
            esperado, _ = veredicto_de_censo(censo)
            if censo.get("veredicto") != esperado:
                errores.append(
                    f"[{rid}] veredicto del censo {censo.get('veredicto')!r}, corresponde {esperado!r}"
                )
        revision = _prop(regla, "dcgovRevision") or {}
        if revision.get("decision") != "aceptada":
            errores.append(f"[{rid}] solo entran al contrato reglas aceptadas en revision")
        if censo.get("veredicto") == "revisar" and revision.get("decision") == "aceptada":
            errores.append(f"[{rid}] aceptada con un censo que la devuelve a revision")

        expresion = (
            ((regla.get("implementation") or {}).get("check") or {}).get("arguments", {}).get("expression")
        )
        for aviso in _defectos_de_expresion(expresion or ""):
            errores.append(f"[{rid}] {aviso}")

        localizadores = _prop(regla, "dcgovLocalizadores") or []
        if variables_ddi is not None:
            for loc in localizadores:
                if _es_de_fuente_adicional(loc, adicionales):
                    if not _localizador_en_adicional(loc, adicionales, ddi):
                        errores.append(
                            f"[{rid}] el localizador {loc!r} no existe en el documento adicional citado"
                        )
                elif loc not in variables_ddi:
                    errores.append(f"[{rid}] el localizador {loc!r} no existe en el fichero citado")

    if n_reglas == 0:
        errores.append("el contrato no tiene reglas ejecutables (type custom, engine dqx)")
    return errores


def _localizadores_del_documento(ruta: str | Path, fichero: str) -> set[str]:
    """Los localizadores que el documento entregado puede sostener.

    Un DDI los declara como identificadores de variable. Un documento en texto
    (un diccionario de datos, un manual: la via de adopcion y lo que el portal
    produce) no declara nada, asi que un localizador existe en el si aparece
    como palabra entera; lo que la cita dice se cotejo en la compuerta de
    autoria, y aqui solo se comprueba que el ancla no sea inventada.
    """
    crudo = Path(ruta).read_bytes()
    if crudo.lstrip().startswith(b"<"):
        from ..fuentes import variables_ddi as leer

        return {v.id for v in leer(ruta, fichero)}
    texto = crudo.decode("utf-8", errors="replace")
    anclas = re.compile(r"(?<![\w.])[A-Za-z]{1,3}\d{1,4}(?:\.\d{1,3})*(?![\w])")
    apartados = re.compile(r"^\s*#{1,6}\s*(\S+)", flags=re.M)
    return {m.group(0) for m in anclas.finditer(texto)} | {m.group(1) for m in apartados.finditer(texto)}


def reglas_dqx(contrato: dict) -> list[dict]:
    """Reglas explicitas del contrato tal como las compila DQX 0.16.

    Reproduce el generador nativo (`generate_rules_from_contract` sin reglas
    predefinidas, de texto ni de esquema) para probar sin Databricks; una
    prueba lo compara con la salida real de DQX guardada en tests/fixtures.
    En produccion compila DQX (ADR-003) y esta funcion no se usa.
    """
    salida = []
    for esquema, campo, regla in sorted(_reglas(contrato), key=lambda t: t[1] is None):
        if not _es_de_dcgov(regla):
            continue
        impl = dict(regla["implementation"])
        metadatos = {
            "contract_id": contrato.get("id"),
            "contract_version": contrato.get("version"),
            "odcs_version": contrato.get("apiVersion"),
            "schema": esquema,
            "rule_type": "explicit",
        }
        if campo is not None:
            metadatos["field"] = campo
        impl["user_metadata"] = metadatos
        salida.append(impl)
    return salida


def enriquecer(reglas: list[dict], contrato: dict) -> list[dict]:
    """Agrega la procedencia de dcgov a reglas ya compiladas por DQX.

    DQX 0.16 conserva el id del contrato pero no sus customProperties, de modo
    que la procedencia no llegaria a los resultados. Esta funcion copia a
    user_metadata el id de la regla y sus localizadores; DQX propaga
    user_metadata a cada fila marcada, y asi toda deteccion remite a su regla
    y a su fuente documental. Una regla compilada sin contraparte en el
    contrato es un error: no puede ejecutarse nada sin procedencia.
    """
    por_nombre = {r["implementation"]["name"]: r for _, _, r in _reglas(contrato) if _es_de_dcgov(r)}
    salida = []
    for regla in reglas:
        origen = por_nombre.get(regla.get("name"))
        if origen is None:
            raise ValueError(f"regla {regla.get('name')!r} sin contraparte con procedencia en el contrato")
        nueva = dict(regla)
        nueva["user_metadata"] = {
            **(regla.get("user_metadata") or {}),
            "dcgov_rule_id": origen["id"],
            "dcgov_localizadores": ",".join(_prop(origen, "dcgovLocalizadores") or []),
            "dcgov_perfil": PERFIL,
        }
        salida.append(nueva)
    return salida


def _es_de_fuente_adicional(localizador: str, adicionales: list) -> bool:
    return any(
        str(localizador).upper().startswith(str(ad.get("prefijo", "")).upper())
        for ad in adicionales
        if ad.get("prefijo")
    )


def _localizador_en_adicional(localizador: str, adicionales: list, ddi) -> bool:
    """El localizador existe en el texto versionado del documento adicional.

    El texto se busca junto al DDI (`docs/fuentes/<documento>`), que es donde
    el inventario lo versiona; si no esta a mano, no se puede juzgar y se
    admite: el contrato declara la huella, y quien tenga el fichero lo coteja."""
    import re

    for ad in adicionales:
        if not str(localizador).upper().startswith(str(ad.get("prefijo", "")).upper()):
            continue
        ruta = Path(ddi).parent / str(ad.get("documento", ""))
        if not ruta.exists():
            return True
        return bool(
            re.search(rf"^## {re.escape(str(localizador))}\b", ruta.read_text(encoding="utf8"), flags=re.M)
        )
    return False


def construir_regla(
    numero: int,
    descripcion: str,
    dimension: str,
    check: dict,
    citas: list[tuple[str, str]],
    localizadores: list[str],
    censo: dict,
    revision: dict,
    autoria: dict,
    criticidad: str = "error",
) -> dict:
    """Regla de calidad con procedencia completa. La usa la superficie de autoria.

    `citas` es una lista de (url, cita textual), una por definicion que la
    regla invoca: una regla entre campos cita cada variable que relaciona.
    """
    rid = f"dcgov-R{numero:03d}"
    return {
        "id": rid,
        "type": "custom",
        "engine": "dqx",
        "description": descripcion,
        "dimension": dimension,
        "authoritativeDefinitions": [
            {"type": "sourceDocumentation", "url": url, "description": cita} for url, cita in citas
        ],
        "customProperties": [
            {"property": "dcgovLocalizadores", "value": list(localizadores)},
            {"property": "dcgovCenso", "value": dict(censo)},
            {"property": "dcgovRevision", "value": dict(revision)},
            {"property": "dcgovAutoria", "value": dict(autoria)},
        ],
        "implementation": {"name": rid.lower().replace("-", "_"), "criticality": criticidad, "check": check},
    }
