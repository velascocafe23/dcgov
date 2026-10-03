"""La vía de adopción, de extremo a extremo, sobre una fuente que no es un DDI.

Hasta la ronda 7 esta prueba no existía, y por eso el camino estaba roto en su
tercer paso sin que nada lo dijera: `plantilla/adoptar.py` aceptaba un documento
en texto y `dcgov censar` solo aceptaba XML de DDI, de modo que la compuerta que
el proyecto declara como su aporte no se podía ejercer sobre ninguna fuente
real. Una guía que promete una vía necesita una prueba que la recorra entera.
"""

from __future__ import annotations

import importlib.util
import subprocess
import sys
from pathlib import Path

import pandas as pd
import pytest
import yaml

RAIZ = Path(__file__).resolve().parents[1]

MANUAL = """\
# Manual de pagos a proveedores v3

## 4.1 Estado del pago
Un pago anulado no conserva importe: su importe es cero.

## 4.2 Importe
El importe se expresa con punto decimal y sin separador de miles.
"""

PROPUESTAS = """\
- descripcion: Un pago anulado tiene importe cero.
  dimension: consistency
  columnas: [estado, importe]
  citas:
    - localizador: '4.1'
      texto: "Un pago anulado no conserva importe: su importe es cero."
    - localizador: '4.2'
      texto: "El importe se expresa con punto decimal y sin separador de miles."
  expresion: NOT (estado = 'anulado' AND importe <> '0.00')
- descripcion: Los pagos vigentes tambien tienen importe cero.
  dimension: consistency
  columnas: [estado, importe]
  citas:
    - localizador: '4.1'
      texto: "Un pago anulado no conserva importe: su importe es cero."
    - localizador: '4.2'
      texto: "El importe se expresa con punto decimal y sin separador de miles."
  expresion: NOT (estado = 'pagado' AND importe <> '0.00')
"""


@pytest.fixture
def fuente(tmp_path: Path) -> Path:
    """Una fuente propia: tabla, documento en texto y dos propuestas.

    La segunda propuesta cita el documento igual de bien que la primera y es
    falsa sobre los datos. Es el caso que separa una compuerta de un informe.
    """
    pd.DataFrame(
        {
            "id_pago": [str(i) for i in range(1, 21)],
            "estado": ["pagado"] * 15 + ["anulado"] * 5,
            "importe": ["100.50"] * 15 + ["0.00"] * 5,
        }
    ).to_parquet(tmp_path / "pagos.parquet")
    (tmp_path / "manual.md").write_text(MANUAL)
    (tmp_path / "propuestas.yaml").write_text(PROPUESTAS)
    (tmp_path / "fuente.yaml").write_text(
        yaml.safe_dump(
            {
                "fuente": "pagos_proveedores",
                "tabla": "finanzas.pagos_proveedores",
                "clave_de_fila": "id_pago",
                "documento": {
                    "ruta": "manual.md",
                    "nombre": "Manual de pagos v3",
                    "localizadores": "seccion",
                },
                "convenciones": "Todos los valores llegan como texto.",
                "columnas": ["id_pago", "estado", "importe"],
                "dominio": "finanzas",
            },
            allow_unicode=True,
        )
    )
    return tmp_path


def _adoptar():
    ruta = RAIZ / "plantilla" / "adoptar.py"
    spec = importlib.util.spec_from_file_location("adoptar", ruta)
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


def test_el_armazon_sale_con_el_esquema_y_sin_reglas(fuente):
    salida = fuente / "salida"
    assert (
        _adoptar().main([str(fuente / "fuente.yaml"), "--raiz", str(fuente), "--destino", str(salida)]) == 0
    )
    contrato = yaml.safe_load((salida / "contrato.odcs.yaml").read_text())
    propiedades = contrato["schema"][0]["properties"]
    assert [p["name"] for p in propiedades] == ["id_pago", "estado", "importe"]
    assert contrato["schema"][0]["quality"] == []
    clave = next(c for c in contrato["customProperties"] if c["property"] == "dcgovClaveFila")
    assert clave["value"] == "id_pago"


def test_el_armazon_no_valida_y_la_lista_de_tareas_la_escribe_el_validador(fuente):
    """Un contrato que no afirma nada no protege nada. Que el validador lo
    rechace no es un defecto de la plantilla: es la compuerta haciendo su
    trabajo, y su reproche es la primera tarea del adoptante."""
    salida = fuente / "salida"
    _adoptar().main([str(fuente / "fuente.yaml"), "--raiz", str(fuente), "--destino", str(salida)])
    pendiente = (salida / "PENDIENTE.md").read_text()
    assert "no tiene reglas ejecutables" in pendiente
    assert "Gobierna **0**" in pendiente


def test_el_armazon_no_se_escribe_donde_la_reproduccion_lo_valida(fuente):
    """Por omisión va a `borradores/` y no a `contratos/`: `make reproducir`
    valida los contratos del repositorio, y adoptar una fuente propia no puede
    romper la reproducción del proyecto."""
    assert _adoptar().main([str(fuente / "fuente.yaml"), "--raiz", str(fuente)]) == 0
    assert (fuente / "borradores" / "pagos_proveedores" / "contrato.odcs.yaml").exists()
    assert not (fuente / "contratos").exists()


def test_el_contexto_lleva_el_documento_y_las_convenciones_de_quien_adopta(fuente):
    salida = fuente / "salida"
    _adoptar().main([str(fuente / "fuente.yaml"), "--raiz", str(fuente), "--destino", str(salida)])
    contexto = (salida / "contexto.txt").read_text()
    assert "pagos_proveedores" in contexto
    assert "Todos los valores llegan como texto." in contexto
    assert "Un pago anulado no conserva importe" in contexto, "el documento tiene que llegar entero"


def test_el_censo_se_ejerce_sobre_un_documento_en_texto(fuente):
    """El paso que estaba roto. La compuerta acepta la regla que los datos
    sostienen y devuelve a revisión la que refutan, **citando las dos el
    documento igual de bien**. Si esto no corre, la vía de adopción es un
    folleto."""
    proceso = subprocess.run(
        [
            sys.executable,
            "-m",
            "dcgov.cli",
            "censar",
            str(fuente / "propuestas.yaml"),
            "--corpus",
            str(fuente / "pagos.parquet"),
            "--documento",
            str(fuente / "manual.md"),
            "--localizadores",
            "4.1",
            "4.2",
        ],
        capture_output=True,
        text=True,
    )
    assert "aceptada" in proceso.stdout, proceso.stderr
    assert "revisar" in proceso.stdout
    assert "1 de 2 propuestas no pasan la compuerta" in proceso.stdout
    assert proceso.returncode == 1, "una regla refutada tiene que hacer fallar el paso de CI"


def test_sin_documento_ni_ddi_el_censo_lo_dice_en_vez_de_reventar(fuente):
    proceso = subprocess.run(
        [
            sys.executable,
            "-m",
            "dcgov.cli",
            "censar",
            str(fuente / "propuestas.yaml"),
            "--corpus",
            str(fuente / "pagos.parquet"),
        ],
        capture_output=True,
        text=True,
    )
    assert proceso.returncode == 2
    assert "--ddi" in proceso.stderr and "--documento" in proceso.stderr
