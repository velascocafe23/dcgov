"""El lado del DDI del contraste con el oráculo independiente.

`docs/fuentes/oraculo_independiente.md` enfrenta tres documentos variable por
variable, y de los tres solo uno está versionado en el repositorio. Lo que estas
pruebas fijan es ese lado: los dominios que el DDI declara, tal como el documento
los afirma.

POR QUÉ FIJARLOS. El README de la carpeta promete que si el DANE republica los
microdatos o actualiza el DDI, la divergencia sea «detectable y no silenciosa».
Para el manifiesto lo es, porque la huella del fichero cambia. Para el contraste
no lo era: una categoría que apareciera o desapareciera dejaría el documento
afirmando una coincidencia o un conflicto que ya no existe, y nadie se enteraría.
El conflicto de `n_hijosv` es el caso: vive de que el DDI declare 20, 21 y 22, y
si una versión nueva los retira, la predicción P9 del preregistro deja de tener
objeto.

Lo que estas pruebas NO comprueban es el lado del RUAF-ND ni el de la metodología,
porque esos documentos no están en la carpeta. Eso lo hará la compuerta de citas
en cuanto estén, y hasta entonces el propio documento declara su estado.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from dcgov.fuentes import variables_ddi

DDI = Path(__file__).resolve().parents[1] / "docs/fuentes/COL-DANE-EEVV-2023.xml"
CONTRASTE = Path(__file__).resolve().parents[1] / "docs/fuentes/oraculo_independiente.md"


@pytest.fixture(scope="module")
def ddi() -> dict:
    return {v.nombre: v for v in variables_ddi(DDI, "F35")}


def codigos(variable) -> list[str]:
    return [c for c, _ in variable.categorias if c and c != '"']


# --- la corroboración: lo que el contraste afirma que coincide ---------------


def test_numconsul_declara_cero_a_veinticinco(ddi):
    """Coincide exactamente con «valores numéricos entre 0 y 25» del RUAF-ND."""
    cs = codigos(ddi["numconsul"])
    assert [c for c in cs if c != "99"] == [f"{n:02d}" for n in range(26)]
    assert "99" in cs, "el faltante tiene que seguir declarado"


@pytest.mark.parametrize("nombre", ["apgar1", "apgar2"])
def test_el_apgar_declara_uno_a_diez(ddi, nombre):
    """Coincide con «un rango de 1 a 10» del RUAF-ND.

    Los dos documentos excluyen el cero. Que un APGAR de 0 al minuto exista en la
    clínica -un nacido vivo sin signos que se reanima- es una divergencia entre los
    documentos y el mundo, no entre los documentos, y como tal se declara en el
    bloque de casos legítimos y no como conflicto documental.
    """
    cs = codigos(ddi[nombre])
    assert [c for c in cs if c != "99"] == [f"{n:02d}" for n in range(1, 11)]
    assert "00" not in cs


def test_edad_madre_cubre_de_diez_a_cincuenta_y_cuatro(ddi):
    """Las bandas del DDI tienen que cubrir el soporte 10-54 del RUAF-ND."""
    etiquetas = [e for c, e in ddi["edad_madre"].categorias if c and c != "99"]
    assert etiquetas[0].startswith("De 10-14")
    assert etiquetas[-1].startswith("De 50-54")
    assert len(etiquetas) == 9, "nueve bandas de cinco años cubren 10-54"


def test_t_ges_viene_en_bandas_y_no_en_semanas(ddi):
    """La trampa del contraste: el RUAF-ND declara semanas y el DDI publica bandas.

    Aplicar «entre la semana 20 y la 43» como dominio de la variable publicada
    seria un error de tipo. Las bandas de los extremos son abiertas, y por eso
    absorben las semanas 20-21 y 42-43 sin contradecir al RUAF-ND.
    """
    etiquetas = {e for c, e in ddi["t_ges"].categorias if c}
    assert "Menos de 22" in etiquetas and "De 42 y más" in etiquetas
    assert not any(e.strip().isdigit() for e in etiquetas), "no hay semanas sueltas"


# --- el hueco: lo que el DDI no declara -------------------------------------


@pytest.mark.parametrize(
    "nombre,faltante",
    [("n_emb", "99"), ("edad_padre", "999"), ("ultcurmad", "99"), ("ultcurpad", "99")],
)
def test_las_cuatro_variables_sin_dominio_siguen_sin_dominio(ddi, nombre, faltante):
    """El hueco que el oráculo llena en dos de las cuatro.

    Si una version nueva del DDI les diera dominio, el contraste sobraría para esa
    variable y habría que rehacerlo: de ahí que esto sea una prueba y no una nota.
    """
    cs = codigos(ddi[nombre])
    assert cs == [faltante], f"{nombre} declara mas que su faltante: {cs}"


# --- el conflicto: de lo que vive la predicción P9 --------------------------


def test_n_hijosv_declara_hasta_veintidos(ddi):
    """El conflicto con el RUAF-ND, que declara «mayor o igual 1 y menor a 20».

    La predicción P9 del preregistro vive de estas tres categorías. Si una versión
    nueva del DDI retira el 20, el 21 y el 22, el conflicto desaparece y P9 deja
    de tener objeto: esta prueba es el aviso.
    """
    cs = [c for c in codigos(ddi["n_hijosv"]) if c != "99"]
    assert cs == [str(n) for n in range(1, 23)]
    assert {"20", "21", "22"} <= set(cs), "las tres categorias en conflicto"


# --- el documento dice lo que el DDI dice -----------------------------------


def test_el_contraste_no_afirma_coincidencias_que_el_ddi_no_sostiene(ddi):
    """Una compuerta mínima sobre la prosa: las cifras citadas tienen que estar.

    No comprueba el documento entero -eso no lo hace una prueba- sino que los
    números que el contraste pone en la columna del DDI son los que el DDI trae.
    """
    texto = CONTRASTE.read_text(encoding="utf8")
    for afirmacion in (
        "27 categorías: `00`–`25` y `99`",
        "11 categorías: `01`–`10` y `99`",
        "23 categorías",
        "**solo** `99` = sin información",
    ):
        assert afirmacion in texto, f"el contraste ya no afirma: {afirmacion}"
    assert len(codigos(ddi["numconsul"])) == 27
    assert len(codigos(ddi["apgar1"])) == 11
    assert len(codigos(ddi["n_hijosv"])) == 23


def test_los_dos_documentos_del_oraculo_estan_versionados_con_su_huella():
    """Hasta el 7 de octubre de 2026 esta prueba fallaba a proposito cuando un PDF
    aparecia sin que las citas se hubieran cotejado. Ahora exige lo contrario: que
    los dos esten, con la huella que el inventario declara, y que el contraste ya
    no diga «pendiente»."""
    import hashlib

    carpeta = DDI.parent
    huellas = {
        "MINSALUD-RUAF-ND.pdf": "f46f476e2d9e1173db24e4666344b9f7ca07933de7ea9ff20718720a49709f40",
        "DANE-EEVV-Metodologia.pdf": "d7693b75e3464169a61848e191854dd9e695f2f3e580a62f1be9b8b1e2fa8edb",
    }
    for pdf, huella in huellas.items():
        ruta = carpeta / pdf
        assert ruta.exists(), f"{pdf} no esta versionado"
        assert hashlib.sha256(ruta.read_bytes()).hexdigest() == huella, f"{pdf} no es el fichero cotejado"
    texto = CONTRASTE.read_text(encoding="utf8")
    assert "pendiente de verificación carácter por carácter" not in texto
    assert "no están en esta carpeta" not in texto


def test_las_citas_del_oraculo_aparecen_literalmente_en_los_pdf():
    """El cotejo A2 de la campaña, como prueba y no como recuerdo."""
    import shutil
    import subprocess

    if shutil.which("pdftotext") is None:
        pytest.skip("sin pdftotext")
    from dcgov.autoria.propuesta import _normalizar

    def texto_de(pdf):
        return _normalizar(
            subprocess.run(["pdftotext", str(DDI.parent / pdf), "-"], capture_output=True, text=True).stdout
        )

    ruaf, metod = texto_de("MINSALUD-RUAF-ND.pdf"), texto_de("DANE-EEVV-Metodologia.pdf")
    for cita in (
        "Permite ingresar valores numéricos entre 0 y 25",
        "el resultado de la sumatoria de los criterios en un rango de 1 a 10",
        "en un rango de edad entre los 10 y los 54 años",
        "Permite registrar el dato en un rango entre la semana 20 y la 43",
        "Permite ingresar valores entre 1 y 24",
        "Este campo permite ingresar valores numéricos mayor o igual a 12",
        "Debe ser mayor o igual 1 y menor a 20",
        "Este dato solo se registra si en la variable número de hijos nacidos vivos es mayor a 1",
    ):
        assert _normalizar(cita) in ruaf, cita
    assert (
        _normalizar(
            "El validador permite hacer cruces de valores lógicos relacionando variables como peso, "
            "talla del recién nacido, con tiempo de gestación, que tienen unos rangos válidos"
        )
        in metod
    )


# --- P9: el comparador que decide el conflicto -----------------------------


def test_p9_compara_en_numero_y_no_en_texto():
    """El `.sav` trae los codigos como cadena, y «9» > «20» en orden lexicografico.

    Comparar en texto habria contado toda paridad de 9 hijos como si superase la
    cota de 20 del RUAF-ND, y P9 habria salido «confirmada» con 20.000 registros
    que no la sostienen.
    """
    import pandas as pd

    p9 = _p9()
    serie = pd.Series(["1", "9", "19", "20", "21", "22", "99", "", None, "no_es_numero"])
    marcadas = p9.excede(serie)
    assert list(serie[marcadas]) == ["20", "21", "22"]


def test_p9_no_cuenta_el_codigo_de_faltante():
    """`99` es «sin informacion», no una paridad de 99 hijos.

    Contarlo convertiria el codigo de faltante en la prueba del conflicto, que es
    el defecto que la auditoria del bloque de control corrigio en otro sitio del
    proyecto: una cosa es «lo mire y esta mal» y otra «no lo encontre».
    """
    import pandas as pd

    p9 = _p9()
    assert not p9.excede(pd.Series(["99"])).any()
    assert p9.FALTANTE == "99" and p9.COTA_RUAF == 20


def _p9():
    import sys

    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "experiments/eevv_2023"))
    import p9

    return p9


def test_el_texto_del_manual_versionado_sale_del_pdf_versionado():
    """`docs/fuentes/MINSALUD-RUAF-ND.nacimientos.txt` es lo que el modelo recibe
    (Enmienda 5); tiene que ser exactamente lo que `extraer_manual.py` saca del
    PDF con la huella del inventario, o la procedencia del contrato seria de un
    texto que nadie puede reproducir."""
    pytest.importorskip("pdfplumber")
    import subprocess
    import sys

    r = subprocess.run(
        [sys.executable, str(DDI.parent / "extraer_manual.py"), "--comprobar"], capture_output=True, text=True
    )
    assert r.returncode == 0, r.stderr
