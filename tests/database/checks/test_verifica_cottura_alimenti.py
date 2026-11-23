"""Verifiche del controllo di cottura_alimento su database SQLite isolato."""

import pytest
from sqlalchemy import create_engine, text

from app.core.database import Base
from database.checks.verifica_cottura_alimenti import verifica_cottura


pytestmark = pytest.mark.integration


@pytest.fixture
def motore():
    motore = create_engine("sqlite+pysqlite:///:memory:")
    Base.metadata.create_all(motore)
    with motore.begin() as connessione:
        for codice in ("000020", "000025", "000026"):
            connessione.execute(
                text("INSERT INTO anagrafica_alimenti (codice_alimento, nome_alimento, categoria) "
                     "VALUES (:c, :c, 'Cereali')"),
                {"c": codice},
            )
    yield motore
    motore.dispose()


def inserisci(motore, righe):
    with motore.begin() as connessione:
        for codice, stato, crudo in righe:
            connessione.execute(
                text("INSERT INTO cottura_alimento VALUES (:c, :s, :r)"),
                {"c": codice, "s": stato, "r": crudo},
            )


def test_tabella_coerente(motore):
    inserisci(motore, [("000020", False, None), ("000025", True, "000020"), ("000026", True, "000020")])

    riepilogo = verifica_cottura(motore)

    assert riepilogo["esito"] == "superato"
    assert riepilogo["problemi"] == []
    assert riepilogo["alimenti_cotti"] == 2
    assert riepilogo["crudi_di_riferimento"] == 1


def test_alimento_senza_riga(motore):
    inserisci(motore, [("000020", False, None), ("000025", True, "000020")])

    riepilogo = verifica_cottura(motore)

    assert riepilogo["esito"] == "fallito"
    assert riepilogo["problemi"] == ["000026: senza riga di cottura"]


def test_crudo_a_sua_volta_cotto(motore):
    inserisci(motore, [("000020", False, None), ("000025", True, "000020"), ("000026", True, "000025")])

    riepilogo = verifica_cottura(motore)

    assert riepilogo["problemi"] == ["000026: crudo 000025 è a sua volta cotto"]


def test_tabella_vuota(motore):
    riepilogo = verifica_cottura(motore)

    assert riepilogo["esito"] == "fallito"
    assert len(riepilogo["problemi"]) == 3
