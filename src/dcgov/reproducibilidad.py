"""Manifiesto de reproduccion: que debe salir igual, y que no puede salir igual.

Un repositorio con pruebas en verde no es un resultado reproducible. Lo que un
tercero necesita es poder correr el experimento y **saber si lo que le salio es
lo mismo**, y eso exige dos cosas que no suelen escribirse:

1. las entradas con su suma, para distinguir «la herramienta cambio» de «baje
   otro fichero»;
2. **que cifras tienen que coincidir exactamente y cuales no pueden.**

La segunda es la que falta en casi todo paquete de replicacion. En este
experimento, L1 y L3 derivan de entradas versionadas por un camino
determinista: si a un tercero le sale otro numero, hay un defecto. L2, L4 y L5
pasan por un modelo de lenguaje, que no da la misma salida dos veces ni con
temperatura cero. Exigirles coincidencia exacta seria declarar irreproducible
lo que funciona; no exigirles nada seria declarar reproducible cualquier cosa.
El manifiesto las separa y les pide a cada una lo que se les puede pedir.

    python -m dcgov.reproducibilidad manifiesto     # escribe el manifiesto
    python -m dcgov.reproducibilidad verificar      # lo compara con lo que hay
    python -m dcgov.reproducibilidad entorno        # el entorno, para el acta
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import platform
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path

MANIFIESTO = Path("docs/resultados/manifiesto.json")

ENTRADAS = {
    "docs/fuentes/COL-DANE-EEVV-2023.xml": "la documentacion instrumental de la fuente (DDI)",
    "contratos/eevv_2023/ejemplo_lenguaje.odcs.yaml": "el contrato con procedencia documental",
    "experiments/eevv_2023/config.yaml": "el plan de inyeccion que construye la verdad-terreno",
    "docs/preregistro.md": "lo que se fijo antes de medir",
}
"""Lo que hay que tener identico antes de comparar un resultado. No incluye el
`.sav`: no se versiona, y su suma se verifica en `make prepare-eevv`."""

SHA256_FUENTE = "e6db2a924c88d5b5a01f94714cabb0089eb9ac8e7aa7339e50ab5c154ff9da39"
"""`BD-EEVV-Nacimientos-2023.sav`, catalogo 843 del DANE. La misma constante que
comprueba `experiments/eevv_2023/prepare.py`, repetida aqui a proposito: el
manifiesto tiene que poder leerse solo."""

DETERMINISTA = {"L1": True, "L2": False, "L3": True, "L4": False, "L5": False}
"""Que linea puede exigir coincidencia exacta.

