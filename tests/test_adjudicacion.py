"""El instrumento de adjudicacion manual de las detecciones invalidas.

El ledger y las detecciones de este modulo son de prueba y se nombran como tales:
filas 1 a 9 corrompidas, 20 a 22 en el bloque de control, 90 en adelante limpias.
Ninguna cifra de aqui corresponde a una corrida del experimento.
"""

from pathlib import Path

import pandas as pd
import pytest
import yaml

from dcgov.evaluation.adjudicacion import (
    ESTRATO_CONTROL,
    ESTRATO_RESTO,
    ESTRATO_SIN_ANOTACION,
    INDECIDIBLE,
    MINIMO_POR_ESTRATO,
    ORIGEN_COLUMNA,
    ORIGEN_DETECCION,
    VEREDICTOS,
    ContextoFicha,
    Ficha,
    FichaAjena,
    FichaIncompleta,
    SinCasosDecidibles,
    VeredictoDesconocido,
    asignar,
    colapsar_estratos,
    estratos_por_fila,
    muestrear,
    nativas_por_fila,
    precision_ajustada,
    reglas_de_detecciones,
    reglas_por_columna,
    tabla_ajustada,
    tamano_de_muestra,
    wilson,
)
from dcgov.evaluation.metrics import clasificar, evaluate
from dcgov.injection.ledger import Entry, Ledger

SESION4 = Path(__file__).resolve().parents[1] / "docs/resultados/sesion4"

LEDGER_DE_PRUEBA = Ledger(
    [
        Entry(1, "sexo", "E06_desplazamiento_de_categoria", "1", "2", instance="PB1_prueba"),
        Entry(2, "sexo", "E06_desplazamiento_de_categoria", "2", "1", instance="PB1_prueba"),
        Entry(3, "area", "E01_valor_fuera_de_dominio", "1", "99", instance="PB2_prueba"),
        Entry(4, "area", "E01_valor_fuera_de_dominio", "1", "99", instance="PB2_prueba"),
        Entry(20, "*", "", is_trap=True, instance="PC_control"),
        Entry(21, "*", "", is_trap=True, instance="PC_control"),
    ]
)

# Tres validas (1/sexo, 3/area, 4/area) y nueve invalidas.
DETECCIONES_DE_PRUEBA = [
    (1, "sexo"),
    (3, "area"),
    (4, "area"),
    (1, "area"),
    (2, "area"),
    (20, "sexo"),
    (21, "peso"),
    (90, "peso"),
    (91, "peso"),
    (92, "peso"),
    (93, "peso"),
    (94, "peso"),
]


def clas_de_prueba():
    return clasificar(LEDGER_DE_PRUEBA, DETECCIONES_DE_PRUEBA)


def ficha_de_prueba(n=6, **kwargs):
    return muestrear(clas_de_prueba(), LEDGER_DE_PRUEBA, tool="LP", n=n, **kwargs)


def adjudicar(ficha, veredictos, tmp_path, nombre="ficha.csv"):
    """Escribe la ficha, le pone veredictos como lo haria una persona, y la relee."""
    ruta = tmp_path / nombre
    ficha.save(ruta)
    frame = pd.read_csv(ruta, dtype=str, keep_default_na=False)
    frame["veredicto"] = list(veredictos)
    frame.to_csv(ruta, index=False)
    return Ficha.load(ruta)


# ------------------------------------------------------------------ muestreo


def test_la_muestra_solo_contiene_detecciones_invalidas():
    """Se pide mas de lo que hay: la poblacion son las nueve invalidas, no las doce."""
    clas = clas_de_prueba()
    ficha = ficha_de_prueba(n=len(DETECCIONES_DE_PRUEBA))
    sacadas = set(zip(ficha.frame["row_id"], ficha.frame["columna"]))
    assert len(sacadas) == len(clas.invalidas) == 9
    assert sacadas == set(clas.invalidas)
    assert not sacadas & set(clas.validas)


def test_la_misma_semilla_y_el_mismo_insumo_dan_la_misma_muestra():
    """Sin derivacion por etiqueta desde dcgov.seeds, dos corridas difieren (ADR-000)."""
    a = ficha_de_prueba().frame["id_caso"].tolist()
    b = ficha_de_prueba().frame["id_caso"].tolist()
    assert a == b


def test_cada_linea_base_se_muestrea_con_su_propio_generador():
    """Anadir una linea base no puede cambiar la muestra ya adjudicada de otra."""
    clas = clas_de_prueba()
    una = muestrear(clas, LEDGER_DE_PRUEBA, tool="LP", n=4).frame["row_id"].tolist()
    otra = muestrear(clas, LEDGER_DE_PRUEBA, tool="LQ", n=4).frame["row_id"].tolist()
    assert una != otra, "dos lineas con la misma etiqueta de semilla producirian la misma muestra"


