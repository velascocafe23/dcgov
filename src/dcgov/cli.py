"""Interfaz de linea de comandos.

dcgov info     [--registro dcgov.taxonomies.eevv_nacimientos_2023]
dcgov inject   --config experiments/eevv_2023/config.yaml
dcgov evaluate --ledger data/processed/ledger.csv --detections runs/dqx.csv --tool DQX --n-rows N

dcgov muestrear-invalidas --ledger ... --detections ... --tool L1 --salida ficha_L1.csv
dcgov precision-ajustada  --ficha ficha_L1.csv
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
from .injection.preparacion import cota_superior_sin_detecciones as _cota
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
            index=salida.index,
            dtype=object,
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

    control = ledger.metadata["bloque_control"]
    print(f"\nbloque de control: {control['casos']} casos en {len(control['familias'])} familias")
    for familia, n in control["familias"].items():
        print(f"  {familia:<42} {n:>5}   cota al 95 % con 0 detecciones: {_cota(n):.2%}")
    print(f"  verificados: {control.get('verificadas', control['casos'])} de {control['casos']}")
    print(f"  sin proteccion: {control['sin_proteccion']}")
    print(f"  sin verificar: {control.get('no_verificadas', 0)}")
    if control["sin_proteccion"] or control.get("no_verificadas"):
        # El corpus queda escrito aposta: hace falta para diagnosticar. Lo que no
        # puede es pasar por bueno, porque las corrupciones que recibio el bloque
        # se miden despues como falsos positivos de la herramienta evaluada.
        for fila, motivo in control["motivos"].items():
            print(f"    fila {fila}: {motivo}")
        if control["sin_proteccion"]:
            print("\nEl bloque de control recibio corrupcion. El corpus no es valido para medir.")
        else:
            # Se dice distinto a proposito: no se sabe que el bloque este roto,
            # se sabe que no se pudo comprobar que no lo este, y confundir las
            # dos cosas es el defecto que esta rama vino a cerrar.
            print(
                "\nLa auditoria no pudo inspeccionar parte del bloque de control. "
                "No se puede afirmar que el corpus sea valido para medir."
            )
        return 1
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


def _cmd_muestrear_invalidas(args: argparse.Namespace) -> int:
    """Escribe la ficha de adjudicacion de una linea base.

    Reutiliza el mismo filtro de nativas y el mismo mapa de campos que
    `evaluate`: si la ficha partiera de otra clasificacion, la precision ajustada
    corregiria una cifra distinta de la publicada.
    """
    from .evaluation.adjudicacion import (
        ContextoFicha,
        muestrear,
        nativas_por_fila,
        reglas_de_detecciones,
        reglas_por_columna,
    )
    from .evaluation.metrics import clasificar

    ledger = Ledger.load(args.ledger)
    detections = pd.read_csv(args.detections, dtype=str)
    pairs = list(zip(detections["row_id"], detections["column"]))
    nativas = pd.read_csv(args.nativas, dtype=str) if args.nativas else None
    campos = campos_por_instancia(cargar_registro(args.registro)) if args.registro else None
    clas = clasificar(
        ledger,
        pairs,
        excluidas=None if nativas is None else nativas["row_id"],
        campos=campos,
    )

    contexto = ContextoFicha(
        corpus=_leer(args.corpus) if args.corpus else None,
        reglas=reglas_por_columna(yaml.safe_load(Path(args.reglas).read_text(encoding="utf-8")))
        if args.reglas
        else None,
        reglas_por_deteccion=reglas_de_detecciones(detections),
        nativas=nativas_por_fila(nativas) if nativas is not None else None,
    )
    ficha = muestrear(
        clas,
        ledger,
        tool=args.tool,
        contexto=contexto,
        n=args.n_muestra,
        margen=args.margen,
        confianza=args.confianza,
    )
    ficha.save(args.salida)

    meta = ficha.metadata
    print(f"detecciones admitidas : {meta['n_detecciones']}")
    print(f"  validas             : {meta['n_validas']}  (precision cruda {meta['precision_cruda']:.4f})")
    print(f"  invalidas           : {meta['n_invalidas']}")
    print(f"muestra               : {meta['n_muestra']} casos, semilla {meta['semilla_derivada']}")
    for h, k in meta["muestra_por_estrato"].items():
        print(f"  {h:<46} {k:>4} de {meta['poblacion_por_estrato'][h]}")
    print(f"\nficha -> {args.salida}  (firma {ficha.checksum()[:16]}...)")
    print("Llene la columna 'veredicto' de cada fila y luego corra 'dcgov precision-ajustada'.")
    return 0


def _cmd_precision_ajustada(args: argparse.Namespace) -> int:
    from .evaluation.adjudicacion import Ficha, precision_ajustada

    resultado = precision_ajustada(Ficha.load(args.ficha), confianza=args.confianza)
    print(resultado.summary())
    print()
    print(resultado.por_estrato.to_string(index=False))
    print(f"\nveredictos: {resultado.conteo}")
    print(f"theta {resultado.theta:.4f} sobre {resultado.n_decidibles} decidibles")
    print(f"tamano efectivo {resultado.n_efectivo:.1f}")
    if args.salida:
        pd.DataFrame([{k: v for k, v in vars(resultado).items() if k != "por_estrato"}]).to_csv(
            args.salida, index=False
        )
        print(f"-> {args.salida}")
    return 0


def _cmd_validar_contrato(args: argparse.Namespace) -> int:
    from .contrato import cargar, validar

    errores = validar(cargar(args.contrato), args.ddi)
    for e in errores:
        print(f"  {e}")
    print(f"{args.contrato}: {'valido' if not errores else f'{len(errores)} defectos'}")
    return 0 if not errores else 1


def _cmd_censar(args: argparse.Namespace) -> int:
    """Censa propuestas de regla contra el corpus limpio, sin llamar a ningun modelo.

    Es la compuerta del proceso de autoria, aislada para poder ejercerla sobre
    reglas escritas a mano: la pregunta que responde es si los datos sostienen la
    regla, y esa pregunta no depende de quien la haya escrito.
    """
    import pandas as pd

    from .autoria import aplicador_duckdb, censar_todas, contexto_desde_ddi, parsear
    from .autoria.censo import resumen
    from .autoria.contexto import contexto_desde_texto, instruccion_para
    from .fuentes import variables_ddi

    if not args.ddi and not args.documento:
        print("declare --ddi (XML de DDI) o --documento (texto con localizadores)", file=sys.stderr)
        return 2

    limpio = pd.read_parquet(args.corpus)
    if args.ddi:
        contexto = contexto_desde_ddi(args.ddi, args.fichero, limpio.columns)
        localizadores = {v.id for v in variables_ddi(args.ddi, args.fichero)}
    else:
        # La via para una fuente que no es un DDI. La compuerta del censo es lo
        # que el proyecto declara como su aporte, y hasta aqui solo se podia
        # ejercer sobre microdatos documentados en DDI, que es un formato que
        # casi ninguna organizacion tiene. Los localizadores los declara quien
        # adopta, porque solo el sabe como se nombra un sitio de su documento.
        texto = Path(args.documento).read_text(encoding="utf-8", errors="replace")
        contexto = contexto_desde_texto(
            Path(args.documento).name,
            texto,
            limpio.columns,
            instruccion=instruccion_para(Path(args.corpus).stem),
        )
        localizadores = set(args.localizadores or ())
        if not localizadores:
            print(
                "aviso: sin --localizadores, el filtro de forma no puede comprobar que "
                "las citas apunten a un sitio que exista en el documento; comprueba solo "
                "que el texto citado este en el.",
                file=sys.stderr,
            )
    propuestas = parsear(
        Path(args.propuestas).read_text(encoding="utf-8"),
        contexto.columnas,
        localizadores,
        contexto.texto_ddi,
    )
    censar_todas(propuestas, aplicador_duckdb(limpio), muestra=Path(args.corpus).name, umbral=args.umbral)

    tabla = pd.DataFrame(resumen(propuestas))
    print(tabla.to_string(index=False, max_colwidth=46))
    if args.salida:
        tabla.to_csv(args.salida, index=False)
        print(f"\n-> {args.salida}")
    # Codigo de salida: la compuerta es el censo, no solo el filtro de forma. Un
    # paso de CI que use `dcgov censar` falla si alguna regla queda refutada.
    pendientes = [p for p in propuestas if not p.viable or (p.censo or {}).get("veredicto") != "aceptada"]
    if pendientes:
        print(f"\n{len(pendientes)} de {len(propuestas)} propuestas no pasan la compuerta del censo")
    return 0 if not pendientes else 1


def _cmd_remediar(args: argparse.Namespace) -> int:
    """Aplica las decisiones de la mesa de gobierno sobre la cuarentena."""
    from .operacion import (
        DecisionInvalida,
        aplicar_a_csv,
        aplicar_a_tabla,
        leer_decisiones,
        reglas_a_revision,
    )

    try:
        decisiones = leer_decisiones(args.decisiones)
    except DecisionInvalida as e:
        print(f"decisiones rechazadas: {e}", file=sys.stderr)
        return 2
    if not decisiones:
        print("el fichero no trae decisiones")
        return 1
    if args.cuarentena:
        salida = args.salida or str(
            Path(args.cuarentena).with_name(Path(args.cuarentena).stem + "_decidida.csv")
        )
        aplicadas = aplicar_a_csv(args.cuarentena, decisiones, salida)
        print(f"-> {salida}")
    else:
        from pyspark.sql import SparkSession

        spark = SparkSession.builder.getOrCreate()
        aplicadas = aplicar_a_tabla(spark, args.tabla, decisiones)
    total = sum(aplicadas.values())
    print(
        f"{len(decisiones)} decisiones, {total} incumplimientos marcados: "
        + ", ".join(f"{k} {v}" for k, v in sorted(aplicadas.items()))
    )
    if total < len(decisiones):
        print(
            f"  {len(decisiones) - total} decisiones no encontraron un incumplimiento pendiente "
            "(ya decidido, o clave que no esta)"
        )
    revision = reglas_a_revision(decisiones)
    if revision:
        print("\nReglas que vuelven a revision del contrato (el dato era legitimo):")
        for regla, n in revision.items():
            print(f"  {regla}: {n} fila(s)")
        if args.reglas:
            with open(args.reglas, "w", encoding="utf8") as f:
                f.write("regla,filas_que_lo_piden\n" + "".join(f"{r},{n}\n" for r, n in revision.items()))
            print(f"-> {args.reglas}")
    return 0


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

    p_muestra = sub.add_parser(
        "muestrear-invalidas",
        help="ficha de adjudicacion: muestra estratificada de las detecciones invalidas",
    )
    p_muestra.add_argument("--ledger", required=True)
    p_muestra.add_argument("--detections", required=True)
    p_muestra.add_argument("--tool", required=True)
    p_muestra.add_argument("--salida", required=True, help="CSV de la ficha (se escribe tambien .meta.json)")
    p_muestra.add_argument("--nativas", default=None, help="el mismo CSV que recibe 'evaluate'")
    p_muestra.add_argument("--registro", default=None, help="el mismo registro que recibe 'evaluate'")
    p_muestra.add_argument("--corpus", default=None, help="corpus corrompido: llena 'valor' y 'fila_json'")
    p_muestra.add_argument("--reglas", default=None, help="YAML de verificaciones de la corrida")
    p_muestra.add_argument(
        "--n-muestra", dest="n_muestra", type=int, default=None, help="por defecto, el de --margen"
    )
    p_muestra.add_argument("--margen", type=float, default=0.04, help="semiamplitud sobre la precision")
    p_muestra.add_argument("--confianza", type=float, default=0.95)
    p_muestra.set_defaults(func=_cmd_muestrear_invalidas)

    p_prec = sub.add_parser(
        "precision-ajustada", help="precision ajustada con intervalo, desde una ficha adjudicada"
    )
    p_prec.add_argument("--ficha", required=True)
    p_prec.add_argument("--confianza", type=float, default=None, help="por defecto, la de la ficha")
    p_prec.add_argument("--salida", default=None, help="CSV con el resultado")
    p_prec.set_defaults(func=_cmd_precision_ajustada)

    p_val = sub.add_parser("validar-contrato", help="validar un contrato contra ODCS v3.1.0 y el perfil")
    p_val.add_argument("contrato")
    p_val.add_argument("--ddi", default=None, help="documento fuente para verificar localizadores y huella")
    p_val.set_defaults(func=_cmd_validar_contrato)

    p_censo = sub.add_parser("censar", help="contrastar propuestas de regla con el corpus limpio")
    p_censo.add_argument("propuestas", help="YAML de propuestas en el formato de la superficie de autoria")
    p_censo.add_argument("--corpus", required=True, help="parquet del corpus limpio")
    p_censo.add_argument("--ddi", default=None, help="XML de DDI; o use --documento")
    p_censo.add_argument(
        "--documento", default=None, help="documento en texto (diccionario de datos, norma, ficha)"
    )
    p_censo.add_argument(
        "--localizadores",
        nargs="*",
        default=None,
        help="con --documento: los sitios citables del documento (apartados, identificadores)",
    )
    p_censo.add_argument("--fichero", default="F35")
    p_censo.add_argument("--umbral", type=float, default=0.01)
    p_censo.add_argument("--salida", default=None)
    p_censo.set_defaults(func=_cmd_censar)

    p_rem = sub.add_parser(
        "remediar",
        help="aplicar las decisiones de la mesa de gobierno (docs/portal/gobierno.html) sobre la cuarentena",
    )
    p_rem.add_argument("--decisiones", required=True, help="CSV que descarga la mesa de gobierno")
    destino = p_rem.add_mutually_exclusive_group(required=True)
    destino.add_argument(
        "--tabla", help="tabla de cuarentena (catalogo.esquema.fuente_cuarentena), con Spark"
    )
    destino.add_argument("--cuarentena", help="o la cuarentena exportada a CSV, sin Spark")
    p_rem.add_argument(
        "--salida", default=None, help="con --cuarentena: CSV resultante (por defecto <nombre>_decidida.csv)"
    )
    p_rem.add_argument("--reglas", default=None, help="CSV con las reglas que vuelven a revision")
    p_rem.set_defaults(func=_cmd_remediar)

    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
