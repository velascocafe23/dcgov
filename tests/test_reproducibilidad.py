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
    tmp_path: Path,
    *,
    recall_l1: float = 0.3552,
    recall_l2: float = 0.0968,
    suma: str = "09c89895",
    nombre: str = "corrida",
) -> Path:
    """Un arbol minimo con una entrada versionada y una corrida.

    `nombre` construye la corrida **nueva** de un replicador en otro directorio,
    que es donde cae de verdad (`make recoger DESTINO=...`). La distincion
    importa: sobre la corrida publicada se comprueba ademas la evidencia por
    suma, y sobre una nueva no, porque una corrida nueva de una linea con modelo
    produce legitimamente otros ficheros.
    """
    (tmp_path / "docs" / "resultados" / nombre).mkdir(parents=True)
    (tmp_path / "docs" / "preregistro.md").write_text("lo que se fijo antes de medir\n")
    corrida = tmp_path / "docs" / "resultados" / nombre
    (corrida / "notas.json").write_text(json.dumps({"ledger_checksum": suma, "n_filas": 50101}))
    (corrida / "comparativa.csv").write_text(
        "Herramienta,Recall,Precision,FP (filas limpias),FP sobre trampas,Tipos cubiertos,Detecciones\n"
        f"L1,{recall_l1},0.564,0.0092,0.0,11/31,1954\n"
        f"L2,{recall_l2},1.0,0.0,0.0,3/31,300\n"
    )
    return tmp_path


ENTRADAS_DE_PRUEBA = {"docs/preregistro.md": "lo que se fijo antes de medir"}
"""El arbol sintetico declara las entradas que tiene.

`construir` falla si una entrada declarada no existe -una ruta mal escrita
firmaba la nada y el veredicto salia REPRODUCIDO-, de modo que un arbol de
prueba no puede heredar la lista del proyecto."""


def manifiesto_de(arbol_: Path) -> dict:
    return construir(arbol_, "docs/resultados/corrida", entradas=ENTRADAS_DE_PRUEBA)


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
    arbol(nuevo := (tmp_path / "otro"), recall_l1=0.3553, nombre="mi_corrida")
    informe = verificar(manifiesto, nuevo, "docs/resultados/mi_corrida")
    assert any("L1.recall" in d and "determinista" in d for d in informe.discrepancias)


def test_una_linea_con_modelo_que_se_mueve_poco_sigue_siendo_la_misma_conclusion(tmp_path):
    """L2 pide reglas a un modelo: exigirle coincidencia exacta declararia
    irreproducible lo que funciona."""
    base = arbol(tmp_path)
    manifiesto = manifiesto_de(base)
    arbol(nuevo := (tmp_path / "otro"), recall_l2=0.0968 + 0.02, nombre="mi_corrida")
    informe = verificar(manifiesto, nuevo, "docs/resultados/mi_corrida")
    assert informe.reproducido, str(informe)
    assert any("L2.recall" in x for x in informe.dentro_de_tolerancia)


def test_una_linea_con_modelo_que_se_mueve_mucho_si_es_discrepancia(tmp_path):
    base = arbol(tmp_path)
    manifiesto = manifiesto_de(base)
    arbol(nuevo := (tmp_path / "otro"), recall_l2=0.60, nombre="mi_corrida")
    informe = verificar(manifiesto, nuevo, "docs/resultados/mi_corrida")
    assert not informe.reproducido
    assert any("L2.recall" in d and "tolerancia" in d for d in informe.discrepancias)


def test_otra_verdad_terreno_invalida_la_comparacion_completa(tmp_path):
    """Dos ledgers distintos no son la misma medicion repetida: son dos preguntas."""
    base = arbol(tmp_path)
    manifiesto = manifiesto_de(base)
    arbol(nuevo := (tmp_path / "otro"), suma="ffffffff", nombre="mi_corrida")
    informe = verificar(manifiesto, nuevo, "docs/resultados/mi_corrida")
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


