"""El bloque de control: tamano, criterio de seleccion y la propiedad que lo define.

La propiedad es una sola: **ningun registro del bloque de control recibe
corrupcion**. Se verifica sobre la corrida entera y por los tres caminos por los
que el motor podria alterar una fila, sin nombrar ninguna causa concreta.

Por que asi y no como una prueba del defecto del dia. El defecto que motiva este
archivo comparaba el identificador de fila como texto contra su version
numerica, y dejo 40 de 900 casos sin proteccion. Una prueba que pasara trampas
con `row_id` de texto habria atrapado ese defecto y solo ese. La que hay aqui
reconstruye el camino real -el bloque se escribe a CSV y se vuelve a leer, que es
donde el identificador cambia de tipo- y despues comprueba la propiedad contra
los datos, no contra la causa: si otro fallo del motor toca una fila del bloque,
la prueba lo ve igual.
"""

from __future__ import annotations

import pandas as pd
import pytest

from dcgov.corpus import eevv_conforme
from dcgov.injection import CUPO_POR_FAMILIA, auditar, inject
from dcgov.injection.ledger import ROW_LEVEL, Entry, Ledger
from dcgov.injection.preparacion import (
    censo_de_instancias,
    cota_superior_sin_detecciones,
    seleccionar_trampas,
)
from dcgov.taxonomies.eevv_nacimientos_2023 import REGISTRO

N_CORPUS = 6_000
CUPO = 30
ETIQUETA = "pruebas:control"

# Un plan amplio a proposito: cuanto mas del corpus se corrompe, mas seguro es
# que un bloque sin proteccion reciba corrupcion y la propiedad se rompa.
PLAN = [
    {
        "strategy": "E11_anulacion_de_valor",
        "instance": "A1_nulo_campo_obligatorio",
        "column": "peso_nac",
        "n": 400,
    },
    {
        "strategy": "E01_valor_fuera_de_dominio",
        "instance": "A2_valor_fuera_de_dominio",
        "column": "sexo",
        "sentinels": ["4", "7"],
        "n": 400,
    },
    {
        "strategy": "E06_desplazamiento_de_categoria",
        "instance": "B3_ges_doble_codificacion",
        "column": "t_ges_agru_cie",
        "domain": ["1", "2", "3", "4", "5"],
        "n": 400,
    },
    {
        "strategy": "E03_incoherencia_aritmetica",
        "instance": "B8_hijos_vs_embarazos",
        "column": "n_hijosv",
        "referencia": "mul_parto",
        "sentido": "mayor",
        "n": 400,
    },
    {
        "strategy": "E01_valor_fuera_de_dominio",
        "instance": "B17_numconsul_dominio_declarado",
        "column": "numconsul",
        "sentinels": ["26", "40"],
        "n": 400,
    },
    {
        "strategy": "E02_contradiccion_entre_campos",
        "instance": "B26_no_asegurada_con_administradora",
        "combinaciones": [{"seg_social": "5", "idclasadmi": "1"}],
        "n": 400,
    },
    {"strategy": "E09_duplicado_semantico", "instance": "A4_duplicado_exacto", "n": 50},
]


@pytest.fixture(scope="module")
def limpio() -> pd.DataFrame:
    return eevv_conforme(N_CORPUS, "pruebas:corpus_conforme")


@pytest.fixture(scope="module")
def bloque(limpio, tmp_path_factory) -> list[Entry]:
    """El bloque de control tal como llega al inyector en la corrida real.

    Pasa por el CSV a proposito: `prepare.py` lo escribe y `dcgov inject` lo
    relee con `dtype=str`. Construirlo en memoria evitaria el unico tramo del
    recorrido donde el identificador cambia de representacion.
    """
    censo = censo_de_instancias(limpio, REGISTRO)
    trampas, _ = seleccionar_trampas(
        limpio, REGISTRO, cupo=CUPO, run_label=ETIQUETA, excluir=censo.filas_nativas
    )
    ruta = Ledger(trampas, {"bloque": "C"}).save(tmp_path_factory.mktemp("c") / "trampas.csv")
    return [e for e in Ledger.load(ruta).entries if e.is_trap]


@pytest.fixture(scope="module")
def corrida(limpio, bloque):
    censo = censo_de_instancias(limpio, REGISTRO)
    corrupto, ledger = inject(
        limpio,
        PLAN,
        traps=bloque,
        run_label=ETIQUETA,
        registro=REGISTRO,
        protegidas=censo.filas_nativas,
    )
    return corrupto, ledger


# --- La propiedad ----------------------------------------------------------


def test_ningun_registro_del_bloque_de_control_recibe_corrupcion(limpio, bloque, corrida):
    corrupto, ledger = corrida
    assert ledger.corruptions, "sin corrupciones la propiedad se cumple por vacuidad"
    auditoria = auditar(limpio, corrupto, ledger)
    assert auditoria.casos == len(bloque)
    assert auditoria.sin_proteccion == (), auditoria.motivos


