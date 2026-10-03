"""La CLI de punta a punta: la ruta que usa `make reproduce-eevv`."""

import hashlib
from pathlib import Path

import pandas as pd
import pytest
import yaml
from conftest import eevv_sintetico

from dcgov import cli
from dcgov.evaluation.adjudicacion import FichaIncompleta
from dcgov.injection.ledger import Entry, Ledger


def test_info_sin_registro(capsys):
    assert cli.main(["info"]) == 0
    salida = capsys.readouterr().out
    assert "E10_unidad_o_escala_incorrecta" in salida


def test_info_con_registro_marca_las_pendientes(capsys):
    assert cli.main(["info", "--registro", "dcgov.taxonomies.eevv_nacimientos_2023"]) == 0
    salida = capsys.readouterr().out
    assert "PENDIENTE] B4_peso_vs_gestacion" in salida
    assert "fuente] B3_ges_doble_codificacion" in salida


def test_cargar_registro_rechaza_modulo_sin_registro():
    with pytest.raises(ValueError):
        cli.cargar_registro("dcgov.seeds")


@pytest.fixture
def experimento(tmp_path):
    frame = eevv_sintetico(800)
    entrada = tmp_path / "eevv.parquet"
    frame.to_parquet(entrada, index=False)
    nativas = tmp_path / "nativas.csv"
    pd.DataFrame({"row_id": ["0", "1"], "instance": ["x", "x"]}).to_csv(nativas, index=False)
    trampas = tmp_path / "trampas.csv"
    Ledger([Entry(row_id=5, column="*", strategy="", is_trap=True, instance="C3")]).save(trampas)
    config = {
        "run_label": "cli",
        "registro": "dcgov.taxonomies.eevv_nacimientos_2023",
        "input": str(entrada),
        "nativas": str(nativas),
        "traps_ledger": str(trampas),
        "output_data": str(tmp_path / "corrupto.parquet"),
        "output_ledger": str(tmp_path / "ledger.csv"),
        "plan": [
            {
                "strategy": "E06_desplazamiento_de_categoria",
                "instance": "B3_ges_doble_codificacion",
                "column": "t_ges_agru_cie",
                "domain": ["1", "2", "3", "4", "5"],
                "n": 15,
            },
            {
                "strategy": "E03_incoherencia_aritmetica",
                "instance": "B4_peso_vs_gestacion",
                "excluir": "sin_fuente",
            },
        ],
    }
    ruta = tmp_path / "config.yaml"
    ruta.write_text(yaml.safe_dump(config), encoding="utf-8")
    return ruta, config


def test_inject_y_evaluate_de_punta_a_punta(experimento, capsys):
    ruta, config = experimento
    assert cli.main(["inject", "--config", str(ruta)]) == 0
    ledger = Ledger.load(config["output_ledger"])
    assert len(ledger.corruptions) == 15
    assert {e.row_id for e in ledger.corruptions}.isdisjoint({"0", "1", "5"})
    assert len(ledger.traps) == 1
    assert "B4_peso_vs_gestacion" not in {e.instance for e in ledger.entries}, "bloque excluido"

    detecciones = ledger.to_frame().loc[lambda f: ~f["is_trap"], ["row_id", "column"]]
    ruta_det = ruta.parent / "det.csv"
    detecciones.to_csv(ruta_det, index=False)
    assert (
        cli.main(
            [
                "evaluate",
                "--ledger",
                config["output_ledger"],
                "--detections",
                str(ruta_det),
                "--tool",
                "oraculo",
                "--n-rows",
                "800",
            ]
        )
        == 0
    )
    assert "recall 100.0%" in capsys.readouterr().out
    assert (
        cli.main(
            [
                "evaluate",
                "--ledger",
                config["output_ledger"],
                "--detections",
                str(ruta_det),
                "--tool",
                "oraculo",
                "--n-rows",
                "800",
                "--nativas",
                config["nativas"],
            ]
        )
        == 0
    )
    assert "precision 100.0%" in capsys.readouterr().out


def test_inject_es_reproducible_por_cli(experimento):
    ruta, config = experimento
    cli.main(["inject", "--config", str(ruta)])
    a = Ledger.load(config["output_ledger"]).checksum()
    cli.main(["inject", "--config", str(ruta)])
    assert Ledger.load(config["output_ledger"]).checksum() == a


