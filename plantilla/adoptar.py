#!/usr/bin/env python3
"""Arranca dcgov sobre una fuente que no es EEVV.

    python plantilla/adoptar.py plantilla/mi_fuente.yaml

Produce tres cosas y ninguna de ellas es una regla:

1. `contratos/<fuente>/contrato.odcs.yaml` — el armazon: el esquema de la
   tabla, la clave de fila y la huella del documento. Cero reglas.
2. `contratos/<fuente>/PENDIENTE.md` — el trabajo que queda, columna por
   columna, encabezado por **lo que el validador reprocha al armazon**.
3. `contratos/<fuente>/contexto.txt` — el texto exacto que recibiria la
   superficie de autoria, para que se pueda leer antes de pedirle nada a un
   modelo.

Que no produzca reglas es la decision de diseño, no una limitacion. Un
generador que induce reglas de los datos ya existe -es el perfilador de DQX, la
linea base L1- y cubre 11 de 31 tipos de fallo sin cubrir ninguna relacion
entre campos. Lo que dcgov aporta empieza donde termina eso: una regla entra
cuando cita el documento, sobrevive al censo contra datos reales y alguien la
firma.

Y el armazon **no valida**, a proposito. `dcgov validar-contrato` lo rechaza
porque no tiene ninguna regla ejecutable, que es lo correcto: un contrato que
no afirma nada no protege nada, y dejarlo pasar seria dejar que una fuente
figure como gobernada por estar declarada. La lista de reproches del validador
es la lista de tareas, y la escribe la compuerta y no esta plantilla.
"""

from __future__ import annotations

import argparse
import hashlib
import sys
from pathlib import Path

import yaml

RAIZ = Path(__file__).resolve().parents[1]
if str(RAIZ / "src") not in sys.path:
    sys.path.insert(0, str(RAIZ / "src"))

from dcgov.autoria.contexto import contexto_desde_texto, instruccion_para  # noqa: E402
from dcgov.contrato.perfil import validar  # noqa: E402

OBLIGATORIOS = ("fuente", "clave_de_fila", "documento")

PREGUNTAS = """\
Para cada columna, lo que el contrato necesita que el documento responda:

| Pregunta | Lo que produce en el contrato |
|---|---|
| ¿Puede venir vacía? | `required` |
| ¿Qué valores admite? | `logicalTypeOptions.pattern` o una regla de dominio |
| ¿Entre qué límites? | `minimum` / `maximum` |
| ¿Se repite? | `unique` |
| ¿De qué otra columna depende? | **una regla entre campos, y es la que importa** |

La última fila es la que ninguna herramienta que mire solo los datos puede
contestar, y es la razón de que haya un documento en este proceso.
"""


def declaracion(ruta: Path) -> dict:
    datos = yaml.safe_load(ruta.read_text()) or {}
    faltan = [c for c in OBLIGATORIOS if not datos.get(c)]
    if faltan:
        raise SystemExit(f"{ruta}: falta declarar {', '.join(faltan)}")
    if datos["clave_de_fila"] == "row_id":
        print(
            "aviso: `clave_de_fila: row_id` es el valor de ejemplo. Si su tabla no "
            "tiene una columna llamada asi, la cuarentena no se podra remediar.",
            file=sys.stderr,
        )
    return datos


def columnas_de(datos: dict, base: Path) -> list[str]:
    """De la muestra si la hay, de la declaracion si no."""
    if datos.get("columnas"):
        return list(datos["columnas"])
    muestra = datos.get("muestra")
    if not muestra:
        raise SystemExit("declare `columnas` o `muestra`: sin columnas no hay esquema que escribir")
    ruta = base / muestra
    if not ruta.exists():
        raise SystemExit(f"no existe {ruta}; o apunte `muestra` a un fichero que exista o declare `columnas`")
    import pandas as pd

    leer = pd.read_parquet if ruta.suffix == ".parquet" else pd.read_csv
    return list(leer(ruta, **({} if ruta.suffix == ".parquet" else {"nrows": 5})).columns)


def contrato_vacio(datos: dict, columnas: list[str], huella: str) -> dict:
    fuente = datos["fuente"]
    return {
        "apiVersion": "v3.1.0",
        "kind": "DataContract",
        "id": f"urn-dcgov-{fuente.replace('_', '-')}",
        "name": f"{fuente} · contrato de dcgov",
        "version": "0.1.0",
        "status": "draft",
        "domain": datos.get("dominio", "sin-dominio"),
        "description": {
            "purpose": (
                f"Contrato de la frontera Bronze-Silver de {fuente}. Sin reglas todavia: "
                "cada una entra citando el documento y sobreviviendo al censo."
            )
        },
        "customProperties": [
            {"property": "dcgovPerfil", "value": "procedencia/1.0"},
            {"property": "dcgovClaveFila", "value": datos["clave_de_fila"]},
            {
                "property": "dcgovFuente",
                "value": {
                    "documento": datos["documento"].get("nombre", datos["documento"]["ruta"]),
                    # `fichero` es la parte del documento a la que apuntan los
                    # localizadores. En un DDI es el identificador del fichero;
                    # en un manual, el apartado. Si no se declara, el nombre
                    # del documento: el perfil lo exige y dejarlo vacio solo
                    # cambia de sitio el hueco.
                    "fichero": datos["documento"].get("fichero") or Path(datos["documento"]["ruta"]).name,
                    "huella": huella,
                },
            },
        ],
        "schema": [
            {
                "name": fuente,
                "physicalType": "table",
                "description": (datos.get("convenciones") or "").strip() or "Frontera Bronze-Silver.",
                "properties": [
                    {"name": c, "logicalType": "string", "physicalType": "STRING"} for c in columnas
                ],
                "quality": [],
            }
        ],
    }