def test_la_propiedad_se_comprueba_contra_un_plan_que_si_toca_el_corpus(limpio, corrida):
    """Sin esto, la propiedad podria cumplirse porque el plan no corrompe nada."""
    _, ledger = corrida
    tocadas = {str(e.row_id) for e in ledger.corruptions}
    assert len(tocadas) > N_CORPUS * 0.1, f"solo {len(tocadas)} filas corrompidas de {N_CORPUS}"


def test_la_corrida_deja_el_veredicto_en_la_metadata_del_ledger(bloque, corrida):
    """Un bloque degradado tiene que viajar con el artefacto que contamina."""
    _, ledger = corrida
    control = ledger.metadata["bloque_control"]
    assert control["casos"] == len(bloque)
    assert control["sin_proteccion"] == 0
    assert set(control["familias"]) == {c.id for c in REGISTRO.casos_legitimos}
    assert sum(control["familias"].values()) == len(bloque)


# --- Que la auditoria vea los tres caminos, no solo el del ledger ----------


def test_la_auditoria_ve_una_celda_alterada_que_nadie_anoto(limpio, corrida):
    corrupto, ledger = corrida
    # El identificador vuelve del CSV como texto; el indice del corpus es
    # numerico. La prueba cruza ese limite a mano, igual que lo cruza el motor.
    fila = int(ledger.traps[0].row_id)
    manipulado = corrupto.copy()
    manipulado.at[fila, "sexo"] = "9"
    auditoria = auditar(limpio, manipulado, ledger)
    assert auditoria.sin_proteccion == (str(fila),)
    assert "sexo" in auditoria.motivos[str(fila)]


def test_la_auditoria_ve_una_anotacion_sobre_un_caso_de_control(limpio, corrida):
    corrupto, ledger = corrida
    fila = int(ledger.traps[1].row_id)
    contaminado = Ledger(
        list(ledger.entries) + [Entry(row_id=fila, column="sexo", strategy="E01_valor_fuera_de_dominio")]
    )
    auditoria = auditar(limpio, corrupto, contaminado)
    assert auditoria.sin_proteccion == (str(fila),)


def test_la_auditoria_ve_una_copia_de_un_caso_de_control(limpio, corrida):
    """E09 no toca la fila que copia ni la nombra en la anotacion de la copia.

    Si el bloque perdiera la proteccion frente a E09, el caso de control pasaria
    a ser un duplicado exacto sin que su fila cambiara ni apareciera en el
    ledger, y toda deteccion de A4 sobre el contaria como falso positivo.
    """
    corrupto, ledger = corrida
    fila = int(ledger.traps[2].row_id)
    copia = limpio.loc[fila].to_dict()
    copia["row_id"] = "copia"
    con_copia = pd.concat([corrupto, pd.DataFrame([copia], index=["copia"])])
    contaminado = Ledger(
        list(ledger.entries) + [Entry(row_id="copia", column=ROW_LEVEL, strategy="E09_duplicado_semantico")]
    )
    auditoria = auditar(limpio, con_copia, contaminado)
    assert auditoria.sin_proteccion == (str(fila),)
    assert "duplicada" in auditoria.motivos[str(fila)]


# --- El cuarto camino: lo que la auditoria no pudo mirar --------------------


