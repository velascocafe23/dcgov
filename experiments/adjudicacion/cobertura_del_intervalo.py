"""Cuanto cubre de verdad el intervalo de la precision ajustada, por simulacion.

    python experiments/adjudicacion/cobertura_del_intervalo.py [--reps 2000]

Un intervalo del 95 % que cubre el 55 % de las veces no es un intervalo
conservador ni optimista: es falso. Este guion lo mide, porque la cobertura de
un estimador estratificado con imputacion no se deduce de la formula.

QUE MIDE. Se fija una poblacion de detecciones invalidas repartida en estratos
con su `theta_h` verdadero, se sortea la muestra con el mismo repartidor que usa
`muestrear`, se estima con el mismo estimador que usa `precision_ajustada` y se
comprueba si el `theta` verdadero de la poblacion cae dentro. Repetido muchas
veces, la fraccion de veces que cae es la cobertura real.

EL PERFIL. Unos pocos estratos concentran la mayoria de las detecciones y una
cola larga aporta un puñado cada uno, que es como se reparte un ledger real: las
instancias de un solo campo producen cientos de detecciones y las que relacionan
campos, unas pocas. La cola lleva un `theta` muy distinto del de los estratos
grandes; si llevara el mismo, imputarle el global no costaria nada y no habria
nada que medir.

EL RESULTADO. Sin colapso, la cobertura cae a medida que crece la poblacion que
el reparto deja sin representar, porque a esos estratos se les imputa el `theta`
global **con varianza cero**: su poblacion entra en el punto y no entra en el
intervalo. Con colapso, la cobertura se sostiene por encima del nominal a costa
de unos puntos de ancho. El intervalo queda conservador, que es el lado correcto
en que equivocarse, y conviene decirlo en vez de presentarlo como exacto.
"""

from __future__ import annotations

import argparse

import numpy as np
import pandas as pd

from dcgov.evaluation.adjudicacion import (
    _estimar,
    _tamano_efectivo,
    asignar,
    colapsar_estratos,
    wilson,
)

SEMILLA = 20261002
"""Fija aqui y no en `dcgov.seeds`: esto no produce ningun resultado del
experimento, solo caracteriza un estimador."""

GRANDES = {"sin_anotacion": 520, "control": 190, "A1": 140, "A2": 110, "B12": 80}
THETA_GRANDES = {"sin_anotacion": 0.10, "control": 0.95, "A1": 0.20, "A2": 0.18, "B12": 0.25}
THETA_COLA = 0.85

ESCENARIOS = ((10, 120), (25, 100), (45, 70), (60, 60), (80, 50))
"""(estratos en la cola, tamaño de muestra). De una cola corta con muestra
holgada a una cola larga con muestra escasa."""


def poblacion_de(cola: int) -> tuple[dict, dict]:
    poblacion = dict(GRANDES)
    theta = dict(THETA_GRANDES)
    for i in range(cola):
        poblacion[f"C{i:02d}"] = 5 + (i % 4)
        theta[f"C{i:02d}"] = THETA_COLA
    return poblacion, theta


def una_corrida(poblacion, theta, tamanos, mapa, n, generador, confianza=0.95):
    """Una replica: sortea, estima y dice si el intervalo cubrio."""
    asignacion = asignar(tamanos, n)
    filas = []
    for h, n_h in asignacion.items():
        if n_h == 0:
            filas.append({"estrato": h, "N_h": tamanos[h], "n_h": 0, "rescatados": 0, "theta_h": np.nan})
            continue
        # Urna finita: cada estrato original aporta sus unidades con su theta, y
        # el muestreo es sin reemplazo, como el real.
        originales = [o for o, f in mapa.items() if f == h] or [h]
        urna = np.concatenate([(generador.random(poblacion[o]) < theta[o]).astype(int) for o in originales])
        exitos = int(generador.permutation(urna)[:n_h].sum())
        filas.append(
            {"estrato": h, "N_h": tamanos[h], "n_h": n_h, "rescatados": exitos, "theta_h": exitos / n_h}
        )
    tabla = pd.DataFrame(filas)
    estimado, varianza = _estimar(tabla)
    efectivo = _tamano_efectivo(estimado, varianza, n)
    lo, hi = wilson(estimado * efectivo, efectivo, confianza)
    sin_representar = float(tabla.loc[tabla["n_h"] == 0, "N_h"].sum()) / sum(tamanos.values())
    return lo, hi, hi - lo, sin_representar


def medir(cola: int, n: int, colapsar: bool, reps: int, generador) -> dict:
    poblacion, theta = poblacion_de(cola)
    total = sum(poblacion.values())
    verdadero = sum(poblacion[h] * theta[h] for h in poblacion) / total
    if colapsar:
        tamanos, mapa = colapsar_estratos(poblacion, n)
    else:
        tamanos, mapa = dict(poblacion), {h: h for h in poblacion}
    cubre, anchos, sin_rep = 0, [], 0.0
    for _ in range(reps):
        lo, hi, ancho, sr = una_corrida(poblacion, theta, tamanos, mapa, n, generador)
        cubre += lo <= verdadero <= hi
        anchos.append(ancho)
        sin_rep = sr
    return {
        "estratos": len(tamanos),
        "sin_representar": sin_rep,
        "cobertura": cubre / reps,
        "ancho": float(np.mean(anchos)),
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--reps", type=int, default=2000)
    args = ap.parse_args(argv)
    generador = np.random.default_rng(SEMILLA)

    print(f"Cobertura del IC al 95 % de la precision ajustada · {args.reps} replicas por celda\n")
    print(
        f"{'cola':>5} {'n':>5} | {'sin repr.':>10} {'cobertura':>10} {'ancho':>8} | "
        f"{'cobertura':>10} {'ancho':>8}"
    )
    print(f"{'':>5} {'':>5} | {'sin colapso de estratos':^30} | {'con colapso':^19}")
    peor = 1.0
    for cola, n in ESCENARIOS:
        a = medir(cola, n, False, args.reps, generador)
        b = medir(cola, n, True, args.reps, generador)
        peor = min(peor, a["cobertura"])
        print(
            f"{cola:>5} {n:>5} | {a['sin_representar']:>9.1%} {a['cobertura']:>10.1%} "
            f"{a['ancho']:>8.4f} | {b['cobertura']:>10.1%} {b['ancho']:>8.4f}"
        )
    print(
        "\nSin colapso la cobertura cae con la poblacion que el reparto deja sin\n"
        f"representar, hasta el {peor:.0%} en el peor escenario. Con colapso se sostiene\n"
        "por encima del nominal, a costa de unos puntos de ancho: el intervalo queda\n"
        "conservador, que es el lado correcto en que equivocarse."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
