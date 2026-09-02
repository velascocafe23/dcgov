"""Interfaz de linea de comandos.

dcgov inject   --config experiments/spike_dane/config.yaml
dcgov evaluate --ledger data/interim/ledger.csv --detections runs/dqx.csv --tool DQX
dcgov info
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import pandas as pd
import yaml

from . import __version__
from .evaluation.metrics import evaluate
from .injection.injector import inject, registered
from .injection.ledger import Ledger
from .seeds import GLOBAL_SEED
from .taxonomy import TAXONOMY, TAXONOMY_VERSION


def _cmd_info(_: argparse.Namespace) -> int:
    print(f"dcgov {__version__}")
    print(f"semilla global: {GLOBAL_SEED}")
    print(f"taxonomia: {TAXONOMY_VERSION} ({len(TAXONOMY)} tipos)")
    print(f"estrategias registradas: {len(registered())}/{len(TAXONOMY)}")
    for error_id in sorted(TAXONOMY):
        marca = "si" if error_id in registered() else "--"
        print(f"  [{marca}] {error_id}")
    return 0


def _cmd_inject(args: argparse.Namespace) -> int:
    config = yaml.safe_load(Path(args.config).read_text(encoding="utf-8"))
    source = Path(config["input"])
    frame = pd.read_parquet(source) if source.suffix == ".parquet" else pd.read_csv(source)

    corrupted, ledger = inject(
        frame,
        plan=config["plan"],
        traps=config.get("traps"),
        run_label=config.get("run_label", "default"),
    )

    out_data = Path(config["output_data"])
    out_data.parent.mkdir(parents=True, exist_ok=True)
    corrupted.to_parquet(out_data, index=False)
    ledger.save(config["output_ledger"])

    print(f"corpus corrupto -> {out_data}")
    print(f"ledger          -> {config['output_ledger']}  ({len(ledger)} anotaciones)")
    print(f"checksum        -> {ledger.checksum()}")
    return 0


def _cmd_evaluate(args: argparse.Namespace) -> int:
    ledger = Ledger.load(args.ledger)
    detections = pd.read_csv(args.detections)
    pairs = list(zip(detections["row_id"], detections["column"]))
    result = evaluate(ledger, pairs, tool=args.tool, n_rows=args.n_rows)
    print(result.summary())
    print()
    print(result.per_type.to_string(index=False))
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="dcgov", description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("info", help="estado del paquete y la taxonomia").set_defaults(func=_cmd_info)

    p_inject = sub.add_parser("inject", help="inyectar errores segun un plan YAML")
    p_inject.add_argument("--config", required=True)
    p_inject.set_defaults(func=_cmd_inject)

    p_eval = sub.add_parser("evaluate", help="evaluar detecciones contra el ledger")
    p_eval.add_argument("--ledger", required=True)
    p_eval.add_argument("--detections", required=True)
    p_eval.add_argument("--tool", required=True)
    p_eval.add_argument("--n-rows", dest="n_rows", type=int, required=True)
    p_eval.set_defaults(func=_cmd_evaluate)

    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
