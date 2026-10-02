"""La compuerta de forma frente al banco adversario, con veredicto.

    python experiments/demo/run_compuerta.py [--salida docs/resultados/compuerta]

El banco vive en `dcgov.autoria.banco`, de modo que la suite de pruebas lo
comprueba en cada corrida de CI; este guion lo ejecuta y versiona su resultado
para las figuras del informe.

No es una demostracion: cada caso declara el motivo por el que debe ser
rechazado, y la corrida falla con codigo distinto de cero si alguno no lo
produce.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from dcgov.autoria.banco import evaluar


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--salida", default="docs/resultados/compuerta")
    args = p.parse_args()
    salida = Path(args.salida)
    salida.mkdir(parents=True, exist_ok=True)

    tabla = evaluar()
    admisibles = tabla[tabla.esperado == "acepta"]
    adversarias = tabla[tabla.esperado == "rechaza"]
    resumen = {
        "casos": len(tabla),
        "admisibles": len(admisibles),
        "adversarias": len(adversarias),
        "admisibles_aceptadas": int((admisibles.obtenido == "acepta").sum()),
        "adversarias_rechazadas": int((adversarias.obtenido == "rechaza").sum()),
        "motivo_exacto": int(adversarias.correcto.sum()),
        "familias": sorted(adversarias.familia.unique().tolist()),
        "todos_correctos": bool(tabla.correcto.all()),
    }

    print(tabla[["caso", "familia", "esperado", "obtenido", "correcto"]].to_string(index=False))
    print()
    for clave, valor in resumen.items():
        print(f"  {clave:24} {valor}")

    tabla.to_csv(salida / "banco_adversario.csv", index=False)
    (salida / "resumen.json").write_text(json.dumps(resumen, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\n-> {salida}")
    if not resumen["todos_correctos"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
