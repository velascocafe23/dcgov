"""Pruebas del analisis de sensibilidad del criterio de acierto.

El caso de referencia (`LEDGER`, `CAMPOS`, `DETECCIONES`) esta construido para
que todas las cifras salgan a mano: cinco unidades de verdad-terreno, tres de
una instancia de tres campos y dos de una instancia de un campo, mas una trampa.
Cada aserto escribe la fraccion en vez del decimal para que la cuenta quede a
la vista y un cambio de criterio no pase como redondeo.
"""

from __future__ import annotations

import importlib.util
import json
from itertools import combinations
from pathlib import Path

import pandas as pd
import pytest

from dcgov.evaluation import (
    campos_declarados,
    campos_no_declarados,
    comparar,
    cota_desde_corrida,
    premisa_de_la_cota,
    tabla_por_instancia,
    tabla_resumen,
)
from dcgov.injection.ledger import ROW_LEVEL, Entry, Ledger
from dcgov.seeds import rng

B6 = "B6_cesarea_partera_domicilio"
A2 = "A2_valor_fuera_de_dominio"

# Tres corrupciones de B6, siempre sobre tipo_parto, y dos de A2 sobre sexo.
LEDGER = Ledger(
    [
        Entry(1, "tipo_parto", "E02_contradiccion_entre_campos", "1", "2", instance=B6),
        Entry(2, "tipo_parto", "E02_contradiccion_entre_campos", "1", "2", instance=B6),
        Entry(3, "tipo_parto", "E02_contradiccion_entre_campos", "1", "2", instance=B6),
        Entry(4, "sexo", "E01_valor_fuera_de_dominio", "1", "4", instance=A2),
        Entry(5, "sexo", "E01_valor_fuera_de_dominio", "2", "7", instance=A2),
        Entry(9, "*", "TRAP", is_trap=True),
    ]
)
CAMPOS = {B6: ("tipo_parto", "aten_par", "sit_parto"), A2: ("sexo",)}

# (1, aten_par) es el caso en disputa: columna hermana dentro de B6.
# (7, peso_nac) es falso positivo sobre fila limpia; (9, sexo) cae en la trampa.
DETECCIONES = [(1, "aten_par"), (2, "tipo_parto"), (4, "sexo"), (7, "peso_nac"), (9, "sexo")]

N_FILAS = 100
LIMPIAS = N_FILAS - 5  # 95: las cinco filas con verdad-terreno salen del denominador


@pytest.fixture
def caso():
    return comparar(LEDGER, DETECCIONES, tool="L1", n_rows=N_FILAS, campos=CAMPOS)


def test_campos_vacios_hacen_coincidir_los_dos_criterios():
    """Sin mapa de campos no hay relajacion: la objecion del revisor no aplica."""
    for campos in ({}, None):
        s = comparar(LEDGER, DETECCIONES, tool="L1", n_rows=N_FILAS, campos=campos)
        resumen = s.resumen()
        assert (resumen["delta"] == 0).all()
        assert s.relajado.recall == s.estricto.recall
        assert s.relajado.precision == s.estricto.precision
        assert s.relajado.types_covered == s.estricto.types_covered


def test_columna_hermana_cuenta_en_el_relajado_y_no_en_el_estricto():
    """El nucleo de la objecion: la misma deteccion vale o no segun el criterio."""
    solo_hermana = comparar(LEDGER, [(1, "aten_par")], tool="L1", n_rows=N_FILAS, campos=CAMPOS)
    assert solo_hermana.relajado.recall == 1 / 5
    assert solo_hermana.estricto.recall == 0.0
    por_instancia = solo_hermana.por_instancia().set_index("tipo")
    assert por_instancia.loc[B6, "aciertos_relajado"] == 1
    assert por_instancia.loc[B6, "aciertos_estricto"] == 0
    assert por_instancia.loc[B6, "delta_aciertos"] == 1


