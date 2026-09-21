"""Fixture condivise per i test della pipeline."""

import hashlib
import json

import pytest
import requests
import pandas as pd


# Supporto condiviso dai test di get_food_links_Crea e pagine_html_foods.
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


# Dati per i test di _carica_link_locali_rigidi.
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


# Dati per i test di _calcola_hash_lista_link.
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


# Pagina indice e risultati attesi per i test di get_food_links_Crea.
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


# Cataloghi locali e online per i test di food_links_json_aggiornato.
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


# HTML validi e non validi per i test di _valida_html_alimento.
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


# Cache completa, non valida e mancante per la modalità link "esistenti".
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


# Cache e risposte HTTP per l'aggiornamento di pagine_html_foods.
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


# Catalogo locale per il fallback offline di pagine_html_foods.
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


# Factory di risposte usata dai test che simulano richieste HTTP.
@pytest.fixture
def risposta_http_finta():
    return RispostaHttpFinta

# HTML e risultati attesi per i test di importazione_alimenti.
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



# Generatore HTML condiviso dai test di estrazione delle composizioni.
def crea_html_composizione(
    porzione="Valore per Porzione 80 g",
    classe_riga="corponutriente",
    celle=None,
    intestazioni=None,
):
    """Crea una tabella nutrizionale minima per i test di composizione."""
    intestazioni = intestazioni or [
        "Descrizione Nutriente",
        "Unità di Misura",
        "Valore per 100 g",
        "Min.",
        "Max.",
        porzione,
        "Origine Dato",
        "Metodiche",
        "Referenze",
    ]
    celle = celle or [
        "Proteine",
        "g",
        "12,5",
        "10",
        "15",
        "10",
        "Analisi",
        "Metodo CREA",
        "Riferimento",
    ]
    celle_intestazione = "".join(f"<th>{valore}</th>" for valore in intestazioni)
    celle_riga = "".join(f"<td>{valore}</td>" for valore in celle)
    return f"""
    <html><body><table class="tblmain tablesorter">
      <tr class="intestazione">{celle_intestazione}</tr>
      <tr class="{classe_riga}">{celle_riga}</tr>
    </table></body></html>
    """


# Intestazioni per i test di _estrai_metadati_porzione.
@pytest.fixture
def dati_metadati_porzione():
    intestazione_base = [
        "Descrizione Nutriente",
        "Unità di Misura",
        "Valore per 100 g",
        "Min.",
        "Max.",
        "",
        "Origine Dato",
        "Metodiche",
        "Referenze",
    ]

    def con_porzione(testo):
        intestazione = list(intestazione_base)
        intestazione[5] = testo
        return intestazione

    return {
        "decimale": [con_porzione("Valore per Porzione 12,5 ml")],
        "senza_dettagli": [con_porzione("Valore per Porzione")],
        "non_riconosciuta": [con_porzione("Porzione 80 g")],
        "discordanti": [
            con_porzione("Valore per Porzione 80 g"),
            con_porzione("Valore per Porzione 100 g"),
        ],
    }


# HTML valido e DataFrame atteso per estrazione_dati_alimento.
@pytest.fixture
def dati_composizione_alimento(tmp_path):
    cartella_html = tmp_path / "html_foods"
    cartella_html.mkdir()
    codice = "000001"
    (cartella_html / f"{codice}.html").write_text(
        crea_html_composizione(), encoding="utf-8"
    )
    return {
        "codice": codice,
        "cartella_html": cartella_html,
        "colonne": [
            "codice_alimento",
            "descrizione",
            "unita_misura",
            "valore_100g",
            "min",
            "max",
            "valore_porzione",
            "porzione_quantita",
            "porzione_unita",
            "origine_dato",
            "metodiche",
            "referenze",
            "tipo_nutriente",
        ],
        "riga": {
            "codice_alimento": codice,
            "descrizione": "Proteine",
            "unita_misura": "g",
            "valore_100g": "12,5",
            "min": "10",
            "max": "15",
            "valore_porzione": "10",
            "porzione_quantita": 80.0,
            "porzione_unita": "g",
            "origine_dato": "Analisi",
            "metodiche": "Metodo CREA",
            "referenze": "Riferimento",
            "tipo_nutriente": "corponutriente",
        },
    }


# HTML anomali per i test di validazione di estrazione_dati_alimento.
@pytest.fixture
def casi_composizione_non_valida(tmp_path):
    cartella_html = tmp_path / "html_non_validi"
    cartella_html.mkdir()
    casi = {
        "senza_tabella": ("<html></html>", "Tabella nutrizionale non trovata"),
        "senza_righe": (
            '<table class="tblmain"><tr class="intestazione"></tr></table>',
            "Nessuna riga nutrizionale",
        ),
        "classe_errata": (
            crea_html_composizione(classe_riga="corposconosciuto"),
            "Classe nutrizionale non valida",
        ),
        "numero_celle": (
            crea_html_composizione(celle=["Proteine"]),
            "esattamente 9 celle",
        ),
        "intestazione_errata": (
            crea_html_composizione(
                intestazioni=[
                    "Nutriente errato",
                    "Unità di Misura",
                    "Valore per 100 g",
                    "Min.",
                    "Max.",
                    "Valore per Porzione 80 g",
                    "Origine Dato",
                    "Metodiche",
                    "Referenze",
                ]
            ),
            "Intestazioni HTML non valide",
        ),
    }
    for codice, (html, _) in casi.items():
        (cartella_html / f"{codice}.html").write_text(html, encoding="utf-8")
    return {"cartella_html": cartella_html, "casi": casi}


# DataFrame per i test di salva_dati_alimento e importa_dati_alimento.
@pytest.fixture
def dataframe_composizione():
    return pd.DataFrame([
        {
            "codice_alimento": "000001",
            "descrizione": "Proteine",
            "valore_100g": "12,5",
        }
    ])


# Errori strutturati per i test di salva_errori_importazione.
@pytest.fixture
def errori_composizione():
    return [{
        "codice_alimento": "000002",
        "tipo_errore": "ValueError",
        "messaggio": "tabella non valida",
    }]


# Directory vecchia e nuova per i test di _pubblica_batch_atomico.
@pytest.fixture
def cartelle_pubblicazione_batch(tmp_path):
    temporanea = tmp_path / ".composizioni.batch-prova"
    destinazione = tmp_path / "composizioni"
    temporanea.mkdir()
    destinazione.mkdir()
    (temporanea / "nuovo.csv").write_text("nuovo", encoding="utf-8")
    (destinazione / "vecchio.csv").write_text("vecchio", encoding="utf-8")
    return {"temporanea": temporanea, "destinazione": destinazione}