L1 sale del perfilador sobre un corpus congelado y L3 de los metadatos del DDI:
dos entradas versionadas y ningun azar en el camino. L2, L4 y L5 piden reglas a
un modelo de lenguaje; la version del modelo cambia bajo el mismo nombre y la
decodificacion no es determinista ni a temperatura cero.
"""

TOLERANCIA = 0.05
"""Cuanto puede moverse una cifra que pasa por un modelo y seguir siendo la
misma conclusion. Es una tolerancia declarada, no medida: con una sola corrida
de L2 no hay varianza estimada. Queda escrita para que el tercero sepa contra
que se le esta comparando, y para que la segunda corrida la pueda corregir."""

CIFRAS = ("recall", "precision", "fp_filas_limpias", "fp_trampas", "instancias_cubiertas")

_RENOMBRE = {
    "Recall": "recall",
    "Precision": "precision",
    "FP (filas limpias)": "fp_filas_limpias",
    "FP sobre trampas": "fp_trampas",
    "Detecciones": "detecciones",
}


def huella(ruta: str | Path) -> str:
    h = hashlib.sha256()
    with open(ruta, "rb") as f:
        for trozo in iter(lambda: f.read(1 << 20), b""):
            h.update(trozo)
    return h.hexdigest()


def _version(paquete: str) -> str:
    try:
        from importlib.metadata import version

        return version(paquete)
    except Exception:  # noqa: BLE001
        return "ausente"


def entorno() -> dict:
    """El entorno en que se corrio, al nivel que explica una diferencia."""
    try:
        commit = subprocess.run(
            ["git", "rev-parse", "HEAD"], capture_output=True, text=True, check=True
        ).stdout.strip()
        sucio = bool(
            subprocess.run(
                ["git", "status", "--porcelain"], capture_output=True, text=True, check=True
            ).stdout.strip()
        )
    except Exception:  # noqa: BLE001
        commit, sucio = "sin git", False
    return {
        "python": sys.version.split()[0],
        "plataforma": platform.platform(),
        "commit": commit,
        "arbol_sucio": sucio,
        "paquetes": {
            p: _version(p) for p in ("pandas", "numpy", "pyarrow", "PyYAML", "jsonschema", "pyreadstat")
        },
    }


def cifras_de_corrida(directorio: str | Path) -> dict:
    """Las cifras que el informe cita, leidas de donde el experimento las dejo."""
    ruta = Path(directorio)
    notas = json.loads((ruta / "notas.json").read_text()) if (ruta / "notas.json").exists() else {}
    salida = {
        "ledger_checksum": notas.get("ledger_checksum", ""),
        "n_filas": notas.get("n_filas"),
        "lineas": {},
    }
    with open(ruta / "comparativa.csv", newline="") as f:
        for fila in csv.DictReader(f):
            linea = fila["Herramienta"]
            cubiertas, totales = (fila.get("Tipos cubiertos") or "0/0").split("/")
            salida["lineas"][linea] = {
                **{destino: float(fila[origen]) for origen, destino in _RENOMBRE.items() if origen in fila},
                "instancias_cubiertas": int(cubiertas),
                "instancias_totales": int(totales),
                "determinista": DETERMINISTA.get(linea, False),
            }
    return salida


def construir(raiz: str | Path = ".", corrida: str = "docs/resultados/sesion4") -> dict:
    """El manifiesto completo: entradas, cifras y entorno."""
    base = Path(raiz)
    return {
        "version_manifiesto": 1,
        "corrida": corrida,
        "tolerancia_lineas_con_modelo": TOLERANCIA,
        "fuente_primaria": {
            "catalogo": "https://microdatos.dane.gov.co/index.php/catalog/843",
            "fichero": "BD-EEVV-Nacimientos-2023.sav",
            "sha256": SHA256_FUENTE,
        },
        "entradas": {
            ruta: {"sha256": huella(base / ruta), "que_es": descripcion}
            for ruta, descripcion in ENTRADAS.items()
            if (base / ruta).exists()
        },
        "resultados": cifras_de_corrida(base / corrida),
        "entorno_de_referencia": entorno(),
    }


@dataclass
class Informe:
    """Lo que salio de comparar. Se lee de arriba a abajo y termina en un veredicto."""

    iguales: list[str] = field(default_factory=list)
    dentro_de_tolerancia: list[str] = field(default_factory=list)
    discrepancias: list[str] = field(default_factory=list)
    ausentes: list[str] = field(default_factory=list)

    @property
    def reproducido(self) -> bool:
        return not self.discrepancias and not self.ausentes

    def __str__(self) -> str:
        lineas = [
            f"{len(self.iguales)} coinciden exactamente",
            f"{len(self.dentro_de_tolerancia)} dentro de la tolerancia declarada",
        ]
        for titulo, items in (("falta", self.ausentes), ("no coincide", self.discrepancias)):
            for item in items:
                lineas.append(f"  [{titulo}] {item}")
        lineas.append("REPRODUCIDO" if self.reproducido else "NO REPRODUCIDO")
        return "\n".join(lineas)


def verificar(manifiesto: dict, raiz: str | Path = ".") -> Informe:
    """Compara el manifiesto con lo que hay en el arbol ahora.

    Las entradas se comparan por suma, exacta siempre: una entrada distinta
    invalida la comparacion de cualquier cifra que se haga despues, y por eso se
    informa antes. Las cifras se comparan segun `determinista`.
    """
    base, informe = Path(raiz), Informe()
    for ruta, esperado in manifiesto.get("entradas", {}).items():
        if not (base / ruta).exists():
            informe.ausentes.append(f"{ruta}: {esperado['que_es']}")
        elif huella(base / ruta) != esperado["sha256"]:
            informe.discrepancias.append(
                f"{ruta}: la entrada cambio ({esperado['que_es']}); "
                f"esperado {esperado['sha256'][:12]}, hay {huella(base / ruta)[:12]}"
            )
        else:
            informe.iguales.append(ruta)

    corrida = base / manifiesto.get("corrida", "")
    if not (corrida / "comparativa.csv").exists():
        informe.ausentes.append(f"{corrida}/comparativa.csv: la corrida que el manifiesto describe")
        return informe

    tolerancia = manifiesto.get("tolerancia_lineas_con_modelo", TOLERANCIA)
    esperados = manifiesto["resultados"]
    obtenidos = cifras_de_corrida(corrida)
    if esperados.get("ledger_checksum") != obtenidos.get("ledger_checksum"):
        informe.discrepancias.append(
            "ledger_checksum: la verdad-terreno no es la misma, de modo que ninguna "
            f"cifra de abajo es comparable (esperado {str(esperados.get('ledger_checksum'))[:12]}, "
            f"hay {str(obtenidos.get('ledger_checksum'))[:12]})"
        )
    for linea, cifras in esperados.get("lineas", {}).items():
        if linea not in obtenidos["lineas"]:
            informe.ausentes.append(f"{linea}: el manifiesto la trae y la corrida no")
            continue
        for cifra in CIFRAS:
            if cifra not in cifras:
                continue
            esperado, obtenido = cifras[cifra], obtenidos["lineas"][linea].get(cifra)
            etiqueta = f"{linea}.{cifra}: esperado {esperado}, obtenido {obtenido}"
            if obtenido == esperado:
                informe.iguales.append(f"{linea}.{cifra}")
            elif cifras.get("determinista", False):
                informe.discrepancias.append(
                    f"{etiqueta} — {linea} es determinista: una diferencia aqui es un defecto, no azar"
                )
            elif obtenido is None or abs(obtenido - esperado) > tolerancia:
                informe.discrepancias.append(f"{etiqueta} — fuera de la tolerancia declarada de {tolerancia}")
            else:
                informe.dentro_de_tolerancia.append(etiqueta)
    return informe


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="dcgov.reproducibilidad", description=__doc__)
    sub = parser.add_subparsers(dest="orden", required=True)
    for nombre in ("manifiesto", "verificar", "entorno"):
        p = sub.add_parser(nombre)
        if nombre != "entorno":
            p.add_argument("--fichero", default=str(MANIFIESTO))
            p.add_argument("--raiz", default=".")
        if nombre == "manifiesto":
            p.add_argument("--corrida", default="docs/resultados/sesion4")
    args = parser.parse_args(argv)

    if args.orden == "entorno":
        print(json.dumps(entorno(), indent=2, ensure_ascii=False))
        return 0
    if args.orden == "manifiesto":
        datos = construir(args.raiz, args.corrida)
        destino = Path(args.fichero)
        destino.parent.mkdir(parents=True, exist_ok=True)
        destino.write_text(json.dumps(datos, indent=2, ensure_ascii=False) + "\n")
        print(f"{destino}: {len(datos['entradas'])} entradas, {len(datos['resultados']['lineas'])} lineas")
        return 0

    fichero = Path(args.fichero)
    if not fichero.exists():
        print(f"falta {fichero}: correr `make manifiesto` en el arbol de referencia", file=sys.stderr)
        return 2
    informe = verificar(json.loads(fichero.read_text()), args.raiz)
    print(informe)
    return 0 if informe.reproducido else 1


if __name__ == "__main__":
    raise SystemExit(main())