def test_cifras_del_caso_de_referencia(caso):
    """Caso a lapiz. Cinco unidades; relajado acierta 1, 2 y 4; estricto solo 2 y 4."""
    rel, est = caso.relajado, caso.estricto

    assert rel.recall == 3 / 5
    assert est.recall == 2 / 5

    # Cinco detecciones. Invalidas: la trampa y la fila limpia para el relajado;
    # tambien (1, aten_par) para el estricto.
    assert rel.n_detections == est.n_detections == 5
    assert rel.precision == 3 / 5
    assert est.precision == 2 / 5

    # La tasa de FP es por fila y (1, aten_par) cae en una fila con verdad-terreno:
    # no entra al numerador. Por eso esta cifra NO se mueve, y eso es un resultado.
    assert rel.false_positive_rate == 2 / LIMPIAS
    assert est.false_positive_rate == 2 / LIMPIAS
    assert rel.trap_false_positive_rate == est.trap_false_positive_rate == 1.0

    # Cobertura con umbral 0.5: B6 pasa a 2/3 en relajado y cae a 1/3 en estricto.
    assert (rel.types_covered, est.types_covered) == (2, 1)
    assert rel.types_total == est.types_total == 2


def test_el_detalle_por_instancia_dice_cuanto_se_mueve_cada_una(caso):
    tabla = caso.por_instancia().set_index("tipo")
    assert tabla.loc[B6, ["n_injected", "aciertos_relajado", "aciertos_estricto"]].tolist() == [3, 2, 1]
    assert tabla.loc[B6, "delta_recall"] == pytest.approx(1 / 3)
    assert tabla.loc[B6, "campos_declarados"] == 3
    assert bool(tabla.loc[B6, "cubierta_relajado"]) and not bool(tabla.loc[B6, "cubierta_estricto"])

    # La instancia de un solo campo no puede moverse: es el contraste que
    # sostiene la respuesta al revisor.
    assert tabla.loc[A2, ["aciertos_relajado", "aciertos_estricto"]].tolist() == [1, 1]
    assert tabla.loc[A2, "delta_aciertos"] == 0
    assert tabla.loc[A2, "campos_declarados"] == 1


def test_el_denominador_no_cambia_entre_criterios(caso):
    """Si las unidades cambiaran, los dos recall no serian comparables."""
    resumen = caso.resumen().set_index("metrica")
    assert resumen.loc["Unidades de verdad-terreno", "delta"] == 0
    assert resumen.loc["Unidades de verdad-terreno", "relajado"] == 5
    assert resumen.loc["Instancias evaluadas", "delta"] == 0
    assert resumen.loc["Detecciones", "delta"] == 0


def test_el_resumen_trae_toda_cifra_publicada(caso):
    """La tabla comparativa de la sustentacion no puede quedar a medias."""
    metricas = set(caso.resumen()["metrica"])
    assert {
        "Recall",
        "Precision",
        "FP (filas limpias)",
        "FP sobre trampas",
        "Instancias cubiertas",
        "Detecciones",
    } <= metricas


def _universo(columnas):
    """Pares (fila, columna) con filas corrompidas, limpias y la trampa."""
    return [(f, c) for f in (1, 3, 4, 9) for c in columnas]


UNIVERSO_CHICO = _universo(("tipo_parto", "aten_par", "sexo"))
UNIVERSO_ANCHO = _universo(("tipo_parto", "aten_par", "sit_parto", "sexo", "peso_nac"))


def _monotona(pares) -> None:
    s = comparar(LEDGER, list(pares), tool="x", n_rows=N_FILAS, campos=CAMPOS)
    assert s.relajado.recall >= s.estricto.recall, pares
    assert s.relajado.types_covered >= s.estricto.types_covered, pares
    assert (s.por_instancia()["delta_aciertos"] >= 0).all(), pares


@pytest.mark.parametrize("k", [0, 1, 2, 3])
def test_el_relajado_nunca_acierta_menos_que_el_estricto(k):
    """Propiedad del criterio: las columnas admitidas del relajado contienen las del estricto.

    Se recorre todo subconjunto de hasta tres detecciones sobre un universo de
    filas corrompidas, limpias y de trampa. Si alguna combinacion diera relajado
    por debajo de estricto, hay un defecto: o `evaluate` dejo de construir el
    conjunto admitido como una union, o el ledger anota corrupciones fuera de
    los campos de su instancia (lo que `campos_no_declarados` detecta aparte).
    """
    for pares in combinations(UNIVERSO_CHICO, k):
        _monotona(pares)


def test_la_monotonia_aguanta_conjuntos_grandes_de_detecciones():
    """Muestra de subconjuntos mayores, con la semilla del proyecto: ningun azar sin registrar."""
    g = rng("tests:sensibilidad:monotonia")
    for _ in range(120):
        k = int(g.integers(4, 9))
        indices = g.choice(len(UNIVERSO_ANCHO), size=k, replace=False)
        _monotona([UNIVERSO_ANCHO[i] for i in indices])


