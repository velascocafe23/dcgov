"""La superficie de autoria en veinte segundos, sin red ni Databricks.

    python experiments/demo/run_autoria.py

Reproduce en miniatura el hallazgo que dio forma al framework. Un proponente
escribe dos reglas sobre partos, las dos citando el documento del instrumento y
las dos plausibles. Una es cierta. La otra es la que la sesion 3 encontro falsa
sobre los microdatos del DANE: «los hijos nacidos vivos no pueden superar al
numero de embarazos», que ignora que una madre de gemelos primerizos tiene dos
hijos y un solo embarazo.

El censo contra los datos las separa, y la demostracion es que ninguna de las
dos se distingue de la otra por su procedencia documental: las dos citan. Solo
los datos las distinguen.

No sustituye al experimento sobre EEVV; existe para que cualquiera verifique el
argumento antes de descargar 500 MB de microdatos.
"""

from __future__ import annotations

import textwrap
from pathlib import Path

import pandas as pd

from dcgov.autoria import ContextoBase, ProponenteFijo, Superficie, aplicador_duckdb
from dcgov.contrato import validar
from dcgov.seeds import rng

N = 4_000
SALIDA = Path("data/processed/demo_autoria")

# Documento del instrumento en miniatura, con las tres definiciones que importan.
DOCUMENTO = """\
## n_hijosv (V001)
Etiqueta: Numero de hijos nacidos vivos que ha tenido la madre, incluido el presente
Categorias: 1 = 1 hijo ... 20 = 20 hijos, 99 = Sin informacion

## n_emb (V002)
Etiqueta: Numero de embarazos de la madre, incluido el presente
Categorias: 1 = 1 embarazo ... 20 = 20 embarazos, 99 = Sin informacion

## mul_parto (V003)
Etiqueta: Multiplicidad del embarazo
Categorias: 1 = Simple, 2 = Doble, 3 = Triple, 4 = Cuadruple o mas

## tipo_parto (V004)
Etiqueta: Tipo de parto de este nacimiento
Categorias: 1 = Espontaneo, 2 = Cesarea, 3 = Instrumentado

## aten_par (V005)
Etiqueta: El parto fue atendido por
Categorias: 1 = Medico, 2 = Enfermero(a), 3 = Auxiliar de enfermeria, 5 = Partera

## sit_parto (V006)
Etiqueta: Sitio del parto
Categorias: 1 = Institucion de salud, 2 = Domicilio, 3 = Otro
"""

# Lo que escribe el proponente: dos reglas, las dos con cita del documento.
PROPUESTAS = """\
- descripcion: Un parto por cesarea no puede haber sido atendido por una partera en un domicilio.
  dimension: consistency
  columnas: [tipo_parto, aten_par, sit_parto]
  citas:
    - localizador: V004
      texto: "Tipo de parto de este nacimiento: 2 = Cesarea"
    - localizador: V005
      texto: "El parto fue atendido por: 5 = Partera"
    - localizador: V006
      texto: "Sitio del parto: 2 = Domicilio"
  expresion: "NOT (tipo_parto = '2' AND aten_par = '5' AND sit_parto = '2')"

- descripcion: Los hijos nacidos vivos de una madre no pueden superar a su numero de embarazos.
  dimension: consistency
  columnas: [n_hijosv, n_emb]
  citas:
    - localizador: V001
      texto: "Numero de hijos nacidos vivos que ha tenido la madre, incluido el presente"
    - localizador: V002
      texto: "Numero de embarazos de la madre, incluido el presente"
  expresion: "TRY_CAST(n_hijosv AS INT) <= TRY_CAST(n_emb AS INT)"
"""

# La reformulacion, despues de mirar los registros que el censo devolvio.
REFORMULADA = """\
- descripcion: En un primer embarazo, los hijos nacidos vivos no superan la multiplicidad del parto.
  dimension: consistency
  columnas: [n_hijosv, n_emb, mul_parto]
  citas:
    - localizador: V001
      texto: "Numero de hijos nacidos vivos que ha tenido la madre, incluido el presente"
    - localizador: V002
      texto: "Numero de embarazos de la madre, incluido el presente"
    - localizador: V003
      texto: "Multiplicidad del embarazo: 1 = Simple, 2 = Doble, 3 = Triple"
  expresion: >-
    NOT (n_emb = '1' AND mul_parto IN ('1','2','3') AND n_hijosv <> '99'
    AND TRY_CAST(n_hijosv AS INT) > TRY_CAST(mul_parto AS INT))
"""

COLUMNAS = ("n_hijosv", "n_emb", "mul_parto", "tipo_parto", "aten_par", "sit_parto")


