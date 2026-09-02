import pytest

from dcgov.injection.ledger import Entry, Ledger


def _ledger():
    return Ledger(
        [
            Entry(1, "sexo", "E06_desplazamiento_de_categoria", "1", "2"),
            Entry(2, "area", "E01_valor_fuera_de_dominio", "1", "99"),
            Entry(7, "area", "TRAP", is_trap=True, rationale="parto rural legitimo"),
        ]
    )


def test_particion_corrupciones_trampas():
    ledger = _ledger()
    assert len(ledger.corruptions) == 2
    assert len(ledger.traps) == 1


def test_checksum_invariante_al_orden():
    a = _ledger()
    b = Ledger(list(reversed(a.entries)))
    assert a.checksum() == b.checksum()


def test_roundtrip_y_deteccion_de_alteracion(tmp_path):
    path = tmp_path / "ledger.csv"
    _ledger().save(path)
    assert len(Ledger.load(path)) == 3

    contenido = path.read_text().replace("parto rural legitimo", "alterado")
    path.write_text(contenido)
    with pytest.raises(ValueError, match="Checksum"):
        Ledger.load(path)
