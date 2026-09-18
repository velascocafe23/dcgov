"""Censo de reglas candidatas sobre EEVV 2023, antes de registrarlas.

ESTADO (sesion 3): 22 candidatas registradas como B11-B32; K15 descartada;
K16 y K18 pendientes del catalogo DIVIPOLA. El script se conserva porque es el
procedimiento que toda regla nueva debe pasar antes de entrar al registro.

    python experiments/eevv_2023/candidatas.py

Veinticinco expectativas que el DDI sugiere y que la taxonomia todavia no
registra, casi todas sobre las 21 variables sin recorrer. Ninguna es instancia:
son hipotesis. La leccion de B8 es que una regla con localizador puede ser
falsa, asi que ninguna entra al registro sin pasar antes por este censo.

Criterio de lectura (el mismo que el umbral de revision del censo principal):
  - tasa nativa por encima del umbral: la regla probablemente esta mal escrita,
    o la fuente la incumple sistematicamente. Revisar antes de registrar.
  - evaluables ~ 0: la regla no tiene poblacion en esta fuente.
  - tasa baja y poblacion suficiente: candidata a instancia.

No se proponen reglas sobre `idpertet` (pertenencia etnica): no hay expectativa
de calidad que la justifique y su uso exige una razon que el proyecto no tiene.

Requiere haber corrido `make prepare-eevv`. Catalogos opcionales:
  data/raw/divipola.csv   columnas cod_dpto, cod_munic (K16, K18)
  pycountry instalado     ISO 3166-1 numerico (K17)
"""

from __future__ import annotations

import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Callable

import pandas as pd

ENTRADA = Path("data/interim/eevv_2023.parquet")
SALIDA = Path("data/processed/eevv_2023_candidatas.csv")
UMBRAL = 0.01
VACIOS = {None, "", '"'}


def num(fila: dict, campo: str) -> int | None:
    val = fila.get(campo)
    if val in VACIOS:
        return None
    try:
        return int(float(val))
    except (TypeError, ValueError):
        return None


def presente(fila: dict, campo: str) -> bool:
    val = fila.get(campo)
    return val not in VACIOS and not (isinstance(val, float) and pd.isna(val))


def fecha_anterior(fila: dict) -> pd.Timestamp | None:
    val = fila.get("fecha_nacm")
    if val in VACIOS or (isinstance(val, float) and pd.isna(val)):
        return None
    for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%Y%m%d", "%Y-%m", "%Y%m", "%m/%Y"):
        try:
            return pd.to_datetime(str(val), format=fmt)
        except (TypeError, ValueError):
            continue
    return None


def en_dominio(campo: str, validos: set) -> Callable:
    def pred(f, ctx):
        val = num(f, campo)
        if val is None:
            return None if not presente(f, campo) else True  # texto no numerico: fuera
        return val not in validos

    return pred


@dataclass
class Candidata:
    id: str
    forma: str
    procedencia: str
    fuente: str
    descripcion: str
    campos: tuple
    predicado: Callable
    requiere: tuple = ()


def _k16(f, ctx):
    d = num(f, "cod_dpto")
    return None if d is None else d not in ctx["departamentos"]


def _k17(f, ctx):
    p = num(f, "codpres")
    return None if p is None else p not in ctx["iso"]


def _k18(f, ctx):
    d, m = num(f, "codptore"), num(f, "codmunre")
    return None if d is None or m is None else (d, m) not in ctx["divipola"]


def _regimen(f, regimenes: set, clases: set):
    r, c = num(f, "seg_social"), num(f, "idclasadmi")
    if r is None or c is None or r == 9 or c == 9:
        return None
    return r in regimenes and c in clases if r in regimenes else False


def _k22(f, ctx):
    s = num(f, "sit_parto")
    return None if s is None or s == 9 else presente(f, "otro_sit") and s != 3


def _k23(f, ctx):
    h = num(f, "n_hijosv")
    return None if h is None or h == 99 else h == 1 and presente(f, "fecha_nacm")


def _k24(f, ctx):
    p = num(f, "codpres")
    return None if p is None else p != 170 and presente(f, "codptore")


def _k25(f, ctx):
    anterior, ano, mes = fecha_anterior(f), num(f, "ano"), num(f, "mes")
    if anterior is None or ano is None or mes is None:
        return None
    return anterior > pd.Timestamp(year=ano, month=mes, day=1) + pd.offsets.MonthEnd(0)


