"""Test della fase di estrazione delle composizioni CREA."""

import json

import pandas as pd
import pytest

from data_extraction.Crea_data.extraction_phases import (
    import_composizione_alimenti as modulo,
)
from data_extraction.Crea_data.extraction_phases.import_composizione_alimenti import (
    _estrai_metadati_porzione,
    _pubblica_batch_atomico,
    estrazione_dati_alimento,
    importa_dati_alimento,
    importa_dati_alimenti,
    salva_dati_alimento,
    salva_errori_importazione,
)


pytestmark = pytest.mark.unit


def test_estrai_metadati_porzione_normalizza_quantita_decimale(
    dati_metadati_porzione,
):
    risultato = _estrai_metadati_porzione(
        dati_metadati_porzione["decimale"], "000001"
    )

    assert risultato == (12.5, "ml")


def test_estrai_metadati_porzione_gestisce_dettagli_assenti(
    dati_metadati_porzione,
):
    with pytest.warns(UserWarning, match="Quantità della porzione non indicata"):
        quantita, unita = _estrai_metadati_porzione(
            dati_metadati_porzione["senza_dettagli"], "000001"
        )

    assert pd.isna(quantita)
    assert pd.isna(unita)


def test_estrai_metadati_porzione_rifiuta_intestazioni_non_valide(
    dati_metadati_porzione,
):
    with pytest.raises(ValueError, match="non riconosciuta"):
        _estrai_metadati_porzione(
            dati_metadati_porzione["non_riconosciuta"], "000001"
        )

    with pytest.raises(ValueError, match="Porzioni discordanti"):
        _estrai_metadati_porzione(
            dati_metadati_porzione["discordanti"], "000001"
        )


def test_estrazione_dati_alimento_costruisce_dataframe(
    monkeypatch,
    dati_composizione_alimento,
):
    monkeypatch.setattr(
        modulo, "HTML_FOODS_DIR", dati_composizione_alimento["cartella_html"]
    )

    risultato = estrazione_dati_alimento(dati_composizione_alimento["codice"])

    assert list(risultato.columns) == dati_composizione_alimento["colonne"]
    assert risultato.to_dict(orient="records") == [
        dati_composizione_alimento["riga"]
    ]


def test_estrazione_dati_alimento_segnala_file_mancante(monkeypatch, tmp_path):
    monkeypatch.setattr(modulo, "HTML_FOODS_DIR", tmp_path)

    with pytest.raises(FileNotFoundError, match="File HTML non trovato"):
        estrazione_dati_alimento("inesistente")


def test_estrazione_dati_alimento_rifiuta_strutture_non_valide(
    monkeypatch,
    casi_composizione_non_valida,
):
    monkeypatch.setattr(
        modulo,
        "HTML_FOODS_DIR",
        casi_composizione_non_valida["cartella_html"],
    )

    for codice, (_, messaggio) in casi_composizione_non_valida["casi"].items():
        with pytest.raises(ValueError, match=messaggio):
            estrazione_dati_alimento(codice)


def test_salva_dati_alimento_scrive_csv(
    tmp_path,
    dataframe_composizione,
):
    percorso = salva_dati_alimento(
        dataframe_composizione,
        "000001",
        tmp_path / "composizioni",
    )

    assert percorso == tmp_path / "composizioni" / "alimento_000001.csv"
    pd.testing.assert_frame_equal(
        pd.read_csv(percorso, dtype=str),
        dataframe_composizione,
    )


def test_importa_dati_alimento_estrae_salva_e_restituisce_dataframe(
    monkeypatch,
    tmp_path,
    dataframe_composizione,
):
    chiamate = []
    monkeypatch.setattr(
        modulo,
        "estrazione_dati_alimento",
        lambda codice: chiamate.append(("estrai", codice)) or dataframe_composizione,
    )
    monkeypatch.setattr(
        modulo,
        "salva_dati_alimento",
        lambda df, codice, cartella: chiamate.append(
            ("salva", df, codice, cartella)
        ),
    )

    risultato = importa_dati_alimento("000001", tmp_path)

    assert risultato is dataframe_composizione
    assert chiamate == [
        ("estrai", "000001"),
        ("salva", dataframe_composizione, "000001", tmp_path),
    ]


