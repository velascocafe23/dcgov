"""Recalcular la tabla publicada sin la fuente, y fallar si no sale igual.

El manifiesto (`dcgov.reproducibilidad`) comprueba que las cifras publicadas
sigan siendo las que se publicaron: compara sumas. Esto es otra pregunta, y es
la que un jurado hace primero: **las cifras publicadas, ¿salen de donde dicen
salir?** Comparar un fichero consigo mismo no la responde; hay que volver a
calcular la tabla desde sus insumos y ver si coincide.

Hasta ahora no se podia, y no por falta de codigo. La evaluacion solo necesita
el ledger y las detecciones; las detecciones estan archivadas en
`docs/resultados/sesion4/`, pero el ledger no se versionaba porque dos de sus
ocho columnas transcriben celdas del archivo del DANE. Retiradas esas dos
columnas (ver `COLUMNAS_DE_MICRODATO` en `dcgov.injection.ledger`), el ledger se
publica y el recalculo entero deja de necesitar los microdatos: ni `.sav`, ni
Spark, ni Databricks.

Lo que SI sigue necesitando la fuente, para que no se confunda lo que esto
prueba con lo que no: volver a *producir* las detecciones. Eso exige el corpus
corrompido, y el corpus corrompido exige `injected_value`, que es justo lo que
la exportacion retira. Aqui se recalcula la medicion sobre las detecciones
archivadas; no se vuelve a ejecutar DQX.

    python -m dcgov.recalculo exportar --ledger <completo> --excluidas <nativas>
    python -m dcgov.recalculo verificar        # make recalcular
"""

from __future__ import annotations

import argparse
import io
import json
import sys
from dataclasses import dataclass, field
from pathlib import Path

import pandas as pd

from .cli import campos_por_instancia, cargar_registro
from .evaluation.metrics import comparison_table, evaluate
from .injection.ledger import Ledger

PAQUETE = "docs/resultados/recalculo"
"""Donde vive el paquete de recalculo.

Fuera del directorio de la corrida a proposito: el manifiesto construye su
bloque de evidencia por glob sobre la corrida, y meter ahi un fichero derivado
de ella lo convertiria en evidencia de si mismo.
"""

CORRIDA = "docs/resultados/sesion10"
LEDGER = "ledger_publicable.csv"
EXCLUIDAS = "nativas.csv"
REGISTRO = "dcgov.taxonomies.eevv_nacimientos_2023"

_COLUMNAS_EXCLUIDAS = ("row_id",)
"""Lo unico que se publica del censo de violaciones nativas: el identificador.

Hay que publicar algo. Son las filas que **ya** violaban una instancia en los
datos oficiales, y `evaluate` las descuenta porque una deteccion sobre ellas no
es ni acierto ni error; sin la lista, la cifra de detecciones de L1 sale 1992 en
vez de las 1954 publicadas. Es un insumo de la medicion, no un detalle, y una
cifra cuyos insumos no se publican no es recalculable.

Lo que NO se publica, y es la unica decision interesante de este modulo: la
columna `instance` del censo. El fichero de origen
(`data/processed/eevv_2023_nativas.csv`) empareja cada fila con la instancia que
viola, y esa pareja dice mas sobre la fuente que todo el ledger junto. El ledger
afirma hechos *negativos* y de baja entropia sobre una fila -que antes de la
corrupcion cumplia una regla publicada, como la cumple casi todo el archivo-;
`(fila, instancia)` afirma uno *positivo* y estrecho: una instancia como B2, que
el plan define por una combinacion de dos codigos, fija dos celdas de un
registro real de nacimiento.

`evaluate` solo necesita el `row_id` -`excluidas` es una lista de
identificadores-, de modo que retirar `instance` no le cuesta nada al recalculo
y le quita a la publicacion su disclosure mas fuerte. Con el identificador solo
se sabe que la fila viola **alguna** de las 31 instancias, sin cual, y el reparto
agregado ya esta publicado en el censo. Se escribe columna por columna y no
copiando el fichero, por la misma razon por la que el ledger se exporta: el
origen vive en `data/processed/` y nada garantiza que manana no traiga una
columna mas.
"""


