"""Los datos del director, desde un fichero de texto y no desde el binario.

Los cinco campos viven en `base.docx`. Rellenarlos a mano significa abrir Word,
escribir dentro de una tabla y guardar: el cambio no deja rastro en `git`, se
pierde si alguien regenera la base, y es el unico dato del trabajo que no esta en
un fichero de texto.

Lo que estas pruebas cuidan sobre todo es el emparejamiento. «Nombre», «Correo
electrónico», «Cédula» e «ID UPB» aparecen DOS veces en la portada, una en la
tabla del estudiante y otra en la del director. Emparejar por el orden de
aparicion de los huecos pondria el correo donde va la cedula, y nadie lo notaria
hasta tenerlo impreso.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "docs/tesis"))

import portada  # noqa: E402

CABECERA = (
    '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
    '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
)


def p(texto=""):
    cuerpo = f"<w:r><w:rPr><w:b/></w:rPr><w:t>{texto}</w:t></w:r>" if texto else ""
    return f"<w:p>{cuerpo}</w:p>"


def doc(*textos):
    return CABECERA + "<w:body>" + "".join(p(t) for t in textos) + "</w:body></w:document>"


def textos(xml):
    return [portada.texto_de(m.group(0)) for m in portada._PARRAFO.finditer(xml)]


PORTADA = doc(
    "Datos del Estudiante",
    "Nombre",
    "Sebastián Velasco Ardila",
    "Correo electrónico",
    "sebastian.velasco@upb.edu.co",
    "Cédula",
    "1094926216",
    "ID UPB",
    "420967",
    "Datos del Director",
    "Nombre",
    "[Completar]",
    "Correo electrónico",
    "[Completar]",
    "Formación máxima del director",
    "[Completar]",
    "Cédula",
    "[Completar]",
    "ID UPB",
    "[Completar]",
    "Facultad/Institución/Empresa",
    "Universidad Pontificia Bolivariana",
    "Medellín, 2026.09.18",
)

LLENO = {
    "director": {
        "nombre": "Ada Lovelace",
        "correo": "ada@upb.edu.co",
        "formacion": "Doctora en Ciencias",
        "cedula": "999",
        "id_upb": "111",
    },
    "fecha": "Medellín, 2026.12.01",
}


def test_cada_dato_cae_bajo_su_etiqueta():
    nuevo, puestos, faltan = portada.rellenar(PORTADA, LLENO)
    ts = textos(nuevo)
    i = ts.index("Datos del Director")
    assert ts[i : i + 11] == [
        "Datos del Director",
        "Nombre",
        "Ada Lovelace",
        "Correo electrónico",
        "ada@upb.edu.co",
        "Formación máxima del director",
        "Doctora en Ciencias",
        "Cédula",
        "999",
        "ID UPB",
        "111",
    ]
    assert faltan == [] and len(puestos) == 5


def test_no_toca_los_datos_del_estudiante():
    """«Nombre», «Cédula» e «ID UPB» estan tambien en la tabla de arriba."""
    nuevo, _, _ = portada.rellenar(PORTADA, LLENO)
    ts = textos(nuevo)
    assert "Sebastián Velasco Ardila" in ts
    assert "1094926216" in ts and "420967" in ts


def test_un_campo_vacio_se_queda_como_hueco_y_se_informa():
    """No se inventa nada. Un nombre inventado en una portada es peor que un
    hueco declarado, y la compuerta de higiene sigue rechazando el documento."""
    datos = {"director": dict(LLENO["director"], nombre="", cedula="")}
    nuevo, puestos, faltan = portada.rellenar(PORTADA, datos)
    assert faltan == ["nombre", "cedula"]
    assert sorted(puestos) == ["correo", "formacion", "id_upb"]
    assert textos(nuevo).count("[Completar]") == 2


def test_sin_datos_no_cambia_nada():
    nuevo, puestos, faltan = portada.rellenar(PORTADA, {})
    assert puestos == [] and len(faltan) == 5
    assert textos(nuevo).count("[Completar]") == 5


def test_no_empareja_a_traves_de_un_parrafo_con_texto():
    """Si entre la etiqueta y su hueco hay prosa, la pareja se rompe: mas vale no
    rellenar que rellenar el hueco equivocado."""
    roto = doc("Datos del Director", "Nombre", "una nota que alguien metio", "[Completar]")
    nuevo, puestos, faltan = portada.rellenar(roto, LLENO)
    assert puestos == [] and "[Completar]" in textos(nuevo)


def test_pone_la_fecha_de_la_portada():
    nuevo, _, _ = portada.rellenar(PORTADA, LLENO)
    assert "Medellín, 2026.12.01" in textos(nuevo)
    assert "Medellín, 2026.09.18" not in textos(nuevo)


def test_retira_el_marcador_de_pagina_opcional():
    """La higiene no lo cazaba: su regla de parrafo entre corchetes pide 40
    caracteres y «[PÁGINA OPCIONAL]» tiene diecisiete."""
    con = doc("AGRADECIMIENTOS", "[PÁGINA OPCIONAL]", "texto")
    nuevo, _, _ = portada.rellenar(con, LLENO)
    assert "[PÁGINA OPCIONAL]" not in textos(nuevo)
    assert "AGRADECIMIENTOS" in textos(nuevo)


def test_conserva_el_formato_de_la_celda():
    nuevo, _, _ = portada.rellenar(PORTADA, LLENO)
    assert "<w:b/>" in nuevo, "la tipografia de la plantilla no se pierde al rellenar"


def test_el_yaml_del_repositorio_trae_los_cinco_datos_del_director():
    """Hasta el 7 de octubre de 2026 esta prueba exigia que viniera vacio, para
    que un nombre de ejemplo no acabara impreso. Ese dia el autor confirmo los
    cinco datos, y ahora se exige que esten todos: un hueco volveria a dejar un
    [Completar] en la portada."""
    import yaml

    ruta = Path(__file__).resolve().parents[1] / "docs/tesis/portada.yaml"
    datos = yaml.safe_load(ruta.read_text(encoding="utf8"))
    assert set(datos["director"]) == {"nombre", "correo", "formacion", "cedula", "id_upb"}
    assert all(str(v).strip() for v in datos["director"].values())
    assert datos["director"]["correo"].endswith("@upb.edu.co")