def test_salva_errori_importazione_scrive_riepilogo_json(
    tmp_path,
    errori_composizione,
):
    percorso = salva_errori_importazione(errori_composizione, tmp_path)

    assert percorso.is_file()
    assert json.loads(percorso.read_text(encoding="utf-8")) == {
        "totale_errori": 1,
        "errori": errori_composizione,
    }


def test_pubblica_batch_atomico_sostituisce_la_destinazione(
    cartelle_pubblicazione_batch,
):
    _pubblica_batch_atomico(
        cartelle_pubblicazione_batch["temporanea"],
        cartelle_pubblicazione_batch["destinazione"],
    )

    destinazione = cartelle_pubblicazione_batch["destinazione"]
    assert (destinazione / "nuovo.csv").read_text(encoding="utf-8") == "nuovo"
    assert not (destinazione / "vecchio.csv").exists()
    assert not cartelle_pubblicazione_batch["temporanea"].exists()
    assert not list(destinazione.parent.glob(".composizioni.precedente-*"))


def test_importa_dati_alimenti_pubblica_batch_completo_e_mostra_avanzamento(
    monkeypatch,
    tmp_path,
    capsys,
):
    def importa(codice, cartella):
        (cartella / f"alimento_{codice}.csv").write_text(
            str(codice), encoding="utf-8"
        )

    monkeypatch.setattr(modulo, "importa_dati_alimento", importa)

    risultato = importa_dati_alimenti(
        (codice for codice in ["000001", "000002"]),
        tmp_path / "composizioni",
        tmp_path / "errori",
    )

    assert risultato["batch_pubblicato"] is True
    assert risultato["codici_importati"] == ["000001", "000002"]
    assert risultato["codici_elaborati"] == ["000001", "000002"]
    assert risultato["errori"] == []
    assert sorted(
        percorso.name for percorso in (tmp_path / "composizioni").glob("*.csv")
    ) == ["alimento_000001.csv", "alimento_000002.csv"]
    assert capsys.readouterr().out.splitlines() == [
        "Importazione composizioni: 1/2 (50.0%)",
        "Importazione composizioni: 2/2 (100.0%)",
    ]


def test_importa_dati_alimenti_non_pubblica_batch_parziale(
    monkeypatch,
    tmp_path,
):
    destinazione = tmp_path / "composizioni"
    destinazione.mkdir()
    (destinazione / "precedente.csv").write_text("valido", encoding="utf-8")

    def importa(codice, cartella):
        if codice == "000002":
            raise ValueError("composizione non valida")
        (cartella / f"alimento_{codice}.csv").write_text("parziale", encoding="utf-8")

    monkeypatch.setattr(modulo, "importa_dati_alimento", importa)

    risultato = importa_dati_alimenti(
        ["000001", "000002"],
        destinazione,
        tmp_path / "errori",
    )

    assert risultato["batch_pubblicato"] is False
    assert risultato["codici_importati"] == []
    assert risultato["codici_elaborati"] == ["000001"]
    assert [errore["tipo_errore"] for errore in risultato["errori"]] == [
        "ValueError",
        "batch_parziale_non_pubblicato",
    ]
    assert (destinazione / "precedente.csv").read_text(encoding="utf-8") == "valido"
    assert not (destinazione / "alimento_000001.csv").exists()


def test_importa_dati_alimenti_non_pubblica_batch_vuoto(tmp_path):
    destinazione = tmp_path / "composizioni"
    destinazione.mkdir()
    (destinazione / "precedente.csv").write_text("valido", encoding="utf-8")

    risultato = importa_dati_alimenti(
        [],
        destinazione,
        tmp_path / "errori",
    )

    assert risultato["batch_pubblicato"] is False
    assert risultato["codici_importati"] == []
    assert risultato["codici_elaborati"] == []
    assert risultato["errori"][0]["tipo_errore"] == "batch_vuoto_non_pubblicato"
    assert (destinazione / "precedente.csv").read_text(encoding="utf-8") == "valido"
