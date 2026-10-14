"""El proponente: quien escribe las reglas candidatas a partir del contexto base.

Un protocolo, no una clase concreta, para que la pieza que varia entre lineas
base sea sustituible sin tocar el resto del proceso. `ProponenteLLM` es el que
usa el experimento; `ProponenteFijo` permite probar el proceso completo en CI
sin red ni Databricks.
"""

from __future__ import annotations

import time
from typing import Protocol

from .contexto import ContextoBase


class Proponente(Protocol):
    """Devuelve la respuesta cruda del proponente ante un contexto base.

    `preguntar` recibe un texto ya armado y devuelve la respuesta cruda; es lo
    que usan la pasada de pares y la autocritica de la Enmienda 4. `__call__`
    sigue siendo la primera llamada, con `contexto.prompt()`."""

    def __call__(self, contexto: ContextoBase) -> str: ...

    def preguntar(self, texto: str) -> str: ...


class ProponenteFijo:
    """Devuelve una respuesta preparada. Para pruebas y para repetir una corrida.

    Permite ejercitar el filtro de forma, el censo y la revision sobre una
    respuesta conocida, incluidas las mal formadas, que es donde el proceso
    tiene que demostrar que descarta en vez de enmendar.
    """

    nombre = "fijo"

    def __init__(self, respuesta: str, *siguientes: str):
        self.respuesta = respuesta
        self.siguientes = list(siguientes)
        """Respuestas para las llamadas posteriores a la primera, en orden; cuando
        se agotan, el proponente responde con una lista vacia."""
        self.recibido: str | None = None
        self.recibidos: list[str] = []

    def __call__(self, contexto: ContextoBase) -> str:
        self.recibido = contexto.prompt()
        self.recibidos.append(self.recibido)
        return self.respuesta

    def preguntar(self, texto: str) -> str:
        self.recibidos.append(texto)
        return self.siguientes.pop(0) if self.siguientes else "[]"


def _espera_de(cliente) -> float | None:
    """Segundos que el cliente HTTP del SDK espera una respuesta, o None si no se ve."""
    try:
        return float(cliente._api_client._api_client._http_timeout_seconds)
    except AttributeError:
        pass
    try:
        return float(cliente._api_client._http_timeout_seconds)
    except AttributeError:
        return None


