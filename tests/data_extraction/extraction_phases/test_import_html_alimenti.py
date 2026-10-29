"""Test della fase di acquisizione degli HTML CREA."""

import json

import pytest
import requests

from data_extraction.Crea_data.extraction_phases import import_html_alimenti as modulo


pytestmark = pytest.mark.unit


def test_carica_link_locali_rigidi_accetta_catalogo_valido(
    tmp_path, dati_caricamento_link_locali
):
    percorso = tmp_path / "food_links.json"
    percorso.write_text(
        json.dumps(dati_caricamento_link_locali["validi"]), encoding="utf-8"
    )

    assert modulo._carica_link_locali_rigidi(percorso) == (
        dati_caricamento_link_locali["validi"]
    )


def test_carica_link_locali_rigidi_rifiuta_cataloghi_non_validi(
    tmp_path, dati_caricamento_link_locali
):
    for indice, (contenuto, messaggio) in enumerate(
        dati_caricamento_link_locali["non_validi"]
    ):
        percorso = tmp_path / f"food_links_{indice}.json"
        if contenuto is not None:
            percorso.write_text(contenuto, encoding="utf-8")

        with pytest.raises(RuntimeError, match=messaggio):
            modulo._carica_link_locali_rigidi(percorso)


def test_calcola_hash_lista_link_include_ordine_e_formato_stabile(
    dati_hash_link,
):
    links = dati_hash_link["links"]

    assert modulo._calcola_hash_lista_link(links) == dati_hash_link["hash_atteso"]
    assert modulo._calcola_hash_lista_link(links) != (
        modulo._calcola_hash_lista_link(list(reversed(links)))
    )


def test_get_food_links_crea_filtra_ordina_e_salva(
    monkeypatch, tmp_path, dati_indice_crea, risposta_http_finta
):
    scritture = []
    monkeypatch.setattr(
        modulo.requests,
        "get",
        lambda *args, **kwargs: risposta_http_finta(dati_indice_crea["html"]),
    )
    monkeypatch.setattr(modulo, "FOOD_LINKS_FILE", tmp_path / "links.json")
    monkeypatch.setattr(
        modulo, "FOOD_LINKS_CODICI_INVALIDI", tmp_path / "invalidi.json"
    )
    monkeypatch.setattr(
        modulo,
        "scrivi_json",
        lambda dati, percorso: scritture.append((dati, percorso)),
    )

    links, invalidi = modulo.get_food_links_Crea()

    assert links == dati_indice_crea["links"]
    assert invalidi == dati_indice_crea["invalidi"]
    assert scritture == [
        (links, tmp_path / "links.json"),
        (invalidi, tmp_path / "invalidi.json"),
    ]


def test_get_food_links_crea_non_sovrascrive_se_non_trova_alimenti(
    monkeypatch, risposta_http_finta
):
    monkeypatch.setattr(
        modulo.requests,
        "get",
        lambda *args, **kwargs: risposta_http_finta(
            '<a href="/pagina-generica">x</a>'
        ),
    )
    monkeypatch.setattr(
        modulo,
        "scrivi_json",
        lambda *args: pytest.fail("non deve scrivere alcun JSON"),
    )

    with pytest.raises(ValueError, match="Nessun link alimento"):
        modulo.get_food_links_Crea()


def test_food_links_json_aggiornato(
    monkeypatch, tmp_path, dati_confronto_link_online
):
    chiamate = []

    def recupera(salva_json=True):
        chiamate.append(salva_json)
        return (
            dati_confronto_link_online["online"],
            dati_confronto_link_online["invalidi"],
        )

    monkeypatch.setattr(modulo, "get_food_links_Crea", recupera)

    for indice, (contenuto_locale, aggiornato) in enumerate(
        dati_confronto_link_online["casi"]
    ):
        percorso = tmp_path / f"links_{indice}.json"
        percorso.write_text(contenuto_locale, encoding="utf-8")

        assert modulo.food_links_json_aggiornato(percorso) == (
            aggiornato,
            dati_confronto_link_online["online"],
            dati_confronto_link_online["invalidi"],
        )

    assert chiamate == [False] * len(dati_confronto_link_online["casi"])


def test_valida_html_alimento_descrive_il_primo_errore(dati_validazione_html):
    for html, motivo in dati_validazione_html["non_validi"]:
        assert modulo._valida_html_alimento(html, "1") == (None, motivo)


def test_valida_html_alimento_restituisce_il_documento_valido(
    dati_validazione_html,
):
    soup, motivo = modulo._valida_html_alimento(
        dati_validazione_html["valido"], "001"
    )

    assert motivo is None
    assert soup.find("table", class_="tblmain") is not None


