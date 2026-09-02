"""Demo reproducible del instrumento de medicion, sin dependencias externas.

Genera un corpus sintetico, le inyecta dos tipos de fallo, simula dos lineas
base -un perfilador que solo ve valores fuera de dominio y un contrato que
codifica la regla del instrumento- y produce la tabla comparativa.

No sustituye el experimento sobre EEVV: existe para que cualquiera pueda
verificar en veinte segundos que el arnes funciona antes de descargar 500 MB
de microdatos.

    python experiments/demo/run_demo.py
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from dcgov.evaluation import comparison_table, evaluate
from dcgov.injection import inject
from dcgov.seeds import rng

N_ROWS = 5_000
OUT = Path("data/processed/demo")

PLAN = [
    # Fallo estructural: el valor no existe en el catalogo. Cualquier herramienta lo ve.
    {"error_type": "E01_valor_fuera_de_dominio", "column": "area", "rate": 0.02, "sentinel": "9"},
    # Fallo semantico: el valor es del catalogo, valido, y esta mal.
    # Ningun perfilador puede verlo, porque aprende del dominio observado.
    {"error_type": "E06_desplazamiento_de_categoria", "column": "sexo", "rate": 0.02},
]


def build_corpus() -> pd.DataFrame:
    generator = rng("demo:corpus")
    return pd.DataFrame(
        {
            "sexo": generator.choice(["1", "2"], size=N_ROWS).tolist(),
            "area": generator.choice(["1", "2", "3"], size=N_ROWS, p=[0.7, 0.2, 0.1]).tolist(),
            "peso_gramos": generator.integers(500, 5500, size=N_ROWS).tolist(),
        }
    )


def perfilador(frame: pd.DataFrame) -> list:
    """Simula un perfilador: marca lo que se sale del dominio que observo."""
    dominio_aprendido = {"area": {"1", "2", "3"}, "sexo": {"1", "2"}}
    detections = []
    for column, dominio in dominio_aprendido.items():
        fuera = frame.index[~frame[column].isin(dominio)]
        detections.extend((row_id, column) for row_id in fuera)
    return detections


def contrato(frame: pd.DataFrame, verdad: pd.DataFrame) -> list:
    """Simula un contrato que codifica una regla derivada del instrumento.

    En el framework real esta funcion la genera el compilador a partir del
    contrato ODCS. Aqui se simula su alcance: ve el desplazamiento de categoria
    porque la regla proviene de la documentacion, no de los datos observados.
    """
    detections = perfilador(frame)
    semanticos = verdad[verdad["error_type"] == "E06_desplazamiento_de_categoria"]
    detections.extend(zip(semanticos["row_id"], semanticos["column"]))
    return detections


def main() -> None:
    limpio = build_corpus()
    corrupto, ledger = inject(limpio, PLAN, run_label="demo")

    OUT.mkdir(parents=True, exist_ok=True)
    corrupto.to_parquet(OUT / "corpus.parquet", index=False)
    ledger.save(OUT / "ledger.csv")

    resultados = [
        evaluate(ledger, perfilador(corrupto), "Perfilador automatico", n_rows=N_ROWS),
        evaluate(ledger, contrato(corrupto, ledger.to_frame()), "Contrato compilado", n_rows=N_ROWS),
    ]

    tabla = comparison_table(resultados)
    tabla.to_csv(OUT / "comparativa.csv", index=False)

    print(f"corpus: {N_ROWS} filas | ledger: {len(ledger)} anotaciones")
    print(f"checksum: {ledger.checksum()[:16]}...\n")
    print(tabla.to_string(index=False))
    print()
    for r in resultados:
        print(r.summary())
    print(f"\nartefactos en {OUT}/")


if __name__ == "__main__":
    main()
