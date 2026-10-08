"""La herramienta de adjudicación del navegador devuelve la ficha con la firma intacta.

`docs/adjudicacion/adjudicar.html` lee una ficha, deja escribir veredicto y nota
y la descarga. Lo que esta prueba comprueba es lo único que importa de ella:
que las trece columnas fijas salen idénticas (la firma de la ficha coincide) y
que `calcular` acepta el fichero. Necesita Playwright y un Chromium; sin ellos
se omite.
"""

from __future__ import annotations

import os
import shutil
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parents[1]
FICHA = RAIZ / "docs/resultados/sesion10/adjudicacion/ficha_L4.csv"
HERRAMIENTA = RAIZ / "docs/adjudicacion/adjudicar.html"


def _chromium() -> str | None:
    for ruta in (os.environ.get("PLAYWRIGHT_CHROMIUM"), "/opt/pw-browsers/chromium"):
        if ruta and Path(ruta).exists():
            return ruta
    return None


@pytest.mark.skipif(not FICHA.exists(), reason="sin ficha de la iteración 3")
def test_la_ficha_descargada_conserva_la_firma_y_calcular_la_acepta(tmp_path):
    sync_playwright = pytest.importorskip("playwright.sync_api").sync_playwright
    # La ficha versionada ya esta adjudicada: se parte de una copia en blanco, que es
    # lo que la herramienta recibe cuando alguien adjudica por primera vez.
    import pandas as pd

    from dcgov.evaluation.adjudicacion import Ficha

    en_blanco = tmp_path / "entrada" / FICHA.name
    en_blanco.parent.mkdir()
    ficha_df = pd.read_csv(FICHA, dtype=str, keep_default_na=False)
    ficha_df["veredicto"] = ""
    ficha_df["nota"] = ""
    ficha_df.to_csv(en_blanco, index=False)

    with sync_playwright() as p:
        try:
            navegador = p.chromium.launch(executable_path=_chromium())
        except Exception as e:  # sin navegador instalado
            pytest.skip(f"sin Chromium para Playwright: {e}")
        pagina = navegador.new_context(accept_downloads=True).new_page()
        errores: list[str] = []
        pagina.on("pageerror", lambda e: errores.append(str(e)))
        pagina.goto(HERRAMIENTA.as_uri())
        pagina.set_input_files("#fichero", str(en_blanco))
        pagina.wait_for_timeout(300)
        n = int(pagina.inner_text("#posicion").split("/")[1])
        for k in range(n):
            pagina.keyboard.press("3" if k % 5 == 0 else "1")
            if k % 5 == 0:
                pagina.fill("#nota", "nota de prueba")
            pagina.keyboard.press("Control+Enter")
        with pagina.expect_download() as descarga:
            pagina.click("#descargar")
        salida = tmp_path / FICHA.name
        descarga.value.save_as(str(salida))
        navegador.close()

    assert errores == []
    shutil.copy(FICHA.with_suffix(".csv.meta.json"), tmp_path / FICHA.with_suffix(".csv.meta.json").name)
    ficha = Ficha.load(salida)  # verifica muestra y firma, falla con FichaAjena si no cuadran
    assert set(ficha.veredictos()) <= {"falso_positivo", "nativa"}
