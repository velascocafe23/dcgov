#!/usr/bin/env python3
"""Prepara una fuente ajena para el estudio de adopcion: datos y documento con localizadores.

    .venv/bin/python experiments/adopcion/preparar.py experiments/adopcion/fuentes/secop_ii.yaml

Deja en `data/adopcion/<fuente>/`:

- `muestra.parquet` (y `muestra.csv`, para el taller del portal): hasta N filas
  de la fuente, todas las columnas como texto, con `row_id` posicional si la
  fuente no declara clave de fila;
- `documento.txt`: la documentacion de la fuente como texto con un localizador
  por campo (`## C<n> · <campo>`), que es lo que la superficie de autoria exige:
  un sitio estable al que una cita pueda apuntar y contra el que se coteje
  caracter por caracter;
- `meta.json`: de donde salio cada cosa, cuando, con que licencia y con que huella.

Tres origenes, que cubren casi todo lo publico:

- `socrata`: un portal Socrata (datos.gov.co, NYC Open Data, data.gov). El CSV
  sale de `/resource/<id>.csv` y el diccionario de la descripcion de cada columna
  en `/api/views/<id>.json`. Cualquier conjunto de esos portales entra sin escribir
  codigo.
- `csv_y_diccionario`: un CSV (o .csv.gz) y un diccionario de datos en CSV con
  columnas de nombre, tipo y descripcion (Inside Airbnb publica el suyo asi).
- `parquet_y_pdf`: un parquet y un diccionario en PDF con capa de texto, del que
  se extrae un bloque por campo buscando el nombre de cada columna (NYC TLC).

Se ejecuta en una maquina con salida a internet; el repositorio no versiona los
datos (`data/` esta en `.gitignore`), solo `meta.json` y `documento.txt`, que son
lo que un tercero necesita para repetir la corrida con los mismos ficheros.
"""

from __future__ import annotations

import argparse
import hashlib
import io
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
import yaml

RAIZ = Path(__file__).resolve().parents[2]
DATOS = RAIZ / "data" / "adopcion"


def _descargar(url: str) -> bytes:
    import requests

    r = requests.get(url, timeout=300, headers={"User-Agent": "dcgov-adopcion/1.0"})
    r.raise_for_status()
    return r.content


def _huella(datos: bytes) -> str:
    return hashlib.sha256(datos).hexdigest()


def _como_texto(frame: pd.DataFrame, clave: str) -> pd.DataFrame:
    # Todo como texto y los vacios como None de verdad (no pd.NA), que es lo que
    # parquet y Spark entienden como nulo.
    def texto(v):
        if v is None or v is pd.NA or (isinstance(v, float) and v != v) or v == "":
            return None
        return str(v)

    # Columna a columna y con dtype object explicito: pandas convertiria los None
    # en NaN si infiriera el tipo.
    frame = pd.DataFrame(
        {
            c: pd.Series([texto(v) for v in frame[c].tolist()], dtype=object, index=frame.index)
            for c in frame.columns
        }
    )
    if clave == "row_id" and "row_id" not in frame.columns:
        frame.insert(0, "row_id", range(len(frame)))
    return frame


def _encabezado(decl: dict, origen_doc: str) -> str:
    return (
        f"DICCIONARIO DE DATOS de {decl['titulo']} ({decl['productor']}; licencia {decl['licencia']}). "
        f"Fuente del diccionario: {origen_doc}. Un campo por apartado; el localizador de cada campo es "
        "C seguido de su número, y la cita debe copiar literalmente la frase del apartado.\n"
    )


def _documento(decl: dict, campos: list[tuple[str, str, str]], origen_doc: str) -> str:
    bloques = [_encabezado(decl, origen_doc)]
    for n, (campo, tipo, descripcion) in enumerate(campos, start=1):
        tipo = tipo or "no declarado"
        descripcion = descripcion or "sin descripción en el diccionario"
        bloques.append(f"## C{n} · {campo}\nTipo: {tipo}\nDescripción: {descripcion}\n")
    return "\n".join(bloques)


