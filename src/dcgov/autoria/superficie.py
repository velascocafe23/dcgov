"""La superficie de autoria de dcgov: de la documentacion al contrato.

    contexto base ─> el proponente escribe ─> censo contra datos ─> revision ─> contrato

Cuatro pasos y una sola regla que los atraviesa: nada llega al contrato sin
haber citado el documento, sin haber sido contrastado con los datos reales y sin
una decision humana registrada. Es el componente que la tesis evalua como L4, y
lo que lo separa de L5 no es el modelo ni el documento, que son los mismos, sino
este recorrido.

Uso:

    from dcgov.autoria import Superficie, ProponenteLLM, aplicador_duckdb

    s = Superficie(contexto, ProponenteLLM(ws, MODELO), aplicador_duckdb(limpio), muestra="EEVV 2023")
    s.proponer().censar().revisar_automatico(revisor="...", justificacion="...")
    contrato = s.publicar(tabla="eevv_2023", identificador="urn-...", nombre="...")
"""

from __future__ import annotations

from pathlib import Path

from . import censo as _censo
from . import revision as _revision
from .contexto import ContextoBase, Corrida
from .proponente import Proponente, ejecutar
from .propuesta import parsear


class Superficie:
    """Orquesta los cuatro pasos y conserva el expediente de la corrida."""

    def __init__(
        self,
        contexto: ContextoBase,
        proponente: Proponente,
        aplicador: _censo.Aplicador | None = None,
        muestra: str = "",
        umbral: float = _censo.UMBRAL,
        modelo: str | None = None,
    ):
        self.contexto = contexto
        self.proponente = proponente
        self.aplicador = aplicador
        self.muestra = muestra
        self.umbral = umbral
        self.corrida = Corrida(
            contexto=contexto, modelo=modelo or getattr(proponente, "nombre", "desconocido")
        )
        self.respuesta: str | None = None
        self.propuestas: list = []

    # -- paso 1 y 2: el proponente escribe y el filtro de forma descarta ---------

    def proponer(self, localizadores=None) -> Superficie:
        from ..fuentes import variables_ddi

        if localizadores is None:
            # Relativa a la raiz del repositorio y no al directorio de trabajo: el
            # cuaderno de Databricks corre desde `notebooks/`, y `docs/fuentes`
            # resuelta desde ahi no existe. La primera corrida de autoria de la
            # sesion 8 cayo con FileNotFoundError por esto, antes de proponer nada.
            raiz = Path(__file__).resolve().parents[3]
            ddi = raiz / "docs" / "fuentes" / self.contexto.documento
            if not ddi.exists():
                ddi = Path("docs/fuentes") / self.contexto.documento
            localizadores = {v.id for v in variables_ddi(ddi, self.contexto.fichero)}
        self.respuesta, segundos, modelo = ejecutar(self.proponente, self.contexto, self.corrida.modelo)
        self.corrida.modelo, self.corrida.segundos = modelo, segundos
        self.propuestas = parsear(
            self.respuesta, self.contexto.columnas, localizadores, self.contexto.texto_ddi
        )
        self.corrida.propuestas = self.propuestas
        return self

    # -- paso 3: el censo contrasta con los datos --------------------------------

    def censar(self, aplicador: _censo.Aplicador | None = None) -> Superficie:
        aplicar = aplicador or self.aplicador
        if aplicar is None:
            raise ValueError("el censo necesita un aplicador: sin datos reales no hay compuerta")
        _censo.censar_todas(self.propuestas, aplicar, self.muestra, self.umbral)
        return self

    # -- paso 4: la revision decide ----------------------------------------------

    def revisar_automatico(self, revisor: str, justificacion: str, modo: str = "operacion") -> Superficie:
        """Decide por el veredicto del censo. Es el revisor del protocolo de evaluacion."""
        _revision.aceptar_automaticamente(self.propuestas, revisor, justificacion, modo)
        return self

    def decidir(
        self, indice: int, decision: str, revisor: str, justificacion: str, modo: str = "operacion"
    ) -> dict:
        """Decision de una persona sobre una propuesta, por su numero en la cola."""
        return _revision.decidir(self.propuestas[indice - 1], decision, revisor, justificacion, modo)

    # -- salidas ------------------------------------------------------------------

    def cola(self) -> list[dict]:
        """La cola de revision con la evidencia de cada propuesta."""
        return _censo.resumen(self.propuestas)

    def conteo(self) -> dict[str, int]:
        return _censo.contar(self.propuestas)

    @property
    def aceptadas(self) -> list:
        return [p for p in self.propuestas if (p.decision or {}).get("decision") == "aceptada"]

    def publicar(self, tabla: str, identificador: str, nombre: str, version: str = "0.1.0") -> dict:
        return _revision.publicar(
            self.propuestas, self.contexto, self.corrida.modelo, tabla, identificador, nombre, version
        )

    def acta(self) -> dict:
        return _revision.acta(self.propuestas, self.corrida)
