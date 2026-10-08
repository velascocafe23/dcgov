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
from .proponente import Proponente, ejecutar, preguntar
from .propuesta import descartar_duplicadas, parsear


def _como_yaml(p) -> str:
    import yaml

    return yaml.safe_dump(
        [
            {
                "descripcion": p.descripcion,
                "dimension": p.dimension,
                "columnas": list(p.columnas),
                "citas": list(p.citas),
                "expresion": p.expresion,
            }
        ],
        sort_keys=False,
        allow_unicode=True,
    )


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
            contexto=contexto,
            modelo=modelo or getattr(proponente, "nombre", "desconocido"),
            tope_tokens=getattr(proponente, "max_tokens", None),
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
        # Los localizadores de los documentos adicionales (Enmienda 5) se suman
        # siempre: vienen del documento, no de quien llama.
        localizadores = set(localizadores) | {
            loc for d in self.contexto.adicionales for loc in d.localizadores
        }
        self._localizadores = set(localizadores)
        self.respuesta, segundos, modelo = ejecutar(self.proponente, self.contexto, self.corrida.modelo)
        self.corrida.modelo, self.corrida.segundos = modelo, segundos
        self.propuestas = parsear(
            self.respuesta, self.contexto.columnas, localizadores, self.contexto.documentos()
        )
        for p in self.propuestas:
            p.paso = "individual"
        self.corrida.registrar("individual", self.contexto.prompt(), segundos, len(self.propuestas))
        self.corrida.propuestas = self.propuestas
        return self

    def _incorporar(self, respuesta: str, paso: str) -> list:
        nuevas = parsear(respuesta, self.contexto.columnas, self._localizadores, self.contexto.documentos())
        for p in nuevas:
            p.paso = paso
        self.propuestas.extend(nuevas)
        # Las repetidas se juzgan contra TODO lo anterior, no solo contra la tanda.
        descartar_duplicadas(self.propuestas)
        self.corrida.propuestas = self.propuestas
        return nuevas

    def proponer_pares(self) -> Superficie:
        """La segunda llamada de la Enmienda 4: solo relaciones entre variables.

        El mismo documento y las mismas columnas; lo que cambia es la peticion.
        Lo que vuelve pasa por la misma compuerta de forma y el mismo censo que
        lo demas, y lo que repita una propuesta anterior se descarta como tal."""
        texto = self.contexto.prompt_de_pares()
        respuesta, segundos = preguntar(self.proponente, texto)
        self.respuestas = getattr(self, "respuestas", {})
        self.respuestas["pares"] = respuesta
        nuevas = self._incorporar(respuesta, "pares")
        self.corrida.segundos += segundos
        self.corrida.registrar("pares", texto, segundos, len(nuevas))
        return self

    MOTIVOS_DE_FORMA = (
        "convierte tipos sin TRY_CAST",
        "no es una condición sobre la fila",
        "no se puede ejecutar",
    )
    """Los descartes que la autocritica puede devolver al modelo: los de forma
    de la expresion. Una cita inventada, un localizador inexistente o una
    columna no declarada no se devuelven: reescribirlos seria enmendar la
    procedencia, y eso es justo lo que no se hace."""

    def reescribir_descartadas(self) -> Superficie:
        """La autocritica de la Enmienda 4: las descartadas por forma vuelven al
        modelo con el motivo, y la compuerta vuelve a decidir.

        El modelo no ve datos ni censo: ve su propia regla y una frase sobre su
        sintaxis. Se reporta con y sin esta pasada."""
        descartadas = [
            (_como_yaml(p), p.descarte)
            for p in self.propuestas
            if p.descarte
            and any(m in p.descarte for m in self.MOTIVOS_DE_FORMA)
            and getattr(p, "paso", "") != "reescrita"
        ]
        self.respuestas = getattr(self, "respuestas", {})
        if not descartadas:
            self.respuestas["reescritura"] = ""
            self.corrida.registrar("reescritura", "", 0.0, 0)
            return self
        texto = self.contexto.prompt_de_reescritura(descartadas)
        respuesta, segundos = preguntar(self.proponente, texto)
        self.respuestas["reescritura"] = respuesta
        nuevas = self._incorporar(respuesta, "reescrita")
        self.corrida.segundos += segundos
        self.corrida.registrar("reescritura", texto, segundos, len(nuevas))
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
