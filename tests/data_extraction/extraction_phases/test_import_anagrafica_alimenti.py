"""Test della fase di estrazione delle anagrafiche CREA."""

import pytest

from bs4 import BeautifulSoup

from data_extraction.Crea_data.extraction_phases.import_anagrafica_alimenti import (
    _estrai_codici_langual,
    importazione_alimenti,
)


pytestmark = pytest.mark.unit


FUNZIONI_DA_TESTARE = (
    "_estrai_codici_langual",
    "importazione_alimenti",
)


def test_estrai_codici_langual(dati_anagrafica_alimenti):
    """Estrae le associazioni LanguaL da una sezione HTML valida."""
    codice_alimento = dati_anagrafica_alimenti["codici"][0]
    percorso_html = (
        dati_anagrafica_alimenti["cartella_html"]
        / f"{codice_alimento}.html"
    )
    soup = BeautifulSoup(
        percorso_html.read_text(encoding="utf-8"),
        "html.parser",
    )
    errori = []

    risultato = _estrai_codici_langual(
        soup,
        percorso_html,
        errori,
    )

    assert risultato == dati_anagrafica_alimenti["langual_atteso"][
        codice_alimento
    ]
    assert errori == []


def test_importazione_alimenti(dati_anagrafica_alimenti):
    """Importa anagrafiche e LanguaL dagli HTML richiesti senza errori."""
    risultato = importazione_alimenti(
        codici_alimento=dati_anagrafica_alimenti["codici"],
        restituisci_dettagli=True,
        cartella_html=dati_anagrafica_alimenti["cartella_html"],
        cartella_destinazione=dati_anagrafica_alimenti["cartella_output"],
    )

    assert risultato["alimenti"] == dati_anagrafica_alimenti[
        "alimenti_attesi"
    ]
    assert risultato["langual"] == dati_anagrafica_alimenti[
        "langual_atteso"
    ]
    assert risultato["errori"] == []
    assert (
        dati_anagrafica_alimenti["cartella_output"] / "foods.csv"
    ).is_file()
    assert risultato["percorso_langual"].is_file()
    assert risultato["percorso_errori"].is_file()
