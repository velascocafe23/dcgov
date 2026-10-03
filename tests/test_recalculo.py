"""Que el ledger se pueda publicar sin microdato y que publicado baste para recalcular.

Las tres propiedades que este modulo vigila, y lo que se rompe si cada una cae:

1. La exportacion no deja pasar `original_value` ni `injected_value`. Es una
   condicion de uso de la fuente y no una preferencia: si cae, el artefacto deja
   de ser publicable y con el la unica via de recalculo que no exige el `.sav`.
2. Evaluar con la exportacion da exactamente lo mismo que evaluar con el ledger
   completo. Si cae, el recalculo mide otra cosa y coincidir seria casualidad.
3. `make recalcular` falla si una cifra se mueve. Si cae, el objetivo sale verde
   sobre una tabla alterada, que es peor que no tener objetivo.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pandas as pd
import pytest

from dcgov.injection.ledger import (
    COLUMNAS_DE_MICRODATO,
    COLUMNAS_PUBLICABLES,
    LEDGER_COLUMNS,
    ROW_LEVEL,
    Entry,
    Ledger,
)
from dcgov.recalculo import EXCLUIDAS, LEDGER, exportar, recalcular, verificar
from dcgov.reproducibilidad import ENTRADAS

ORIGINAL = "VALOR-ORIGINAL-DEL-DANE"
INYECTADO = "VALOR-INYECTADO"


def ledger_sintetico() -> Ledger:
    """Una corrida en miniatura con las tres formas de anotacion que existen.

    Los valores llevan una marca reconocible para que la prueba de fuga busque
    el contenido y no solo el nombre de la columna: retirar la cabecera y dejar
    el valor en otro sitio pasaria una prueba que solo mirara nombres.
    """
    return Ledger(
        [
            Entry(
                1,
                "sexo",
                "E06_desplazamiento_de_categoria",
                ORIGINAL,
                INYECTADO,
                instance="B3_ges_doble_codificacion",
            ),
            Entry(
                2,
                "areanac",
                "E01_valor_fuera_de_dominio",
                ORIGINAL,
                INYECTADO,
                instance="B11_areanac_dominio_declarado",
            ),
            Entry(
                3, "peso_nac", "E11_anulacion_de_valor", ORIGINAL, None, instance="A1_nulo_campo_obligatorio"
            ),
            Entry(
                900,
                ROW_LEVEL,
                "E09_duplicado_semantico",
                instance="A4_duplicado_exacto",
                rationale="copia de 4",
            ),
            Entry(
                7,
                ROW_LEVEL,
                "",
                is_trap=True,
                instance="C1_parto_rural_legitimo",
                rationale="no debe disparar: B11",
            ),
        ],
        {"run_label": "sintetico", "bloques": [{"strategy": "E06", "aplicadas": 1, "solicitadas": 1}]},
    )


DETECCIONES = {
    "L1": [("1", "sexo"), ("2", "areanac"), ("3", "peso_nac"), ("900", "sexo"), ("55", "mes")],
    "L2": [("1", "sexo"), ("4", "mes")],
}
"""Detecciones inventadas que ejercitan acierto por celda, acierto de fila
completa, falso positivo sobre fila limpia y deteccion sobre fila excluida."""

EXCLUIDAS_SINTETICAS = [("55", "B2_regimen_vs_administradora"), ("55", "B8_hijos_vs_embarazos")]
"""La misma fila violando dos instancias, que es lo que trae el censo real."""


# --- 1. La exportacion no publica microdato ---------------------------------


def test_la_exportacion_no_deja_pasar_ninguna_columna_prohibida(tmp_path):
    """La condicion de licencia, comprobada sobre los bytes que se publicarian."""
    destino = ledger_sintetico().exportar_publicable(tmp_path / LEDGER)
    csv = destino.read_text(encoding="utf-8")
    meta = Path(str(destino) + ".meta.json").read_text(encoding="utf-8")

    cabecera = csv.splitlines()[0].split(",")
    assert cabecera == list(COLUMNAS_PUBLICABLES)
    for columna in COLUMNAS_DE_MICRODATO:
        assert columna not in cabecera
    # Y el contenido, no solo la cabecera: un valor de la fuente colado en otra
    # columna o en la metadata seria la misma fuga por otra puerta.
    for texto in (csv, meta):
        assert ORIGINAL not in texto
        assert INYECTADO not in texto
    # La metadata declara que se retiro y por que, de modo que el fichero se
    # explica solo ante quien lo recibe sin este repositorio.
    declarado = json.loads(meta)
    assert declarado["sin_microdato"] is True
    assert set(declarado["columnas_retiradas"]) == set(COLUMNAS_DE_MICRODATO)
    assert declarado["motivo_del_retiro"]


def test_toda_columna_del_esquema_esta_clasificada():
    """Una columna nueva no se publica ni se omite por omision: alguien decide.

    Las dos listas son explicitas justo para esto. Si el esquema crece y nadie
    clasifica la columna nueva, esta prueba cae antes de que la exportacion la
    publique sin que nadie lo haya pensado.
    """
    clasificadas = set(COLUMNAS_PUBLICABLES) | set(COLUMNAS_DE_MICRODATO)
    assert set(LEDGER_COLUMNS) == clasificadas


def test_una_columna_sin_clasificar_impide_exportar(monkeypatch, tmp_path):
    monkeypatch.setattr("dcgov.injection.ledger.LEDGER_COLUMNS", [*LEDGER_COLUMNS, "nota_nueva"])
    with pytest.raises(ValueError, match="sin clasificar"):
        ledger_sintetico().exportar_publicable(tmp_path / LEDGER)


def test_la_exportacion_detecta_su_propia_alteracion(tmp_path):
    destino = ledger_sintetico().exportar_publicable(tmp_path / LEDGER)
    assert len(Ledger.load(destino)) == 5
    destino.write_text(destino.read_text().replace("B3_ges_doble_codificacion", "B9_educacion_vs_edad"))
    with pytest.raises(ValueError, match="Checksum"):
        Ledger.load(destino)


def test_el_ledger_publicable_no_se_firma_como_el_completo(tmp_path):
    """La firma saldria, y seria la de un ledger con los valores vacios: un numero
    con la forma de la huella de la corrida que no es la huella de la corrida."""
    completo = ledger_sintetico()
    destino = completo.exportar_publicable(tmp_path / LEDGER)
    publicable = Ledger.load(destino)
    assert publicable.sin_microdato
    with pytest.raises(ValueError, match="exportacion publicable"):
        publicable.checksum()
    assert publicable.checksum_publicable() == completo.checksum_publicable()
    # Y la huella del completo viaja en la metadata, que es como se ata la
    # exportacion a la corrida que produjo las cifras.
    assert publicable.metadata["checksum_ledger_completo"] == completo.checksum()


def test_un_ledger_completo_sigue_firmandose_y_leyendose_igual(tmp_path):
    """La exportacion es una forma mas y no un cambio de formato: el camino
    normal de `save`/`load` no se mueve."""
    completo = ledger_sintetico()
    ruta = completo.save(tmp_path / "ledger.csv")
    recargado = Ledger.load(ruta)
    assert not recargado.sin_microdato
    assert recargado.checksum() == completo.checksum()
    assert recargado.entries[0].original_value == ORIGINAL


# --- 2. Recalcular con la exportacion da lo mismo ---------------------------


N_FILAS = 1000


def _resultados(ledger: Ledger) -> dict:
    from dcgov.evaluation.metrics import evaluate

    salida = {}
    for linea, pares in DETECCIONES.items():
        salida[linea] = evaluate(
            ledger,
            pares,
            tool=linea,
            n_rows=N_FILAS,
            excluidas=[r for r, _ in EXCLUIDAS_SINTETICAS],
        )
    return salida


def test_evaluar_con_la_exportacion_da_lo_mismo_que_con_el_ledger_completo(tmp_path):
    """La propiedad que justifica publicar la exportacion en lugar del ledger.

    `evaluate` compara pares (fila, columna) contra detecciones y no mira los
    valores, de modo que retirarlos no le quita nada a la medicion. Esto lo
    comprueba en vez de suponerlo.
    """
    completo = ledger_sintetico()
    publicable = Ledger.load(completo.exportar_publicable(tmp_path / LEDGER))

    con_completo, con_publicable = _resultados(completo), _resultados(publicable)
    for linea in DETECCIONES:
        a, b = con_completo[linea], con_publicable[linea]
        assert (a.recall, a.precision, a.false_positive_rate, a.trap_false_positive_rate) == (
            b.recall,
            b.precision,
            b.false_positive_rate,
            b.trap_false_positive_rate,
        )
        assert (a.types_covered, a.types_total, a.n_detections) == (
            b.types_covered,
            b.types_total,
            b.n_detections,
        )
        pd.testing.assert_frame_equal(a.per_type, b.per_type)


def test_la_lista_de_excluidas_publica_el_identificador_y_no_la_instancia(tmp_path):
    """`(fila, instancia)` afirma un hecho positivo y estrecho sobre un registro
    real -B2 fija dos codigos-, y `evaluate` no lo necesita: `excluidas` es una
    lista de identificadores. Publicar la pareja seria disclosure gratuito."""
    corrida, paquete = corrida_sintetica(tmp_path)
    publicada = pd.read_csv(paquete / EXCLUIDAS, dtype=str)
    assert list(publicada.columns) == ["row_id"]
    assert "instance" not in publicada.columns
    texto = (paquete / EXCLUIDAS).read_text()
    assert "B2_regimen_vs_administradora" not in texto
    # Y sin la repeticion, que sin la columna `instance` solo delataria cuantas
    # reglas incumple ese registro.
    assert publicada["row_id"].tolist() == ["55"]


def test_exportar_rechaza_una_exportacion_como_origen(tmp_path):
    """Exportar lo ya exportado produciria un fichero cuya metadata firma un
    ledger de valores vacios y lo llama la huella de la corrida."""
    ya = ledger_sintetico().exportar_publicable(tmp_path / LEDGER)
    pd.DataFrame(EXCLUIDAS_SINTETICAS, columns=["row_id", "instance"]).to_csv(
        tmp_path / EXCLUIDAS, index=False
    )
    with pytest.raises(ValueError, match="ya es una exportacion publicable"):
        exportar(ya, tmp_path / EXCLUIDAS, tmp_path / "otro")


# --- 3. `make recalcular` falla si una cifra se mueve -----------------------


def corrida_sintetica(tmp_path: Path) -> tuple[Path, Path]:
    """Un arbol con una corrida publicada y su paquete de recalculo.

    La corrida se publica evaluando con el ledger COMPLETO, que es lo que hizo
    el cuaderno de la sesion 4, y el recalculo vuelve a medir con el exportado.
    Asi el caso base no es una tabla comparada consigo misma: es la pregunta de
    si la exportacion sostiene las cifras del ledger completo.
    """
    from dcgov.evaluation.metrics import comparison_table

    completo = ledger_sintetico()
    corrida = tmp_path / "corrida"
    corrida.mkdir(parents=True)
    paquete = tmp_path / "recalculo"
    pd.DataFrame(EXCLUIDAS_SINTETICAS, columns=["row_id", "instance"]).to_csv(
        tmp_path / "nativas_origen.csv", index=False
    )
    exportar(completo.save(tmp_path / "ledger_completo.csv"), tmp_path / "nativas_origen.csv", paquete)

    (corrida / "notas.json").write_text(
        json.dumps({"ledger_checksum": completo.checksum(), "n_filas": N_FILAS}), encoding="utf-8"
    )
    for linea, pares in DETECCIONES.items():
        pd.DataFrame(pares, columns=["row_id", "column"]).to_csv(
            corrida / f"detecciones_{linea}.csv", index=False
        )
    publicados = _resultados(completo)
    comparison_table(list(publicados.values())).to_csv(corrida / "comparativa.csv", index=False)
    for linea, resultado in publicados.items():
        resultado.per_type.to_csv(corrida / f"por_instancia_{linea}.csv", index=False)
    return corrida, paquete


def test_una_corrida_intacta_se_declara_recalculada(tmp_path):
    corrida, paquete = corrida_sintetica(tmp_path)
    informe = verificar(corrida, paquete, registro=None)
    assert informe.recalculado, str(informe)
    assert "ledger_checksum" in informe.comparadas


def test_el_recalculo_con_la_exportacion_reproduce_la_tabla_del_ledger_completo(tmp_path):
    """La propiedad entera, de punta a punta: la tabla que publico el ledger
    completo sale otra vez desde el ledger exportado y las detecciones
    archivadas, celda por celda y sin una sola conversion de por medio."""
    from dcgov.evaluation.metrics import comparison_table

    corrida, paquete = corrida_sintetica(tmp_path)
    tabla, por_instancia, ledger = recalcular(corrida, paquete, registro=None)
    assert ledger.sin_microdato

    publicados = _resultados(ledger_sintetico())
    pd.testing.assert_frame_equal(tabla, comparison_table(list(publicados.values())))
    for linea, resultado in publicados.items():
        pd.testing.assert_frame_equal(por_instancia[linea], resultado.per_type)


def test_una_cifra_que_se_mueve_en_la_comparativa_hace_fallar_el_recalculo(tmp_path):
    corrida, paquete = corrida_sintetica(tmp_path)
    comparativa = corrida / "comparativa.csv"
    original = comparativa.read_text()
    tabla = pd.read_csv(comparativa, dtype=str)
    tabla.loc[tabla["Herramienta"] == "L1", "Recall"] = "0.9999"
    tabla.to_csv(comparativa, index=False)
    assert comparativa.read_text() != original

    informe = verificar(corrida, paquete, registro=None)
    assert not informe.recalculado
    assert any("comparativa[L1].Recall" in d and "0.9999" in d for d in informe.discrepancias), informe


def test_un_conteo_que_se_mueve_tambien_se_detecta(tmp_path):
    """`Detecciones` y `Tipos cubiertos` son enteros y texto, no flotantes: una
    comparacion por aproximacion los dejaria pasar."""
    corrida, paquete = corrida_sintetica(tmp_path)
    comparativa = corrida / "comparativa.csv"
    comparativa.write_text(comparativa.read_text().replace(",4\n", ",5\n"))
    informe = verificar(corrida, paquete, registro=None)
    assert not informe.recalculado


def test_el_desglose_por_instancia_tambien_se_recalcula(tmp_path):
    """De ahi sale la afirmacion central del trabajo -cuantos tipos cubre cada
    linea-, y un resumen que coincide sobre un desglose que no coincide no es un
    recalculo."""
    corrida, paquete = corrida_sintetica(tmp_path)
    fichero = corrida / "por_instancia_L1.csv"
    tabla = pd.read_csv(fichero, dtype=str)
    tabla.loc[0, "n_detected"] = "0"
    tabla.to_csv(fichero, index=False)
    informe = verificar(corrida, paquete, registro=None)
    assert not informe.recalculado
    assert any("por_instancia_L1" in d and "n_detected" in d for d in informe.discrepancias), informe


def test_una_linea_publicada_que_el_recalculo_no_produce_se_nombra(tmp_path):
    corrida, paquete = corrida_sintetica(tmp_path)
    comparativa = corrida / "comparativa.csv"
    comparativa.write_text(comparativa.read_text() + "L4,0.99,0.99,0.0,0.0,30/31,3100\n")
    informe = verificar(corrida, paquete, registro=None)
    assert not informe.recalculado
    # Sin detecciones_L4.csv no hay nada desde donde recalcular su cifra, y el
    # informe lo nombra en vez de interrumpir con una traza: es el hueco que un
    # paquete de replicacion esconde con mas facilidad.
    assert any("detecciones_L4.csv" in a for a in informe.ausentes), informe


def test_una_exportacion_de_otra_corrida_invalida_la_comparacion(tmp_path):
    """Dos ledgers distintos no son la misma medicion: la discrepancia se informa
    antes de cualquier cifra, porque invalida todas."""
    corrida, paquete = corrida_sintetica(tmp_path)
    notas = corrida / "notas.json"
    datos = json.loads(notas.read_text())
    datos["ledger_checksum"] = "f" * 64
    notas.write_text(json.dumps(datos), encoding="utf-8")
    informe = verificar(corrida, paquete, registro=None)
    assert not informe.recalculado
    assert any(d.startswith("ledger:") for d in informe.discrepancias), informe


def test_sin_el_paquete_el_recalculo_falla_y_dice_como_producirlo(tmp_path):
    """No poder verificar no es haber verificado, y el objetivo lo refleja."""
    corrida, paquete = corrida_sintetica(tmp_path)
    (paquete / LEDGER).unlink()
    informe = verificar(corrida, paquete, registro=None)
    assert not informe.recalculado
    assert any("exportar-recalculo" in a for a in informe.ausentes), informe


def test_sin_las_filas_excluidas_el_recalculo_no_se_da_por_bueno(tmp_path):
    """El insumo que no esta en el ledger. Sin el, las detecciones no se
    descuentan y la cifra publicada no se puede reproducir."""
    corrida, paquete = corrida_sintetica(tmp_path)
    (paquete / EXCLUIDAS).unlink()
    informe = verificar(corrida, paquete, registro=None)
    assert not informe.recalculado
    assert any(EXCLUIDAS in a for a in informe.ausentes), informe


def test_la_orden_que_corre_make_recalcular_devuelve_el_veredicto_en_su_codigo(tmp_path, capsys):
    """Lo que `make` ve es el codigo de salida, no el informe: un recalculo que
    no coincide y devuelve 0 dejaria el objetivo verde sobre una tabla alterada."""
    from dcgov.recalculo import main

    corrida, paquete = corrida_sintetica(tmp_path)
    argumentos = ["verificar", "--corrida", str(corrida), "--paquete", str(paquete)]
    assert main([*argumentos, "--registro", ""]) == 0
    assert "RECALCULADO" in capsys.readouterr().out

    comparativa = corrida / "comparativa.csv"
    tabla = pd.read_csv(comparativa, dtype=str)
    tabla.loc[0, "Precision"] = "0.123"
    tabla.to_csv(comparativa, index=False)
    assert main([*argumentos, "--registro", ""]) == 1


def test_la_orden_de_exportacion_escribe_los_dos_ficheros(tmp_path, capsys):
    from dcgov.recalculo import main

    completo = ledger_sintetico().save(tmp_path / "ledger_completo.csv")
    pd.DataFrame(EXCLUIDAS_SINTETICAS, columns=["row_id", "instance"]).to_csv(
        tmp_path / "nativas_origen.csv", index=False
    )
    destino = tmp_path / "paquete"
    codigo = main(
        [
            "exportar",
            "--ledger",
            str(completo),
            "--excluidas",
            str(tmp_path / "nativas_origen.csv"),
            "--destino",
            str(destino),
        ]
    )
    assert codigo == 0
    assert (destino / LEDGER).exists()
    assert (destino / f"{LEDGER}.meta.json").exists()
    assert (destino / EXCLUIDAS).exists()
    assert "manifiesto" in capsys.readouterr().out


# --- El manifiesto cubre el paquete ----------------------------------------


def test_el_manifiesto_declara_el_paquete_de_recalculo_entre_sus_entradas():
    """Para que alterar el ledger publicado se detecte como lo que es: un cambio
    de entrada que invalida toda cifra comparada despues."""
    assert "docs/resultados/recalculo/ledger_publicable.csv" in ENTRADAS
    assert "docs/resultados/recalculo/nativas.csv" in ENTRADAS


# --------------------------------------------- el criterio con el que se recalcula de verdad


def test_recalcular_pasa_el_criterio_del_registro_y_no_None(monkeypatch, tmp_path):
    """El hueco de verdad, que la primera correccion no cerro.

    La prueba anterior llamaba a `evaluate` directamente y afirmaba en su
    docstring que veria un `recalcular` que dejara de pasar `campos`. No lo
    veia: las 23 pruebas de este fichero pasan `registro=None`. Esta intercepta
    `evaluate` y comprueba que `recalcular` le entrega el criterio del registro.
    """
    import dcgov.recalculo as modulo

    vistos = []
    original = modulo.evaluate

    def espia(*args, **kwargs):
        vistos.append(kwargs.get("campos"))
        return original(*args, **kwargs)

    monkeypatch.setattr(modulo, "evaluate", espia)
    corrida, paquete = corrida_sintetica(tmp_path)
    recalcular(corrida, paquete, registro="dcgov.taxonomies.eevv_nacimientos_2023")
    assert vistos, "si `recalcular` dejara de llamar a evaluate, esta prueba no probaria nada"
    assert all(c for c in vistos), (
        "recalcular tiene que pasar los campos del registro: con campos=None el criterio "
        "de acierto no es el que produjo la cifra publicada"
    )


def test_el_criterio_relajado_y_el_estricto_no_dan_lo_mismo(tmp_path):
    """El hueco que la auditoria de QA encontro: las 21 pruebas de este fichero
    pasaban `registro=None`, de modo que `campos=None` y el criterio relajado
    -el que `make recalcular` usa de verdad- no se ejercia nunca.

    Con el registro puesto, una instancia multicampo detectada por una columna
    hermana cuenta como acierto; sin el, no. Si el recalculo dejara de pasar
    `campos`, esta prueba lo ve.
    """
    from dcgov.evaluation import evaluate
    from dcgov.injection.ledger import Entry, Ledger

    ledger = Ledger([Entry(row_id="1", column="tipo_parto", strategy="E01", instance="B6")])
    detecciones = [("1", "aten_par")]  # columna hermana, no la corrompida
    campos = {"B6": ("tipo_parto", "aten_par", "sit_parto")}

    con = evaluate(ledger, detecciones, tool="L", n_rows=100, campos=campos)
    sin = evaluate(ledger, detecciones, tool="L", n_rows=100, campos=None)
    assert con.recall == 1.0, "con el registro, la columna hermana cuenta"
    assert sin.recall == 0.0, "sin el registro, no"
    assert con.recall != sin.recall, (
        "si estas dos coincidieran, esta prueba no distinguiria que criterio usa el recalculo"
    )


def test_el_sidecar_no_arrastra_la_suma_del_fichero_que_se_leyo(tmp_path):
    """Regresion del defecto que el commit anterior dice haber corregido y dejo
    sin prueba: `save` splateaba la metadata al final, y un ledger venido de
    `load` trae en su metadata el `checksum_sha256` del fichero que leyo. El
    resultado era un fichero firmado por otro.
    """
    from dcgov.injection.ledger import Entry, Ledger

    uno = tmp_path / "uno.csv"
    Ledger([Entry(row_id="1", column="sexo", strategy="E01", instance="A2")]).save(uno)
    releido = Ledger.load(uno)
    assert "checksum_sha256" in releido.metadata, "el escenario del defecto exige esto"

    releido.entries.append(Entry(row_id="2", column="ano", strategy="E01", instance="A2"))
    otro = tmp_path / "otro.csv"
    releido.save(otro)

    sidecar = json.loads(Path(str(otro) + ".meta.json").read_text())
    assert sidecar["checksum_sha256"] == Ledger.load(otro).checksum(), (
        "el sidecar tiene que firmar lo que hay en SU fichero, no lo que firmaba el anterior"
    )


def test_la_exportacion_tampoco_arrastra_la_suma_del_fichero_que_se_leyo(tmp_path):
    """El hermano de `save`, que la primera correccion dejo fuera. Lleva el mismo
    comentario y tenia el mismo defecto latente, y es **el fichero que un tercero
    recibe**: si su sidecar firmara otra cosa, el recalculo arrancaria creyendo
    verificada una exportacion que no lo esta.
    """
    from dcgov.injection.ledger import Entry, Ledger

    uno = tmp_path / "uno.csv"
    Ledger([Entry(row_id="1", column="sexo", strategy="E01", instance="A2")]).save(uno)
    releido = Ledger.load(uno)
    assert "checksum_sha256" in releido.metadata, "el escenario del defecto exige esto"

    exportado = tmp_path / "publicable.csv"
    releido.exportar_publicable(exportado)
    sidecar = json.loads(Path(str(exportado) + ".meta.json").read_text())
    esperado = hashlib.sha256(exportado.read_bytes()).hexdigest()
    assert sidecar["checksum_sha256"] == esperado, (
        "el sidecar de la exportacion tiene que firmar SU fichero, no el que se leyo"
    )


def test_cero_cifras_comparadas_no_es_un_recalculo():
    """La guarda contra el exito vacuo: «no poder verificar no es haber
    verificado» tiene que valer tambien cuando no habia nada que verificar."""
    from dcgov.recalculo import Informe

    assert Informe().recalculado is False
    vacio = Informe()
    vacio.comparadas.append("L1.Recall")
    assert vacio.recalculado is True
