"""Control central de aleatoriedad.

Toda fuente de azar del proyecto deriva de GLOBAL_SEED. Ningun modulo debe
llamar a random.seed() ni a np.random.seed() por su cuenta: si dos experimentos
comparten estado global, dejan de ser reproducibles de forma independiente.

La derivacion es determinista y estable entre ejecuciones y entre maquinas:
usa BLAKE2b sobre la etiqueta, no hash() de Python, que esta aleatorizado por
proceso salvo que se fije PYTHONHASHSEED.
"""

from __future__ import annotations

import hashlib

import numpy as np

GLOBAL_SEED = 20260902
"""Semilla maestra del proyecto. Cambiarla invalida todos los resultados publicados."""


def derive_seed(label: str, global_seed: int = GLOBAL_SEED) -> int:
    """Deriva una semilla estable a partir de una etiqueta legible.

    >>> derive_seed("muestreo_estratificado") == derive_seed("muestreo_estratificado")
    True
    """
    payload = f"{global_seed}:{label}".encode()
    digest = hashlib.blake2b(payload, digest_size=8).digest()
    return int.from_bytes(digest, "big") % (2**31 - 1)


def rng(label: str, global_seed: int = GLOBAL_SEED) -> np.random.Generator:
    """Generador NumPy aislado para una etapa concreta del experimento."""
    return np.random.default_rng(derive_seed(label, global_seed))
