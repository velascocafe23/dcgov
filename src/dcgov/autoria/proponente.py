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
    """Devuelve la respuesta cruda del proponente ante un contexto base."""

    def __call__(self, contexto: ContextoBase) -> str: ...


class ProponenteFijo:
    """Devuelve una respuesta preparada. Para pruebas y para repetir una corrida.

    Permite ejercitar el filtro de forma, el censo y la revision sobre una
    respuesta conocida, incluidas las mal formadas, que es donde el proceso
    tiene que demostrar que descarta en vez de enmendar.
    """

    nombre = "fijo"

    def __init__(self, respuesta: str):
        self.respuesta = respuesta
        self.recibido: str | None = None

    def __call__(self, contexto: ContextoBase) -> str:
        self.recibido = contexto.prompt()
        return self.respuesta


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

    def __init__(self, cliente, modelo: str, temperatura: float = 0.0, max_tokens: int = 8000):
        self.cliente = cliente
        self.modelo = modelo
        self.temperatura = temperatura
        self.max_tokens = max_tokens
        config = getattr(cliente, "config", None)
        if config is not None and (getattr(config, "http_timeout_seconds", 0) or 0) < self.TIEMPO_LIMITE:
            config.http_timeout_seconds = self.TIEMPO_LIMITE

    @property
    def nombre(self) -> str:
        return self.modelo

    def __call__(self, contexto: ContextoBase) -> str:
        from databricks.sdk.service.serving import ChatMessage, ChatMessageRole

        punto = self.modelo.split("/")[-1]  # el prefijo de proveedor es de litellm, no del endpoint
        respuesta = self.cliente.serving_endpoints.query(
            name=punto,
            messages=[ChatMessage(role=ChatMessageRole.USER, content=contexto.prompt())],
            temperature=self.temperatura,
            max_tokens=self.max_tokens,
        )
        return respuesta.choices[0].message.content


def ejecutar(proponente: Proponente, contexto: ContextoBase, modelo: str | None = None):
    """Llama al proponente y devuelve la respuesta cruda con el tiempo que tardo."""
    inicio = time.perf_counter()
    respuesta = proponente(contexto)
    segundos = time.perf_counter() - inicio
    return respuesta, segundos, modelo or getattr(proponente, "nombre", "desconocido")