def _ledger_v1(tmp_path):
    ruta = tmp_path / "v1.csv"
    fila = {
        "row_id": "1",
        "column": "sexo",
        "error_type": "E06_desplazamiento_de_categoria",
        "original_value": "1",
        "injected_value": "2",
        "is_trap": "False",
        "rationale": "",
    }
    frame = pd.DataFrame([fila])
    frame.to_csv(ruta, index=False)
    payload = frame.astype(str).sort_values(list(frame.columns)).to_csv(index=False).encode()
    return ruta, hashlib.sha256(payload).hexdigest()


def test_ledger_v1_se_lee_y_se_verifica(tmp_path):
    import json

    ruta, firma = _ledger_v1(tmp_path)
    (tmp_path / "v1.csv.meta.json").write_text(json.dumps({"checksum_sha256": firma}))
    ledger = Ledger.load(ruta)
    assert ledger.entries[0].strategy == "E06_desplazamiento_de_categoria"
    assert ledger.entries[0].instance == ""


def test_ledger_v1_alterado_se_rechaza(tmp_path):
    import json

    ruta, _ = _ledger_v1(tmp_path)
    (tmp_path / "v1.csv.meta.json").write_text(json.dumps({"checksum_sha256": "0" * 64}))
    with pytest.raises(ValueError, match="v1"):
        Ledger.load(ruta)


def test_adjudicacion_de_punta_a_punta_por_cli(experimento, capsys):
    """inject -> muestrear-invalidas -> alguien llena la ficha -> precision-ajustada."""
    ruta, config = experimento
    cli.main(["inject", "--config", str(ruta)])
    ledger = Ledger.load(config["output_ledger"])

    # Detecciones de prueba: los aciertos del ledger mas ruido sobre filas limpias.
    aciertos = ledger.to_frame().loc[lambda f: ~f["is_trap"], ["row_id", "column"]]
    ruido = pd.DataFrame({"row_id": [str(700 + i) for i in range(20)], "column": ["sexo"] * 20})
    ruta_det = ruta.parent / "det_mixtas.csv"
    pd.concat([aciertos, ruido]).to_csv(ruta_det, index=False)

    ficha_csv = ruta.parent / "ficha.csv"
    assert (
        cli.main(
            [
                "muestrear-invalidas",
                "--ledger",
                config["output_ledger"],
                "--detections",
                str(ruta_det),
                "--tool",
                "LP",
                "--corpus",
                config["output_data"],
                "--salida",
                str(ficha_csv),
            ]
        )
        == 0
    )
    salida = capsys.readouterr().out
    assert "invalidas" in salida and "ficha ->" in salida
    assert ficha_csv.exists() and Path(str(ficha_csv) + ".meta.json").exists()

    frame = pd.read_csv(ficha_csv, dtype=str, keep_default_na=False)
    assert (frame["valor"] != "").all(), "con --corpus, cada caso trae su valor"
    frame["veredicto"] = "falso_positivo"
    frame.to_csv(ficha_csv, index=False)

    assert cli.main(["precision-ajustada", "--ficha", str(ficha_csv)]) == 0
    salida = capsys.readouterr().out
    assert "precision cruda" in salida and "ajustada" in salida


def test_precision_ajustada_falla_si_la_ficha_viene_sin_llenar(experimento):
    ruta, config = experimento
    cli.main(["inject", "--config", str(ruta)])
    ledger = Ledger.load(config["output_ledger"])
    ruta_det = ruta.parent / "det_ruido.csv"
    pd.DataFrame({"row_id": [str(700 + i) for i in range(20)], "column": ["sexo"] * 20}).to_csv(
        ruta_det, index=False
    )
    ficha_csv = ruta.parent / "vacia.csv"
    cli.main(
        [
            "muestrear-invalidas",
            "--ledger",
            config["output_ledger"],
            "--detections",
            str(ruta_det),
            "--tool",
            "LP",
            "--salida",
            str(ficha_csv),
        ]
    )
    assert ledger is not None
    with pytest.raises(FichaIncompleta, match="sin veredicto"):
        cli.main(["precision-ajustada", "--ficha", str(ficha_csv)])


def test_el_corpus_escrito_conserva_los_nulos(tmp_path):
    frame = pd.DataFrame({"a": ["1", None], "b": [2.0, float("nan")]})
    ruta = tmp_path / "x.parquet"
    cli._como_texto(frame).to_parquet(ruta, index=False)
    leido = pd.read_parquet(ruta)
    assert leido["a"].isna().tolist() == [False, True]
    assert leido["b"].tolist()[0] == "2.0" and pd.isna(leido["b"].tolist()[1])
