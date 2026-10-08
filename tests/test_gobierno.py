"""La mesa de gobierno: decidir sobre la cuarentena y que lo decidido se aplique.

Es la pieza que cierra el ciclo de ADR-005. Lo que se prueba, de extremo a
extremo: la cuarentena que deja la demostracion entra en `gobierno.html`, alguien
decide fila a fila y por regla, el CSV de decisiones que sale pasa la validacion
de `leer_decisiones`, `dcgov remediar` lo aplica sobre la cuarentena exportada
dejando quien y cuando, y las reglas que el gobierno devolvio a revision quedan
listadas. Y, con Spark, que `remediar` con regla solo toca los incumplimientos
de esa regla.
"""

from __future__ import annotations

import csv
import os
from pathlib import Path

import pandas as pd
import pytest

from dcgov.cli import main as cli
from dcgov.operacion import (
    COLUMNAS_DECISION,
    DecisionInvalida,
    aplicar_a_csv,
    leer_decisiones,
    reglas_a_revision,
)

RAIZ = Path(__file__).resolve().parents[1]
CUARENTENA = RAIZ / "docs/resultados/operacion/cuarentena.csv"
HERRAMIENTA = RAIZ / "docs/portal/gobierno.html"


def _decisiones(ruta: Path, filas: list[dict]) -> Path:
    with ruta.open("w", newline="", encoding="utf8") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNAS_DECISION)
        w.writeheader()
        for fila in filas:
            w.writerow({c: fila.get(c, "") for c in COLUMNAS_DECISION})
    return ruta


def _cuarentena_minima(ruta: Path) -> Path:
    pd.DataFrame(
        [
            {
                "row_id": "1",
                "n_hijosv": "3",
                "mul_parto": "1",
                "dcgov_regla": "r002",
                "dcgov_columnas": "n_hijosv,mul_parto",
                "dcgov_mensaje": "m",
                "dcgov_localizadores": "V1",
                "dcgov_estado": "pendiente",
            },
            {
                "row_id": "1",
                "n_hijosv": "3",
                "mul_parto": "1",
                "dcgov_regla": "r001",
                "dcgov_columnas": "tipo_parto",
                "dcgov_mensaje": "m",
                "dcgov_localizadores": "V2",
                "dcgov_estado": "pendiente",
            },
            {
                "row_id": "2",
                "n_hijosv": "1",
                "mul_parto": "1",
                "dcgov_regla": "r002",
                "dcgov_columnas": "n_hijosv,mul_parto",
                "dcgov_mensaje": "m",
                "dcgov_localizadores": "V1",
                "dcgov_estado": "pendiente",
            },
            {
                "row_id": "3",
                "n_hijosv": "9",
                "mul_parto": "1",
                "dcgov_regla": "r002",
                "dcgov_columnas": "n_hijosv,mul_parto",
                "dcgov_mensaje": "m",
                "dcgov_localizadores": "V1",
                "dcgov_estado": "remediada",
            },
        ]
    ).to_csv(ruta, index=False)
    return ruta


def test_una_decision_sin_quien_o_con_motivo_desconocido_no_se_aplica(tmp_path):
    base = {
        "clave_columna": "row_id",
        "clave": "1",
        "regla": "r002",
        "estado": "descartada",
        "motivo": "regla_a_revision",
        "quien": "gobierno",
    }
    with pytest.raises(DecisionInvalida, match="quien"):
        leer_decisiones(_decisiones(tmp_path / "a.csv", [{**base, "quien": ""}]))
    with pytest.raises(DecisionInvalida, match="motivo"):
        leer_decisiones(_decisiones(tmp_path / "b.csv", [{**base, "motivo": "porque_si"}]))
    # El estado sale del motivo: un motivo que descarta no puede remediar.
    with pytest.raises(DecisionInvalida, match="implica"):
        leer_decisiones(_decisiones(tmp_path / "c.csv", [{**base, "estado": "remediada"}]))
    with pytest.raises(DecisionInvalida, match="faltan columnas"):
        (tmp_path / "d.csv").write_text("clave,regla\n1,r002\n")
        leer_decisiones(tmp_path / "d.csv")


