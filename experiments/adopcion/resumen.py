#!/usr/bin/env python3
"""La tabla del estudio de adopcion, desde los resumenes de cada fuente.

    .venv/bin/python experiments/adopcion/resumen.py

Escribe `docs/resultados/adopcion/README.md` con una fila por fuente: lo que el
proceso produjo sobre cada una sin intervencion. Las cifras salen de
`resumen.json`; nada se escribe a mano.
"""

from __future__ import annotations

import json
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
CARPETA = RAIZ / "docs" / "resultados" / "adopcion"


def main() -> int:
    filas = []
    for r in sorted(CARPETA.glob("*/resumen.json")):
        filas.append(json.loads(r.read_text(encoding="utf8")))
    if not filas:
        print("sin resumenes en", CARPETA)
        return 1
    lineas = [
        "# Estudio de adopción · el proceso sobre fuentes ajenas",
        "",
        "Cada fila es una fuente pública que no es EEVV, con lo que cualquiera tiene a mano: un",
        "fichero y su diccionario de datos. La superficie de autoría corrió sobre ella sin",
        "intervención (el modelo propone, la compuerta de forma descarta, el censo contra la muestra",
        "devuelve, la revisión acepta lo que el censo avala). Lo que se mide no es cuántos fallos",
        "detecta, que exige una taxonomía y un corpus corrompido por fuente, sino si el proceso corre",
        "y qué produce. Cada carpeta lleva el documento con sus localizadores, la entrada exacta del",
        "modelo con su huella, las respuestas crudas, el acta, la cola de revisión, el contrato y los",
        "reproches del validador. Los datos no se versionan; `meta.json` dice de dónde salieron, con",
        "qué licencia y con qué huella.",
        "",
        "| Fuente | Sector | Licencia | Filas | Columnas | Documentadas | Propuestas | Descartadas "
        "| Devueltas | Aceptadas | Entre campos | Columnas gobernadas | Contrato válido |",
        "|---|---|---|---|---|---|---|---|---|---|---|---|---|",
    ]
    for f in filas:
        lineas.append(
            f"| {f['titulo']} | {f.get('sector', '')} | {f['licencia']} | {f['filas']:,} | {f['columnas']} | "
            f"{f.get('campos_documentados', '')} | {f['propuestas']} | {f['descartadas_por_forma']} | "
            f"{f['devueltas_por_el_censo']} | {f['aceptadas']} | {f['aceptadas_entre_campos']} | "
            f"{f['columnas_gobernadas']} | {'sí' if f['contrato_valida'] else 'no'} |".replace(",", ".")
        )
    lineas += ["", "Motivos de descarte por fuente:", ""]
    for f in filas:
        motivos = (
            ", ".join(
                f"{k} ({v})"
                for k, v in sorted(f.get("motivos_de_descarte", {}).items(), key=lambda kv: -kv[1])
            )
            or "ninguno"
        )
        lineas.append(
            f"- **{f['titulo']}**: {motivos}. Modelo `{f['modelo']}`, censo en "
            f"{f.get('motor', 'spark local')}, {f['segundos_modelo']} s, "
            f"huella de entrada `{f['huella_entrada'][:12]}…`."
        )
    (CARPETA / "README.md").write_text("\n".join(lineas) + "\n", encoding="utf8")
    print(f"{len(filas)} fuentes -> {CARPETA / 'README.md'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
