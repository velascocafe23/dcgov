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

PENDIENTES = (
    "docs/resultados/recalculo/ledger_publicable.csv",
    "docs/resultados/recalculo/nativas.csv",
)
"""Entradas declaradas que **todavia no se han producido**.

El paquete de recalculo se produce una sola vez, en la maquina que tiene los
microdatos (`make exportar-recalculo`). Hasta entonces no existe, y eso no es un
defecto del manifiesto sino un hecho del proyecto. La diferencia con saltarselas
en silencio -que es como una ruta mal escrita firmaba la nada- es que aqui estan
nombradas: el manifiesto las lleva en `entradas_pendientes` y quien lo lea ve lo
que falta en vez de ver cuatro entradas donde deberia haber seis."""

DERIVADAS = (
    "docs/resultados/aridad",
    "docs/resultados/sensibilidad",
    # Lo que la V1.6 anadio y la ronda 10 encontro sin firmar: las fichas
    # adjudicadas con los veredictos del segundo adjudicador, la corrida
    # corregida de la iteracion 3 y las salidas del estudio de adopcion. Git las
    # cubre; el manifiesto es la garantia que el trabajo ofrece, y no las
    # nombraba.
    "docs/resultados/sesion10/adjudicacion",
    "docs/resultados/sesion10c",
    "docs/resultados/adopcion",
    # El segundo caso de estudio entero: la corrida, su autoria, la aridad, el
    # bloque de control y el censo. La ronda 11 lo encontro sin firmar.
    "docs/resultados/defunciones",
)
"""Tablas y carpetas que se derivan de artefactos versionados y se firman
fichero a fichero, recorriendo subcarpetas."""

ENTRADAS = {
    "docs/fuentes/COL-DANE-EEVV-2023.xml": "la documentacion instrumental de la fuente (DDI)",
    "contratos/eevv_2023/ejemplo_lenguaje.odcs.yaml": (
        "el contrato de demostracion del lenguaje (tres reglas)"
    ),
    "docs/resultados/sesion10/autoria/contrato_l4.yaml": (
        "el contrato de L4 que se midio en la iteracion 3 (55 reglas), producido por la superficie de autoria"
    ),
    "docs/fuentes/MINSALUD-RUAF-ND.nacimientos.txt": (
        "el texto del manual del RUAF-ND tal como lo recibio el modelo en la iteracion 3, "
        "extraido del PDF versionado con docs/fuentes/extraer_manual.py"
    ),
    "experiments/eevv_2023/config.yaml": "el plan de inyeccion que construye la verdad-terreno",
    "docs/preregistro.md": "lo que se fijo antes de medir",
    # El criterio de acierto con el que se recompone la cifra publicada vive
    # aqui: `campos_por_instancia` lo lee de este modulo. Sin firmarlo, un
    # cambio en el registro -como el que la ronda 7 hizo- mueve lo que
    # `make recalcular` recalcula sin que nada lo nombre como entrada cambiada.
    "src/dcgov/taxonomies/eevv_nacimientos_2023.py": (
        "el registro de la taxonomia: declara que columnas admite cada instancia, "
        "que es el criterio de acierto con el que se recompone la cifra publicada"
    ),
    "docs/resultados/recalculo/ledger_publicable.csv": (
        "la verdad-terreno sin las dos columnas de microdato, que es con lo que un "
        "tercero recalcula la tabla publicada sin descargar la fuente"
    ),
    "docs/resultados/recalculo/nativas.csv": (
        "las filas que ya violaban una instancia en los datos oficiales y por eso no "
        "cuentan ni como acierto ni como error"
    ),
    # El estudio de adopcion: el documento con localizadores que recibio el modelo
    # por cada fuente ajena. Es la entrada de esas corridas; lo que produjeron
    # (acta, contrato, resumen) vive al lado en docs/resultados/adopcion/.
    "docs/resultados/adopcion/secop_ii/documento.txt": (
        "el diccionario de SECOP II con un localizador por campo, tal como lo recibio el modelo"
    ),
    "docs/resultados/adopcion/airbnb_bogota/documento.txt": (
        "el diccionario de Inside Airbnb Bogota con un localizador por campo, tal como lo recibio el modelo"
    ),
    "docs/resultados/adopcion/nyc_tlc_yellow/documento.txt": (
        "el diccionario de los taxis amarillos de NYC con un localizador por campo, como lo recibio el modelo"
    ),
    # El segundo caso de estudio: lo que se fijo antes de medir, lo que recibio el
    # modelo y el criterio de acierto con que se recompone su tabla.
    "docs/preregistro_defunciones.md": (
        "lo que se fijo antes de medir el segundo caso (defunciones no fetales 2023)"
    ),
    "experiments/eevv_defunciones_2023/config.yaml": (
        "el plan de inyeccion del segundo caso, con la suma del fichero del DANE que exige"
    ),
    "src/dcgov/taxonomies/eevv_defunciones_2023.py": (
        "el registro de la taxonomia del segundo caso: el criterio de acierto de su tabla"
    ),
    "docs/fuentes/MINSALUD-RUAF-ND.defunciones.txt": (
        "el texto del certificado de defuncion del manual del RUAF-ND tal como lo recibio el modelo"
    ),
    "docs/resultados/recalculo/defunciones/ledger_publicable.csv": (
        "la verdad-terreno del segundo caso sin las dos columnas de microdato"
    ),
    "docs/resultados/recalculo/defunciones/nativas.csv": (
        "las filas del segundo caso que ya violaban una instancia en los datos oficiales"
    ),
}
"""Lo que hay que tener identico antes de comparar un resultado. No incluye el
`.sav`: no se versiona, y su suma se verifica en `make prepare-eevv`.

El paquete de recalculo entra aqui, y no en el bloque de evidencia, porque es
una ENTRADA de la medicion y no una salida: si cambia, lo que `make recalcular`
recalcule despues no es lo mismo que se publico. El ledger exportado lleva
ademas su propia suma en su `.meta.json`, que `Ledger.load` verifica al leerlo;
tenerlo aqui agrega lo que esa suma no puede dar, que es detectar la sustitucion
del par CSV + `.meta.json` por otro par coherente.

`construir` solo declara las entradas que existen, de modo que mientras el
paquete no se haya producido el manifiesto no lo nombra y nada falla por su
ausencia. Esa holgura es deliberada y tiene un precio: `make recalcular` si
falla sin el paquete, porque no poder verificar no es haber verificado.
"""

