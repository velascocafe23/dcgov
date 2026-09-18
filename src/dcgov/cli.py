"""Interfaz de linea de comandos.

dcgov info     [--registro dcgov.taxonomies.eevv_nacimientos_2023]
dcgov inject   --config experiments/eevv_2023/config.yaml
dcgov evaluate --ledger data/processed/ledger.csv --detections runs/dqx.csv --tool DQX --n-rows N
"""

from __future__ import annotations

import argparse
import importlib
import sys
from pathlib import Path

import pandas as pd
import yaml

from . import __version__
from .evaluation.metrics import evaluate
from .injection.injector import inject, registered
from .injection.ledger import Ledger
from .injection.preparacion import cargar_contexto
from .seeds import GLOBAL_SEED
from .taxonomy import VERSION_MARCO, Registro


def cargar_registro(ruta_modulo: str) -> Registro:
    """Importa un registro por ruta de modulo. Explicito: no hay registro por defecto."""
    registro = getattr(importlib.import_module(ruta_modulo), "REGISTRO", None)
    if not isinstance(registro, Registro):
        raise ValueError(f"{ruta_modulo} no expone un REGISTRO")
    return registro


def campos_por_instancia(registro: Registro) -> dict[str, tuple]:
    return {i.id: tuple(i.campos) for i in registro.instancias}


def _cmd_info(args: argparse.Namespace) -> int:
    print(f"dcgov {__version__}")
    print(f"semilla global: {GLOBAL_SEED}")
    print(f"marco de taxonomia: {VERSION_MARCO}")
    print(f"estrategias registradas ({len(registered())}):")
    for sid in registered():
        print(f"  {sid}")
    if args.registro:
        reg = cargar_registro(args.registro)
        print(f"registro: {reg.dominio} {reg.version} ({len(reg.instancias)} instancias)")
        for inst in reg.instancias:
            marca = "fuente" if inst.fundamentado else "PENDIENTE"
            print(f"  [{marca:>9}] {inst.id}")
    return 0


def _leer(ruta: str | Path) -> pd.DataFrame:
    ruta = Path(ruta)
    frame = pd.read_parquet(ruta) if ruta.suffix == ".parquet" else pd.read_csv(ruta, dtype=str)
    if "row_id" in frame.columns:
        frame = frame.set_index("row_id", drop=False)
        frame.index.name = None
    return frame


def _como_texto(frame: pd.DataFrame) -> pd.DataFrame:
    """Una sola representacion por celda, sin convertir los nulos en texto.

    `astype(str)` escribia None como "None": el nulo inyectado por E11 dejaba
    de ser nulo en el archivo y ninguna herramienta podia verlo.
    """
    salida = frame.copy()
    for col in salida.columns:
        salida[col] = pd.Series(
            [None if v is None or (isinstance(v, float) and pd.isna(v)) else str(v) for v in salida[col]],
            index=salida.index, dtype=object,
        )
    return salida


def _cmd_inject(args: argparse.Namespace) -> int:
    config = yaml.safe_load(Path(args.config).read_text(encoding="utf-8"))
    frame = _leer(config["input"])
    registro = cargar_registro(config["registro"]) if config.get("registro") else None

    traps: list = []
    if config.get("traps_ledger"):
        traps = [e for e in Ledger.load(config["traps_ledger"]).entries if e.is_trap]
    protegidas: set = set()
    if config.get("nativas"):
        nativas = pd.read_csv(config["nativas"], dtype=str)
        protegidas = {type(frame.index[0])(r) for r in nativas["row_id"]} if len(frame) else set()

    ctx = cargar_contexto(config.get("preparacion", {}).get("divipola"))
    corrupted, ledger = inject(
        frame,
        plan=[b for b in config["plan"] if not b.get("excluir")],
        traps=traps,
        run_label=config.get("run_label", "default"),
        registro=registro,
        ctx=ctx,
        protegidas=protegidas,
    )

    out_data = Path(config["output_data"])
    out_data.parent.mkdir(parents=True, exist_ok=True)
    _como_texto(corrupted).to_parquet(out_data, index=False)
    ledger.save(config["output_ledger"])

    print(f"corpus corrupto -> {out_data}")
    print(f"ledger          -> {config['output_ledger']}  ({len(ledger)} anotaciones)")
    print(f"checksum        -> {ledger.checksum()}")
    for b in ledger.metadata["bloques"]:
        falta = "" if b["aplicadas"] >= b["solicitadas"] else "  << INCOMPLETO"
        inst = b["instance"] or "-"
        print(f"  {b['strategy']:<42} {inst:<30} {b['aplicadas']:>5}/{b['solicitadas']}{falta}")
    return 0


def _cmd_evaluate(args: argparse.Namespace) -> int:
    ledger = Ledger.load(args.ledger)
    detections = pd.read_csv(args.detections, dtype=str)
    pairs = list(zip(detections["row_id"], detections["column"]))
    excluidas = pd.read_csv(args.nativas, dtype=str)["row_id"] if args.nativas else None
    campos = campos_por_instancia(cargar_registro(args.registro)) if args.registro else None
    result = evaluate(ledger, pairs, tool=args.tool, n_rows=args.n_rows, excluidas=excluidas, campos=campos)
    print(result.summary())
    print()
    print(result.per_type.to_string(index=False))
    return 0


def _cmd_validar_contrato(args: argparse.Namespace) -> int:
    from .contrato import cargar, validar

    errores = validar(cargar(args.contrato), args.ddi)
    for e in errores:
        print(f"  {e}")
    print(f"{args.contrato}: {'valido' if not errores else f'{len(errores)} defectos'}")
    return 0 if not errores else 1


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="dcgov", description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)

    p_info = sub.add_parser("info", help="estado del paquete y, opcionalmente, de un registro")
    p_info.add_argument("--registro", default=None)
    p_info.set_defaults(func=_cmd_info)

    p_inject = sub.add_parser("inject", help="inyectar errores segun un plan YAML")
    p_inject.add_argument("--config", required=True)
    p_inject.set_defaults(func=_cmd_inject)

    p_eval = sub.add_parser("evaluate", help="evaluar detecciones contra el ledger")
    p_eval.add_argument("--ledger", required=True)
    p_eval.add_argument("--detections", required=True)
    p_eval.add_argument("--tool", required=True)
    p_eval.add_argument("--n-rows", dest="n_rows", type=int, required=True)
    p_eval.add_argument("--nativas", default=None, help="CSV con row_id de violaciones nativas a excluir")
    p_eval.add_argument("--registro", default=None, help="registro: acierto por fila en sus campos")
    p_eval.set_defaults(func=_cmd_evaluate)

    p_val = sub.add_parser("validar-contrato", help="validar un contrato contra ODCS v3.1.0 y el perfil")
    p_val.add_argument("contrato")
    p_val.add_argument("--ddi", default=None, help="documento fuente para verificar localizadores y huella")
    p_val.set_defaults(func=_cmd_validar_contrato)

    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
