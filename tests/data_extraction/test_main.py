"""Test dell'interfaccia a riga di comando della pipeline CREA."""

import pytest

from data_extraction import main as modulo


pytestmark = pytest.mark.unit


def test_main_propaga_il_limite_alla_pipeline(
    monkeypatch,
    argomenti_main_limitati,
):
    chiamate = []
    monkeypatch.setattr(
        modulo,
        "esegui_pipeline",
        lambda **opzioni: chiamate.append(opzioni) or "risultato",
    )

    risultato = modulo.main(argomenti_main_limitati["argv"])

    assert risultato == "risultato"
    assert chiamate == [argomenti_main_limitati["chiamata_attesa"]]
