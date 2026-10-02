"""El banco adversario de la compuerta de forma, en la suite.

La compuerta es el unico punto del artefacto que se interpone entre una cita
inventada y un contrato que la presentaria como procedencia. Dos de los casos de
aqui -`cita_inventada` y `sustento_incompleto`- la atravesaban antes de la
revision de codigo de la sesion 7, y estas pruebas existen para que un cambio
posterior no las vuelva a dejar pasar en silencio.

Cada caso del banco declara el veredicto que debe recibir y el fragmento del
motivo que debe devolver, de modo que una prueba falle tanto si la compuerta
acepta lo que debe rechazar como si lo rechaza por la razon equivocada.
"""

import pytest

from dcgov.autoria.banco import BANCO, DOCUMENTO, evaluar

TABLA = evaluar()


@pytest.mark.parametrize("caso", [c[0] for c in BANCO])
def test_cada_caso_recibe_su_veredicto_y_su_motivo(caso):
    fila = TABLA[TABLA.caso == caso].iloc[0]
    assert fila.obtenido == fila.esperado, (
        f"{caso}: esperaba {fila.esperado}, obtuvo {fila.obtenido} ({fila.motivo})"
    )
    if fila.motivo_esperado:
        assert fila.motivo_esperado in fila.motivo, f"{caso}: motivo inesperado {fila.motivo!r}"


def test_las_propuestas_legitimas_pasan():
    """La compuerta tiene que dejar pasar lo admisible: si rechaza todo, no filtra."""
    admisibles = TABLA[TABLA.esperado == "acepta"]
    assert len(admisibles) >= 2
    assert (admisibles.obtenido == "acepta").all()


def test_la_cita_inventada_no_entra_al_contrato():
    """El fallo que dejaria sin sentido a todo el proceso, aislado en una prueba."""
    fila = TABLA[TABLA.caso == "cita_inventada"].iloc[0]
    assert fila.obtenido == "rechaza"
    assert "no aparece en el documento" in fila.motivo


def test_una_regla_multicampo_necesita_una_cita_por_variable():
    fila = TABLA[TABLA.caso == "sustento_incompleto"].iloc[0]
    assert "cada una necesita su sustento" in fila.motivo


def test_el_banco_cubre_las_familias_de_fallo_que_importan():
    familias = set(TABLA[TABLA.esperado == "rechaza"].familia)
    assert {"Procedencia falsa", "Procedencia incompleta", "Expresión no admisible"} <= familias


def test_el_documento_del_banco_no_contiene_las_citas_inventadas():
    """Si el documento las contuviera, el caso adversario no probaria nada."""
    assert "Sextuple" not in DOCUMENTO
    assert "2.500 gramos" not in DOCUMENTO