def test_pagine_html_foods_modalita_esistenti_non_usa_la_rete(
    monkeypatch, scenario_html_esistenti
):
    monkeypatch.setattr(
        modulo.requests,
        "get",
        lambda *args, **kwargs: pytest.fail("la modalità esistenti è offline"),
    )

    risultato = modulo.pagine_html_foods(
        restituisci_dettagli=True,
        cartella_html=scenario_html_esistenti["cartella_html"],
        percorso_links=scenario_html_esistenti["percorso_links"],
        percorso_codici_invalidi=scenario_html_esistenti["percorso_invalidi"],
        percorso_errori=scenario_html_esistenti["percorso_errori"],
        modalita_link=modulo.MODALITA_LINK_ESISTENTI,
    )

    assert risultato["download_completo"] is False
    assert risultato["html_totali"] == 3
    assert risultato["html_gia_presenti"] == 1
    assert risultato["html_scaricati"] == 0
    assert risultato["cache_html_non_validi"] == [
        {"codice": "002", "motivo": "tabella_anagrafica_mancante"}
    ]
    assert risultato["codici_download_falliti"] == ["002", "003"]
    errori = json.loads(
        scenario_html_esistenti["percorso_errori"].read_text(encoding="utf-8")
    )
    assert [errore["tipo_errore"] for errore in errori] == [
        "html_locale_non_valido",
        "html_locale_mancante",
    ]


def test_pagine_html_foods_aggiorna_catalogo_e_scarica_solo_file_necessari(
    monkeypatch, scenario_html_aggiornamento
):
    monkeypatch.setattr(
        modulo,
        "food_links_json_aggiornato",
        lambda percorso: (
            False,
            scenario_html_aggiornamento["links"],
            scenario_html_aggiornamento["invalidi"],
        ),
    )
    monkeypatch.setattr(
        modulo.requests,
        "get",
        lambda url, **kwargs: scenario_html_aggiornamento["risposte"][url],
    )
    monkeypatch.setattr(modulo.time, "sleep", lambda _: None)

    risultato = modulo.pagine_html_foods(
        restituisci_dettagli=True,
        cartella_html=scenario_html_aggiornamento["cartella_html"],
        percorso_links=scenario_html_aggiornamento["percorso_links"],
        percorso_codici_invalidi=scenario_html_aggiornamento["percorso_invalidi"],
        percorso_errori=scenario_html_aggiornamento["percorso_errori"],
    )

    assert risultato["lista_link_aggiornata"] is True
    assert risultato["dati_sorgente_aggiornati"] is True
    assert risultato["html_gia_presenti"] == 1
    assert risultato["html_scaricati"] == 1
    assert risultato["codici_download_falliti"] == ["003"]
    assert risultato["cache_html_non_validi"] == [
        {"codice": "002", "motivo": "tabella_anagrafica_mancante"}
    ]
    assert (
        scenario_html_aggiornamento["cartella_html"] / "002.html"
    ).read_text(encoding="utf-8") != "cache corrotta"
    assert json.loads(
        scenario_html_aggiornamento["percorso_links"].read_text(encoding="utf-8")
    ) == scenario_html_aggiornamento["links"]
    assert json.loads(
        scenario_html_aggiornamento["percorso_invalidi"].read_text(
            encoding="utf-8"
        )
    ) == scenario_html_aggiornamento["invalidi"]


def test_pagine_html_foods_usa_catalogo_locale_se_crea_non_raggiungibile(
    monkeypatch, scenario_html_offline
):
    monkeypatch.setattr(
        modulo,
        "food_links_json_aggiornato",
        lambda percorso: (_ for _ in ()).throw(
            requests.ConnectionError("offline")
        ),
    )

    risultato = modulo.pagine_html_foods(
        restituisci_dettagli=True,
        cartella_html=scenario_html_offline["cartella_html"],
        percorso_links=scenario_html_offline["percorso_links"],
        percorso_codici_invalidi=scenario_html_offline["percorso_invalidi"],
        percorso_errori=scenario_html_offline["percorso_errori"],
    )

    assert risultato["download_completo"] is True
    assert risultato["cache_link_offline_usata"] is True
    assert risultato["html_gia_presenti"] == 1
    assert risultato["percorso_codici_invalidi"] is None


def test_pagine_html_foods_rifiuta_modalita_sconosciuta(tmp_path):
    with pytest.raises(ValueError, match="modalita_link non valida"):
        modulo.pagine_html_foods(
            cartella_html=tmp_path / "html", modalita_link="sconosciuta"
        )


def test_pagine_html_foods_limita_i_link_elaborati(
    monkeypatch,
    scenario_html_esistenti,
):
    monkeypatch.setattr(
        modulo.requests,
        "get",
        lambda *args, **kwargs: pytest.fail("la modalità esistenti è offline"),
    )

    risultato = modulo.pagine_html_foods(
        restituisci_dettagli=True,
        cartella_html=scenario_html_esistenti["cartella_html"],
        percorso_links=scenario_html_esistenti["percorso_links"],
        percorso_codici_invalidi=scenario_html_esistenti["percorso_invalidi"],
        percorso_errori=scenario_html_esistenti["percorso_errori"],
        modalita_link=modulo.MODALITA_LINK_ESISTENTI,
        limite=1,
    )

    assert risultato["download_completo"] is True
    assert risultato["esecuzione_limitata"] is True
    assert risultato["limite_alimenti"] == 1
    assert risultato["html_totali"] == 1
    assert risultato["html_gia_presenti"] == 1
    assert risultato["codici_download_falliti"] == []


def test_pagine_html_foods_rifiuta_limite_non_positivo(tmp_path):
    with pytest.raises(ValueError, match="maggiore di zero"):
        modulo.pagine_html_foods(
            cartella_html=tmp_path / "html",
            limite=0,
        )
