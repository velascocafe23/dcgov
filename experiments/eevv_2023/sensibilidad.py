"""Sensibilidad del criterio de acierto sobre una corrida de lineas base.

Relee las detecciones que una corrida ya guardo y las vuelve a evaluar con los
dos criterios de acierto -el relajado, que admite cualquier columna declarada
por la instancia, y el estricto, que exige la celda exacta- para publicar las
dos lecturas de cada cifra junto a su diferencia. Responde a la objecion de que
la relajacion favorece a las reglas multicolumna: con la tabla a la vista, la
objecion se vuelve una medicion.

    python experiments/eevv_2023/sensibilidad.py
    python experiments/eevv_2023/sensibilidad.py --corrida docs/resultados/sesion4 \
        --salida docs/resultados/sesion4/sensibilidad.csv

No vuelve a correr ninguna linea base: solo reevalua `detecciones_*.csv`. Por
eso basta el entorno local y no hace falta Databricks. Antes de medir compara el
checksum del ledger con el que la corrida anoto en `notas.json`: un ledger
regenerado que no coincida describe otra corrupcion, y cruzarlo con estas
detecciones no falla en ningun lado, solo publica cifras falsas.

RESTRICCION DE PROCEDENCIA. La verdad-terreno no esta versionada: `data/` entra
completo en `.gitignore` porque el ledger se deriva de microdatos DANE que el
repositorio no puede redistribuir. Sin ledger no hay evaluacion posible, asi
que este guion no estima ni interpola nada: informa que falta, da la orden que
lo regenera y sale con codigo distinto de cero. Las cifras de este analisis
existen solo despues de correr `make reproduce-eevv` en una copia con los
microdatos descargados.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import pandas as pd
import yaml

from dcgov.cli import campos_por_instancia, cargar_registro
from dcgov.evaluation import (
    FormaDesconocida,
    campos_no_declarados,
    comparar,
    cota_desde_corrida,
    premisa_de_la_cota,
    tabla_de_cotas,
    tabla_por_instancia,
    tabla_resumen,
)
from dcgov.injection.ledger import Ledger

AQUI = Path(__file__).resolve().parent
CONFIG = AQUI / "config.yaml"
CORRIDA = Path("docs/resultados/sesion10")
ORDEN_REGENERAR = "make reproduce-eevv"


def _breve(valor: float) -> str:
    texto = f"{valor:.4f}"
    return texto.rstrip("0").rstrip(".") if "." in texto else texto


def valores_de_config() -> dict:
    """Toma del plan del experimento las rutas de ledger, nativas y registro.

    Repetirlas como constantes aqui garantizaba que algun dia dejaran de
    coincidir con `config.yaml` y el analisis se publicara contra otro ledger
    que el de la corrida.
    """
    config = yaml.safe_load(CONFIG.read_text(encoding="utf-8"))
    return {
        "ledger": config.get("output_ledger"),
        "nativas": config.get("nativas"),
        "registro": config.get("registro"),
    }


def detecciones_de(corrida: Path) -> dict[str, list[tuple[str, str]]]:
    """Lee `detecciones_<linea>.csv` de la corrida, en orden de nombre de linea."""
    salida = {}
    for ruta in sorted(corrida.glob("detecciones_*.csv")):
        linea = ruta.stem.removeprefix("detecciones_")
        tabla = pd.read_csv(ruta, dtype=str, keep_default_na=False)
        salida[linea] = list(zip(tabla["row_id"], tabla["column"]))
    return salida


def notas_de(corrida: Path) -> dict:
    """Notas de la corrida: traen `n_filas` y el checksum del ledger que se uso."""
    notas = corrida / "notas.json"
    return json.loads(notas.read_text(encoding="utf-8")) if notas.exists() else {}


def plan_de(ruta_config: str | Path) -> list:
    """Los bloques del plan de inyeccion. Es artefacto versionado."""
    return yaml.safe_load(Path(ruta_config).read_text(encoding="utf-8")).get("plan", [])


def campos_del_registro(ruta_modulo: str):
    return campos_por_instancia(cargar_registro(ruta_modulo))


def cotas_de(corrida: Path, campos) -> list:
    """La cota por linea, desde `por_instancia_<linea>.csv`. Sin ledger."""
    salida = []
    for fichero in sorted(corrida.glob("por_instancia_*.csv")):
        linea = fichero.stem.removeprefix("por_instancia_")
        salida.append(cota_desde_corrida(pd.read_csv(fichero), campos, linea))
    return salida


PAQUETE_RECALCULO = Path("docs/resultados/recalculo")


def huella_completa_de(ruta_ledger: str | Path) -> str | None:
    """La huella del ledger completo que la exportacion publicable dejo en su meta."""
    meta = Path(str(ruta_ledger) + ".meta.json")
    if not meta.exists():
        return None
    return json.loads(meta.read_text(encoding="utf8")).get("checksum_ledger_completo")


def ledger_publicable_de(corrida: Path) -> tuple[str, str] | None:
    """El ledger publicable y las nativas del paquete de recalculo, si la
    corrida se midio sobre ese mismo ledger; si no, None."""
    ledger = PAQUETE_RECALCULO / "ledger_publicable.csv"
    nativas = PAQUETE_RECALCULO / "nativas.csv"
    if not (ledger.exists() and nativas.exists()):
        return None
    # Solo si la corrida declara su ledger y es exactamente el exportado: sin
    # esa huella no hay forma de saber que la verdad-terreno es la suya.
    esperado = notas_de(corrida).get("ledger_checksum")
    if not esperado or huella_completa_de(ledger) != esperado:
        return None
    return str(ledger), str(nativas)


def main(argv: list[str] | None = None) -> int:
    base = valores_de_config()
    parser = argparse.ArgumentParser(prog="sensibilidad", description=__doc__)
    parser.add_argument(
        "--corrida", default=str(CORRIDA), help="directorio con detecciones_*.csv y notas.json"
    )
    parser.add_argument("--ledger", default=base["ledger"], help="verdad-terreno de la corrida")
    parser.add_argument("--nativas", default=base["nativas"], help="CSV con row_id de violaciones nativas")
    parser.add_argument("--registro", default=base["registro"], help="registro de la taxonomia")
    parser.add_argument(
        "--config", default=str(CONFIG), help="plan de inyeccion; de el sale la premisa de la cota"
    )
    parser.add_argument("--n-rows", dest="n_rows", type=int, default=None, help="filas del corpus")
    parser.add_argument("--umbral-cobertura", dest="umbral", type=float, default=0.5)
    parser.add_argument(
        "--salida", default=None, help="CSV del resumen; el detalle va a <stem>_por_instancia.csv"
    )
    args = parser.parse_args(argv)

    corrida = Path(args.corrida)
    if not corrida.is_dir():
        print(f"No existe la corrida {corrida}.", file=sys.stderr)
        return 1

    # La verdad-terreno y las filas protegidas salen del mismo comando, asi que
    # se reportan juntas: media explicacion obliga a correr el guion dos veces
    # para enterarse de la otra mitad.
    faltan = [Path(r) for r in (args.ledger, args.nativas) if r and not Path(r).exists()]
    publicable = ledger_publicable_de(corrida) if faltan else None
    if publicable:
        # El ledger completo no esta (no se redistribuye), pero el paquete de
        # recalculo lleva la forma publicable: las mismas filas, columnas e
        # instancias sin los dos valores. `evaluate` no mira los valores, de
        # modo que la medicion completa bajo el criterio estricto se puede hacer
        # con el. La ronda 10 del comite encontro que `make reproducir` se
        # cortaba aqui con la respuesta ya en el repositorio.
        args.ledger, args.nativas = publicable
        faltan = []
        print("Ledger completo ausente: se usa la exportacion publicable del paquete de")
        print(f"recalculo ({args.ledger}), cuya huella del ledger completo coincide con la de")
        print("la corrida.\n")
    if faltan:
        # Sin ledger no hay medicion, pero si hay una COTA, y la cota puede
        # bastar. Los dos criterios solo pueden diferir en una instancia que
        # declare dos o mas campos **y tenga aciertos**; si ninguna los tiene, la
        # igualdad esta demostrada y no hace falta medir nada. La version
        # anterior de este guion salia aqui con codigo 2 y dejaba la pregunta del
        # revisor sin respuesta hasta que alguien bajara los microdatos, cuando
        # la respuesta estaba en el repositorio.
        campos = campos_del_registro(args.registro)

        # La premisa PRIMERO. La version anterior imprimia la cota y su veredicto
        # -«los dos criterios coinciden»- y solo despues comprobaba si podia
        # sostenerlo, de modo que quien leyera la salida por un pipe veia la
        # conclusion y no el rechazo. El rechazo iba ademas partido entre las dos
        # salidas, cortado a mitad de frase.
        try:
            faltas = premisa_de_la_cota(plan_de(args.config), campos)
        except FormaDesconocida as exc:
            print(f"No se puede comprobar la premisa de la cota: {exc}", file=sys.stderr)
            return 2
        if faltas:
            print(
                "La cota NO se puede sostener: el plan corrompe columnas que su instancia\n"
                "no declara, y entonces el criterio estricto puede acertar donde el relajado\n"
                "no, incluso en instancias de un solo campo.\n",
                file=sys.stderr,
            )
            for falta in faltas:
                print(f"  {falta}", file=sys.stderr)
            return 2

        cotas = cotas_de(corrida, campos)
        print("Sin la verdad-terreno no hay medicion completa. Pero hay cota, y sale de")
        print("lo que ya esta versionado: el detalle por instancia de la corrida.\n")
        if cotas:
            print(tabla_de_cotas(cotas).to_string(index=False), "\n")
            for c in cotas:
                print(f"  {c}")
            print("\nLa premisa de la cota se comprobo contra el plan de inyeccion y el")
            print("registro: ninguna instancia corrompe una columna que no declare, de modo")
            print("que el admitido relajado contiene al estricto en todas ellas.")

        zanjado = bool(cotas) and not any(c.delta_posible for c in cotas)
        if args.salida and cotas:
            # La cota y la medicion completa son dos tablas con esquemas
            # distintos, y la auditoria encontro que compartir nombre de fichero
            # convierte el manifiesto en una trampa: firmada la cota, correr la
            # medicion el dia que exista el ledger deja el arbol en NO
            # REPRODUCIDO. Cada una escribe con su nombre.
            destino = Path(args.salida).with_name("cota.csv")
            destino.parent.mkdir(parents=True, exist_ok=True)
            tabla_de_cotas(cotas).to_csv(destino, index=False)
            print(f"\n-> {destino}")
        if zanjado:
            print(
                "\nLos dos criterios dan lo mismo en esta corrida: la eleccion de criterio no\n"
                "favorece a ninguna linea. La medicion completa solo hara falta cuando alguna\n"
                "linea cubra una instancia que relacione dos o mas campos."
            )
            return 0
        print("Falta la verdad-terreno de la corrida:", file=sys.stderr)
        for ruta in faltan:
            print(f"  {ruta}", file=sys.stderr)
        print(
            "\nNo esta versionada: `data/` entra completo en .gitignore porque el ledger se\n"
            "deriva de microdatos DANE que el repositorio no redistribuye. Regenerar con:\n"
            f"\n    {ORDEN_REGENERAR}\n\n"
            "Requiere data/raw/BD-EEVV-Nacimientos-2023.sav (microdatos.dane.gov.co,\n"
            "catalogo 843); ver data/README.md. Sin esos archivos este analisis no tiene\n"
            "cifras y no se inventa ninguna.",
            file=sys.stderr,
        )
        return 2

    detecciones = detecciones_de(corrida)
    if not detecciones:
        print(f"La corrida {corrida} no tiene archivos detecciones_*.csv.", file=sys.stderr)
        return 1

    notas = notas_de(corrida)
    n_rows = args.n_rows or notas.get("n_filas")
    if not n_rows:
        print(
            f"Falta el numero de filas del corpus: ni --n-rows ni n_filas en {corrida}/notas.json.",
            file=sys.stderr,
        )
        return 1
    n_rows = int(n_rows)

    ledger = Ledger.load(args.ledger)
    # Las detecciones se midieron contra un corpus concreto. Un ledger
    # regenerado que no de el mismo checksum describe otra corrupcion, y la
    # comparacion seria entre una verdad-terreno y las detecciones de otra: no
    # da error en ningun lado y publica cifras falsas. Se corta aqui.
    esperado = notas.get("ledger_checksum")
    huella = huella_completa_de(args.ledger) if ledger.sin_microdato else ledger.checksum()
    if esperado and esperado != huella:
        print(
            f"El ledger no es el de la corrida.\n  notas.json: {esperado}\n"
            f"  {args.ledger}: {huella}\n\n"
            "Las detecciones se midieron sobre el corpus que produjo ese ledger. Regenerar\n"
            f"con `{ORDEN_REGENERAR}` desde los mismos microdatos y semilla, o analizar la\n"
            "corrida que corresponda a este ledger.",
            file=sys.stderr,
        )
        return 3

    campos = campos_por_instancia(cargar_registro(args.registro)) if args.registro else None
    excluidas = pd.read_csv(args.nativas, dtype=str)["row_id"] if args.nativas else None

    incoherentes = campos_no_declarados(ledger, campos)
    if incoherentes:
        # Unica condicion que rompe la monotonia del criterio. Se avisa aqui
        # porque en la tabla aparece como un delta negativo que parece ruido.
        print("ADVERTENCIA: corrupciones en columnas que su instancia no declara:", file=sys.stderr)
        for instancia, columna in incoherentes:
            print(f"  {instancia} <- {columna}", file=sys.stderr)

    print(f"corrida: {corrida}  |  ledger: {args.ledger}  |  filas: {n_rows:,}")
    print(f"checksum del ledger: {huella}")
    print(f"lineas: {', '.join(detecciones)}\n")

    sensibilidades = [
        comparar(
            ledger,
            pares,
            tool=linea,
            n_rows=n_rows,
            campos=campos,
            coverage_threshold=args.umbral,
            excluidas=excluidas,
        )
        for linea, pares in detecciones.items()
    ]

    resumen = tabla_resumen(sensibilidades)
    detalle = tabla_por_instancia(sensibilidades)
    pd.set_option("display.width", 220, "display.max_colwidth", 45)
    # El resumen mezcla tasas y conteos en la misma columna. Al imprimir se
    # recortan los ceros de cola: "1" y no "1.000000" para once instancias
    # cubiertas. El CSV conserva el valor completo.
    print(resumen.to_string(index=False, float_format=_breve))
    print()
    for s in sensibilidades:
        print(s.linea())
    print("\nInstancias que mas se mueven entre criterios:")
    movidas = detalle[detalle["delta_aciertos"].fillna(0) != 0]
    print((movidas if not movidas.empty else detalle.head(10)).to_string(index=False))
    if movidas.empty:
        print("(ninguna: las dos lecturas coinciden instancia por instancia)")

    if args.salida:
        salida = Path(args.salida)
        salida.parent.mkdir(parents=True, exist_ok=True)
        resumen.to_csv(salida, index=False)
        ruta_detalle = salida.with_name(f"{salida.stem}_por_instancia{salida.suffix}")
        detalle.to_csv(ruta_detalle, index=False)
        print(f"\n-> {salida}")
        print(f"-> {ruta_detalle}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
