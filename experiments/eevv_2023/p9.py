#!/usr/bin/env python3
"""P9: si el fichero publicado contradice al sistema que lo captura.

    python experiments/eevv_2023/p9.py [--config experiments/eevv_2023/config.yaml]

QUE DECIDE. La Enmienda 3 del preregistro encontro un desacuerdo entre dos
documentos del productor del dato, ninguno de los dos escrito por el autor:

- el DDI publica para `n_hijosv` las categorias 1 a 22 y el 99;
- el manual del RUAF-ND dice, de esa misma variable, «Debe ser mayor o igual 1 y
  menor a 20».

Tres lecturas caben, y no son equivalentes: que el fichero de 2023 traiga
registros de 20 o mas y la regla de captura no se haya aplicado; que no los traiga
y la lista del DDI sea declarada y no observada; o que la cota del RUAF-ND haya
cambiado dentro de la version 2.0 entre 2023 y 2025. Esta orden distingue la
primera de las otras dos, y por eso P9 quedo escrita **antes** de mirar.

POR QUE ES UNA ORDEN Y NO UNA CONSULTA A MANO. Una prediccion preinscrita que se
responde improvisando en un notebook no es verificable por un tercero: no se sabe
con que lectura, que normalizacion ni que denominador se respondio. Esta reutiliza
las del arnes -misma verificacion de huella, misma `normalizar`, mismo `row_id`
sobre el archivo completo antes de muestrear-, de modo que la cifra que imprime es
la misma que imprimiria cualquiera.

DOS DENOMINADORES, Y LA DIFERENCIA IMPORTA. P9 afirma algo del **fichero
publicado**, de modo que su denominador es el archivo completo. Lo que decide si
una instancia sobre esos registros seria **evaluable** es otra cosa: la muestra
estratificada de 50.001 con la que corre el experimento. Se informan los dos, y no
se confunden: un conflicto real en el archivo que no aparezca en la muestra
sostiene P9 y no sostiene una instancia.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import pandas as pd
import yaml

from dcgov.injection.preparacion import normalizar
from dcgov.seeds import derive_seed

sys.path.insert(0, str(Path(__file__).resolve().parent))

from prepare import SHA256_SAV, sha256  # noqa: E402

COTA_RUAF = 20
"""El valor que el RUAF-ND declara que no admite: «menor a 20».

Variable 29 del manual de usuario del modulo de nacimientos. El localizador es el
numero de variable, impreso en el documento, y no la pagina."""

FALTANTE = "99"
"""`99` = sin informacion en el DDI. No es una paridad de 99 hijos.

Contarlo entre los que superan la cota seria el defecto que esta orden existe para
no cometer: convertiria el codigo de faltante en la prueba del conflicto."""


def excede(serie: pd.Series) -> pd.Series:
    """Las filas cuya paridad declarada supera la cota del RUAF-ND.

    Se compara en numero y no en texto -el `.sav` trae los codigos como cadena y
    `"9" > "20"` es verdadero en orden lexicografico-, y lo que no es un entero
    queda fuera en vez de contarse: una paridad ilegible no es una paridad de 20.
    """
    numerico = pd.to_numeric(serie.where(serie != FALTANTE), errors="coerce")
    return numerico.notna() & (numerico >= COTA_RUAF)


def informar(etiqueta: str, serie: pd.Series) -> int:
    marcadas = excede(serie)
    n = int(marcadas.sum())
    print(f"\n{etiqueta}: {len(serie):,} filas")
    print(f"  con n_hijosv >= {COTA_RUAF}: {n:,}  ({n / len(serie):.4%})")
    if n:
        reparto = serie[marcadas].value_counts().sort_index()
        print("  reparto:", ", ".join(f"{v}={c:,}" for v, c in reparto.items()))
    faltantes = int((serie == FALTANTE).sum())
    ilegibles = int(pd.to_numeric(serie.where(serie != FALTANTE), errors="coerce").isna().sum()) - faltantes
    print(
        f"  excluidos del conteo: {faltantes:,} con el codigo {FALTANTE}"
        f" (sin informacion), {max(ilegibles, 0):,} ilegibles"
    )
    return n


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="experiments/eevv_2023/config.yaml")
    args = ap.parse_args(argv)
    prep = yaml.safe_load(Path(args.config).read_text(encoding="utf-8"))["preparacion"]

    raw = Path(prep["raw"])
    if not raw.exists():
        print(f"Falta {raw}. Ver data/README.md", file=sys.stderr)
        return 1
    if sha256(raw) != SHA256_SAV:
        print(
            f"{raw} no coincide con el SHA-256 publicado. P9 no se responde sobre otro\n"
            "fichero: la prediccion es sobre el publicado en 2023 y nada mas.",
            file=sys.stderr,
        )
        return 1

    import pyreadstat

    crudo, _ = pyreadstat.read_sav(str(raw))
    frame = normalizar(crudo)
    if "n_hijosv" not in frame.columns:
        print("el .sav no trae n_hijosv", file=sys.stderr)
        return 1
    frame.insert(0, "row_id", range(len(frame)))
    frame.index = frame["row_id"].to_numpy()

    print("P9 · «El fichero publicado de 2023 contiene registros con n_hijosv >= 20,")
    print("      que el sistema de captura declara que no admite.»")
    print(f"\nDDI (versionado): declara las categorias 1-22 y el {FALTANTE}.")
    print("RUAF-ND var. 29: «Debe ser mayor o igual 1 y menor a 20».")

    en_archivo = informar("archivo completo (el denominador de P9)", frame["n_hijosv"])

    muestra = prep.get("muestra")
    if muestra:
        fraccion = int(muestra["n"]) / len(frame)
        semilla = derive_seed("muestreo_estratificado")
        sub = pd.concat(
            g.sample(frac=fraccion, random_state=semilla)
            for _, g in frame.groupby(muestra["estratos"], dropna=False, sort=True)
        ).sort_index()
        en_muestra = informar("muestra del experimento (decide si seria evaluable)", sub["n_hijosv"])
    else:
        en_muestra = en_archivo

    print("\n" + "=" * 70)
    if en_archivo:
        print("P9 CONFIRMADA. El fichero publicado contiene paridades que el sistema de")
        print("captura declara inadmisibles, de modo que el conflicto entre los dos")
        print("documentos del productor alcanza al dato y no se queda en los documentos.")
        if en_muestra:
            print(f"\nLa muestra del experimento trae {en_muestra:,}: una instancia sobre esta")
            print("regla seria evaluable. Registrarla sigue el camino normal -propuesta,")
            print("censo, revision-, y su fuente es el RUAF-ND var. 29, no el DDI.")
        else:
            print("\nLa muestra del experimento no trae ninguno: la instancia quedaria sin")
            print("poblacion evaluable y no se registra. P9 se sostiene igual; es una")
            print("afirmacion sobre la fuente y no sobre la muestra.")
    else:
        print("P9 REFUTADA. El fichero no contiene ninguno, de modo que la lista de")
        print("categorias del DDI es declarada y no observada: mas ancha que el dato. El")
        print("conflicto se queda entre los documentos y no alcanza al dato, y la")
        print("instancia correspondiente no se registra.")
    print("=" * 70)
    print("\nAnote el resultado en docs/preregistro.md, bajo la Enmienda 3.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