def test_la_semilla_derivada_queda_declarada_en_el_sidecar():
    meta = ficha_de_prueba().metadata
    assert meta["etiqueta_semilla"] == "adjudicacion:LP"
    assert isinstance(meta["semilla_derivada"], int)
    assert meta["global_seed"] == 20260902


def test_el_identificador_de_caso_no_depende_del_orden_de_la_ficha():
    """Una hoja de calculo reordena filas; los veredictos deben seguir a su caso."""
    ficha = ficha_de_prueba()
    por_fila = dict(zip(zip(ficha.frame["row_id"], ficha.frame["columna"]), ficha.frame["id_caso"]))
    otra = muestrear(clas_de_prueba(), LEDGER_DE_PRUEBA, tool="LP", n=9)
    for clave, caso in zip(zip(otra.frame["row_id"], otra.frame["columna"]), otra.frame["id_caso"]):
        if clave in por_fila:
            assert por_fila[clave] == caso


# ------------------------------------------------------------------ estratificacion


def test_el_estrato_separa_control_anotada_y_sin_anotacion():
    estratos = estratos_por_fila(LEDGER_DE_PRUEBA)
    assert estratos["1"] == "PB1_prueba"
    assert estratos["20"] == ESTRATO_CONTROL
    assert "90" not in estratos


def test_una_fila_con_dos_instancias_lleva_las_dos_en_su_estrato():
    ledger = Ledger(
        [
            Entry(7, "sexo", "E06_desplazamiento_de_categoria", instance="PB1_prueba"),
            Entry(7, "area", "E01_valor_fuera_de_dominio", instance="PB2_prueba"),
        ]
    )
    assert estratos_por_fila(ledger)["7"] == "PB1_prueba+PB2_prueba"


def test_la_ficha_cubre_los_tres_estratos_cuando_la_muestra_lo_permite():
    ficha = muestrear(clas_de_prueba(), LEDGER_DE_PRUEBA, tool="LP", n=9)
    assert set(ficha.frame["estrato"]) == {"PB1_prueba", ESTRATO_CONTROL, ESTRATO_SIN_ANOTACION}


def test_el_reparto_es_proporcional_al_tamano_del_estrato():
    assert asignar({"grande": 80, "chico": 20}, 10) == {"grande": 8, "chico": 2}


def test_el_reparto_no_entrega_mas_casos_de_los_que_el_estrato_tiene():
    reparto = asignar({"grande": 97, "chico": 1, "otro": 2}, 50)
    assert reparto["chico"] <= 1 and reparto["otro"] <= 2
    assert sum(reparto.values()) == 50


def test_el_reparto_es_determinista_ante_empates():
    """Con restos iguales el desempate es el nombre, no el orden del diccionario."""
    uno = asignar({"a": 10, "b": 10, "c": 10}, 4)
    otro = asignar({"c": 10, "b": 10, "a": 10}, 4)
    assert uno == otro


def test_no_se_pueden_pedir_mas_casos_que_la_poblacion():
    with pytest.raises(ValueError, match="poblacion"):
        asignar({"a": 3}, 10)


# ------------------------------------------------------------------ tamano de muestra


def test_el_tamano_sale_del_margen_y_de_la_precision_cruda():
    """115 no es una constante: es lo que pide +-4 puntos con precision cruda 0,564."""
    assert tamano_de_muestra(852, 0.564, margen=0.04) == 115
    assert tamano_de_muestra(852, 0.564, margen=0.02) > tamano_de_muestra(852, 0.564, margen=0.04)


def test_cuanto_mas_baja_la_precision_cruda_mas_grande_la_muestra():
    """La holgura que la correccion puede mover es (1 - cruda): mas holgura, mas muestra."""
    assert tamano_de_muestra(5000, 0.20, margen=0.04) > tamano_de_muestra(5000, 0.80, margen=0.04)


def test_el_tamano_nunca_supera_la_poblacion():
    assert tamano_de_muestra(40, 0.10, margen=0.04) == 40


def test_sin_detecciones_invalidas_no_hay_nada_que_adjudicar():
    assert tamano_de_muestra(0, 1.0) == 0


# ------------------------------------------------------------------ contenido de la ficha


def test_la_ficha_trae_lo_que_el_ledger_dice_de_la_fila():
    ficha = muestrear(clas_de_prueba(), LEDGER_DE_PRUEBA, tool="LP", n=9)
    por_fila = dict(zip(ficha.frame["row_id"], ficha.frame["ledger_fila"]))
    assert "PB1_prueba [sexo: '1' -> '2']" == por_fila["1"]
    assert por_fila["90"] == "(sin anotacion)"


