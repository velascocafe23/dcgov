"""Revision humana y publicacion del contrato.

Ultimo paso del proceso y el que decide: el modelo propone, el censo contrasta
y una persona acepta o rechaza con la evidencia a la vista. Nada entra al
contrato sin esa decision, y la decision queda escrita en el contrato junto a
la regla, no en un registro aparte.

En operacion, quien gobierna los datos tambien agrega y retira reglas. En el
protocolo de evaluacion (apartado 5.1.6 del informe) la revision se restringe a
aceptar o rechazar sin modificar, porque el revisor conoce la taxonomia contra
la que se mide el contrato; `modo="evaluacion"` impone esa restriccion en el
codigo en vez de confiarla a la disciplina del revisor.
"""

from __future__ import annotations

import datetime as dt
from pathlib import Path

import yaml

from ..contrato import PERFIL, construir_regla

MODOS = ("operacion", "evaluacion")


def _hoy() -> str:
    return dt.date.today().isoformat()


def decidir(propuesta, decision: str, revisor: str, justificacion: str, modo: str = "operacion") -> dict:
    """Registra la decision de revision sobre una propuesta.

    Una propuesta descartada por forma o con un censo que la devuelve a revision
    no puede aceptarse: el validador del contrato rechaza esa combinacion
    (ADR-004), de modo que el limite se verifica dos veces.
    """
    if modo not in MODOS:
        raise ValueError(f"modo {modo!r}; esperaba uno de {MODOS}")
    if decision not in ("aceptada", "rechazada"):
        raise ValueError("la decision es 'aceptada' o 'rechazada'")
    if decision == "aceptada":
        if not propuesta.viable:
            raise ValueError(f"no se puede aceptar una propuesta descartada: {propuesta.descarte}")
        if (propuesta.censo or {}).get("veredicto") != "aceptada":
            raise ValueError("no se puede aceptar una propuesta cuyo censo la devuelve a revision")
    if len(justificacion) < 10:
        raise ValueError("la revision exige una justificacion escrita")
    propuesta.decision = {
        "decision": decision,
        "revisor": revisor,
        "fecha": _hoy(),
        "justificacion": justificacion,
    }
    return propuesta.decision


def aceptar_automaticamente(propuestas, revisor: str, justificacion: str, modo: str = "operacion") -> list:
    """Acepta toda propuesta cuyo censo la avala, y rechaza el resto.

    Es el revisor del protocolo de evaluacion: decide por el veredicto del censo
    y por nada mas, de modo que el contrato de L4 no recibe criterio humano que
    pudiera venir del conocimiento de la taxonomia. En operacion la revision la
    hace una persona, propuesta por propuesta.
    """
    for p in propuestas:
        if p.viable and (p.censo or {}).get("veredicto") == "aceptada":
            decidir(p, "aceptada", revisor, justificacion, modo)
        else:
            motivo = p.descarte or "el censo la devuelve a revision"
            p.decision = {
                "decision": "rechazada",
                "revisor": revisor,
                "fecha": _hoy(),
                "justificacion": f"{justificacion} Motivo: {motivo}.",
            }
    return propuestas


def _url_de(localizador: str, contexto) -> str:
    """La URL de una cita: el fichero del documento al que su localizador pertenece."""
    for d in getattr(contexto, "adicionales", ()):
        if str(localizador).upper().startswith(d.prefijo.upper()):
            return f"docs/fuentes/{d.nombre}#{localizador}"
    return f"docs/fuentes/{contexto.documento}#{localizador}"


def _regla(numero: int, p, contexto, modelo: str) -> dict:
    return construir_regla(
        numero=numero,
        descripcion=p.descripcion,
        dimension=p.dimension,
        check={
            "function": "sql_expression",
            "arguments": {"expression": p.expresion, "columns": list(p.columnas)},
        },
        citas=[(_url_de(c["localizador"], contexto), c["texto"]) for c in p.citas],
        localizadores=p.localizadores,
        censo=p.censo,
        revision=p.decision,
        autoria={"origen": "llm", "modelo": modelo, "huellaEntrada": contexto.huella_entrada},
    )


def publicar(
    propuestas,
    contexto,
    modelo: str,
    tabla: str,
    identificador: str,
    nombre: str,
    version: str = "0.1.0",
    descripcion: str = "",
) -> dict:
    """Contrato ODCS con las propuestas aceptadas, en el perfil de procedencia.

    Las rechazadas no entran: quedan en el acta de la corrida, fuera del
    contrato pero dentro del expediente.
    """
    aceptadas = [p for p in propuestas if (p.decision or {}).get("decision") == "aceptada"]
    propiedades = [
        {"name": c, "logicalType": "string", "physicalType": "STRING", "required": False}
        for c in ("row_id", *contexto.columnas)
    ]
    reglas_tabla, por_columna = [], {}
    for i, p in enumerate(aceptadas, 1):
        regla = _regla(i, p, contexto, modelo)
        if len(p.columnas) == 1:
            por_columna.setdefault(p.columnas[0], []).append(regla)
        else:
            reglas_tabla.append(regla)
    for prop in propiedades:
        if prop["name"] in por_columna:
            prop["quality"] = por_columna[prop["name"]]

    return {
        "apiVersion": "v3.1.0",
        "kind": "DataContract",
        "id": identificador,
        "name": nombre,
        "version": version,
        "status": "draft",
        "domain": "estadisticas-vitales",
        "description": {"purpose": descripcion or f"Contrato de calidad para {tabla}."},
        "customProperties": [
            {"property": "dcgovPerfil", "value": PERFIL},
            {
                "property": "dcgovFuente",
                "value": {
                    "documento": contexto.documento,
                    "fichero": contexto.fichero,
                    "huella": contexto.huella_documento,
                },
            },
            *(
                [
                    {
                        "property": "dcgovFuentesAdicionales",
                        "value": [
                            {
                                "documento": d.nombre,
                                "huella": d.huella,
                                "prefijo": d.prefijo,
                                "titulo": d.titulo,
                            }
                            for d in contexto.adicionales
                        ],
                    }
                ]
                if getattr(contexto, "adicionales", ())
                else []
            ),
        ],
        "schema": [
            {
                "name": tabla,
                "physicalType": "table",
                "description": (
                    "Todos los valores como texto, codigos sin ceros a la izquierda. "
                    "Reglas producidas por la superficie de autoria de dcgov."
                ),
                **({"quality": reglas_tabla} if reglas_tabla else {}),
                "properties": propiedades,
            }
        ],
    }


def escribir(contrato: dict, destino: str | Path, encabezado: str = "") -> Path:
    ruta = Path(destino)
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_text(
        (encabezado or "# Generado por la superficie de autoria de dcgov; no editar a mano.\n")
        + yaml.safe_dump(contrato, sort_keys=False, allow_unicode=True, width=110),
        encoding="utf-8",
    )
    return ruta


def acta(propuestas, corrida) -> dict:
    """Expediente de la corrida: lo aceptado y lo rechazado, con su motivo.

    Va al anexo de reproducibilidad. Sin el, el contrato muestra las reglas que
    sobrevivieron pero no lo que el proceso descarto, que es la mitad del
    argumento.
    """
    return {
        "corrida": corrida.resumen(),
        "propuestas": [
            {
                "descripcion": p.descripcion,
                "dimension": p.dimension,
                "columnas": p.columnas,
                "expresion": p.expresion,
                "citas": p.citas,
                "censo": p.censo,
                "revision": p.decision,
                "descarte": p.descarte,
                "paso": getattr(p, "paso", "individual"),
            }
            for p in propuestas
        ],
    }