def _tabla_con_cabecera(crudo: bytes, columnas: list[str]) -> pd.DataFrame:
    """Lee un CSV cuya cabecera no esta necesariamente en la primera fila.

    Las hojas de calculo exportadas traen titulos y filas vacias antes de la
    cabecera. Se busca la primera fila que contenga todas las columnas
    declaradas (sin distinguir mayusculas) y se lee desde ahi.
    """
    bruto = pd.read_csv(io.BytesIO(crudo), dtype=str, keep_default_na=False, header=None)
    buscadas = [c.strip().lower() for c in columnas]
    for i, fila in bruto.iterrows():
        celdas = [str(v).strip().lower() for v in fila.tolist()]
        if all(b in celdas for b in buscadas):
            cabecera = [str(v).strip() for v in fila.tolist()]
            tabla = bruto.iloc[i + 1 :].copy()
            tabla.columns = cabecera
            # Devuelve las columnas con el nombre tal como se declararon.
            renombre = {c: d for c in cabecera for d in columnas if c.lower() == d.strip().lower()}
            return tabla.rename(columns=renombre)
    raise SystemExit(f"el diccionario no tiene una fila de cabecera con las columnas {columnas}")


# ---------------------------------------------------------------- origenes


def socrata(decl: dict) -> tuple[pd.DataFrame, list[tuple[str, str, str]], dict]:
    o = decl["origen"]
    base = f"https://{o['dominio']}"
    meta = json.loads(_descargar(f"{base}/api/views/{o['conjunto']}.json"))
    columnas = [c for c in meta["columns"] if not str(c.get("fieldName", "")).startswith(":")]
    campos = [
        (c["fieldName"], c.get("dataTypeName", ""), (c.get("description") or "").strip()) for c in columnas
    ]
    csv = _descargar(f"{base}/resource/{o['conjunto']}.csv?$limit={o.get('filas', 50000)}")
    frame = pd.read_csv(io.BytesIO(csv), dtype=str, keep_default_na=False)
    frame = frame.replace({"": None})
    origen = {
        "metadatos": f"{base}/api/views/{o['conjunto']}.json",
        "csv": f"{base}/resource/{o['conjunto']}.csv",
        "huella_csv": _huella(csv),
        "licencia_portal": (meta.get("license") or {}).get("name"),
    }
    return frame, campos, origen


def csv_y_diccionario(decl: dict) -> tuple[pd.DataFrame, list[tuple[str, str, str]], dict]:
    o = decl["origen"]
    crudo = _descargar(o["csv"])
    frame = pd.read_csv(
        io.BytesIO(crudo),
        dtype=str,
        keep_default_na=False,
        compression="gzip" if o["csv"].endswith(".gz") else None,
        nrows=o.get("filas", 50000),
    )
    frame = frame.replace({"": None})
    dic_crudo = _descargar(o["diccionario"])
    nombre, tipo, desc = o["diccionario_columnas"]
    dic = _tabla_con_cabecera(dic_crudo, [nombre, tipo, desc])
    # El diccionario de Inside Airbnb lleva varias tablas en una hoja, con un
    # titulo antes de la cabecera; se queda con las filas cuyo campo exista en
    # el CSV, en el orden del CSV.
    por_nombre = {}
    for _, fila in dic.iterrows():
        f = str(fila.get(nombre, "")).strip()
        if f and f not in por_nombre:
            por_nombre[f] = (str(fila.get(tipo, "")).strip(), str(fila.get(desc, "")).strip())
    if not por_nombre:
        print(
            "aviso: el diccionario no trae ninguna fila con campo; revise diccionario_columnas",
            file=sys.stderr,
        )
    campos = [(c, *por_nombre.get(c, ("", ""))) for c in frame.columns]
    (DATOS / decl["fuente"]).mkdir(parents=True, exist_ok=True)
    (DATOS / decl["fuente"] / "diccionario_crudo.csv").write_bytes(dic_crudo)
    origen = {
        "csv": o["csv"],
        "huella_csv": _huella(crudo),
        "diccionario": o["diccionario"],
        "huella_diccionario": _huella(dic_crudo),
    }
    return frame, campos, origen