def corpus() -> pd.DataFrame:
    """Corpus limpio: todo valido, con un 3 % de partos multiples.

    Nada aqui esta corrompido. Los registros que la segunda regla marcara son
    madres de gemelos o trillizos en su primer embarazo, que el instrumento
    admite sin reparos.
    """
    g = rng("demo:autoria")
    multiplicidad = g.choice(["1", "2", "3"], size=N, p=[0.97, 0.025, 0.005])
    embarazos = g.integers(1, 6, size=N)
    hijos = [int(e) - 1 + int(m) for e, m in zip(embarazos, multiplicidad)]
    return pd.DataFrame(
        {
            "row_id": [str(i) for i in range(N)],
            "n_hijosv": [str(min(h, 20)) for h in hijos],
            "n_emb": [str(e) for e in embarazos],
            "mul_parto": multiplicidad.tolist(),
            "tipo_parto": g.choice(["1", "2", "3"], size=N, p=[0.6, 0.35, 0.05]).tolist(),
            "aten_par": g.choice(["1", "2", "3", "5"], size=N, p=[0.8, 0.1, 0.07, 0.03]).tolist(),
            "sit_parto": g.choice(["1", "2", "3"], size=N, p=[0.97, 0.02, 0.01]).tolist(),
        }
    )


def _superficie(limpio: pd.DataFrame, propuestas: str) -> Superficie:
    contexto = ContextoBase(
        documento="instrumento-demo.xml",
        fichero="F00",
        texto_ddi=DOCUMENTO,
        columnas=COLUMNAS,
        huella_documento="0" * 64,
    )
    s = Superficie(
        contexto=contexto,
        proponente=ProponenteFijo(textwrap.dedent(propuestas)),
        aplicador=aplicador_duckdb(limpio),
        muestra=f"corpus sintetico de {N:,} filas",
    )
    return s.proponer(localizadores={"V001", "V002", "V003", "V004", "V005", "V006"}).censar()


def main() -> None:
    SALIDA.mkdir(parents=True, exist_ok=True)
    limpio = corpus()
    print(f"corpus limpio: {len(limpio):,} filas, ninguna corrompida\n")

    print("El proponente escribe dos reglas. Las dos citan el documento:\n")
    s = _superficie(limpio, PROPUESTAS)
    cola = pd.DataFrame(s.cola())
    print(
        cola[["n", "columnas", "localizadores", "evaluables", "violaciones", "tasa", "veredicto"]].to_string(
            index=False
        )
    )

    refutada = next(p for p in s.propuestas if (p.censo or {}).get("veredicto") == "revisar")
    print(f"\n  1. {s.propuestas[0].descripcion}")
    censo1 = s.propuestas[0].censo
    print(
        f"     El censo la avala: {censo1['violacionesNativas']} violaciones en {censo1['evaluables']:,} "
        f"registros ({censo1['tasa']:.2%}), por debajo del umbral del {censo1['umbral']:.0%}."
    )
    print(f"\n  2. {refutada.descripcion}")
    print(f"     El censo la refuta: {refutada.censo['violacionesNativas']:,} registros oficiales la violan")
    print("     y ninguno esta corrompido. Son partos multiples.\n")

    s.revisar_automatico("demo", "Revision por el veredicto del censo.")
    print(f"revision: {s.conteo()}\n")

    print("Reformulada con la tercera definicion del documento, la multiplicidad:\n")
    s2 = _superficie(limpio, REFORMULADA).revisar_automatico(
        "demo", "Reformulada tras el censo; sin violaciones."
    )
    buena = s2.propuestas[0]
    print(f"  {buena.descripcion}")
    print(
        f"  evaluables {buena.censo['evaluables']:,} · violaciones {buena.censo['violacionesNativas']} "
        f"· veredicto {buena.censo['veredicto']}\n"
    )

    contrato = s2.publicar("nacimientos_demo", "urn-dcgov-demo", "Demo de la superficie de autoria")
    defectos = validar(contrato)
    (SALIDA / "contrato.yaml").write_text(
        __import__("yaml").safe_dump(contrato, sort_keys=False, allow_unicode=True), encoding="utf-8"
    )
    cola.to_csv(SALIDA / "cola_revision.csv", index=False)

    print(f"contrato publicado con {len(s2.aceptadas)} regla(s): {'valido' if not defectos else defectos}")
    print(f"-> {SALIDA}/contrato.yaml\n")
    print("Las dos reglas citaban el documento. Solo los datos las distinguieron.")


if __name__ == "__main__":
    main()