D = "P1 x A0 · valor fuera del dominio declarado (celda hoy vacia)"
CANDIDATAS = [
    Candidata(
        "K01",
        D,
        "P1",
        "V1782 areanac catgry 1-3,9",
        "area de nacimiento fuera de 1-3, 9",
        ("areanac",),
        en_dominio("areanac", {1, 2, 3, 9}),
    ),
    Candidata(
        "K02",
        D,
        "P1",
        "V1783 sit_parto catgry 1-3,9",
        "sitio del parto fuera de 1-3, 9",
        ("sit_parto",),
        en_dominio("sit_parto", {1, 2, 3, 9}),
    ),
    Candidata(
        "K03",
        D,
        "P1",
        "V1790 aten_par catgry 1-6,9",
        "atendiente fuera de 1-6, 9",
        ("aten_par",),
        en_dominio("aten_par", {1, 2, 3, 4, 5, 6, 9}),
    ),
    Candidata(
        "K04",
        D,
        "P1",
        "V1795 mul_parto catgry 1-4,9",
        "multiplicidad fuera de 1-4, 9",
        ("mul_parto",),
        en_dominio("mul_parto", {1, 2, 3, 4, 9}),
    ),
    Candidata(
        "K05",
        D,
        "P1",
        "V1796 apgar1 catgry 01-10,99",
        "Apgar al minuto fuera de 1-10, 99 (el 0 no existe)",
        ("apgar1",),
        en_dominio("apgar1", set(range(1, 11)) | {99}),
    ),
    Candidata(
        "K06",
        D,
        "P1",
        "V1797 apgar2 catgry 01-10,99",
        "Apgar a los cinco minutos fuera de 1-10, 99",
        ("apgar2",),
        en_dominio("apgar2", set(range(1, 11)) | {99}),
    ),
    Candidata(
        "K07",
        D,
        "P1",
        "V1793 numconsul catgry 00-25,99",
        "consultas prenatales fuera de 0-25, 99",
        ("numconsul",),
        en_dominio("numconsul", set(range(0, 26)) | {99}),
    ),
    Candidata(
        "K08",
        D,
        "P1",
        "V1789 mes catgry 01-12",
        "mes fuera de 1-12",
        ("mes",),
        en_dominio("mes", set(range(1, 13))),
    ),
    Candidata(
        "K09", D, "P1", "V1788 ano catgry 2023", "ano distinto de 2023", ("ano",), en_dominio("ano", {2023})
    ),
    Candidata(
        "K10",
        D,
        "P1",
        "V1818 tipoformulario catgry 1-3",
        "fuente del certificado fuera de 1-3",
        ("tipoformulario",),
        en_dominio("tipoformulario", {1, 2, 3}),
    ),
    Candidata(
        "K11",
        D,
        "P1",
        "V1817 profesion catgry 1-5",
        "certificador fuera de 1-5 (el DDI no declara 9)",
        ("profesion",),
        en_dominio("profesion", {1, 2, 3, 4, 5}),
    ),
    Candidata(
        "K12",
        D,
        "P1",
        "V1798 idhemoclas catgry 1-4,9",
        "grupo sanguineo fuera de 1-4, 9",
        ("idhemoclas",),
        en_dominio("idhemoclas", {1, 2, 3, 4, 9}),
    ),
    Candidata(
        "K13",
        D,
        "P1",
        "V1809 n_hijosv 'incluido el presente'",
        "hijos nacidos vivos menor que 1",
        ("n_hijosv",),
        lambda f, c: None if num(f, "n_hijosv") in (None, 99) else num(f, "n_hijosv") < 1,
    ),
    Candidata(
        "K14",
        D,
        "P1",
        "V1811 n_emb 'incluido el presente'",
        "embarazos menor que 1",
        ("n_emb",),
        lambda f, c: None if num(f, "n_emb") in (None, 99) else num(f, "n_emb") < 1,
    ),
    Candidata(
        "K15",
        D,
        "P1",
        "V1804 ultcurmad catgry 99",
        "variable publicada solo como 99 trae otro valor",
        ("ultcurmad",),
        en_dominio("ultcurmad", {99}),
    ),
    Candidata(
        "K16",
        "P2 x A0 · codigo inexistente en catalogo externo",
        "P2",
        "V1780 cod_dpto + DIVIPOLA",
        "departamento que no existe en DIVIPOLA",
        ("cod_dpto",),
        _k16,
        ("departamentos",),
    ),
    Candidata(
        "K17",
        "P2 x A0 · codigo inexistente en catalogo externo",
        "P2",
        "V1805 codpres + ISO 3166-1",
        "pais de residencia que no existe en ISO 3166-1",
        ("codpres",),
        _k17,
        ("iso",),
    ),
    Candidata(
        "K18",
        "F5 · combinacion inexistente en catalogo (P2 x A3)",
        "P2",
        "V1806 codptore, V1807 codmunre",
        "par de residencia inexistente en DIVIPOLA (gemela de B1)",
        ("codptore", "codmunre"),
        _k18,
        ("divipola",),
    ),
    Candidata(
        "K19",
        "F6 · categorias excluyentes (P1 x A1)",
        "P1",
        "V1812 seg_social 5; V1813 idclasadmi",
        "no asegurada con administradora declarada",
        ("seg_social", "idclasadmi"),
        lambda f, c: _regimen(f, {5}, {1, 2, 3, 4, 5}),
    ),
    Candidata(
        "K20",
        "F6 · categorias excluyentes (P1 x A1)",
        "P1",
        "V1812 seg_social 3,4; V1813 idclasadmi 1,2",
        "regimen de excepcion o especial afiliada a una EPS",
        ("seg_social", "idclasadmi"),
        lambda f, c: _regimen(f, {3, 4}, {1, 2}),
    ),
    Candidata(
        "K21",
        "F6 · categorias excluyentes (P1 x A1)",
        "P1",
        "V1812 seg_social 1; V1813 idclasadmi 4,5",
        "regimen contributivo con entidad especial o exceptuada",
        ("seg_social", "idclasadmi"),
        lambda f, c: _regimen(f, {1}, {4, 5}),
    ),
    Candidata(
        "K22",
        "NUEVA · presencia condicional (P1 x A1)",
        "P1",
        "V1783 sit_parto 3 'Otro'; V1784 otro_sit",
        "'otro sitio, cual' diligenciado sin que el sitio sea 'Otro'",
        ("sit_parto", "otro_sit"),
        _k22,
    ),
    Candidata(
        "K23",
        "NUEVA · presencia condicional (P1 x A1)",
        "P1",
        "V1809 n_hijosv; V1810 fecha_nacm",
        "fecha del hijo anterior con un solo hijo nacido vivo",
        ("n_hijosv", "fecha_nacm"),
        _k23,
    ),
    Candidata(
        "K24",
        "NUEVA · presencia condicional (P1 x A1)",
        "P1",
        "V1805 codpres; V1806 codptore",
        "residencia en el extranjero con departamento colombiano",
        ("codpres", "codptore"),
        _k24,
    ),
    Candidata(
        "K25",
        "orden temporal (P1 x A1)",
        "P1",
        "V1810 fecha_nacm; V1788 ano; V1789 mes",
        "hijo anterior nacido despues del nacimiento actual",
        ("fecha_nacm", "ano", "mes"),
        _k25,
    ),
]