def test_la_ficha_marca_las_filas_del_bloque_de_control():
    ficha = muestrear(clas_de_prueba(), LEDGER_DE_PRUEBA, tool="LP", n=9)
    control = dict(zip(ficha.frame["row_id"], ficha.frame["en_control"]))
    assert control["20"] == "si" and control["90"] == "no"


def test_la_ficha_marca_las_violaciones_nativas():
    ficha = muestrear(
        clas_de_prueba(),
        LEDGER_DE_PRUEBA,
        tool="LP",
        n=9,
        contexto=ContextoFicha(nativas={"91": "PB9_prueba"}),
    )
    nativa = dict(zip(ficha.frame["row_id"], ficha.frame["nativa"]))
    assert nativa["91"] == "PB9_prueba" and nativa["90"] == "no"


def test_la_ficha_trae_el_valor_marcado_y_la_fila_completa():
    """Las instancias de contradiccion no se juzgan sin ver las otras columnas."""
    corpus = pd.DataFrame(
        {"row_id": ["90", "91"], "peso": ["9999", "3200"], "area": ["1", ""], "sexo": [None, "2"]}
    )
    ficha = muestrear(
        clas_de_prueba(), LEDGER_DE_PRUEBA, tool="LP", n=9, contexto=ContextoFicha(corpus=corpus)
    )
    fila = ficha.frame.set_index("row_id").loc["90"]
    assert fila["valor"] == "9999"
    assert '"area": "1"' in fila["fila_json"]
    assert "sexo" not in fila["fila_json"], "las celdas vacias se omiten"


def test_un_nulo_en_la_celda_marcada_se_distingue_de_una_celda_sin_corpus():
    corpus = pd.DataFrame({"row_id": ["90"], "peso": [None]})
    con = muestrear(
        clas_de_prueba(), LEDGER_DE_PRUEBA, tool="LP", n=9, contexto=ContextoFicha(corpus=corpus)
    ).frame.set_index("row_id")
    sin = muestrear(clas_de_prueba(), LEDGER_DE_PRUEBA, tool="LP", n=9).frame.set_index("row_id")
    assert con.loc["90", "valor"] == "(nulo)"
    assert sin.loc["90", "valor"] == ""


def test_la_regla_de_la_deteccion_se_prefiere_a_la_candidata_por_columna():
    detecciones = pd.DataFrame(
        {"row_id": ["90"], "column": ["peso"], "regla": ["peso_prueba"], "mensaje": ["mensaje de prueba"]}
    )
    contexto = ContextoFicha(
        reglas={"peso": [("candidata_de_prueba", "is_not_null()")]},
        reglas_por_deteccion=reglas_de_detecciones(detecciones),
    )
    ficha = muestrear(clas_de_prueba(), LEDGER_DE_PRUEBA, tool="LP", n=9, contexto=contexto)
    fila = ficha.frame.set_index("row_id")
    assert fila.loc["90", "regla"] == "peso_prueba"
    assert fila.loc["90", "regla_origen"] == ORIGEN_DETECCION
    # Para las filas sin regla en el CSV queda la candidata, marcada como tal.
    assert fila.loc["91", "regla_origen"] == ORIGEN_COLUMNA


def test_el_vocabulario_de_veredictos_queda_declarado_en_el_sidecar(tmp_path):
    ruta = ficha_de_prueba().save(tmp_path / "f.csv")
    import json

    meta = json.loads(Path(str(ruta) + ".meta.json").read_text(encoding="utf-8"))
    assert meta["vocabulario"] == sorted(VEREDICTOS)
    assert len(VEREDICTOS) == 4


# ------------------------------------------------------------------ firma de la ficha


def test_llenar_los_veredictos_no_rompe_la_firma(tmp_path):
    """La firma cubre las columnas fijas: la ficha existe para que alguien escriba en ella."""
    ficha = adjudicar(ficha_de_prueba(), ["falso_positivo"] * 6, tmp_path)
    assert len(ficha.frame) == 6


def test_una_ficha_con_columnas_fijas_alteradas_se_rechaza(tmp_path):
    ruta = ficha_de_prueba().save(tmp_path / "f.csv")
    frame = pd.read_csv(ruta, dtype=str, keep_default_na=False)
    frame.loc[0, "row_id"] = "999"
    frame["veredicto"] = "falso_positivo"
    frame.to_csv(ruta, index=False)
    with pytest.raises(FichaAjena, match="modificadas"):
        Ficha.load(ruta)