def test_anotaciones_de_fila_completa_no_se_mueven():
    """Un duplicado no tiene celda culpable: los dos criterios lo cuentan igual."""
    ledger = Ledger([Entry(11, ROW_LEVEL, "E09_duplicado_semantico", instance="A4_duplicado_exacto")])
    campos = {"A4_duplicado_exacto": ("row_id",)}
    s = comparar(ledger, [(11, "cualquiera")], tool="dup", n_rows=50, campos=campos)
    assert s.relajado.recall == s.estricto.recall == 1.0
    assert (s.resumen()["delta"] == 0).all()


def test_corrupcion_fuera_de_los_campos_declarados_se_reporta():
    """Unica grieta de la monotonia, y se nombra en vez de taparse."""
    ledger = Ledger([Entry(1, "peso_nac", "E02_contradiccion_entre_campos", instance=B6)])
    assert campos_no_declarados(ledger, CAMPOS) == [(B6, "peso_nac")]
    assert campos_no_declarados(LEDGER, CAMPOS) == []

    # Con el ledger incoherente, el relajado deja de contener al estricto: la
    # celda corrompida no esta entre las columnas que la instancia declara.
    s = comparar(ledger, [(1, "peso_nac")], tool="incoherente", n_rows=50, campos=CAMPOS)
    assert s.estricto.recall == 1.0
    assert s.relajado.recall == 0.0


def test_las_trampas_no_dependen_del_criterio():
    s = comparar(LEDGER, [(9, "sexo"), (9, "tipo_parto")], tool="ruidosa", n_rows=N_FILAS, campos=CAMPOS)
    assert s.relajado.trap_false_positive_rate == s.estricto.trap_false_positive_rate == 1.0


def test_detecciones_perezosas_se_consumen_una_sola_vez():
    """Un generador agotado dejaba la segunda rama en cero y fabricaba un delta."""
    s = comparar(LEDGER, (d for d in DETECCIONES), tool="gen", n_rows=N_FILAS, campos=CAMPOS)
    assert s.relajado.n_detections == s.estricto.n_detections == 5


def test_tablas_de_varias_lineas_base_llevan_la_herramienta_al_frente():
    a = comparar(LEDGER, [(1, "aten_par")], tool="L1", n_rows=N_FILAS, campos=CAMPOS)
    b = comparar(LEDGER, [(2, "tipo_parto")], tool="L2", n_rows=N_FILAS, campos=CAMPOS)
    resumen = tabla_resumen([a, b])
    assert list(resumen.columns)[:2] == ["Herramienta", "metrica"]
    assert set(resumen["Herramienta"]) == {"L1", "L2"}
    detalle = tabla_por_instancia([a, b])
    assert list(detalle.columns)[0] == "Herramienta"
    assert len(detalle) == 4  # dos instancias por linea base

    assert tabla_resumen([]).empty and tabla_por_instancia([]).empty


def test_campos_declarados_descuenta_el_comodin_de_fila():
    assert campos_declarados(CAMPOS, B6) == 3
    assert campos_declarados(CAMPOS, A2) == 1
    assert campos_declarados({A2: ("sexo", ROW_LEVEL)}, A2) == 1
    assert campos_declarados(None, B6) == 0
    assert campos_declarados(CAMPOS, "instancia_que_no_existe") == 0


# --------------------------------------------------------------------------
# El guion de punta a punta. El ledger de la corrida real no esta versionado
# (`data/` entra completo en .gitignore), asi que la unica forma honesta de
# probar el instrumento es montarle una corrida sintetica con la misma forma:
# detecciones_<linea>.csv, notas.json, ledger y nativas.
# --------------------------------------------------------------------------

GUION = Path(__file__).resolve().parents[1] / "experiments/eevv_2023/sensibilidad.py"
A1 = "A1_nulo_campo_obligatorio"  # campos=("peso_nac",) en el registro real


def cargar_guion():
    spec = importlib.util.spec_from_file_location("eevv_sensibilidad", GUION)
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