def test_aplicar_sobre_el_csv_decide_por_fila_y_regla_y_no_toca_lo_ya_decidido(tmp_path):
    cuarentena = _cuarentena_minima(tmp_path / "cuarentena.csv")
    decisiones = leer_decisiones(
        _decisiones(
            tmp_path / "decisiones.csv",
            [
                {
                    "clave_columna": "row_id",
                    "clave": "1",
                    "regla": "r002",
                    "estado": "descartada",
                    "motivo": "regla_a_revision",
                    "quien": "ana",
                    "nota": "parto multiple",
                },
                {
                    "clave_columna": "row_id",
                    "clave": "2",
                    "regla": "r002",
                    "estado": "remediada",
                    "motivo": "dato_erroneo",
                    "quien": "ana",
                },
                {
                    "clave_columna": "row_id",
                    "clave": "3",
                    "regla": "r002",
                    "estado": "remediada",
                    "motivo": "dato_erroneo",
                    "quien": "ana",
                },
            ],
        )
    )
    aplicadas = aplicar_a_csv(cuarentena, decisiones, tmp_path / "salida.csv")
    assert aplicadas == {"descartada": 1, "remediada": 1}, (
        "la fila 3 ya estaba remediada y no se vuelve a decidir"
    )
    salida = pd.read_csv(tmp_path / "salida.csv", dtype=str, keep_default_na=False)
    fila1 = salida[salida.row_id == "1"].set_index("dcgov_regla")
    assert fila1.loc["r002", "dcgov_estado"] == "descartada", "la decision es por (fila, regla)"
    assert fila1.loc["r001", "dcgov_estado"] == "pendiente", "la otra regla de la misma fila sigue pendiente"
    assert fila1.loc["r002", "dcgov_remediado_por"] == "ana"
    assert fila1.loc["r002", "dcgov_nota_remediacion"] == "[regla_a_revision] parto multiple"
    assert fila1.loc["r002", "dcgov_remediado_en"] != ""
    assert reglas_a_revision(decisiones) == {"r002": 1}


def test_el_comando_remediar_aplica_y_lista_las_reglas_que_vuelven_a_revision(tmp_path, capsys):
    cuarentena = _cuarentena_minima(tmp_path / "cuarentena.csv")
    decisiones = _decisiones(
        tmp_path / "decisiones.csv",
        [
            {
                "clave_columna": "row_id",
                "clave": "1",
                "regla": "r002",
                "estado": "descartada",
                "motivo": "regla_a_revision",
                "quien": "ana",
                "nota": "legitimo",
            }
        ],
    )
    codigo = cli(
        [
            "remediar",
            "--decisiones",
            str(decisiones),
            "--cuarentena",
            str(cuarentena),
            "--reglas",
            str(tmp_path / "reglas.csv"),
        ]
    )
    assert codigo == 0
    salida = capsys.readouterr().out
    assert "descartada 1" in salida and "r002: 1 fila(s)" in salida
    assert (tmp_path / "cuarentena_decidida.csv").exists()
    assert (tmp_path / "reglas.csv").read_text().splitlines() == ["regla,filas_que_lo_piden", "r002,1"]
    # Una decision invalida no aplica nada y lo dice.
    malas = _decisiones(
        tmp_path / "malas.csv",
        [
            {
                "clave_columna": "row_id",
                "clave": "1",
                "regla": "r002",
                "estado": "descartada",
                "motivo": "regla_a_revision",
                "quien": "",
            }
        ],
    )
    assert cli(["remediar", "--decisiones", str(malas), "--cuarentena", str(cuarentena)]) == 2


def _chromium() -> str | None:
    for ruta in (os.environ.get("PLAYWRIGHT_CHROMIUM"), "/opt/pw-browsers/chromium"):
        if ruta and Path(ruta).exists():
            return ruta
    return None