SHA256_FUENTE = "e6db2a924c88d5b5a01f94714cabb0089eb9ac8e7aa7339e50ab5c154ff9da39"
"""`BD-EEVV-Nacimientos-2023.sav`, catalogo 843 del DANE. La misma constante que
comprueba `experiments/eevv_2023/prepare.py`, repetida aqui a proposito: el
manifiesto tiene que poder leerse solo."""

SHA256_FUENTE_DEFUNCIONES = "9d4d59056c3367a4e36572d8c1b46365aeae04d776c1a3b18878186d6467baa2"
"""`BD-EEVV-Defuncionesnofetales-2023.sav`, el fichero del segundo caso, la misma
constante que `experiments/eevv_defunciones_2023/config.yaml` exige en `prepare`."""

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


TOLERANCIA_ENTERA = 0
"""Cuanto puede moverse un CONTEO y seguir siendo el mismo resultado: nada.

`instancias_cubiertas` y `detecciones` son enteros y la tolerancia decimal no
les aplica: cubrir 3 instancias y cubrir 4 son resultados distintos aunque
disten 0,05. Para una linea con modelo la diferencia se informa igual, pero
diciendo que es la variacion propia de esa linea y no un defecto; para una
determinista es un defecto.
"""

_RENOMBRE = {
    "Recall": "recall",
    "Precision": "precision",
    "FP (filas limpias)": "fp_filas_limpias",
    "FP sobre trampas": "fp_trampas",
    "Detecciones": "detecciones",
}

ENTERAS = ("detecciones", "instancias_cubiertas", "instancias_totales")
"""Las cifras que son conteos. No admiten la tolerancia decimal."""

CIFRAS = tuple(_RENOMBRE.values()) + ("instancias_cubiertas", "instancias_totales")
"""Toda cifra que se lee se compara.

Se deriva de `_RENOMBRE` en vez de escribirse a mano. Escrita a mano, una
columna que el lector lee y la lista no nombra queda sin comparar y el
verificador la da por buena: `detecciones` e `instancias_totales` estaban
exactamente en ese hueco, de modo que `11/31` podia convertirse en `11/99` sin
que nada protestara.
"""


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