def parquet_y_pdf(decl: dict) -> tuple[pd.DataFrame, list[tuple[str, str, str]], dict]:
    o = decl["origen"]
    crudo = _descargar(o["parquet"])
    # Tipos anulables, para que un entero con nulos no se vuelva coma flotante ("1.0").
    frame = pd.read_parquet(io.BytesIO(crudo), dtype_backend="numpy_nullable").head(o.get("filas", 50000))
    pdf = _descargar(o["pdf"])
    import pdfplumber

    texto = "\n".join((p.extract_text() or "") for p in pdfplumber.open(io.BytesIO(pdf)).pages)
    # Un bloque por campo: desde la linea que empieza por el nombre del campo hasta
    # la linea que empieza por el siguiente. Lo que no se encuentre queda sin
    # descripcion, y asi se ve en el documento.
    nombres = list(frame.columns)
    posiciones = {}
    for c in nombres:
        m = re.search(rf"(?im)^{re.escape(c)}\b", texto)
        if m:
            posiciones[c] = m.start()
    orden = sorted(posiciones.items(), key=lambda kv: kv[1])
    campos = []
    for c in nombres:
        if c not in posiciones:
            campos.append((c, "", ""))
            continue
        i = posiciones[c]
        siguientes = [p for _, p in orden if p > i]
        j = min(siguientes) if siguientes else len(texto)
        bloque = " ".join(texto[i:j].split())
        campos.append((c, str(frame[c].dtype), bloque[len(c) :].strip(" :-")))
    origen = {
        "parquet": o["parquet"],
        "huella_parquet": _huella(crudo),
        "pdf": o["pdf"],
        "huella_pdf": _huella(pdf),
    }
    return frame, campos, origen


ORIGENES = {"socrata": socrata, "csv_y_diccionario": csv_y_diccionario, "parquet_y_pdf": parquet_y_pdf}


def main(argv: list[str]) -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("fuente")
    args = p.parse_args(argv)
    decl = yaml.safe_load(Path(args.fuente).read_text(encoding="utf8"))
    destino = DATOS / decl["fuente"]
    destino.mkdir(parents=True, exist_ok=True)
    frame, campos, origen = ORIGENES[decl["origen"]["tipo"]](decl)
    clave = decl.get("clave_de_fila", "row_id")
    frame = _como_texto(frame, clave)
    frame.to_parquet(destino / "muestra.parquet", index=False)
    # La misma muestra en CSV, para arrastrarla al taller del portal junto con documento.txt.
    frame.to_csv(destino / "muestra.csv", index=False)
    fuente_doc = origen.get("metadatos") or origen.get("diccionario") or origen.get("pdf")
    documento = _documento(decl, campos, fuente_doc)
    (destino / "documento.txt").write_text(documento, encoding="utf8")
    con_descripcion = sum(1 for _, _, d in campos if d)
    meta = {
        "fuente": decl["fuente"],
        "titulo": decl["titulo"],
        "productor": decl["productor"],
        "licencia": decl["licencia"],
        "preparado": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "filas": int(len(frame)),
        "columnas": int(len(frame.columns)),
        "campos_documentados": con_descripcion,
        "huella_documento": hashlib.sha256(documento.encode("utf8")).hexdigest(),
        "origen": origen,
    }
    (destino / "meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf8")
    # Lo que se versiona: el documento y la meta, que es lo que un tercero necesita.
    publicado = RAIZ / "docs" / "resultados" / "adopcion" / decl["fuente"]
    publicado.mkdir(parents=True, exist_ok=True)
    (publicado / "documento.txt").write_text(documento, encoding="utf8")
    (publicado / "meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf8")
    print(
        f"{decl['fuente']}: {len(frame):,} filas, {len(frame.columns)} columnas, "
        f"{con_descripcion} con descripción, documento {len(documento):,} caracteres"
    )
    print(f"  datos: {destino}  ·  versionado: {publicado}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