@pytest.fixture
def corrida_sintetica(tmp_path):
    """Dos corrupciones de B6 sobre tipo_parto y una de A1 sobre peso_nac."""
    ledger = Ledger(
        [
            Entry(1, "tipo_parto", "E02_contradiccion_entre_campos", "1", "2", instance=B6),
            Entry(2, "tipo_parto", "E02_contradiccion_entre_campos", "1", "2", instance=B6),
            Entry(3, "peso_nac", "E11_anulacion_de_valor", "3200", None, instance=A1),
            Entry(9, ROW_LEVEL, "C1_trampa", is_trap=True),
        ]
    )
    ledger.save(tmp_path / "ledger.csv")
    (tmp_path / "nativas.csv").write_text("row_id\n77\n", encoding="utf-8")
    corrida = tmp_path / "corrida"
    corrida.mkdir()
    # (1, aten_par) es columna hermana de B6: cuenta relajado, no estricto.
    (corrida / "detecciones_L1.csv").write_text("row_id,column\n1,aten_par\n3,peso_nac\n", encoding="utf-8")
    json.dump(
        {"n_filas": 100, "ledger_checksum": ledger.checksum()},
        open(corrida / "notas.json", "w"),
    )
    return tmp_path


def test_el_guion_sin_ledger_sale_distinto_de_cero_y_dice_como_regenerarlo(
    tmp_path, corrida_sintetica, capsys
):
    """La restriccion dura: sin verdad-terreno no hay cifras, y se dice en voz alta."""
    guion = cargar_guion()
    codigo = guion.main(
        [
            "--corrida",
            str(corrida_sintetica / "corrida"),
            "--ledger",
            str(tmp_path / "no_existe_ledger.csv"),
            "--nativas",
            str(corrida_sintetica / "nativas.csv"),
        ]
    )
    assert codigo != 0
    error = capsys.readouterr().err
    assert guion.ORDEN_REGENERAR in error
    assert "no_existe_ledger.csv" in error


def test_el_guion_rechaza_un_ledger_que_no_es_el_de_la_corrida(corrida_sintetica, capsys):
    """Un ledger con otro checksum describe otra corrupcion: comparar seria inventar."""
    corrida = corrida_sintetica / "corrida"
    notas = json.loads((corrida / "notas.json").read_text(encoding="utf-8"))
    notas["ledger_checksum"] = "0" * 64
    (corrida / "notas.json").write_text(json.dumps(notas), encoding="utf-8")

    guion = cargar_guion()
    codigo = guion.main(
        [
            "--corrida",
            str(corrida),
            "--ledger",
            str(corrida_sintetica / "ledger.csv"),
            "--nativas",
            str(corrida_sintetica / "nativas.csv"),
        ]
    )
    assert codigo == 3
    assert "no es el de la corrida" in capsys.readouterr().err


def test_el_guion_corre_de_punta_a_punta_sobre_una_corrida_sintetica(corrida_sintetica, capsys):
    """Tres unidades: relajado acierta B6 fila 1 y A1; estricto solo A1."""
    guion = cargar_guion()
    salida = corrida_sintetica / "sensibilidad.csv"
    codigo = guion.main(
        [
            "--corrida",
            str(corrida_sintetica / "corrida"),
            "--ledger",
            str(corrida_sintetica / "ledger.csv"),
            "--nativas",
            str(corrida_sintetica / "nativas.csv"),
            "--salida",
            str(salida),
        ]
    )
    assert codigo == 0

    resumen = pd.read_csv(salida).set_index("metrica")
    assert resumen.loc["Recall", "relajado"] == pytest.approx(2 / 3)
    assert resumen.loc["Recall", "estricto"] == pytest.approx(1 / 3)
    assert resumen.loc["Recall", "delta"] == pytest.approx(1 / 3)
    assert resumen.loc["Unidades de verdad-terreno", "delta"] == 0
    assert resumen.loc["Detecciones", "relajado"] == 2

    detalle = pd.read_csv(salida.with_name("sensibilidad_por_instancia.csv")).set_index("tipo")
    assert detalle.loc[B6, "campos_declarados"] == 3
    assert detalle.loc[B6, "delta_aciertos"] == 1
    assert detalle.loc[A1, "campos_declarados"] == 1
    assert detalle.loc[A1, "delta_aciertos"] == 0
    assert "L1: recall 66.7% relajado vs 33.3% estricto" in capsys.readouterr().out


# ------------------------------------------------------- la cota, y la premisa que la sostiene


def test_la_cota_cuenta_las_instancias_multicampo_con_aciertos():
    """Las cuatro mutaciones del cuerpo de la cota que la auditoria dejo vivas."""
    tabla = pd.DataFrame(
        [
            {"tipo": "uno", "n_detected": 50},  # un campo, con aciertos
            {"tipo": "dos", "n_detected": 0},  # dos campos, sin aciertos
            {"tipo": "tres", "n_detected": 7},  # tres campos, con aciertos
        ]
    )
    campos = {"uno": ("a",), "dos": ("a", "b"), "tres": ("a", "b", "c")}
    cota = cota_desde_corrida(tabla, campos, "L")
    assert cota.instancias == 3
    assert cota.multicampo == 2, "dos y tres; `uno` tiene un solo campo"
    assert cota.multicampo_con_aciertos == 1, "solo `tres`"
    assert cota.aciertos_en_multicampo == 7
    assert cota.delta_posible is True


