"""Fixture condivise per i test della pipeline."""

import hashlib
import json

import pytest
import requests


class RispostaHttpFinta:
    """Risposta HTTP minima usata dagli importatori nei test."""

    def __init__(self, testo, errore=None):
        self.text = testo
        self._errore = errore

    def raise_for_status(self):
        if self._errore is not None:
            raise self._errore


def crea_html_alimento(codice):
    """Crea una pagina minima valida per un alimento CREA."""
    return f"""
    <html><body>
      <table class="tablesorter">
        <tr><td>Codice Alimento</td><td>{codice}</td></tr>
      </table>
      <table class="tblmain tablesorter"><tr><td>Proteine</td></tr></table>
    </body></html>
    """


@pytest.fixture
def dati_caricamento_link_locali():
    return {
        "validi": [
            "https://example.test/tabelle-nutrizionali/00123",
            "https://example.test/tabelle-nutrizionali/PC0048",
            "https://example.test/tabelle-nutrizionali/pe7",
        ],
        "non_validi": [
            (None, "non disponibile"),
            ("{", "JSON valido"),
            ("[]", "non vuota"),
            ('["nota-url"]', "link non validi"),
            (
                '["https://example.test/1", "https://example.test/1"]',
                "duplicati",
            ),
            (
                '["https://uno.test/PC1", "https://due.test/pc1"]',
                "stesso codice alimento",
            ),
        ],
    }


@pytest.fixture
def dati_hash_link():
    links = ["https://example.test/1", "https://example.test/PE2"]
    serializzato = json.dumps(
        links,
        ensure_ascii=False,
        separators=(",", ":"),
    ).encode("utf-8")
    return {
        "links": links,
        "hash_atteso": f"sha256:{hashlib.sha256(serializzato).hexdigest()}",
    }


@pytest.fixture
def dati_indice_crea():
    return {
        "html": """
            <a href="/tabelle-nutrizionali/002"></a>
            <a href="/tabelle-nutrizionali/PC1"></a>
            <a href="/tabelle-nutrizionali/002"></a>
            <a href="/tabelle-nutrizionali/ricerca-per-alimento"></a>
            <a href="/altro/003"></a>
        """,
        "links": [
            "https://www.alimentinutrizione.it/tabelle-nutrizionali/002",
            "https://www.alimentinutrizione.it/tabelle-nutrizionali/PC1",
        ],
        "invalidi": [{
            "codice": "ricerca-per-alimento",
            "url": (
                "https://www.alimentinutrizione.it/tabelle-nutrizionali/"
                "ricerca-per-alimento"
            ),
        }],
    }


@pytest.fixture
def dati_confronto_link_online():
    return {
        "online": ["https://example.test/1", "https://example.test/2"],
        "invalidi": [{
            "codice": "indice",
            "url": "https://example.test/indice",
        }],
        "casi": [
            ('["https://example.test/2", "https://example.test/1"]', True),
            ('["https://example.test/1"]', False),
            ('["https://example.test/1", "https://example.test/1"]', False),
            ("{", False),
            ("{}", False),
            ('["https://example.test/1", 2]', False),
        ],
    }


@pytest.fixture
def dati_validazione_html():
    return {
        "valido": crea_html_alimento("001"),
        "non_validi": [
            ("<html></html>", "tabella_anagrafica_mancante"),
            (
                '<table class="tablesorter"><tr><td>Categoria</td>'
                "<td>X</td></tr></table>",
                "codice_alimento_mancante",
            ),
            (
                '<table class="tablesorter"><tr><td>Codice Alimento</td>'
                "<td>2</td></tr></table>",
                "codice_alimento_non_corrispondente",
            ),
            (
                '<table class="tablesorter"><tr><td>Codice Alimento</td>'
                "<td>1</td></tr></table>",
                "tabella_composizione_mancante",
            ),
        ],
    }


@pytest.fixture
def scenario_html_esistenti(tmp_path):
    links = [
        "https://example.test/tabelle-nutrizionali/001",
        "https://example.test/tabelle-nutrizionali/002",
        "https://example.test/tabelle-nutrizionali/003",
    ]
    percorso_links = tmp_path / "links.json"
    percorso_links.write_text(json.dumps(links), encoding="utf-8")
    cartella_html = tmp_path / "html"
    cartella_html.mkdir()
    (cartella_html / "001.html").write_text(
        crea_html_alimento("001"), encoding="utf-8"
    )
    (cartella_html / "002.html").write_text(
        "<html>rotto</html>", encoding="utf-8"
    )
    return {
        "cartella_html": cartella_html,
        "percorso_links": percorso_links,
        "percorso_invalidi": tmp_path / "invalidi.json",
        "percorso_errori": tmp_path / "errori.json",
    }


