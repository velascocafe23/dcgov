"""Que el manifiesto exija a cada linea lo que a esa linea se le puede exigir."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from dcgov.reproducibilidad import (
    DETERMINISTA,
    SHA256_FUENTE,
    cifras_de_corrida,
    construir,
    entorno,
    huella,
    verificar,
)

RAIZ = Path(__file__).resolve().parents[1]
CORRIDA = "docs/resultados/sesion4"


def arbol(
    tmp_path: Path, *, recall_l1: float = 0.3552, recall_l2: float = 0.0968, suma: str = "09c89895"
) -> Path:
    """Un arbol minimo con una entrada versionada y una corrida."""
    (tmp_path / "docs" / "resultados" / "corrida").mkdir(parents=True)
    (tmp_path / "docs" / "preregistro.md").write_text("lo que se fijo antes de medir\n")
    corrida = tmp_path / "docs" / "resultados" / "corrida"
    (corrida / "notas.json").write_text(json.dumps({"ledger_checksum": suma, "n_filas": 50101}))
    (corrida / "comparativa.csv").write_text(
        "Herramienta,Recall,Precision,FP (filas limpias),FP sobre trampas,Tipos cubiertos,Detecciones\n"
        f"L1,{recall_l1},0.564,0.0092,0.0,11/31,1954\n"
        f"L2,{recall_l2},1.0,0.0,0.0,3/31,300\n"
    )
    return tmp_path


def manifiesto_de(arbol_: Path) -> dict:
    return construir(arbol_, "docs/resultados/corrida")


def test_la_suma_de_la_fuente_primaria_es_la_que_verifica_la_preparacion():
    """Repetida a proposito en dos sitios; si se separan, el manifiesto miente."""
    texto = (RAIZ / "experiments" / "eevv_2023" / "prepare.py").read_text()
    assert SHA256_FUENTE in texto


def test_el_manifiesto_del_proyecto_describe_la_corrida_publicada():
    datos = construir(RAIZ, CORRIDA)
    assert datos["resultados"]["ledger_checksum"].startswith("09c89895")
    assert set(datos["resultados"]["lineas"]) == {"L1", "L2", "L3"}
    assert datos["entradas"]["docs/fuentes/COL-DANE-EEVV-2023.xml"]["sha256"]


def test_el_proyecto_se_verifica_contra_su_propio_manifiesto():
    """La prueba que impide que el manifiesto se quede atras del arbol."""
    fichero = RAIZ / "docs" / "resultados" / "manifiesto.json"
    if not fichero.exists():
        pytest.skip("sin manifiesto: correr `make manifiesto`")
    informe = verificar(json.loads(fichero.read_text()), RAIZ)
    assert informe.reproducido, str(informe)


def test_un_arbol_identico_se_declara_reproducido(tmp_path):
    base = arbol(tmp_path)
    assert verificar(manifiesto_de(base), base).reproducido


def test_una_entrada_distinta_se_informa_antes_que_las_cifras(tmp_path):
    base = arbol(tmp_path)
    manifiesto = manifiesto_de(base)
    (base / "docs" / "preregistro.md").write_text("otra cosa\n")
    informe = verificar(manifiesto, base)
    assert not informe.reproducido
    assert any("preregistro" in d and "la entrada cambio" in d for d in informe.discrepancias)


def test_una_linea_determinista_que_se_mueve_es_un_defecto(tmp_path):
    """L1 sale de un corpus congelado por un camino sin azar: no hay tolerancia."""
    base = arbol(tmp_path)
    manifiesto = manifiesto_de(base)
    arbol(base_nuevo := (tmp_path / "otro"), recall_l1=0.3553)
    informe = verificar(manifiesto, base_nuevo)
    assert any("L1.recall" in d and "determinista" in d for d in informe.discrepancias)


def test_una_linea_con_modelo_que_se_mueve_poco_sigue_siendo_la_misma_conclusion(tmp_path):
    """L2 pide reglas a un modelo: exigirle coincidencia exacta declararia
    irreproducible lo que funciona."""
    base = arbol(tmp_path)
    manifiesto = manifiesto_de(base)
    arbol(nuevo := (tmp_path / "otro"), recall_l2=0.0968 + 0.02)
    informe = verificar(manifiesto, nuevo)
    assert informe.reproducido, str(informe)
    assert any("L2.recall" in x for x in informe.dentro_de_tolerancia)


def test_una_linea_con_modelo_que_se_mueve_mucho_si_es_discrepancia(tmp_path):
    base = arbol(tmp_path)
    manifiesto = manifiesto_de(base)
    arbol(nuevo := (tmp_path / "otro"), recall_l2=0.60)
    informe = verificar(manifiesto, nuevo)
    assert not informe.reproducido
    assert any("L2.recall" in d and "tolerancia" in d for d in informe.discrepancias)


def test_otra_verdad_terreno_invalida_la_comparacion_completa(tmp_path):
    """Dos ledgers distintos no son la misma medicion repetida: son dos preguntas."""
    base = arbol(tmp_path)
    manifiesto = manifiesto_de(base)
    arbol(nuevo := (tmp_path / "otro"), suma="ffffffff")
    informe = verificar(manifiesto, nuevo)
    assert any("ledger_checksum" in d and "ninguna" in d for d in informe.discrepancias)


def test_una_corrida_ausente_no_se_declara_reproducida(tmp_path):
    base = arbol(tmp_path)
    manifiesto = manifiesto_de(base)
    (base / "docs" / "resultados" / "corrida" / "comparativa.csv").unlink()
    informe = verificar(manifiesto, base)
    assert not informe.reproducido
    assert any("comparativa.csv" in a for a in informe.ausentes)


def test_cada_linea_declara_si_admite_coincidencia_exacta():
    cifras = cifras_de_corrida(RAIZ / CORRIDA)
    for linea, datos in cifras["lineas"].items():
        assert datos["determinista"] == DETERMINISTA[linea]
    assert cifras["lineas"]["L1"]["determinista"] is True
    assert cifras["lineas"]["L2"]["determinista"] is False


def test_el_entorno_queda_registrado_con_lo_que_explica_una_diferencia():
    datos = entorno()
    assert datos["python"].count(".") == 2
    assert "pandas" in datos["paquetes"]
    assert "commit" in datos


def test_la_huella_es_de_contenido_y_no_de_ruta(tmp_path):
    (a := tmp_path / "a.txt").write_text("igual")
    (b := tmp_path / "b.txt").write_text("igual")
    assert huella(a) == huella(b)