def _texto(frame: pd.DataFrame) -> pd.DataFrame:
    """La tabla tal como quedaria escrita en CSV, leida de vuelta como texto.

    Comparar flotantes recalculados contra el texto de un CSV publicado invita a
    una discrepancia que no es una discrepancia (0.3552 frente a 0.35520000001)
    o, peor, a esconder una que si lo es detras de una tolerancia. Pasando las
    dos tablas por el mismo CSV se compara exactamente lo que el cuaderno
    hubiera escrito, y la igualdad es la de cadenas.
    """
    return pd.read_csv(io.StringIO(frame.to_csv(index=False)), dtype=str, keep_default_na=False)


def _leer_csv(ruta: Path) -> pd.DataFrame:
    return pd.read_csv(ruta, dtype=str, keep_default_na=False)


@dataclass
class Informe:
    """Lo que salio de recalcular. Termina en un veredicto y no en una tabla."""

    comparadas: list[str] = field(default_factory=list)
    discrepancias: list[str] = field(default_factory=list)
    ausentes: list[str] = field(default_factory=list)

    @property
    def recalculado(self) -> bool:
        return bool(self.comparadas) and not self.discrepancias and not self.ausentes

    def __str__(self) -> str:
        lineas = [f"{len(self.comparadas)} cifras recalculadas y coincidentes"]
        for titulo, items in (("falta", self.ausentes), ("no coincide", self.discrepancias)):
            for item in items:
                lineas.append(f"  [{titulo}] {item}")
        if not self.comparadas and not self.discrepancias and not self.ausentes:
            lineas.append("NO SE RECALCULO NADA")
        else:
            lineas.append("RECALCULADO" if self.recalculado else "NO RECALCULADO")
        return "\n".join(lineas)


def exportar(
    ledger_completo: str | Path,
    excluidas: str | Path,
    destino: str | Path = PAQUETE,
) -> list[Path]:
    """Produce el paquete de recalculo desde los artefactos no versionados.

    Se corre UNA vez, en la maquina que tiene los microdatos, despues de
    `make reproduce-eevv`. De ahi salen los dos ficheros que se versionan y que
    a partir de entonces permiten recalcular sin la fuente.
    """
    destino = Path(destino)
    destino.mkdir(parents=True, exist_ok=True)
    ledger = Ledger.load(ledger_completo)
    if ledger.sin_microdato:
        raise ValueError(
            f"{ledger_completo} ya es una exportacion publicable: no hay nada que exportar. "
            "El origen es el ledger completo de data/processed/, el que produce `make inject-eevv`"
        )
    salidas = [ledger.exportar_publicable(destino / LEDGER)]

    tabla = _leer_csv(Path(excluidas))
    faltan = [c for c in _COLUMNAS_EXCLUIDAS if c not in tabla.columns]
    if faltan:
        raise ValueError(f"{excluidas} no trae {faltan}; se esperaba el censo de violaciones nativas")
    # Sin duplicados: una fila que viola dos instancias figura dos veces en el
    # censo, y publicar la repeticion sin la columna `instance` no agrega nada
    # salvo la pista de cuantas reglas incumple ese registro concreto.
    filas = tabla[list(_COLUMNAS_EXCLUIDAS)].drop_duplicates().sort_values("row_id")
    filas.to_csv(destino / EXCLUIDAS, index=False)
    salidas.append(destino / EXCLUIDAS)
    return salidas