@pytest.mark.skipif(not CUARENTENA.exists(), reason="sin la cuarentena de la demostracion")
def test_la_mesa_de_gobierno_produce_decisiones_que_remediar_aplica(tmp_path):
    """De extremo a extremo: la cuarentena de la demostracion, la mesa en el
    navegador, el CSV que descarga y `dcgov remediar` sobre la cuarentena."""
    sync_playwright = pytest.importorskip("playwright.sync_api").sync_playwright
    with sync_playwright() as p:
        try:
            navegador = p.chromium.launch(executable_path=_chromium())
        except Exception as e:
            pytest.skip(f"sin Chromium para Playwright: {e}")
        pagina = navegador.new_context(accept_downloads=True).new_page()
        errores: list[str] = []
        pagina.on("pageerror", lambda e: errores.append(str(e)))
        pagina.goto(HERRAMIENTA.as_uri())
        pagina.set_input_files("#fichero", str(CUARENTENA))
        pagina.wait_for_timeout(300)
        assert "incumplimientos" in pagina.inner_text("#aviso")
        # Sin quien, no hay decision.
        pagina.keyboard.press("3")
        assert "quién decide" in pagina.inner_text("#aviso")
        pagina.fill("#quien", "ana")
        pagina.fill("#nota", "parto multiple: legitimo")
        pagina.click(".decisiones button:nth-child(3)")  # dato legitimo, la regla vuelve a revision
        pagina.wait_for_timeout(100)
        # La decision y la nota, a todas las pendientes de la misma regla.
        pagina.select_option("#filtro", "decididos")
        pagina.wait_for_timeout(100)
        pagina.click("#todas")
        pagina.wait_for_timeout(200)
        pagina.select_option("#filtro", "pendientes")
        pagina.wait_for_timeout(100)
        # Una fila de otra regla (la mesa paso sola a la siguiente con pendientes): dato erroneo.
        pagina.click(".decisiones button:nth-child(1)")
        pagina.wait_for_timeout(100)
        with pagina.expect_download() as d:
            pagina.click("#descargar")
        descargado = tmp_path / "decisiones.csv"
        d.value.save_as(str(descargado))
        navegador.close()
    assert not errores, errores

    decisiones = leer_decisiones(descargado)
    reglas = {d.regla for d in decisiones}
    assert len(reglas) == 2
    revision = reglas_a_revision(decisiones)
    assert len(revision) == 1
    regla_revisada = next(iter(revision))
    cuarentena = pd.read_csv(CUARENTENA, dtype=str, keep_default_na=False)
    assert revision[regla_revisada] == int((cuarentena.dcgov_regla == regla_revisada).sum()), (
        "todas las filas de esa regla"
    )
    assert all(d.quien == "ana" for d in decisiones)
    assert all(d.nota == "parto multiple: legitimo" for d in decisiones if d.regla == regla_revisada)

    aplicadas = aplicar_a_csv(CUARENTENA, decisiones, tmp_path / "cuarentena_decidida.csv")
    assert sum(aplicadas.values()) == len(decisiones)
    decidida = pd.read_csv(tmp_path / "cuarentena_decidida.csv", dtype=str, keep_default_na=False)
    assert (decidida[decidida.dcgov_regla == regla_revisada].dcgov_estado == "descartada").all()
    assert (decidida.dcgov_remediado_por.isin(["", "ana"])).all()
    assert list(decidida.columns) == list(cuarentena.columns), "la cuarentena sale con las mismas columnas"


class _SparkQueRegistra:
    """Un `spark` que guarda el SQL que recibe: UPDATE solo existe sobre Delta, y
    las pruebas locales no lo tienen; lo que se puede fijar aqui es que el SQL
    que llega a la tabla es el que la decision pide."""

    def __init__(self):
        self.sql_recibido: list[str] = []

    def sql(self, texto):
        self.sql_recibido.append(texto)

        class _R:
            @staticmethod
            def first():
                return {"n": 1}

        return _R()


def test_aplicar_a_la_tabla_decide_por_fila_y_regla_y_escapa_la_nota(tmp_path):
    from dcgov.operacion import aplicar_a_tabla

    decisiones = leer_decisiones(
        _decisiones(
            tmp_path / "d.csv",
            [
                {
                    "clave_columna": "row_id",
                    "clave": "1",
                    "regla": "r002",
                    "estado": "descartada",
                    "motivo": "regla_a_revision",
                    "quien": "ana",
                    "nota": "O'Brien lo vio",
                },
                {
                    "clave_columna": "row_id",
                    "clave": "2",
                    "regla": "r002",
                    "estado": "descartada",
                    "motivo": "regla_a_revision",
                    "quien": "ana",
                    "nota": "O'Brien lo vio",
                },
                {
                    "clave_columna": "row_id",
                    "clave": "1",
                    "regla": "r001",
                    "estado": "remediada",
                    "motivo": "dato_erroneo",
                    "quien": "ana",
                },
            ],
        )
    )
    spark = _SparkQueRegistra()
    aplicadas = aplicar_a_tabla(spark, "cat.sch.eevv_cuarentena", decisiones)
    updates = [s for s in spark.sql_recibido if s.startswith("UPDATE")]
    assert len(updates) == 2, "las dos decisiones iguales de r002 van en un solo UPDATE; la de r001 en otro"
    assert "row_id IN ('1', '2')" in updates[0] and "dcgov_regla = 'r002'" in updates[0]
    assert "dcgov_estado = 'pendiente'" in updates[0], "lo ya decidido no se vuelve a decidir"
    assert "O\\'Brien" in updates[0], "un apostrofo en la nota no rompe la sentencia"
    assert "dcgov_regla = 'r001'" in updates[1] and "'remediada'" in updates[1]
    assert aplicadas == {"descartada": 1, "remediada": 1}
