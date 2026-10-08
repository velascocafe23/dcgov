"""Fichas de adjudicacion de una corrida versionada, y la precision ajustada.

    # 1. Generar una ficha por linea base, con el corpus y las reglas de la corrida
    python experiments/eevv_2023/adjudicacion.py muestrear \\
        --corrida docs/resultados/sesion4 --salida docs/resultados/adjudicacion

    # 2. (una persona llena la columna 'veredicto' de cada ficha)

    # 3. Calcular la precision ajustada de todas las fichas llenas
    python experiments/eevv_2023/adjudicacion.py calcular \\
        --salida docs/resultados/adjudicacion

El paso 1 verifica que el ledger local sea el mismo con el que se midio la
corrida, comparando su checksum con el que `notas.json` dejo escrito. Es la
unica forma de garantizar que la precision que se corrige es la publicada: un
ledger regenerado con otra semilla o con otro plan produciria una clasificacion
distinta de las mismas detecciones, y la correccion no seria comparable con la
tabla del informe.

Nada de la corrida se modifica: las fichas se escriben en otro directorio.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import pandas as pd
import yaml

from dcgov.cli import campos_por_instancia
from dcgov.evaluation.adjudicacion import (
    ContextoFicha,
    Ficha,
    muestrear,
    nativas_por_fila,
    precision_ajustada,
    reglas_de_detecciones,
    reglas_por_columna,
    tabla_ajustada,
)
from dcgov.evaluation.metrics import clasificar
from dcgov.injection.ledger import Ledger
from dcgov.taxonomies.eevv_nacimientos_2023 import REGISTRO


class LedgerDeOtraCorrida(SystemExit):
    """El ledger local no es el de la corrida que se quiere adjudicar."""


def _verificar_ledger(ledger: Ledger, corrida: Path) -> None:
    notas = corrida / "notas.json"
    if not notas.exists():
        print(f"AVISO: {notas} no existe; no se puede verificar que el ledger sea el de la corrida")
        return
    esperado = json.loads(notas.read_text(encoding="utf-8")).get("ledger_checksum")
    if esperado and esperado != ledger.checksum():
        raise LedgerDeOtraCorrida(
            f"el ledger local tiene checksum {ledger.checksum()} y {notas.name} declara "
            f"{esperado}: no es el ledger con el que se midio {corrida.name}.\n"
            "Regenerelo con 'make reproduce-eevv' desde el mismo microdato y el mismo plan, "
            "o adjudique contra la corrida que corresponda a este ledger."
        )
    print(f"ledger verificado contra {notas.name}: {ledger.checksum()[:16]}...")


def _lineas(corrida: Path) -> list:
    return sorted(p.stem.split("_", 1)[1] for p in corrida.glob("detecciones_*.csv"))


def muestrear_todas(args: argparse.Namespace) -> int:
    corrida, salida = Path(args.corrida), Path(args.salida)
    if not Path(args.ledger).exists():
        # El ledger es un artefacto derivado y no se versiona: sin el no hay
        # forma de saber que detecciones eran invalidas, y por tanto no hay
        # poblacion que muestrear.
        raise SystemExit(
            f"falta el ledger de la corrida en {args.ledger}.\n"
            "Es el artefacto derivado que dice que se corrompio y donde; sin el no se puede "
            "saber cual de las detecciones era invalida.\n"
            "Regenerelo con 'make reproduce-eevv' (necesita el microdato en data/raw/) o "
            "apunte a otro con --ledger."
        )
    ledger = Ledger.load(args.ledger)
    _verificar_ledger(ledger, corrida)

    nativas = pd.read_csv(args.nativas, dtype=str) if Path(args.nativas).exists() else None
    corpus = pd.read_parquet(args.corpus) if Path(args.corpus).exists() else None
    if corpus is None:
        print(f"AVISO: sin {args.corpus}, las columnas 'valor' y 'fila_json' quedan vacias")
    campos = campos_por_instancia(REGISTRO)
    salida.mkdir(parents=True, exist_ok=True)

    for linea in _lineas(corrida):
        detecciones = pd.read_csv(corrida / f"detecciones_{linea}.csv", dtype=str)
        if detecciones.empty:
            print(f"{linea}: sin detecciones, nada que adjudicar")
            continue
        clas = clasificar(
            ledger,
            list(zip(detecciones["row_id"], detecciones["column"])),
            excluidas=None if nativas is None else nativas["row_id"],
            campos=campos,
        )
        reglas_yaml = corrida / f"reglas_{linea}.yaml"
        contexto = ContextoFicha(
            corpus=corpus,
            reglas=reglas_por_columna(yaml.safe_load(reglas_yaml.read_text(encoding="utf-8")))
            if reglas_yaml.exists()
            else None,
            reglas_por_deteccion=reglas_de_detecciones(detecciones),
            nativas=nativas_por_fila(nativas) if nativas is not None else None,
        )
        ficha = muestrear(clas, ledger, tool=linea, contexto=contexto)
        if ficha.frame.empty:
            print(f"{linea}: cero detecciones invalidas, no hay nada que corregir")
            continue
        ruta = ficha.save(salida / f"ficha_{linea}.csv")
        meta = ficha.metadata
        print(
            f"{linea}: {meta['n_invalidas']} invalidas de {meta['n_detecciones']} "
            f"(cruda {meta['precision_cruda']:.4f}) -> muestra de {meta['n_muestra']} en {ruta}"
        )
    print("\nLlene la columna 'veredicto' de cada ficha; el vocabulario esta en docs/adjudicacion.md.")
    return 0


def calcular_todas(args: argparse.Namespace) -> int:
    salida = Path(args.salida)
    fichas = sorted(salida.glob("ficha_*.csv"))
    if not fichas:
        raise SystemExit(f"no hay fichas en {salida}; corra primero el subcomando 'muestrear'")

    resultados = []
    for ruta in fichas:
        resultado = precision_ajustada(Ficha.load(ruta))
        resultados.append(resultado)
        print(resultado.summary())
        print(resultado.por_estrato.to_string(index=False), "\n")

    tabla = tabla_ajustada(resultados)
    print(tabla.to_string(index=False))
    destino = salida / "precision_ajustada.csv"
    tabla.to_csv(destino, index=False)
    print(f"\n-> {destino}")
    return 0


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="comando", required=True)

    m = sub.add_parser("muestrear", help="una ficha de adjudicacion por linea base")
    m.add_argument("--corrida", default="docs/resultados/sesion10")
    m.add_argument("--salida", default="docs/resultados/adjudicacion")
    m.add_argument("--ledger", default="data/processed/eevv_2023_ledger.csv")
    m.add_argument("--nativas", default="data/processed/eevv_2023_nativas.csv")
    m.add_argument("--corpus", default="data/processed/eevv_2023_corrupto.parquet")
    m.set_defaults(func=muestrear_todas)

    c = sub.add_parser("calcular", help="precision ajustada de las fichas llenas")
    c.add_argument("--salida", default="docs/resultados/adjudicacion")
    c.set_defaults(func=calcular_todas)

    args = p.parse_args()
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
