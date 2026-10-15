"""El anexo de pruebas, desde pytest y no desde una lista escrita a mano.

    make anexo-pruebas        # corre la suite y escribe docs/resultados/pruebas/

Deja tres ficheros que el informe (ANEXO C) y el README leen:

- `resumen.json`: total de pruebas, superadas, omitidas con su motivo, fallidas,
  duracion, cobertura de lineas por modulo del paquete y el detalle por fichero
  de pruebas (nombre, familia, cuantas, cuantas omitidas, segundos).
- `pruebas.csv`: una fila por prueba (fichero, nombre, resultado, segundos).
- `junit.xml`: la salida cruda de pytest, por si alguien quiere otra lectura.

La familia de cada fichero es la misma con que el catalogo agrupa la figura de
pruebas (`pruebas_por_modulo` en catalogo.py): una sola lista, para que el
anexo y la figura no puedan decir cosas distintas.
"""

from __future__ import annotations

import csv
import json
import subprocess
import sys
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
SALIDA = RAIZ / "docs" / "resultados" / "pruebas"

sys.path.insert(0, str(RAIZ / "experiments" / "eevv_2023"))
from catalogo import FAMILIAS_DE_PRUEBAS  # noqa: E402


def correr() -> tuple[Path, Path]:
    SALIDA.mkdir(parents=True, exist_ok=True)
    junit = SALIDA / "junit.xml"
    cobertura = SALIDA / "cobertura.json"
    orden = [
        sys.executable,
        "-m",
        "pytest",
        "-q",
        "-p",
        "no:cacheprovider",
        "-rs",
        "--junitxml",
        str(junit),
        "--cov=dcgov",
        "--cov-report",
        f"json:{cobertura}",
        "--cov-report=",
    ]
    print(" ".join(orden))
    subprocess.run(orden, cwd=RAIZ, check=False)
    if not junit.exists():
        raise SystemExit("pytest no dejo junit.xml")
    return junit, cobertura


def leer(junit: Path, cobertura: Path) -> dict:
    raiz = ET.parse(junit).getroot()
    casos = list(raiz.iter("testcase"))
    filas = []
    por_fichero: dict[str, dict] = defaultdict(
        lambda: {"pruebas": 0, "omitidas": 0, "fallidas": 0, "segundos": 0.0}
    )
    motivos_omision: Counter[str] = Counter()
    for c in casos:
        fichero = Path(c.get("file") or c.get("classname", "").replace(".", "/") + ".py").stem
        if not fichero.startswith("test_"):
            # classname trae tests.test_x[.Clase]; el fichero es el tramo test_x. Un
            # fichero omitido en la recoleccion (pytest.importorskip a nivel de modulo)
            # llega con classname vacio y el modulo en name: «tests.test_dag_airflow».
            origen = f"{c.get('classname', '')}.{c.get('name', '')}"
            partes = [p for p in origen.split(".") if p.startswith("test_")]
            fichero = partes[0] if partes else fichero
        resultado = "superada"
        if c.find("failure") is not None or c.find("error") is not None:
            resultado = "fallida"
        elif c.find("skipped") is not None:
            resultado = "omitida"
            motivo = (c.find("skipped").get("message") or "").strip()
            if motivo == "collection skipped":
                # pytest.importorskip a nivel de modulo: el motivo real va en el
                # cuerpo del elemento («could not import 'airflow'»). En espanol y
                # diciendo donde si corre, que es lo que un lector del anexo pregunta.
                cuerpo = c.find("skipped").text or ""
                motivo = (
                    "el módulo airflow no está instalado en este entorno; el DAG se prueba con "
                    "Airflow real en un trabajo aparte de integración continua"
                    if "airflow" in cuerpo
                    else f"fichero omitido en la recolección: {cuerpo.strip()[:80]}"
                )
            motivos_omision[motivo[:160]] += 1
        segundos = float(c.get("time") or 0)
        filas.append(
            {
                "fichero": fichero,
                "prueba": c.get("name"),
                "resultado": resultado,
                "segundos": round(segundos, 3),
            }
        )
        f = por_fichero[fichero]
        f["pruebas"] += 1
        f["omitidas"] += resultado == "omitida"
        f["fallidas"] += resultado == "fallida"
        f["segundos"] += segundos

    ficheros = [
        {
            "fichero": nombre,
            "familia": FAMILIAS_DE_PRUEBAS.get(
                nombre, nombre.replace("test_", "").replace("_", " ").capitalize()
            ),
            **{k: (round(v, 1) if isinstance(v, float) else v) for k, v in datos.items()},
        }
        for nombre, datos in sorted(por_fichero.items())
    ]
    familias: dict[str, dict] = defaultdict(lambda: {"pruebas": 0, "omitidas": 0, "ficheros": 0})
    for f in ficheros:
        familias[f["familia"]]["pruebas"] += f["pruebas"]
        familias[f["familia"]]["omitidas"] += f["omitidas"]
        familias[f["familia"]]["ficheros"] += 1

    cob = {}
    if cobertura.exists():
        datos = json.loads(cobertura.read_text(encoding="utf8"))
        cob = {
            "lineas_cubiertas_pct": round(datos["totals"]["percent_covered"], 1),
            "lineas": datos["totals"]["num_statements"],
            "por_modulo": {
                Path(ruta).name: round(info["summary"]["percent_covered"], 1)
                for ruta, info in sorted(datos["files"].items())
            },
        }
    return {
        "total": len(filas),
        "superadas": sum(f["resultado"] == "superada" for f in filas),
        "omitidas": sum(f["resultado"] == "omitida" for f in filas),
        "fallidas": sum(f["resultado"] == "fallida" for f in filas),
        "segundos": round(sum(f["segundos"] for f in filas), 1),
        "motivos_de_omision": dict(motivos_omision.most_common()),
        "familias": {k: v for k, v in sorted(familias.items(), key=lambda kv: -kv[1]["pruebas"])},
        "ficheros": ficheros,
        "cobertura": cob,
        "filas": filas,
    }


def main() -> int:
    junit, cobertura = correr()
    resumen = leer(junit, cobertura)
    filas = resumen.pop("filas")
    with (SALIDA / "pruebas.csv").open("w", newline="", encoding="utf8") as f:
        w = csv.DictWriter(f, fieldnames=["fichero", "prueba", "resultado", "segundos"])
        w.writeheader()
        w.writerows(filas)
    (SALIDA / "resumen.json").write_text(
        json.dumps(resumen, ensure_ascii=False, indent=2) + "\n", encoding="utf8"
    )
    if cobertura.exists():
        cobertura.unlink()  # lo que vale esta en resumen.json; el json entero pesa y cambia con cada linea
    print(
        f"{resumen['total']} pruebas: {resumen['superadas']} superadas, {resumen['omitidas']} omitidas, "
        f"{resumen['fallidas']} fallidas, {resumen['segundos']} s; cobertura "
        f"{resumen['cobertura'].get('lineas_cubiertas_pct', '?')} % -> {SALIDA.relative_to(RAIZ)}"
    )
    return 1 if resumen["fallidas"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