def test_un_caso_de_control_que_no_se_localiza_no_se_declara_intacto(limpio, corrida):
    """El bloqueante de la ronda 7, con un defecto hermano del original.

    Los tres caminos trabajan sobre la interseccion de las claves de control con
    el indice del corpus. Una clave que no normaliza igual a los dos lados se
    cae de los tres a la vez -no hay fila que comparar, no hay contenido que
    indexar- y el veredicto salia «intacto» sobre un bloque que nadie habia
    mirado. Aqui se simula perdiendo del corpus una parte del bloque, que es lo
    que cualquier fallo de normalizacion produce.
    """
    corrupto, ledger = corrida
    perdidas = [str(e.row_id) for e in ledger.traps[: len(ledger.traps) // 3]]
    sin_ellas = corrupto.drop(index=[int(f) for f in perdidas])
    limpio_sin = limpio.drop(index=[int(f) for f in perdidas])

    auditoria = auditar(limpio_sin, sin_ellas, ledger)
    assert set(auditoria.no_verificadas) == set(perdidas)
    assert auditoria.sin_proteccion == (), "no estan corrompidas: estan sin mirar, y son cosas distintas"
    assert not auditoria.intacto, (
        "de una fila que no se inspecciono no se puede afirmar que no recibio corrupcion"
    )
    assert auditoria.verificadas == auditoria.casos - len(perdidas)
    assert "sin verificar" in auditoria.resumen()


def test_una_fila_del_bloque_que_desaparece_del_corrompido_se_reporta(limpio, corrida):
    corrupto, ledger = corrida
    fila = int(ledger.traps[0].row_id)
    auditoria = auditar(limpio, corrupto.drop(index=[fila]), ledger)
    assert auditoria.no_verificadas == (str(fila),)
    assert "desaparecio" in auditoria.motivos[str(fila)]
    assert not auditoria.intacto


def test_lo_corrompido_y_lo_no_verificado_no_se_cuentan_dos_veces(limpio, corrida):
    """Una fila alterada **y** ausente del limpio es un solo hecho. Contarla en
    los dos cubos inflaria el informe y haria dudar del resto."""
    corrupto, ledger = corrida
    fila = int(ledger.traps[0].row_id)
    contaminado = Ledger(
        list(ledger.entries) + [Entry(row_id=fila, column="sexo", strategy="E01_valor_fuera_de_dominio")]
    )
    auditoria = auditar(limpio.drop(index=[fila]), corrupto, contaminado)
    assert str(fila) in auditoria.sin_proteccion
    assert str(fila) not in auditoria.no_verificadas


def test_el_veredicto_en_la_metadata_declara_cuantas_se_verificaron(limpio, corrida):
    corrupto, ledger = corrida
    auditoria = auditar(limpio, corrupto, ledger)
    datos = auditoria.a_dict()
    assert datos["verificadas"] == datos["casos"], "en una corrida sana se mira el bloque entero"
    assert datos["no_verificadas"] == 0


# --- El criterio de seleccion ---------------------------------------------


def test_el_bloque_es_el_mismo_con_la_misma_semilla(limpio):
    censo = censo_de_instancias(limpio, REGISTRO)
    a, ca = seleccionar_trampas(limpio, REGISTRO, cupo=CUPO, run_label=ETIQUETA, excluir=censo.filas_nativas)
    b, cb = seleccionar_trampas(limpio, REGISTRO, cupo=CUPO, run_label=ETIQUETA, excluir=censo.filas_nativas)
    assert [(e.row_id, e.instance) for e in a] == [(e.row_id, e.instance) for e in b]
    assert ca.equals(cb)


def test_otra_etiqueta_de_corrida_da_otro_bloque(limpio):
    a, _ = seleccionar_trampas(limpio, REGISTRO, cupo=CUPO, run_label="r1")
    b, _ = seleccionar_trampas(limpio, REGISTRO, cupo=CUPO, run_label="r2")
    assert [e.row_id for e in a] != [e.row_id for e in b]


def test_las_familias_no_comparten_registros(bloque):
    ids = [e.row_id for e in bloque]
    assert len(ids) == len(set(ids))


def test_ninguna_fila_del_bloque_viola_una_instancia_en_el_corpus_limpio(limpio, bloque):
    """Legitimidad respecto de todo el registro, no solo de la familia que la nombra."""
    censo = censo_de_instancias(limpio, REGISTRO)
    assert censo.filas_nativas.isdisjoint({e.row_id for e in bloque})


def test_toda_familia_declara_fuente_y_una_instancia_a_la_que_se_aproxima():
    """Sin localizador, que la combinacion sea legitima es una conjetura del autor."""
    for caso in REGISTRO.casos_legitimos:
        assert caso.fuente is not None, f"{caso.id} sin procedencia documental"
        assert caso.fuente.localizador.strip(), caso.id
        assert caso.tipos_que_no_debe_disparar, f"{caso.id} no se aproxima a ninguna instancia"


def test_las_familias_cubren_las_formas_que_el_experimento_mide():
    """Una forma sin control no distingue una herramienta que acierta de una que marca todo."""
    cubiertas = set()
    for caso in REGISTRO.casos_legitimos:
        for ref in caso.tipos_que_no_debe_disparar:
            objetivo = REGISTRO[ref]
            insts = objetivo.instancias if hasattr(objetivo, "instancias") else (objetivo,)
            cubiertas.update(REGISTRO.forma_de(i.id).id for i in insts)
    assert {"F2_valor_fuera_del_dominio", "F6_categorias_mutuamente_excluyentes"} <= cubiertas
    assert {"F7_relacion_de_contencion_entre_conteos", "F11_discrepancia_entre_codificaciones"} <= cubiertas
    assert len(cubiertas) >= 8, sorted(cubiertas)


# --- El tamano -------------------------------------------------------------


def test_el_cupo_por_familia_sostiene_el_umbral_del_preregistro():
    """300 es el numero: con 150 la cota por familia no cabe bajo el 1 %."""
    assert cota_superior_sin_detecciones(CUPO_POR_FAMILIA) < 0.01
    assert cota_superior_sin_detecciones(150) > 0.01
    assert cota_superior_sin_detecciones(CUPO_POR_FAMILIA - 2) > 0.01, "300 deja de ser el minimo"


def test_una_familia_por_debajo_del_cupo_queda_declarada(limpio):
    _, conteo = seleccionar_trampas(limpio, REGISTRO, cupo=10_000, run_label=ETIQUETA)
    assert not conteo["suficiente"].any()
    assert (conteo["cota_95"] > 0.0).all()
    assert set(conteo.columns) >= {"caso", "poblacion", "seleccionadas", "cupo", "suficiente", "cota_95"}
