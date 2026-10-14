"""Preparacion de EEVV Nacimientos 2023 para el arnes de inyeccion.

    python experiments/eevv_2023/prepare.py [--config experiments/eevv_2023/config.yaml]

Pasos, en este orden, y ninguno se salta:

1. Verifica el SHA-256 del .sav contra el publicado en data/README.md.
2. Lee con pyreadstat y normaliza: columnas en minuscula, codigos como texto.
3. Verifica que todo campo nombrado por el registro exista en el .sav.
4. Asigna row_id sobre el archivo completo, antes de muestrear, para que cada
   fila del corpus remita a una posicion del archivo oficial.
5. Muestrea si la configuracion lo pide.
6. Censa cada instancia: evaluables y violaciones nativas.
7. Selecciona el bloque de control excluyendo las filas con violaciones
   nativas, y reporta cuantos casos quedaron por familia y que puede sostener
   cada una. El criterio de seleccion esta declarado en `seleccionar_trampas` y
   el tamano, en ADR-008.

Salidas en data/interim/ y data/processed/ (no versionadas). El censo y el
conteo de trampas son los insumos de la seccion de diseno experimental.
"""

from __future__ import annotations

import argparse
import hashlib
import sys
from pathlib import Path

import pandas as pd
import yaml

from dcgov.cli import cargar_registro
from dcgov.injection.ledger import Ledger
from dcgov.injection.preparacion import (
    cargar_contexto,
    censo_de_instancias,
    cota_superior_sin_detecciones,
    normalizar,
    seleccionar_trampas,
    verificar_campos,
)
from dcgov.seeds import derive_seed

SHA256_SAV = "e6db2a924c88d5b5a01f94714cabb0089eb9ac8e7aa7339e50ab5c154ff9da39"


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for bloque in iter(lambda: f.read(1 << 20), b""):
            h.update(bloque)
    return h.hexdigest()


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="experiments/eevv_2023/config.yaml")
    args = ap.parse_args(argv)
    cfg = yaml.safe_load(Path(args.config).read_text(encoding="utf-8"))
    prep = cfg["preparacion"]

    raw = Path(prep["raw"])
    if not raw.exists():
        print(f"Falta {raw}. Ver data/README.md", file=sys.stderr)
        return 1
    # El SHA-256 publicado del archivo: el de nacimientos por omision; el segundo
    # caso lo declara en su propia configuracion (experiments/eevv_defunciones_2023).
    if sha256(raw) != prep.get("sha256", SHA256_SAV):
        print(f"{raw} no coincide con el SHA-256 publicado. No se prepara.", file=sys.stderr)
        return 1

    import pyreadstat

    crudo, _ = pyreadstat.read_sav(str(raw))
    frame = normalizar(crudo)
    print(f"crudo: {len(frame):,} filas x {frame.shape[1]} columnas")

    registro = cargar_registro(cfg["registro"])
    errores = verificar_campos(registro, frame.columns)
    if errores:
        print("El registro nombra campos que el .sav no tiene:", *errores, sep="\n  ", file=sys.stderr)
        return 1

    frame.insert(0, "row_id", range(len(frame)))
    frame.index = frame["row_id"].to_numpy()

    muestra = prep.get("muestra")
    if muestra:
        fraccion = int(muestra["n"]) / len(frame)
        semilla = derive_seed("muestreo_estratificado")
        frame = pd.concat(
            g.sample(frac=fraccion, random_state=semilla)
            for _, g in frame.groupby(muestra["estratos"], dropna=False, sort=True)
        ).sort_index()
        print(f"muestra estratificada por {muestra['estratos']}: {len(frame):,} filas")

    ctx = cargar_contexto(prep.get("divipola"))
    for inst in registro.instancias:
        for catalogo in inst.requiere_contexto:
            if catalogo not in ctx:
                print(f"sin catalogo {catalogo}: {inst.id} queda no evaluable y fuera del experimento")

    censo = censo_de_instancias(frame, registro, ctx, umbral_revision=float(prep["umbral_revision_nativa"]))
    trampas, conteo = seleccionar_trampas(
        frame,
        registro,
        cupo=int(prep["cupo_trampas"]),
        run_label=cfg["run_label"],
        excluir=censo.filas_nativas,
    )

    Path(cfg["input"]).parent.mkdir(parents=True, exist_ok=True)
    frame.to_parquet(cfg["input"], index=False)
    Path(cfg["nativas"]).parent.mkdir(parents=True, exist_ok=True)
    censo.nativas.to_csv(cfg["nativas"], index=False)
    censo.resumen.to_csv(prep["salida_censo"], index=False)
    conteo.to_csv(prep["salida_conteo_trampas"], index=False)
    Ledger(trampas, {"run_label": cfg["run_label"], "bloque": "C"}).save(cfg["traps_ledger"])

    print("\nCenso por instancia")
    print(censo.resumen.to_string(index=False))
    a_revisar = censo.resumen.loc[censo.resumen["revisar"], "instance"].tolist()
    if a_revisar:
        print(f"\nREVISAR: fundamentadas con tasa nativa > {prep['umbral_revision_nativa']:.1%}: {a_revisar}")
    print("\nBloque de control")
    print(conteo.to_string(index=False, formatters={"cota_95": "{:.2%}".format}))
    cupo = int(prep["cupo_trampas"])
    print(
        f"total: {int(conteo['seleccionadas'].sum())} casos en {len(conteo)} familias, "
        f"cupo {cupo} por familia; cota agregada al 95 % con 0 detecciones: "
        f"{cota_superior_sin_detecciones(int(conteo['seleccionadas'].sum())):.3%}"
    )
    cortas = conteo.loc[~conteo["suficiente"], "caso"].tolist()
    if cortas:
        # Una familia por debajo del cupo no invalida el bloque: cambia lo que su
        # tasa puede sostener. Se reporta aqui para que el documento no la cite
        # con el intervalo de las que si lo alcanzan.
        print(f"POR DEBAJO DEL CUPO (su tasa lleva intervalo mas ancho): {cortas}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
