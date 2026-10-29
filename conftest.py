"""Configurazione pytest comune a tutto il repository.

Sta nella radice e non in tests/: un conftest.py in tests/ farebbe aggiungere
tests/ a sys.path e il pacchetto tests/app nasconderebbe il vero pacchetto app.
"""

import os

import pytest

pytest_plugins = ["tools.pytest_telemetria", "pytester"]

URL_DATABASE_VIETATO = "postgresql+psycopg://guardia-test.invalid/database_operativo_vietato"

# Impostata prima che i test importino app.core.config: load_dotenv non
# sovrascrive variabili già presenti, quindi l'URL operativo di .env non entra
# nel processo dei test e la suite non dipende dall'esistenza di .env.
os.environ["DATABASE_URL"] = URL_DATABASE_VIETATO


@pytest.fixture(scope="session", autouse=True)
def blocca_database_operativo():
    """Fa fallire subito ogni connessione aperta tramite l'engine dell'applicazione.

    I test che usano un database devono sostituire SessionLocal con una
    sessione verso SQLite in memoria o verso il PostgreSQL di test.
    """
    from sqlalchemy import event

    from app.core.database import engine

    def rifiuta(*_):
        raise RuntimeError(
            "Connessione tramite app.core.database.engine durante i test: "
            "sostituire SessionLocal con un database di test."
        )

    # do_connect scatta prima che il driver tenti la connessione.
    event.listen(engine, "do_connect", rifiuta)
    yield
    event.remove(engine, "do_connect", rifiuta)