class ProponenteLLM:
    """Modelo de lenguaje servido por la API de modelos fundacionales de Databricks.

    Recibe el contexto base y nada mas: ni la taxonomia, ni el ledger, ni el
    corpus corrompido. Lo que recibe se guarda con su huella en cada corrida, de
    modo que la independencia es verificable y no una declaracion de intenciones.
    """

    TIEMPO_LIMITE = 900.0
    """Segundos de espera por la respuesta del modelo.

    El SDK de Databricks corta la lectura a los 60 s y reintenta durante cinco
    minutos; una respuesta de ocho mil tokens con citas tarda mas que eso, de
    modo que la primera corrida de autoria de la sesion 8 (8 de octubre de 2026)
    murio por `TimeoutError` con el modelo todavia escribiendo. No es un tope de
    generacion: el modelo recibe lo mismo y responde lo mismo; es cuanto se le
    espera."""

    MAX_TOKENS = 16000
    """Tope de salida por llamada, el mismo que `lineas_base.spark.MAX_TOKENS_SALIDA`.

    Era 8.000, y con el DDI mas el manual el modelo lo agoto: las respuestas de la
    llamada individual de las iteraciones 2 y 3 (8 de octubre de 2026) terminan a
    media propuesta, y nadie lo comprobaba. Una respuesta cortada no es una
    propuesta menos: es una medicion de L4 por debajo de lo que el modelo propuso.
    Por eso el tope sube al de L5 y, sobre todo, `preguntar` se niega a devolver
    una respuesta que el modelo no termino (`finish_reason` distinto de `stop`)."""

    def __init__(self, cliente, modelo: str, temperatura: float = 0.0, max_tokens: int | None = None):
        self.cliente = cliente
        self.modelo = modelo
        self.temperatura = temperatura
        self.max_tokens = max_tokens or self.MAX_TOKENS
        # El tiempo de espera NO se puede subir sobre un cliente ya construido: el
        # SDK lo copia de la configuracion al crear el cliente HTTP, y tocar la
        # configuracion despues no llega a ninguna parte. La segunda corrida de
        # autoria de la sesion 8 lo demostro: con esta clase subiendo el valor en
        # la configuracion, el SDK siguio cortando a los 60 s. El cliente hay que
        # construirlo con el tiempo puesto, y eso lo hace `cliente_paciente`.
        espera = _espera_de(cliente)
        if espera is not None and espera < self.TIEMPO_LIMITE:
            raise ValueError(
                f"el cliente de Databricks espera {espera:.0f} s por una respuesta y el proponente "
                f"necesita {self.TIEMPO_LIMITE:.0f}: construyalo con ProponenteLLM.cliente_paciente()"
            )

    @classmethod
    def cliente_paciente(cls, **config):
        """Un WorkspaceClient que espera lo que tarda el modelo en responder.

        Sin argumentos, resuelve la autenticacion como siempre (dentro de un
        cuaderno de Databricks, sola). Los argumentos van a `Config`."""
        from databricks.sdk import WorkspaceClient
        from databricks.sdk.config import Config

        config.setdefault("http_timeout_seconds", cls.TIEMPO_LIMITE)
        return WorkspaceClient(config=Config(**config))

    @property
    def nombre(self) -> str:
        return self.modelo

    def __call__(self, contexto: ContextoBase) -> str:
        return self.preguntar(contexto.prompt())

    def preguntar(self, texto: str) -> str:
        from databricks.sdk.service.serving import ChatMessage, ChatMessageRole

        punto = self.modelo.split("/")[-1]  # el prefijo de proveedor es de litellm, no del endpoint
        respuesta = self.cliente.serving_endpoints.query(
            name=punto,
            messages=[ChatMessage(role=ChatMessageRole.USER, content=texto)],
            temperature=self.temperatura,
            max_tokens=self.max_tokens,
        )
        eleccion = respuesta.choices[0]
        motivo = getattr(eleccion, "finish_reason", None)
        motivo = getattr(motivo, "value", motivo)
        if motivo not in (None, "stop"):
            raise RespuestaIncompleta(
                f"el modelo no termino la respuesta (finish_reason={motivo!r}, tope {self.max_tokens} "
                "tokens): la corrida no se da por buena con una respuesta cortada"
            )
        contenido = eleccion.message.content
        # El endpoint puede no informar finish_reason. La autoria de defunciones
        # (14 de octubre de 2026) volvio con 42.941 caracteres, una valla de
        # codigo abierta y la ultima clave sin valor: cortada por el tope y sin
        # motivo declarado. Una valla abierta es la senal mas fiable que queda.
        if contenido and contenido.count("```") % 2 == 1:
            raise RespuestaIncompleta(
                f"la respuesta termina dentro de una valla de codigo abierta (tope {self.max_tokens} "
                "tokens, finish_reason no informado): la corrida no se da por buena con una respuesta cortada"
            )
        return contenido


class RespuestaIncompleta(RuntimeError):
    """El modelo se quedo sin tokens antes de terminar: la respuesta no vale."""


def ejecutar(proponente: Proponente, contexto: ContextoBase, modelo: str | None = None):
    """Llama al proponente y devuelve la respuesta cruda con el tiempo que tardo."""
    inicio = time.perf_counter()
    respuesta = proponente(contexto)
    segundos = time.perf_counter() - inicio
    return respuesta, segundos, modelo or getattr(proponente, "nombre", "desconocido")


def preguntar(proponente: Proponente, texto: str) -> tuple[str, float]:
    """Una llamada posterior con un texto ya armado; devuelve respuesta y segundos."""
    inicio = time.perf_counter()
    respuesta = proponente.preguntar(texto)
    return respuesta, time.perf_counter() - inicio