def recalcular(
    corrida: str | Path = CORRIDA,
    paquete: str | Path = PAQUETE,
    registro: str | None = REGISTRO,
) -> tuple[pd.DataFrame, dict[str, pd.DataFrame], Ledger]:
    """Vuelve a medir cada linea con la misma funcion que produjo lo publicado.

    Es `evaluate` y no una reimplementacion: si fuera otro calculo, el
    recalculo mediria el acuerdo entre dos implementaciones y no la procedencia
    de las cifras. Los insumos son el ledger exportado, las detecciones
    archivadas de la corrida, el numero de filas que `notas.json` registra y el
    registro de la taxonomia, que es codigo versionado.
    """
    corrida, paquete = Path(corrida), Path(paquete)
    ledger = Ledger.load(paquete / LEDGER)
    notas = json.loads((corrida / "notas.json").read_text(encoding="utf-8"))
    n_filas = int(notas["n_filas"])
    fuera = _leer_csv(paquete / EXCLUIDAS)["row_id"].tolist()
    campos = campos_por_instancia(cargar_registro(registro)) if registro else None

    publicada = _leer_csv(corrida / "comparativa.csv")
    resultados, por_instancia = [], {}
    for linea in publicada["Herramienta"]:
        fichero = corrida / f"detecciones_{linea}.csv"
        if not fichero.exists():
            raise FileNotFoundError(
                f"{fichero}: {linea} figura en la comparativa publicada y sus detecciones no "
                "estan archivadas, de modo que su cifra no se puede recalcular desde nada"
            )
        detecciones = _leer_csv(fichero)
        pares = list(zip(detecciones["row_id"], detecciones["column"]))
        resultado = evaluate(ledger, pares, tool=linea, n_rows=n_filas, excluidas=fuera, campos=campos)
        resultados.append(resultado)
        por_instancia[linea] = resultado.per_type
    return comparison_table(resultados), por_instancia, ledger


def verificar(
    corrida: str | Path = CORRIDA,
    paquete: str | Path = PAQUETE,
    registro: str | None = REGISTRO,
) -> Informe:
    """Recalcula y compara contra lo publicado, celda por celda y sin tolerancia.

    No hay tolerancia porque no hay azar en este camino: las detecciones estan
    congeladas en el repositorio y `evaluate` es determinista. El regimen de
    ±0,05 de `dcgov.reproducibilidad` cubre otra cosa -que una linea con modelo
    vuelva a proponer sus reglas- y aqui no aplica: una cifra que se mueve un
    milesimo sobre las mismas detecciones es un defecto del instrumento.

    Se comparan las dos tablas, y no solo la comparativa: el desglose por
    instancia es de donde sale la afirmacion central del trabajo -cuantos tipos
    cubre cada linea- y un resumen que coincide sobre un desglose que no
    coincide no es un recalculo.
    """
    corrida, paquete = Path(corrida), Path(paquete)
    informe = Informe()
    for fichero in (paquete / LEDGER, corrida / "comparativa.csv", corrida / "notas.json"):
        if not fichero.exists():
            informe.ausentes.append(f"{fichero}: insumo del recalculo")
    if not (paquete / EXCLUIDAS).exists():
        informe.ausentes.append(
            f"{paquete / EXCLUIDAS}: las filas que ya violaban una instancia en los datos "
            "oficiales; sin ellas las detecciones no se pueden descontar y la cifra sale otra"
        )
    if informe.ausentes:
        informe.ausentes.append(
            "el paquete de recalculo se produce una sola vez, con los microdatos presentes: "
            "ver `make exportar-recalculo`"
        )
        return informe

    # Una linea publicada sin detecciones archivadas no se puede recalcular, y
    # eso se nombra en el informe en vez de interrumpir con una traza: es un
    # hueco del paquete de replicacion, exactamente del tipo que esto vigila.
    for linea in _leer_csv(corrida / "comparativa.csv")["Herramienta"]:
        if not (corrida / f"detecciones_{linea}.csv").exists():
            informe.ausentes.append(
                f"{corrida}/detecciones_{linea}.csv: {linea} figura en la comparativa publicada "
                "y sus detecciones no estan archivadas; su cifra no se recalcula desde nada"
            )
    if informe.ausentes:
        return informe

    tabla, por_instancia, ledger = recalcular(corrida, paquete, registro)

    # Primero la verdad-terreno. Si la exportacion no sale del ledger que
    # produjo las cifras, lo de abajo compara dos mediciones de cosas distintas,
    # y entonces que coincidan seria la noticia rara.
    notas = json.loads((corrida / "notas.json").read_text(encoding="utf-8"))
    publicado = notas.get("ledger_checksum", "")
    exportado = ledger.metadata.get("checksum_ledger_completo", "")
    if not exportado:
        informe.ausentes.append(
            f"{paquete / LEDGER}.meta.json: sin checksum_ledger_completo, de modo que la "
            "exportacion no se puede atar a la corrida que produjo las cifras"
        )
    elif exportado != publicado:
        informe.discrepancias.append(
            "ledger: la exportacion no sale del ledger de esta corrida "
            f"(notas.json dice {publicado[:12]}, la exportacion {exportado[:12]})"
        )
    else:
        informe.comparadas.append("ledger_checksum")

    _comparar_tabla(informe, "comparativa", "Herramienta", _leer_csv(corrida / "comparativa.csv"), tabla)
    for linea, desglose in por_instancia.items():
        fichero = corrida / f"por_instancia_{linea}.csv"
        if not fichero.exists():
            informe.ausentes.append(f"{fichero}: el desglose por instancia que la corrida publico")
            continue
        _comparar_tabla(informe, f"por_instancia_{linea}", "tipo", _leer_csv(fichero), desglose)
    return informe