def contexto() -> dict:
    ctx: dict = {}
    ruta = Path("data/raw/divipola.csv")
    if ruta.exists():
        t = pd.read_csv(ruta, dtype=str)
        ctx["divipola"] = {(int(d), int(m)) for d, m in zip(t["cod_dpto"], t["cod_munic"])}
        ctx["departamentos"] = {d for d, _ in ctx["divipola"]}
    try:
        import pycountry

        ctx["iso"] = {int(c.numeric) for c in pycountry.countries}
    except ImportError:
        pass
    return ctx


def diagnostico(frame: pd.DataFrame) -> None:
    print("Formato de campos sin categorias en el DDI (muestra de valores):")
    for campo in ("fecha_nacm", "codpres", "otro_sit", "edad_padre", "ultcurmad"):
        vals = frame[campo].dropna()
        print(f"  {campo:<11} no nulos {len(vals):>6}  ejemplos {vals.drop_duplicates().head(5).tolist()}")


def main() -> int:
    if not ENTRADA.exists():
        print(f"Falta {ENTRADA}: correr antes `make prepare-eevv`.", file=sys.stderr)
        return 1
    frame = pd.read_parquet(ENTRADA)
    ctx = contexto()
    diagnostico(frame)
    filas = []
    for k in CANDIDATAS:
        faltan = [r for r in k.requiere if r not in ctx]
        if faltan:
            filas.append(
                dict(
                    id=k.id,
                    evaluables=0,
                    violan=0,
                    tasa=0.0,
                    patrones="",
                    nota=f"falta {','.join(faltan)}",
                    descripcion=k.descripcion,
                )
            )
            continue
        campos = list(k.campos)
        evaluables, violan = 0, []
        for valores in frame[campos].itertuples(index=False, name=None):
            estado = k.predicado(dict(zip(campos, valores)), ctx)
            if estado is None:
                continue
            evaluables += 1
            if estado:
                violan.append(valores)
        patrones = pd.Series(violan).value_counts().head(3).to_dict() if violan else {}
        filas.append(
            dict(
                id=k.id,
                evaluables=evaluables,
                violan=len(violan),
                tasa=len(violan) / evaluables if evaluables else 0.0,
                patrones="; ".join(f"{p}x{n}" for p, n in patrones.items()),
                nota="",
                descripcion=k.descripcion,
            )
        )
    tabla = pd.DataFrame(filas)
    tabla["lectura"] = tabla.apply(
        lambda r: (
            r["nota"]
            or (
                "sin poblacion" if r["evaluables"] < 100 else "REVISAR" if r["tasa"] > UMBRAL else "candidata"
            )
        ),
        axis=1,
    )
    SALIDA.parent.mkdir(parents=True, exist_ok=True)
    tabla.to_csv(SALIDA, index=False)
    pd.set_option("display.width", 200, "display.max_colwidth", 45)
    print()
    print(tabla[["id", "evaluables", "violan", "tasa", "lectura", "patrones"]].to_string(index=False))
    print(f"\n-> {SALIDA}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
