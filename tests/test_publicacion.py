"""Que la salida de una corrida se convierta en filas publicables sin inventar nada."""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
import pytest

from dcgov.resultados.publicacion import (
    ORIGEN_DE_LINEA,
    momento_de_corrida,
    publicar,
    publicar_varias,
)

CORRIDA_REAL = Path(__file__).resolve().parents[1] / "docs" / "resultados" / "sesion4"


def corrida_sintetica(
    tmp_path: Path,
    nombre: str = "20261003T013000Z",
    *,
    cubiertas: int = 2,
    suma: str = "abc123",
    declarado: str | None = None,
) -> Path:
    """Una corrida minima en disco: dos lineas, tres instancias, un ledger."""
    ruta = tmp_path / nombre
    ruta.mkdir()
    (ruta / "notas.json").write_text(json.dumps({"ledger_checksum": suma, "n_filas": 1000}))
    pd.DataFrame(
        [
            {
                "Herramienta": "L1",
                "Recall": 0.5,
                "Precision": 0.6,
                "FP (filas limpias)": 0.01,
                "FP sobre trampas": 0.0,
                "Tipos cubiertos": declarado or f"{cubiertas}/3",
                "Detecciones": 120,
            },
            {
                "Herramienta": "L3",
                "Recall": 0.2,
                "Precision": 1.0,
                "FP (filas limpias)": 0.0,
                "FP sobre trampas": 0.0,
                "Tipos cubiertos": "1/3",
                "Detecciones": 30,
            },
        ]
    ).to_csv(ruta / "comparativa.csv", index=False)
    for linea, cubre in (("L1", cubiertas), ("L3", 1)):
        pd.DataFrame(
            [
                {
                    "tipo": f"A{i}_falla",
                    "estrategias": "E01",
                    "n_injected": 100,
                    "n_detected": 100 if i <= cubre else 0,
                    "recall": 1.0 if i <= cubre else 0.0,
                    "covered": i <= cubre,
                }
                for i in (1, 2, 3)
            ]
        ).to_csv(ruta / f"por_instancia_{linea}.csv", index=False)
    return ruta


def test_momento_sale_del_nombre_del_directorio():
    assert momento_de_corrida("20261003T013000Z").year == 2026
    assert momento_de_corrida("20261003T013000Z").hour == 1


def test_un_nombre_sin_fecha_no_tira_la_corrida():
    """`docs/resultados/sesion4` no se puede fechar y vale mas publicarla sin fecha."""
    assert momento_de_corrida("sesion4") is None


def test_la_suma_del_ledger_viaja_en_todas_las_filas(tmp_path):
    """Es la columna que impide comparar dos mediciones de cosas distintas."""
    publicacion = publicar(corrida_sintetica(tmp_path, suma="deadbeef"))
    for marco in publicacion:
        assert set(marco["ledger_checksum"]) == {"deadbeef"}


def test_la_cobertura_se_recalcula_y_no_se_parte_del_texto(tmp_path):
    publicacion = publicar(corrida_sintetica(tmp_path, cubiertas=2))
    l1 = publicacion.lineas.set_index("linea").loc["L1"]
    assert (l1["instancias_cubiertas"], l1["instancias_totales"]) == (2, 3)


def test_una_corrida_incoherente_falla_en_vez_de_publicarse(tmp_path):
    """Si `comparativa.csv` y `por_instancia_*.csv` no concuerdan, uno de los dos
    no es de esta corrida, y publicar el promedio de ambos seria peor que fallar."""
    ruta = corrida_sintetica(tmp_path, cubiertas=2, declarado="11/31")
    with pytest.raises(ValueError, match="declara 11/31"):
        publicar(ruta)


def test_cada_linea_publica_que_representa(tmp_path):
    publicacion = publicar(corrida_sintetica(tmp_path))
    origenes = dict(zip(publicacion.lineas["linea"], publicacion.lineas["origen_reglas"]))
    assert origenes["L3"] == ORIGEN_DE_LINEA["L3"]
    assert "sin declarar" not in origenes.values()


def test_una_linea_desconocida_no_rompe_la_publicacion(tmp_path):
    ruta = corrida_sintetica(tmp_path)
    tabla = pd.read_csv(ruta / "comparativa.csv")
    tabla.loc[tabla["Herramienta"] == "L3", "Herramienta"] = "L9"
    tabla.to_csv(ruta / "comparativa.csv", index=False)
    publicacion = publicar(ruta)
    assert publicacion.lineas.set_index("linea").loc["L9", "origen_reglas"] == "sin declarar"


def test_los_campos_que_relaciona_vienen_del_registro(tmp_path):
    """La columna sobre la que descansa la afirmacion central: sin ella el tablero
    muestra cuanta cobertura hay y no de que."""
    campos = {"A1_falla": ("a",), "A2_falla": ("a", "b"), "A3_falla": ("a", "b", "c")}
    publicacion = publicar(corrida_sintetica(tmp_path), campos_por_instancia=campos)
    por_instancia = publicacion.instancias.set_index(["linea", "instancia"])
    assert por_instancia.loc[("L1", "A2_falla"), "campos_que_relaciona"] == 2
    assert por_instancia.loc[("L1", "A3_falla"), "campos_que_relaciona"] == 3


def test_sin_registro_la_aridad_queda_nula_y_no_en_cero(tmp_path):
    """Cero campos y «no se cuantos» son cosas distintas: el tablero agrupa
    «sin declarar» aparte en vez de contarlo como instancia de un campo."""
    publicacion = publicar(corrida_sintetica(tmp_path))
    assert publicacion.instancias["campos_que_relaciona"].isna().all()


def test_varias_corridas_se_unen_en_una_serie(tmp_path):
    a = corrida_sintetica(tmp_path, "20261003T010000Z", suma="aaa")
    b = corrida_sintetica(tmp_path, "20261004T010000Z", suma="bbb")
    publicacion = publicar_varias([a, b])
    assert len(publicacion.corridas) == 2
    assert len(publicacion.lineas) == 4
    assert set(publicacion.lineas["ledger_checksum"]) == {"aaa", "bbb"}


def test_sin_corridas_falla_explicito():
    with pytest.raises(ValueError, match="sin corridas"):
        publicar_varias([])


def test_una_comparativa_sin_las_columnas_esperadas_falla(tmp_path):
    ruta = corrida_sintetica(tmp_path)
    pd.DataFrame([{"Herramienta": "L1"}]).to_csv(ruta / "comparativa.csv", index=False)
    with pytest.raises(ValueError, match="no trae"):
        publicar(ruta)


@pytest.mark.skipif(not (CORRIDA_REAL / "comparativa.csv").exists(), reason="sin la corrida publicada")
def test_la_corrida_publicada_de_la_sesion_4_se_publica_entera():
    """La prueba que importa: la corrida real que cita el informe pasa sin tocarla."""
    publicacion = publicar(CORRIDA_REAL)
    assert set(publicacion.lineas["linea"]) == {"L1", "L2", "L3"}
    l1 = publicacion.lineas.set_index("linea").loc["L1"]
    assert (l1["instancias_cubiertas"], l1["instancias_totales"]) == (11, 31)
    assert l1["recall"] == pytest.approx(0.3552)
    assert len(publicacion.instancias) == 93
    assert publicacion.corridas.iloc[0]["n_filas"] == 50101
    assert publicacion.corridas.iloc[0]["ledger_checksum"].startswith("09c89895")