def test_una_ficha_a_la_que_le_faltan_casos_se_rechaza(tmp_path):
    ruta = ficha_de_prueba().save(tmp_path / "f.csv")
    frame = pd.read_csv(ruta, dtype=str, keep_default_na=False)
    frame["veredicto"] = "falso_positivo"
    frame.iloc[1:].to_csv(ruta, index=False)
    with pytest.raises(FichaAjena, match="mismos casos"):
        Ficha.load(ruta)


def test_una_ficha_sin_sidecar_se_rechaza(tmp_path):
    ruta = ficha_de_prueba().save(tmp_path / "f.csv")
    Path(str(ruta) + ".meta.json").unlink()
    with pytest.raises(FichaAjena, match="meta.json"):
        Ficha.load(ruta)


def test_un_csv_cualquiera_no_es_una_ficha(tmp_path):
    ruta = tmp_path / "otro.csv"
    pd.DataFrame({"row_id": ["1"], "column": ["sexo"]}).to_csv(ruta, index=False)
    with pytest.raises(FichaAjena, match="columnas"):
        Ficha.load(ruta)


# ------------------------------------------------------------------ veredictos


def test_una_ficha_incompleta_falla_diciendo_cuantos_faltan(tmp_path):
    ficha = adjudicar(ficha_de_prueba(), ["falso_positivo", "", "", "", "", ""], tmp_path)
    with pytest.raises(FichaIncompleta, match="5 de 6 casos siguen sin veredicto"):
        ficha.veredictos()


def test_un_veredicto_fuera_del_vocabulario_falla_nombrandolo(tmp_path):
    ficha = adjudicar(ficha_de_prueba(), ["no_se"] + ["falso_positivo"] * 5, tmp_path)
    with pytest.raises(VeredictoDesconocido, match="no_se"):
        ficha.veredictos()


def test_los_veredictos_se_leen_sin_importar_mayusculas_ni_espacios(tmp_path):
    ficha = adjudicar(ficha_de_prueba(), [" Falso_Positivo "] + ["atribucion"] * 5, tmp_path)
    assert ficha.veredictos().tolist()[0] == "falso_positivo"


# ------------------------------------------------------------------ el calculo


def test_si_todo_era_falso_positivo_la_ajustada_es_la_cruda(tmp_path):
    ficha = adjudicar(ficha_de_prueba(n=9), ["falso_positivo"] * 9, tmp_path)
    r = precision_ajustada(ficha)
    assert r.precision_ajustada == pytest.approx(r.precision_cruda)
    assert r.theta == 0.0


def test_si_toda_invalida_se_rescata_la_ajustada_es_uno(tmp_path):
    ficha = adjudicar(ficha_de_prueba(n=9), ["atribucion"] * 9, tmp_path)
    r = precision_ajustada(ficha)
    assert r.precision_ajustada == pytest.approx(1.0)
    assert r.precision_cruda < 1.0


def test_la_cruda_coincide_con_la_de_la_funcion_de_evaluacion():
    """La ficha no puede corregir una precision distinta de la publicada."""
    r = evaluate(LEDGER_DE_PRUEBA, DETECCIONES_DE_PRUEBA, "LP", n_rows=100)
    meta = ficha_de_prueba().metadata
    assert meta["precision_cruda"] == pytest.approx(r.precision)
    assert meta["n_detecciones"] == r.n_detections


def test_rescatar_una_parte_deja_la_ajustada_entre_la_cruda_y_uno(tmp_path):
    veredictos = ["atribucion", "nativa", "falso_positivo"] * 3
    r = precision_ajustada(adjudicar(ficha_de_prueba(n=9), veredictos, tmp_path))
    assert r.precision_cruda < r.precision_ajustada < 1.0
    assert r.conteo == {"atribucion": 3, "falso_positivo": 3, "indecidible": 0, "nativa": 3}


def test_el_intervalo_rodea_el_punto_y_no_sale_de_cero_uno(tmp_path):
    veredictos = ["atribucion", "nativa", "falso_positivo"] * 3
    r = precision_ajustada(adjudicar(ficha_de_prueba(n=9), veredictos, tmp_path))
    assert r.ic[0] <= r.precision_ajustada <= r.ic[1]
    assert 0.0 <= r.ic[0] and r.ic[1] <= 1.0


def test_el_intervalo_no_degenera_cuando_la_proporcion_es_extrema(tmp_path):
    """Con Wald, nueve de nueve rescatados dan un intervalo de ancho cero."""
    r = precision_ajustada(adjudicar(ficha_de_prueba(n=9), ["nativa"] * 9, tmp_path))
    assert r.ic[0] < r.ic[1]
    assert r.ic[0] < r.precision_ajustada


