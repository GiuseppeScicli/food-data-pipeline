"""Verifica che i test non possano raggiungere il database operativo (conftest.py di radice)."""

import pytest
from sqlalchemy import text

from app.core import database
from app.core.config import settings
from database.seeds import import_anagrafica_crea, import_cataloghi_crea


pytestmark = pytest.mark.unit

ERRORE_ATTESO = "app.core.database.engine durante i test"


def test_url_operativo_di_env_non_viene_caricato():
    assert database.engine.url.host == "guardia-test.invalid"
    assert "guardia-test.invalid" in settings.database_url


def test_connessione_tramite_engine_applicativo_viene_rifiutata():
    with pytest.raises(RuntimeError, match=ERRORE_ATTESO):
        with database.engine.connect() as connessione:
            connessione.execute(text("SELECT 1"))


@pytest.mark.parametrize("modulo", [import_anagrafica_crea, import_cataloghi_crea])
def test_seed_senza_sessione_di_test_non_raggiunge_il_database(modulo):
    sessione = modulo.SessionLocal()
    try:
        with pytest.raises(RuntimeError, match=ERRORE_ATTESO):
            sessione.execute(text("SELECT 1"))
    finally:
        sessione.close()