def _entradas(base: Path, entradas: dict | None = None) -> dict:
    """Las entradas, con su suma. **Falla si una declarada no esta.**

    La version anterior saltaba en silencio la que no existiera, de modo que una
    ruta mal escrita en `ENTRADAS` firmaba la nada y el veredicto seguia saliendo
    REPRODUCIDO. Una auditoria lo comprobo cambiando una letra del nombre del
    registro de la taxonomia: el manifiesto bajo de cinco entradas a cuatro y no
    protesto nadie. Una entrada que se declara y no se encuentra es un defecto
    del manifiesto, no una entrada opcional.
    """
    entradas = ENTRADAS if entradas is None else entradas
    faltan = [ruta for ruta in entradas if ruta not in PENDIENTES and not (base / ruta).exists()]
    if faltan:
        raise FileNotFoundError(
            "ENTRADAS declara rutas que no existen, de modo que el manifiesto firmaria "
            f"menos de lo que dice firmar: {', '.join(faltan)}"
        )
    return {
        ruta: {"sha256": huella(base / ruta), "que_es": descripcion}
        for ruta, descripcion in entradas.items()
        if (base / ruta).exists()
    }


def construir(
    raiz: str | Path = ".",
    corrida: str = "docs/resultados/sesion10",
    entradas: dict | None = None,
) -> dict:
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
        "fuente_primaria_segundo_caso": {
            "catalogo": "https://microdatos.dane.gov.co/index.php/catalog/843",
            "fichero": "BD-EEVV-Defuncionesnofetales-2023.sav",
            "sha256": SHA256_FUENTE_DEFUNCIONES,
        },
        "entradas": _entradas(base, entradas),
        # Lo que falta por producir, nombrado. Un manifiesto que lista cuatro
        # entradas donde deberia haber seis no dice que faltan dos.
        "entradas_pendientes": [r for r in PENDIENTES if not (base / r).exists()],
        # La evidencia que sostiene las cifras, fichero a fichero y por glob y no
        # por lista a mano: las detecciones fila a fila, el recall por instancia
        # y las reglas que de verdad se aplicaron. Sin esto, vaciar
        # `detecciones_L1.csv` dejaba la verificacion en verde: se comprobaba el
        # resumen y no lo que el resumen resume.
        "evidencia": {
            **{f"{corrida}/{f.name}": huella(f) for f in sorted((base / corrida).iterdir()) if f.is_file()},
            # Las tablas derivadas que se reproducen byte a byte desde artefactos
            # versionados. Viven fuera de la corrida a proposito -anadirlas
            # dentro la dejaria sin reproducir hasta volver a firmarla- y por eso
            # habia que nombrarlas aqui: sostienen la afirmacion central del
            # capitulo de resultados y nada las protegia.
            **{
                f"{derivada}/{f.relative_to(base / derivada).as_posix()}": huella(f)
                for derivada in DERIVADAS
                if (base / derivada).is_dir()
                for f in sorted((base / derivada).rglob("*"))
                if f.is_file() and "__pycache__" not in f.parts
            },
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


def verificar(manifiesto: dict, raiz: str | Path = ".", corrida: str | None = None) -> Informe:
    """Compara el manifiesto con lo que hay en el arbol ahora.

    Las entradas se comparan por suma, exacta siempre: una entrada distinta
    invalida la comparacion de cualquier cifra que se haga despues, y por eso se
    informa antes. Las cifras se comparan segun `determinista`.

    `corrida` apunta a la corrida que se quiere verificar. Son dos preguntas
    distintas y conviene no mezclarlas:

    - **sin `corrida`**, se verifica la corrida publicada contra su manifiesto, y
      entonces la evidencia -las detecciones fila a fila, el recall por
      instancia, las reglas aplicadas- se compara por suma. Aqui la pregunta es
      si alguien altero lo publicado, y la respuesta correcta es identidad.
    - **con otra `corrida`**, se verifica una corrida nueva contra las cifras
      publicadas, y la evidencia NO se compara: una corrida nueva de L2 produce
      legitimamente otros ficheros, y exigirles identidad contradiria el regimen
      de tolerancia que esta misma funcion aplica tres lineas mas abajo.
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

    publicada = manifiesto.get("corrida", "")
    relativa = corrida or publicada
    es_la_publicada = relativa == publicada
    ruta_corrida = base / relativa
    if not (ruta_corrida / "comparativa.csv").exists():
        informe.ausentes.append(f"{ruta_corrida}/comparativa.csv: la corrida que se iba a verificar")
        return informe

    # La evidencia, antes que las cifras: un resumen que coincide sobre ficheros
    # vaciados no es una reproduccion. Solo sobre la corrida publicada; ver el
    # docstring.
    for ruta, suma in (manifiesto.get("evidencia", {}) if es_la_publicada else {}).items():
        if not (base / ruta).exists():
            informe.ausentes.append(f"{ruta}: evidencia que el manifiesto declara")
        elif huella(base / ruta) != suma:
            informe.discrepancias.append(
                f"{ruta}: la evidencia cambio; esperado {suma[:12]}, hay {huella(base / ruta)[:12]}"
            )
        else:
            informe.iguales.append(ruta)
    declarada = set(manifiesto.get("evidencia", {})) if es_la_publicada else set()
    if declarada:
        presentes = {f"{publicada}/{f.name}" for f in ruta_corrida.iterdir() if f.is_file()}
        for derivada in DERIVADAS:
            if (base / derivada).is_dir():
                presentes |= {f"{derivada}/{f.name}" for f in (base / derivada).iterdir() if f.is_file()}
        for extra in sorted(presentes - declarada):
            informe.discrepancias.append(f"{extra}: la corrida trae evidencia que el manifiesto no declara")

    tolerancia = manifiesto.get("tolerancia_lineas_con_modelo", TOLERANCIA)
    esperados = manifiesto["resultados"]
    obtenidos = cifras_de_corrida(ruta_corrida)

    # Una linea que la corrida trae y el manifiesto no es el caso peligroso: un
    # L4 con recall 0,99 aparecido de la nada pasaba la verificacion sin una
    # queja, porque el bucle recorria lo declarado y no lo presente.
    for linea in sorted(set(obtenidos["lineas"]) - set(esperados.get("lineas", {}))):
        informe.discrepancias.append(
            f"{linea}: la corrida la trae y el manifiesto no la declara; "
            "una linea nueva no se compara con nada y no puede darse por reproducida"
        )
    for linea in sorted(set(obtenidos["lineas"]) | set(esperados.get("lineas", {}))):
        if linea not in DETERMINISTA:
            informe.discrepancias.append(
                f"{linea}: sin regimen declarado en DETERMINISTA; no se sabe que exigirle"
            )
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
            elif cifra in ENTERAS:
                # Un conteo no admite tolerancia decimal: cubrir 3 instancias y
                # cubrir 4 son resultados distintos aunque disten 0,05. En una
                # linea con modelo se informa como la variacion que esa linea
                # tiene, con su nombre, en vez de como fallo del replicador.
                informe.discrepancias.append(
                    f"{etiqueta} — es un conteo y {linea} pasa por un modelo: "
                    "esa variacion es la de la linea, y por eso no se puede exigir ni tolerar, "
                    "solo reportar. Hasta que se midan replicas, el resultado de esta linea no es puntual"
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
            p.add_argument("--corrida", default="docs/resultados/sesion10")
            p.add_argument("--permitir-sucio", action="store_true")
        if nombre == "verificar":
            p.add_argument(
                "--corrida",
                default=None,
                help="una corrida nueva que verificar contra las cifras publicadas; "
                "por omision, la publicada, y entonces se comprueba ademas su evidencia",
            )
    args = parser.parse_args(argv)

    if args.orden == "entorno":
        print(json.dumps(entorno(), indent=2, ensure_ascii=False))
        return 0
    if args.orden == "manifiesto":
        datos = construir(args.raiz, args.corrida)
        if datos["entorno_de_referencia"].get("arbol_sucio") and not args.permitir_sucio:
            print(
                "el arbol tiene cambios sin commitear: el estado que este manifiesto "
                "describiria no existe en el historial y nadie podria volver a el.\n"
                "Haga commit, o pase --permitir-sucio si sabe lo que hace.",
                file=sys.stderr,
            )
            return 2
        destino = Path(args.fichero)
        destino.parent.mkdir(parents=True, exist_ok=True)
        destino.write_text(json.dumps(datos, indent=2, ensure_ascii=False) + "\n")
        print(f"{destino}: {len(datos['entradas'])} entradas, {len(datos['resultados']['lineas'])} lineas")
        return 0

    fichero = Path(args.fichero)
    if not fichero.exists():
        print(f"falta {fichero}: correr `make manifiesto` en el arbol de referencia", file=sys.stderr)
        return 2
    informe = verificar(json.loads(fichero.read_text()), args.raiz, args.corrida)
    print(informe)
    return 0 if informe.reproducido else 1


if __name__ == "__main__":
    raise SystemExit(main())