def test_los_indecidibles_salen_del_punto_y_vuelven_como_cotas(tmp_path):
    veredictos = ["atribucion", "atribucion", "falso_positivo", INDECIDIBLE] + ["falso_positivo"] * 5
    r = precision_ajustada(adjudicar(ficha_de_prueba(n=9), veredictos, tmp_path))
    assert r.n_decidibles == 8 and r.n_muestra == 9
    assert r.cota_inferior <= r.precision_ajustada <= r.cota_superior
    assert r.cota_inferior < r.cota_superior, "un indecidible tiene que abrir las cotas"


def test_sin_indecidibles_las_cotas_coinciden_con_el_punto(tmp_path):
    veredictos = ["atribucion", "falso_positivo"] * 4 + ["nativa"]
    r = precision_ajustada(adjudicar(ficha_de_prueba(n=9), veredictos, tmp_path))
    assert r.cota_inferior == pytest.approx(r.precision_ajustada)
    assert r.cota_superior == pytest.approx(r.precision_ajustada)


def test_una_muestra_toda_indecidible_falla_en_vez_de_devolver_una_cifra(tmp_path):
    ficha = adjudicar(ficha_de_prueba(n=6), [INDECIDIBLE] * 6, tmp_path)
    with pytest.raises(SinCasosDecidibles, match="no hay nada que"):
        precision_ajustada(ficha)


def test_la_advertencia_aparece_cuando_lo_indecidible_pasa_del_umbral(tmp_path):
    muchos = [INDECIDIBLE] * 3 + ["falso_positivo"] * 6
    r = precision_ajustada(adjudicar(ficha_de_prueba(n=9), muchos, tmp_path))
    assert "ADVERTENCIA" in r.summary()
    pocos = precision_ajustada(
        adjudicar(ficha_de_prueba(n=9), ["falso_positivo"] * 9, tmp_path, nombre="b.csv")
    )
    assert "ADVERTENCIA" not in pocos.summary()


def test_el_estimador_pondera_por_el_tamano_del_estrato_en_la_poblacion(tmp_path):
    """El peso de cada estrato es su tamano en la poblacion, no en la muestra."""
    ficha = muestrear(clas_de_prueba(), LEDGER_DE_PRUEBA, tool="LP", n=9)
    r = precision_ajustada(adjudicar(ficha, ["atribucion"] * 9, tmp_path))
    pesos = r.por_estrato.set_index("estrato")["N_h"]
    assert pesos.sum() == ficha.metadata["n_invalidas"]
    assert pesos[ESTRATO_SIN_ANOTACION] > pesos[ESTRATO_CONTROL]


def test_ninguna_poblacion_queda_sin_representar(tmp_path):
    """El defecto que cerro el colapso de estratos.

    Un estrato sin casos sorteados obliga a imputarle el theta global **con
    varianza cero**: su poblacion entra en el punto y no entra en el intervalo.
    Con el colapso en el diseño no queda poblacion bajo esa imputacion, y la
    advertencia que la declaraba no tiene nada que declarar.
    """
    r = precision_ajustada(adjudicar(ficha_de_prueba(n=3), ["atribucion"] * 3, tmp_path))
    assert r.n_invalidas_representadas == r.n_invalidas
    assert "heredan el theta global" not in r.summary()


def test_si_quedara_poblacion_sin_representar_el_resultado_lo_dice(tmp_path):
    """La advertencia se conserva como red: el colapso no puede con el caso
    degenerado en que un estrato grande no recibe casos, y callarlo seria peor
    que no haberlo evitado."""
    ficha = adjudicar(ficha_de_prueba(n=3), ["atribucion"] * 3, tmp_path, nombre="huerfano.csv")
    ficha.metadata["poblacion_por_estrato"] = {
        **ficha.metadata["poblacion_por_estrato"],
        "estrato_que_nadie_sorteo": 40,
    }
    ficha.metadata["n_invalidas"] = sum(ficha.metadata["poblacion_por_estrato"].values())
    r = precision_ajustada(ficha)
    assert r.n_invalidas_representadas < r.n_invalidas
    assert "heredan el theta global" in r.summary()
    huerfano = r.por_estrato.set_index("estrato").loc["estrato_que_nadie_sorteo"]
    assert huerfano["n_h"] == 0 and huerfano["N_h"] == 40, (
        "el estrato sin casos tiene que verse en el cuadro, no deducirse de un total que no cuadra"
    )


def test_el_tamano_efectivo_no_supera_los_casos_adjudicados(tmp_path):
    veredictos = ["atribucion", "nativa", "falso_positivo"] * 3
    r = precision_ajustada(adjudicar(ficha_de_prueba(n=9), veredictos, tmp_path))
    assert r.n_efectivo <= r.n_decidibles