@pytest.fixture
def scenario_html_aggiornamento(tmp_path):
    links = [
        "https://example.test/tabelle-nutrizionali/001",
        "https://example.test/tabelle-nutrizionali/002",
        "https://example.test/tabelle-nutrizionali/003",
    ]
    cartella_html = tmp_path / "html"
    cartella_html.mkdir()
    (cartella_html / "001.html").write_text(
        crea_html_alimento("001"), encoding="utf-8"
    )
    (cartella_html / "002.html").write_text(
        "cache corrotta", encoding="utf-8"
    )
    invalidi = [{
        "codice": "indice",
        "url": "https://example.test/indice",
    }]
    return {
        "links": links,
        "invalidi": invalidi,
        "risposte": {
            links[1]: RispostaHttpFinta(crea_html_alimento("002")),
            links[2]: RispostaHttpFinta(
                "",
                requests.ConnectionError("server non raggiungibile"),
            ),
        },
        "cartella_html": cartella_html,
        "percorso_links": tmp_path / "links.json",
        "percorso_invalidi": tmp_path / "invalidi.json",
        "percorso_errori": tmp_path / "errori.json",
    }


@pytest.fixture
def scenario_html_offline(tmp_path):
    link = "https://example.test/tabelle-nutrizionali/001"
    percorso_links = tmp_path / "links.json"
    percorso_links.write_text(json.dumps([link]), encoding="utf-8")
    cartella_html = tmp_path / "html"
    cartella_html.mkdir()
    (cartella_html / "001.html").write_text(
        crea_html_alimento("001"), encoding="utf-8"
    )
    return {
        "cartella_html": cartella_html,
        "percorso_links": percorso_links,
        "percorso_invalidi": tmp_path / "invalidi.json",
        "percorso_errori": tmp_path / "errori.json",
    }


@pytest.fixture
def risposta_http_finta():
    return RispostaHttpFinta


@pytest.fixture
def dati_anagrafica_alimenti(tmp_path):
    """Crea HTML di prova e restituisce codici e risultati attesi."""
    cartella_html = tmp_path / "html_foods"
    cartella_output = tmp_path / "food_data"
    cartella_html.mkdir()

    alimenti = (
        {
            "codice": "000001",
            "nome": "Alimento di prova uno",
            "campi": {
                "Codice Alimento": "000001",
                "Categoria": "Cereali",
            },
            "langual": {
                "PRODOTTO A BASE DI CEREALI": "A0125",
            },
        },
        {
            "codice": "000002",
            "nome": "Alimento di prova due",
            "campi": {
                "Codice Alimento": "000002",
                "Categoria": "Frutta",
            },
            "langual": {
                "FRUTTA INTERA": "B1234",
            },
        },
    )

    for alimento in alimenti:
        righe = "".join(
            f"<tr><td>{chiave}</td><td>{valore}</td></tr>"
            for chiave, valore in alimento["campi"].items()
        )
        elementi_langual = "".join(
            f'<i class="postag" data-content="{descrizione}">'
            f"| {codice}</i>"
            for descrizione, codice in alimento["langual"].items()
        )
        html = f"""
        <html>
          <body>
            <table class="tablesorter">
              <tr><th colspan="2">
                <h1 class="article-title">{alimento['nome']}</h1>
              </th></tr>
              {righe}
            </table>
            <div class="langual">{elementi_langual}</div>
          </body>
        </html>
        """
        percorso_html = cartella_html / f"{alimento['codice']}.html"
        percorso_html.write_text(html, encoding="utf-8")

    return {
        "codici": [alimento["codice"] for alimento in alimenti],
        "alimenti_attesi": [
            {
                "nome_alimento": alimento["nome"],
                **alimento["campi"],
            }
            for alimento in alimenti
        ],
        "langual_atteso": {
            alimento["codice"]: alimento["langual"]
            for alimento in alimenti
        },
        "cartella_html": cartella_html,
        "cartella_output": cartella_output,
    }