def pendiente(datos: dict, columnas: list[str], reproches: list[str]) -> str:
    fuente = datos["fuente"]
    lineas = [
        f"# Lo que falta para que el contrato de `{fuente}` gobierne algo",
        "",
        f"El armazón está escrito y declara {len(columnas)} columnas. Gobierna **0**, y esa cifra",
        "es la que el tablero muestra como cobertura: no hay forma de que parezca mayor",
        "de lo que es.",
        "",
        "## Lo que el validador reprocha hoy",
        "",
        "Esta lista no la escribió la plantilla: sale de `dcgov validar-contrato`, que es",
        "la misma compuerta que corre en CI. Cuando esté vacía, el contrato entra.",
        "",
        *[f"- {r}" for r in reproches],
        "",
    ]
    lineas += [
        "## Los cuatro pasos, en orden",
        "",
        "1. **Que el documento esté en texto.** `contexto.txt` es lo que recibiría la",
        f"   superficie de autoría. Ábralo: si `{datos['documento']['ruta']}` no aportó texto",
        "   con localizadores estables, ningún modelo podrá citarlo y ninguna cita podrá",
        "   verificarse.",
        "2. **Proponer.** Con la superficie de autoría (`notebooks/autoria.py`) o a mano,",
        "   escribiendo las reglas con `dcgov.contrato.perfil.construir_regla`.",
        "3. **Censar.** `dcgov censar` ejecuta cada propuesta contra sus datos limpios. Lo",
        "   que los datos refutan vuelve a revisión, venga de donde venga. Es la compuerta",
        "   y no un informe: una regla con censo en rojo no entra al contrato.",
        "4. **Validar y desplegar.** `dcgov validar-contrato` y el paso Bronze→Silver.",
        "",
        PREGUNTAS,
        "## Las columnas, para marcar",
        "",
        "| Columna | ¿Vacía? | Dominio | Límites | Única | Depende de |",
        "|---|---|---|---|---|---|",
    ]
    lineas += [f"| `{c}` | | | | | |" for c in columnas]
    lineas += [
        "",
        "## Lo que no hay que hacer",
        "",
        "No rellene esta tabla desde los datos. Si un dominio se toma de los valores que",
        "aparecen en la muestra, la regla dice «lo que hubo en enero» y no «lo que el",
        "proceso admite», y el primer valor legítimo que no estaba en enero entra a",
        "cuarentena sin que nadie pueda explicar por qué.",
        "",
    ]
    return "\n".join(lineas)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("declaracion", help="el YAML de la fuente (vea plantilla/fuente.ejemplo.yaml)")
    parser.add_argument("--raiz", default=str(RAIZ))
    parser.add_argument("--destino", default=None, help="por omision, borradores/<fuente>/")
    args = parser.parse_args(argv)

    base = Path(args.raiz)
    datos = declaracion(Path(args.declaracion))
    columnas = columnas_de(datos, base)

    doc = base / datos["documento"]["ruta"]
    if doc.exists():
        texto = doc.read_text(errors="replace")
        huella = hashlib.sha256(doc.read_bytes()).hexdigest()
    else:
        print(f"aviso: no existe {doc}; se escribe el contrato sin huella del documento", file=sys.stderr)
        texto, huella = "", ""

    contrato = contrato_vacio(datos, columnas, huella)
    reproches = validar(contrato)

    # A `borradores/` y no a `contratos/`: el armazon **no valida** a proposito, y
    # `make reproducir` valida todos los contratos del repositorio. Escribirlo en
    # `contratos/` hace que adoptar una fuente propia rompa la reproduccion del
    # proyecto, que es lo contrario de lo que esta plantilla viene a hacer.
    destino = Path(args.destino) if args.destino else base / "borradores" / datos["fuente"]
    destino.mkdir(parents=True, exist_ok=True)
    (destino / "contrato.odcs.yaml").write_text(
        "# Generado por plantilla/adoptar.py. Armazon sin reglas: el validador lo\n"
        "# rechaza hasta que entre la primera. Vea PENDIENTE.md.\n"
        + yaml.safe_dump(contrato, sort_keys=False, allow_unicode=True)
    )
    (destino / "PENDIENTE.md").write_text(pendiente(datos, columnas, reproches))
    contexto = contexto_desde_texto(
        datos["documento"].get("nombre", doc.name),
        texto,
        columnas,
        instruccion=instruccion_para(datos["fuente"], datos.get("convenciones", "")),
        fichero=datos["documento"].get("fichero", ""),
    )
    (destino / "contexto.txt").write_text(contexto.prompt())

    print(f"{destino}/contrato.odcs.yaml  armazon, 0 reglas, {len(columnas)} columnas declaradas")
    print(
        f"{destino}/PENDIENTE.md        {len(reproches)} reproches del validador, y las columnas por marcar"
    )
    print(
        f"{destino}/contexto.txt        {len(contexto.prompt()):,} caracteres, "
        f"huella {contexto.huella_entrada[:12]}"
    )
    print("\nEl validador lo rechaza hasta que entre la primera regla. Es lo correcto:")
    print("un contrato que no afirma nada no protege nada.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