def test_la_tabla_pone_la_cruda_y_la_ajustada_lado_a_lado(tmp_path):
    r = precision_ajustada(adjudicar(ficha_de_prueba(n=9), ["atribucion"] * 9, tmp_path))
    tabla = tabla_ajustada([r])
    assert list(tabla["Herramienta"]) == ["LP"]
    assert "Precision cruda" in tabla.columns and "Precision ajustada" in tabla.columns
    assert "IC 95%" in tabla.columns


# ------------------------------------------------------------------ diseno estratificado
#
# Las pruebas de arriba adjudican las nueve invalidas del ledger de prueba, que es
# un censo: con n_h = N_h la correccion por poblacion finita anula la varianza de
# cada estrato y el intervalo sale del conteo de decidibles. Para ejercer el
# estimador estratificado de verdad hace falta una poblacion mayor que la muestra.

LEDGER_GRANDE = Ledger(
    [Entry(i, "sexo", "E06_prueba", "1", "2", instance="PB1_prueba") for i in range(1, 11)]
    + [Entry(i, "area", "E01_prueba", "1", "99", instance="PB2_prueba") for i in range(11, 21)]
    + [Entry(i, "*", "", is_trap=True, instance="PC_control") for i in range(21, 31)]
)

# Sesenta invalidas en cuatro estratos de 10, 10, 10 y 30, y diez aciertos.
DETECCIONES_GRANDES = (
    [(i, "otra") for i in range(1, 21)]
    + [(i, "sexo") for i in range(21, 31)]
    + [(i, "peso") for i in range(90, 120)]
    + [(i, "sexo") for i in range(1, 11)]
)


def ficha_grande(n):
    clas = clasificar(LEDGER_GRANDE, DETECCIONES_GRANDES)
    return muestrear(clas, LEDGER_GRANDE, tool="LG", n=n)


def alternados(ficha, tmp_path, nombre):
    """Mitad rescatada y mitad error en cada estrato: la varianza no es cero."""
    veredictos = ["atribucion" if i % 2 else "falso_positivo" for i in range(len(ficha.frame))]
    return precision_ajustada(adjudicar(ficha, veredictos, tmp_path, nombre=nombre))


def test_con_muestra_parcial_la_varianza_del_diseno_entra_en_el_intervalo(tmp_path):
    """Con n_h < N_h la correccion por poblacion finita deja de anular la varianza."""
    r = alternados(ficha_grande(24), tmp_path, "g24.csv")
    assert r.n_muestra == 24 and r.n_invalidas == 60
    assert set(r.por_estrato["n_h"]) == {4, 12}
    assert (r.por_estrato["n_h"] < r.por_estrato["N_h"]).all()
    assert r.ic[0] < r.precision_ajustada < r.ic[1]


def test_el_tamano_efectivo_se_topa_en_los_casos_adjudicados(tmp_path):
    """La estratificacion reduce la varianza; sin tope, el intervalo se estrecharia
    por debajo de lo que sostienen los casos realmente juzgados."""
    r = alternados(ficha_grande(24), tmp_path, "g24b.csv")
    assert r.n_efectivo == r.n_decidibles == 24


def test_adjudicar_mas_casos_estrecha_el_intervalo(tmp_path):
    """Es la razon de ser del calculo del tamano de muestra."""
    pocos = alternados(ficha_grande(6), tmp_path, "g6.csv")
    muchos = alternados(ficha_grande(24), tmp_path, "g24c.csv")
    ancho = lambda r: r.ic[1] - r.ic[0]  # noqa: E731
    assert ancho(muchos) < ancho(pocos)


def test_el_diseno_no_deja_estratos_de_un_solo_caso(tmp_path):
    """Con n_h = 1 el estrato da theta y no da varianza, de modo que el intervalo
    se calcularia sobre un diseño distinto del que se muestreo. El colapso los
    evita en el reparto en vez de repararlos al estimar."""
    r = alternados(ficha_grande(6), tmp_path, "g6b.csv")
    assert (r.por_estrato["n_h"] == 1).sum() == 0
    assert (r.por_estrato["n_h"] >= MINIMO_POR_ESTRATO).all()
    assert r.n_efectivo < r.n_decidibles, "la varianza del diseño sigue entrando"
    assert r.ic[0] < r.precision_ajustada < r.ic[1]


# ------------------------------------------------------------------ Wilson


def test_wilson_reproduce_un_valor_de_referencia():
    """60 de 100 al 95 %: 0,5020-0,6906 (Brown, Cai y DasGupta, 2001)."""
    bajo, alto = wilson(60, 100)
    assert bajo == pytest.approx(0.5020, abs=5e-4)
    assert alto == pytest.approx(0.6906, abs=5e-4)


