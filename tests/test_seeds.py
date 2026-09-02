from dcgov.seeds import derive_seed, rng


def test_derivacion_estable():
    assert derive_seed("muestreo") == derive_seed("muestreo")
    assert derive_seed("muestreo") != derive_seed("inyeccion")


def test_generadores_independientes():
    a = rng("bloque_a").integers(0, 1000, size=10).tolist()
    b = rng("bloque_a").integers(0, 1000, size=10).tolist()
    c = rng("bloque_b").integers(0, 1000, size=10).tolist()
    assert a == b
    assert a != c