def test_una_instancia_multicampo_sin_aciertos_no_puede_mover_nada():
    tabla = pd.DataFrame([{"tipo": "dos", "n_detected": 0}])
    cota = cota_desde_corrida(tabla, {"dos": ("a", "b")}, "L")
    assert cota.multicampo == 1 and cota.multicampo_con_aciertos == 0
    assert cota.delta_posible is False
    assert "coinciden" in str(cota)


def test_un_solo_acierto_en_una_multicampo_basta_para_que_la_cota_no_zanje():
    """Si bastara con dos, la cota daria por zanjado un caso que puede moverse."""
    tabla = pd.DataFrame([{"tipo": "dos", "n_detected": 1}])
    cota = cota_desde_corrida(tabla, {"dos": ("a", "b")}, "L")
    assert cota.delta_posible is True
    assert "PUEDE mover" in str(cota)


def test_la_cota_sin_registro_no_zanja_nada():
    """Sin campos, `clasificar` usa la columna anotada por los dos caminos y los
    criterios coinciden; pero la cota no puede afirmarlo de una corrida cuyo
    registro no recibio, y no debe inventarse que lo sabe."""
    tabla = pd.DataFrame([{"tipo": "dos", "n_detected": 5}])
    assert cota_desde_corrida(tabla, None, "L").multicampo == 0


def test_la_cota_exige_las_columnas_que_dice_leer():
    with pytest.raises(ValueError, match="no trae"):
        cota_desde_corrida(pd.DataFrame([{"tipo": "x"}]), {}, "L")


# --- la premisa


def test_la_premisa_se_cumple_en_el_plan_del_experimento():
    """La cota de la corrida publicada vale porque esto es cierto, y por eso se
    comprueba aqui y no se supone."""
    import yaml

    from dcgov.cli import campos_por_instancia, cargar_registro

    raiz = Path(__file__).resolve().parents[1]
    plan = yaml.safe_load((raiz / "experiments/eevv_2023/config.yaml").read_text())["plan"]
    campos = campos_por_instancia(cargar_registro("dcgov.taxonomies.eevv_nacimientos_2023"))
    assert premisa_de_la_cota(plan, campos) == []


def test_un_plan_que_corrompe_una_columna_que_su_instancia_no_declara_rompe_la_premisa():
    """El contraejemplo que la auditoria midio: con la contencion rota, una
    instancia de UN SOLO campo mueve recall, y la cota ni siquiera la cuenta."""
    plan = [{"strategy": "E01", "instance": "X", "column": "b", "n": 1}]
    faltas = premisa_de_la_cota(plan, {"X": ("a",)})
    assert len(faltas) == 1 and "no declara" in faltas[0]


def test_la_premisa_mira_tambien_las_combinaciones():
    """Una estrategia de combinacion anota cualquiera de las columnas que la
    combinacion nombra, no solo una `column`: mirar solo `column` dejaria la
    premisa sin comprobar en las nueve instancias de contradiccion entre campos,
    que son justo las que la cota tiene que poder juzgar."""
    plan = [{"strategy": "E05", "instance": "X", "combinaciones": [{"a": "1", "z": "2"}], "n": 1}]
    faltas = premisa_de_la_cota(plan, {"X": ("a", "b")})
    assert len(faltas) == 1 and "z" in faltas[0]
    assert premisa_de_la_cota(plan, {"X": ("a", "z")}) == []


def test_un_bloque_excluido_no_entra_en_la_premisa():
    plan = [{"strategy": "E01", "instance": "X", "column": "b", "n": 1, "excluir": True}]
    assert premisa_de_la_cota(plan, {"X": ("a",)}) == []


def test_una_instancia_sin_campos_declarados_no_puede_romper_la_premisa():
    """Sin campos, los dos criterios usan la columna anotada: coinciden por
    construccion y no hay contencion que exigir."""
    plan = [{"strategy": "E01", "instance": "X", "column": "b", "n": 1}]
    assert premisa_de_la_cota(plan, {}) == []