def test_wilson_no_sale_del_intervalo_unidad():
    assert wilson(0, 20)[0] == 0.0 and wilson(0, 20)[1] < 1.0
    assert wilson(20, 20)[1] == 1.0 and wilson(20, 20)[0] > 0.0


def test_una_confianza_no_tabulada_se_rechaza():
    with pytest.raises(ValueError, match="no admitida"):
        wilson(5, 10, confianza=0.93)


def test_wilson_sin_casos_se_rechaza():
    with pytest.raises(ValueError, match="al menos un caso"):
        wilson(0, 0)


def test_un_margen_imposible_se_rechaza():
    with pytest.raises(ValueError, match="fuera de"):
        tamano_de_muestra(100, 0.5, margen=1.5)


def test_sin_casos_que_repartir_el_reparto_es_vacio():
    assert asignar({"a": 5, "b": 5}, 0) == {"a": 0, "b": 0}


def test_una_ficha_cuyo_sidecar_no_declara_los_estratos_se_rechaza(tmp_path):
    """Sin los tamanos de los estratos no hay estimador ponderado que calcular."""
    ficha = adjudicar(ficha_de_prueba(n=6), ["falso_positivo"] * 6, tmp_path)
    ficha.metadata.pop("poblacion_por_estrato")
    with pytest.raises(FichaAjena, match="poblacion_por_estrato"):
        precision_ajustada(ficha)


# ------------------------------------------------------------------ artefactos publicados


def test_lee_las_reglas_de_la_corrida_publicada():
    """reglas_L1.yaml de la sesion 4, sin modificarlo: de ahi sale la columna 'regla'."""
    reglas = reglas_por_columna(yaml.safe_load((SESION4 / "reglas_L1.yaml").read_text(encoding="utf-8")))
    assert "areanac" in reglas
    nombres = [n for n, _ in reglas["areanac"]]
    assert "areanac_is_null_or_empty" in nombres and "areanac_other_value" in nombres
    mensajes = dict(reglas["areanac"])
    assert mensajes["areanac_other_value"].startswith("is_in_list(")


def test_las_detecciones_publicadas_no_traen_regla():
    """Por eso la ficha cae en la candidata por columna y lo deja dicho."""
    frame = pd.read_csv(SESION4 / "detecciones_L1.csv", dtype=str)
    assert list(frame.columns) == ["row_id", "column"]
    assert reglas_de_detecciones(frame) == {}


def test_el_tamano_para_la_corrida_publicada_de_l1():
    """Con la comparativa publicada -1954 detecciones, precision 0,564- la muestra es 115."""
    comparativa = pd.read_csv(SESION4 / "comparativa.csv").set_index("Herramienta")
    n_detecciones = int(comparativa.loc["L1", "Detecciones"])
    cruda = float(comparativa.loc["L1", "Precision"])
    n_invalidas = n_detecciones - round(n_detecciones * cruda)
    assert n_invalidas == 852
    assert tamano_de_muestra(n_invalidas, cruda) == 115


def test_sobre_las_detecciones_publicadas_sin_ledger_todas_son_invalidas():
    """Caso limite real: con un ledger vacio no hay acierto posible y la muestra es el censo."""
    frame = pd.read_csv(SESION4 / "detecciones_L1.csv", dtype=str)
    pares = list(zip(frame["row_id"], frame["column"]))
    clas = clasificar(Ledger([]), pares)
    assert len(clas.validas) == 0
    assert len(clas.invalidas) == len(set(pares))
    ficha = muestrear(clas, Ledger([]), tool="L1_sin_ledger")
    assert set(ficha.frame["estrato"]) == {ESTRATO_SIN_ANOTACION}
    assert len(ficha.frame) == tamano_de_muestra(len(clas.invalidas), 0.0)


def test_nativas_por_fila_lee_el_censo_de_nativas():
    frame = pd.DataFrame({"row_id": ["7", "7", "8"], "instance": ["PB2_prueba", "PB1_prueba", "PB1_prueba"]})
    assert nativas_por_fila(frame) == {"7": "PB1_prueba+PB2_prueba", "8": "PB1_prueba"}


# ------------------------------------------------------------------ colapso de estratos


def test_ningun_estrato_final_queda_por_debajo_del_minimo():
    """La propiedad que define el colapso. Sin ella el reparto deja estratos en
    cero y el estimador no tiene mas remedio que imputarles el theta global."""
    poblacion = {"grande": 500, "mediano": 200, **{f"chico{i}": 4 for i in range(20)}}
    n = 60
    tamanos, mapa = colapsar_estratos(poblacion, n)
    reparto = asignar(tamanos, n)
    assert all(k >= MINIMO_POR_ESTRATO for k in reparto.values()), reparto
    assert all(k > 0 for k in reparto.values())