def _comparar_tabla(
    informe: Informe, nombre: str, clave: str, publicada: pd.DataFrame, recalculada: pd.DataFrame
) -> None:
    """Compara dos tablas por clave y no por posicion.

    Por posicion, reordenar las filas saldria como una discrepancia en cada
    celda y el informe no diria nada util; por clave, una fila que aparece o
    desaparece se nombra una vez y cada cifra se compara con la suya.
    """
    recalculada = _texto(recalculada)
    faltan_columnas = [c for c in publicada.columns if c not in recalculada.columns]
    if faltan_columnas:
        informe.discrepancias.append(
            f"{nombre}: el recalculo no produce {faltan_columnas}, de modo que esas "
            "columnas publicadas no se comparan con nada"
        )
    sobran_columnas = [c for c in recalculada.columns if c not in publicada.columns]
    if sobran_columnas:
        informe.discrepancias.append(f"{nombre}: el recalculo produce {sobran_columnas} y lo publicado no")

    izq = publicada.set_index(clave)
    der = recalculada.set_index(clave)
    for fila in sorted(set(izq.index) - set(der.index)):
        informe.discrepancias.append(f"{nombre}[{fila}]: publicada y el recalculo no la produce")
    for fila in sorted(set(der.index) - set(izq.index)):
        informe.discrepancias.append(f"{nombre}[{fila}]: el recalculo la produce y no esta publicada")

    for fila in sorted(set(izq.index) & set(der.index)):
        for columna in publicada.columns:
            if columna == clave or columna in faltan_columnas:
                continue
            esperado, obtenido = izq.at[fila, columna], der.at[fila, columna]
            etiqueta = f"{nombre}[{fila}].{columna}"
            if esperado == obtenido:
                informe.comparadas.append(etiqueta)
            else:
                informe.discrepancias.append(f"{etiqueta}: publicado {esperado}, recalculado {obtenido}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="dcgov.recalculo", description=__doc__)
    sub = parser.add_subparsers(dest="orden", required=True)

    p_exp = sub.add_parser("exportar", help="producir el paquete de recalculo (una sola vez)")
    p_exp.add_argument("--ledger", required=True, help="el ledger COMPLETO, de data/processed/")
    p_exp.add_argument("--excluidas", required=True, help="el censo de violaciones nativas")
    p_exp.add_argument("--destino", default=PAQUETE)

    p_ver = sub.add_parser("verificar", help="recalcular la tabla publicada y compararla")
    p_ver.add_argument("--corrida", default=CORRIDA)
    p_ver.add_argument("--paquete", default=PAQUETE)
    p_ver.add_argument("--registro", default=REGISTRO)

    args = parser.parse_args(argv)
    if args.orden == "exportar":
        for salida in exportar(args.ledger, args.excluidas, args.destino):
            print(f"{salida}")
        print(
            "\nVersione los dos ficheros y vuelva a escribir el manifiesto "
            "(`make manifiesto`): ahora los cubre."
        )
        return 0

    informe = verificar(args.corrida, args.paquete, args.registro)
    print(informe)
    if not informe.recalculado:
        print(
            "\nNo se recalculo la tabla publicada. Mientras esto no salga en verde, "
            "ninguna cifra del capitulo de resultados es verificable por un tercero.",
            file=sys.stderr,
        )
    return 0 if informe.recalculado else 1


if __name__ == "__main__":
    raise SystemExit(main())