def test_una_linea_que_el_manifiesto_no_declara_no_se_da_por_reproducida(tmp_path):
    """El defecto mas grave que encontro la auditoria de la ronda 7: un L4 con
    recall 0,99 aparecido de la nada pasaba la verificacion sin una queja,
    porque el bucle recorria las lineas declaradas y no las presentes. Es
    exactamente la cifra que el trabajo todavia no tiene."""
    base = arbol(tmp_path)
    manifiesto = manifiesto_de(base)
    nuevo = arbol(tmp_path / "otro", nombre="mi_corrida")
    comparativa = nuevo / "docs" / "resultados" / "mi_corrida" / "comparativa.csv"
    comparativa.write_text(comparativa.read_text() + "L4,0.99,0.99,0.0,0.0,30/31,3100\n")
    informe = verificar(manifiesto, nuevo, "docs/resultados/mi_corrida")
    assert not informe.reproducido
    assert any("L4" in d and "no la declara" in d for d in informe.discrepancias)


def test_un_conteo_no_admite_la_tolerancia_decimal(tmp_path):
    """Cubrir 3 instancias y cubrir 4 son resultados distintos aunque disten
    0,05, y es justo la cifra sobre la que descansa la afirmacion central."""
    base = arbol(tmp_path)
    manifiesto = manifiesto_de(base)
    nuevo = arbol(tmp_path / "otro", nombre="mi_corrida")
    comparativa = nuevo / "docs" / "resultados" / "mi_corrida" / "comparativa.csv"
    comparativa.write_text(comparativa.read_text().replace("3/31,300", "4/31,300"))
    informe = verificar(manifiesto, nuevo, "docs/resultados/mi_corrida")
    assert not informe.reproducido
    assert any("L2.instancias_cubiertas" in d and "conteo" in d for d in informe.discrepancias)


def test_la_evidencia_vaciada_de_la_corrida_publicada_se_detecta(tmp_path):
    """Un resumen que coincide sobre ficheros vaciados no es una reproduccion."""
    base = arbol(tmp_path)
    (base / "docs" / "resultados" / "corrida" / "detecciones.csv").write_text("row_id,column\n1,sexo\n")
    manifiesto = manifiesto_de(base)
    (base / "docs" / "resultados" / "corrida" / "detecciones.csv").write_text("")
    informe = verificar(manifiesto, base)
    assert not informe.reproducido
    assert any("detecciones.csv" in d and "evidencia cambio" in d for d in informe.discrepancias)


def test_una_corrida_nueva_no_tiene_que_repetir_los_ficheros_de_la_publicada(tmp_path):
    """La otra cara: exigir identidad de ficheros a una corrida nueva
    contradiria el regimen de tolerancia que esta misma funcion aplica."""
    base = arbol(tmp_path)
    (base / "docs" / "resultados" / "corrida" / "detecciones.csv").write_text("row_id,column\n1,sexo\n")
    manifiesto = manifiesto_de(base)
    nuevo = arbol(tmp_path / "otro", recall_l2=0.0968 + 0.02, nombre="mi_corrida")
    informe = verificar(manifiesto, nuevo, "docs/resultados/mi_corrida")
    assert informe.reproducido, str(informe)


def test_una_entrada_declarada_que_no_existe_hace_fallar_el_manifiesto(tmp_path):
    """El hueco que una auditoria encontro cambiando una letra del nombre del
    registro de la taxonomia: el manifiesto bajaba de cinco entradas a cuatro,
    firmaba la nada y seguia saliendo REPRODUCIDO."""
    base = arbol(tmp_path)
    with pytest.raises(FileNotFoundError, match="no existen"):
        construir(base, "docs/resultados/corrida", entradas={"docs/no_existe.md": "inventada"})


def test_el_proyecto_declara_entradas_que_existen_todas():
    """Y la misma comprobacion sobre la lista de verdad, que es la que importa."""
    from dcgov.reproducibilidad import ENTRADAS, PENDIENTES

    faltan = [r for r in ENTRADAS if not (RAIZ / r).exists()]
    assert set(faltan) <= set(PENDIENTES), (
        "una entrada que falta y no esta declarada como pendiente es una ruta mal escrita"
    )
