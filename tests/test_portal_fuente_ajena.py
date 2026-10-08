"""El contrato que el portal arma sobre una fuente ajena pasa la compuerta real del artefacto.

La fuente es una muestra con la forma de SECOP II (cinco mil filas sintéticas) y
el documento es el que deja `experiments/adopcion/preparar.py`: un apartado por
campo con localizador `C<n>`. El fichero `contrato.json` lo produjo el taller del
portal en un navegador (Chromium, Playwright) subiendo esos dos ficheros, con dos
reglas admitidas y dos rechazadas. Si el perfil o el portal cambian de forma que
este contrato deje de pasar, la prueba lo dice.
"""

from __future__ import annotations

import json
from pathlib import Path

from dcgov.contrato import validar
from dcgov.contrato.perfil import _localizadores_del_documento

CARPETA = Path(__file__).resolve().parent / "fixtures" / "portal_fuente_ajena"


def test_el_contrato_del_portal_pasa_la_compuerta_con_el_documento_en_texto():
    contrato = json.loads((CARPETA / "contrato.json").read_text(encoding="utf8"))
    assert validar(contrato) == []
    assert validar(contrato, CARPETA / "documento.txt") == []


def test_un_localizador_que_el_documento_no_tiene_se_rechaza_tambien_en_texto():
    contrato = json.loads((CARPETA / "contrato.json").read_text(encoding="utf8"))
    texto = json.dumps(contrato).replace('"C5"', '"C9"')
    errores = validar(json.loads(texto), CARPETA / "documento.txt")
    assert any("'C9' no existe" in e for e in errores)


def test_otra_version_del_documento_no_cuadra_con_la_huella(tmp_path):
    contrato = json.loads((CARPETA / "contrato.json").read_text(encoding="utf8"))
    otro = tmp_path / "documento.txt"
    otro.write_text((CARPETA / "documento.txt").read_text(encoding="utf8") + "\n", encoding="utf8")
    assert any("huella no coincide" in e for e in validar(contrato, otro))


def test_los_localizadores_de_un_documento_de_adopcion_son_sus_apartados():
    locs = _localizadores_del_documento(CARPETA / "documento.txt", "")
    assert {f"C{n}" for n in range(1, 8)} <= locs
    assert "C9" not in locs