def test_el_colapso_conserva_la_poblacion_y_mapea_todo_nombre():
    poblacion = {"grande": 500, "mediano": 200, **{f"chico{i}": 4 for i in range(20)}}
    tamanos, mapa = colapsar_estratos(poblacion, 60)
    assert sum(tamanos.values()) == sum(poblacion.values())
    assert set(mapa) == set(poblacion), "todo estrato original tiene que tener destino"
    assert set(mapa.values()) <= set(tamanos)
    assert mapa["grande"] == "grande"
    assert mapa["chico0"] == ESTRATO_RESTO


def test_no_se_colapsa_lo_que_no_hace_falta():
    """Un reparto que ya alcanza a todos no se toca: fundir estratos cuesta la
    reduccion de varianza que la estratificacion daba."""
    poblacion = {"a": 100, "b": 100, "c": 100}
    tamanos, mapa = colapsar_estratos(poblacion, 60)
    assert tamanos == poblacion
    assert mapa == {h: h for h in poblacion}


def test_un_solo_estrato_corto_no_se_funde_consigo_mismo():
    tamanos, mapa = colapsar_estratos({"unico": 7}, 3)
    assert tamanos == {"unico": 7} and mapa == {"unico": "unico"}


def test_el_colapso_no_depende_del_orden_del_diccionario():
    poblacion = {"grande": 500, "mediano": 200, **{f"chico{i}": 4 for i in range(20)}}
    revuelto = dict(sorted(poblacion.items(), reverse=True))
    assert colapsar_estratos(poblacion, 60) == colapsar_estratos(revuelto, 60)


def test_la_ficha_conserva_el_estrato_que_el_ledger_declara():
    """El colapso es una decision del diseño y no puede borrar lo que el ledger
    dice: el adjudicador juzga por la instancia, no por el estrato del reparto."""
    ficha = ficha_de_prueba(n=3)
    assert "estrato_declarado" in ficha.frame.columns
    declarados = set(ficha.frame["estrato_declarado"])
    assert declarados <= set(ficha.metadata["poblacion_por_estrato_declarado"])
    assert ESTRATO_RESTO not in declarados
    assert ficha.metadata["minimo_por_estrato"] == MINIMO_POR_ESTRATO


def test_el_sidecar_declara_que_se_fundio_con_que():
    ficha = ficha_de_prueba(n=3)
    colapso = ficha.metadata["colapso_de_estratos"]
    assert colapso, "este caso colapsa; si dejara de hacerlo, la prueba no prueba nada"
    assert set(colapso.values()) == {ESTRATO_RESTO}
    assert sum(ficha.metadata["poblacion_por_estrato"].values()) == sum(
        ficha.metadata["poblacion_por_estrato_declarado"].values()
    )


def _simulacion():
    """Carga el guion de cobertura por ruta.

    Se carga el guion publicado y no se reescribe su bucle aqui: una prueba que
    reimplementa lo que verifica comparte con ello los supuestos equivocados, y
    es el modo de fallo que la ronda 7 encontro tres veces.
    """
    import importlib.util

    ruta = Path(__file__).resolve().parents[1] / "experiments/adjudicacion/cobertura_del_intervalo.py"
    spec = importlib.util.spec_from_file_location("cobertura_del_intervalo", ruta)
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


def test_sin_colapso_el_intervalo_del_95_no_cubre_el_95():
    """El defecto, medido. Con una cola larga de estratos pequeños el reparto
    deja un cuarto de la poblacion sin representar, se le imputa el theta global
    con varianza cero, y el intervalo nominal del 95 % cubre poco mas de la
    mitad de las veces."""
    import numpy as np

    sim = _simulacion()
    sin = sim.medir(80, 50, colapsar=False, reps=200, generador=np.random.default_rng(sim.SEMILLA))
    assert sin["sin_representar"] > 0.2
    assert sin["cobertura"] < 0.85, sin


def test_con_colapso_el_intervalo_cubre_lo_que_dice_cubrir():
    """Y la correccion, medida con el mismo guion: ninguna poblacion sin
    representar y cobertura por encima del nominal, a costa de ancho."""
    import numpy as np

    sim = _simulacion()
    generador = np.random.default_rng(sim.SEMILLA)
    con = sim.medir(80, 50, colapsar=True, reps=200, generador=generador)
    assert con["sin_representar"] == 0.0
    assert con["cobertura"] >= 0.95, con
