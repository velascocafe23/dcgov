"""Corrida autocontenida del bloque de control, sin descargar microdatos.

    python experiments/control/run_bloque_control.py [--n 50000] [--cupo 300]

Construye el corpus de `dcgov.corpus` con el esquema y las categorias que
declara el DDI versionado de EEVV 2023, selecciona el bloque de control con el
registro real y el mismo criterio que la corrida oficial, le aplica el plan de
inyeccion de `experiments/eevv_2023/config.yaml` y audita el resultado. Reporta
cuantos casos de control hay, de que familias, y cuantos quedaron sin
proteccion, que debe ser cero. Devuelve 1 si alguno quedo sin proteccion.

QUE MIDE Y QUE NO. El mecanismo es el mismo que el de la corrida oficial, y por
eso esta corrida verifica que el bloque de control sobrevive al inyector y que
la auditoria lo reporta. Las POBLACIONES de la tabla no son estimaciones de
nada: salen de un corpus que muestrea cada variable uniformemente sobre sus
categorias declaradas, de modo que una familia puede salir aqui mucho mas
frecuente que en los nacimientos reales. La poblacion real de cada familia la
mide `experiments/eevv_2023/prepare.py` sobre el `.sav` y la reporta familia por
familia. Confundir las dos cosas seria inventar una cifra.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import yaml

from dcgov.corpus import FICHERO_EEVV_2023, eevv_conforme
from dcgov.injection import auditar, inject
from dcgov.injection.ledger import Ledger
from dcgov.injection.preparacion import (
    censo_de_instancias,
    cota_superior_sin_detecciones,
    seleccionar_trampas,
    verificar_campos,
)

RAIZ = Path(__file__).resolve().parents[2]
CONFIG = RAIZ / "experiments/eevv_2023/config.yaml"
OUT = RAIZ / "data/processed/control"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=50_000, help="filas del corpus sintetico")
    ap.add_argument("--cupo", type=int, default=None, help="cupo por familia; por defecto, el del config")
    ap.add_argument("--etiqueta", default="control:sintetico")
    args = ap.parse_args(argv)

    cfg = yaml.safe_load(CONFIG.read_text(encoding="utf-8"))
    from dcgov.cli import cargar_registro

    registro = cargar_registro(cfg["registro"])
    cupo = args.cupo if args.cupo is not None else int(cfg["preparacion"]["cupo_trampas"])

    limpio = eevv_conforme(args.n, args.etiqueta)
    defectos = verificar_campos(registro, limpio.columns)
    if defectos:
        print("El registro nombra campos que el DDI no declara:", *defectos, sep="\n  ")
        return 1

    censo = censo_de_instancias(limpio, registro)
    trampas, conteo = seleccionar_trampas(
        limpio, registro, cupo=cupo, run_label=args.etiqueta, excluir=censo.filas_nativas
    )

    # El bloque viaja por CSV, como en la corrida oficial: `prepare.py` lo
    # escribe y `dcgov inject` lo vuelve a leer. El viaje es parte de lo que se
    # verifica, porque es donde el identificador cambia de tipo.
    OUT.mkdir(parents=True, exist_ok=True)
    ruta = Ledger(trampas, {"run_label": args.etiqueta, "bloque": "C"}).save(OUT / "trampas.csv")
    recargadas = [e for e in Ledger.load(ruta).entries if e.is_trap]

    plan = [b for b in cfg["plan"] if not b.get("excluir")]
    corrupto, ledger = inject(
        limpio,
        plan=plan,
        traps=recargadas,
        run_label=args.etiqueta,
        registro=registro,
        protegidas=censo.filas_nativas,
    )
    ledger.save(OUT / "ledger.csv")

    auditoria = auditar(limpio, corrupto, ledger)
    total = len(recargadas)
    print(f"corpus: {len(limpio):,} filas x {limpio.shape[1]} columnas (esquema DDI {FICHERO_EEVV_2023})")
    print(f"plan: {len(plan)} bloques, {len(ledger.corruptions)} corrupciones anotadas")
    print(f"ledger: {ruta.name} y ledger.csv en {OUT}")
    print(f"checksum: {ledger.checksum()[:16]}...\n")

    print("Bloque de control por familia")
    print(conteo.to_string(index=False, formatters={"cota_95": "{:.2%}".format}))
    print(
        f"\ntotal: {total} casos en {len(conteo)} familias, cupo {cupo} por familia; "
        f"cota agregada al 95 % con 0 detecciones: {cota_superior_sin_detecciones(total):.3%}"
    )
    cortas = conteo.loc[~conteo["suficiente"], "caso"].tolist()
    if cortas:
        print(f"por debajo del cupo en este corpus: {cortas}")

    print(f"\nverificados: {auditoria.verificadas} de {auditoria.casos}")
    print(f"sin proteccion: {len(auditoria.sin_proteccion)}")
    print(f"sin verificar: {len(auditoria.no_verificadas)}")
    if not auditoria.intacto:
        for fila, motivo in sorted(auditoria.motivos.items()):
            print(f"  fila {fila}: {motivo}")
        if auditoria.sin_proteccion:
            print("\nEl bloque de control recibio corrupcion. El corpus no es valido para medir.")
        else:
            print(
                "\nLa auditoria no pudo inspeccionar parte del bloque de control. "
                "No se puede afirmar que el corpus sea valido para medir."
            )
        return 1
    print(
        f"El bloque de control quedo intacto: los {auditoria.casos} casos se inspeccionaron "
        "y ninguno recibio corrupcion."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
