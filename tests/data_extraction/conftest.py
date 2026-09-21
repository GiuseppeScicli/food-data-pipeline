"""Fixture condivise per i test della pipeline."""

import csv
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
                "PASTA, RIPIENA, COTTA (EFSA FOODEX2)": "A040X",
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


# Scrittura di CSV minimali condivisa dai test di version_comparison.
def scrivi_csv_versione(percorso, righe):
    percorso.parent.mkdir(parents=True, exist_ok=True)
    with percorso.open("w", encoding="utf-8", newline="") as file:
        scrittore = csv.DictWriter(file, fieldnames=list(righe[0]))
        scrittore.writeheader()
        scrittore.writerows(righe)


# Link validi e non validi per _codice_da_link e _carica_link_per_codice.
@pytest.fixture
def dati_link_versioni(tmp_path):
    validi = [
        "https://example.test/alimenti/000001",
        "https://example.test/alimenti/PC2/",
    ]
    percorso_valido = tmp_path / "links_validi.json"
    percorso_valido.write_text(json.dumps(validi), encoding="utf-8")
    casi_non_validi = {
        "radice_non_lista": {},
        "link_non_stringa": [1],
        "codice_duplicato": [
            "https://uno.test/000001",
            "https://due.test/000001",
        ],
    }
    percorsi_non_validi = {}
    for nome, dati in casi_non_validi.items():
        percorso = tmp_path / f"{nome}.json"
        percorso.write_text(json.dumps(dati), encoding="utf-8")
        percorsi_non_validi[nome] = percorso
    return {
        "validi": validi,
        "percorso_valido": percorso_valido,
        "attesi": {"000001": validi[0], "PC2": validi[1]},
        "percorsi_non_validi": percorsi_non_validi,
    }


# File binario noto per il test di _calcola_hash_file.
@pytest.fixture
def file_hash_versione(tmp_path):
    contenuto = (b"contenuto CREA\x00" * 1000) + b"fine"
    percorso = tmp_path / "alimento.html"
    percorso.write_bytes(contenuto)
    return {
        "percorso": percorso,
        "hash": hashlib.sha256(contenuto).hexdigest(),
    }


# CSV e JSON validi/non validi per i loader di version_comparison.
@pytest.fixture
def dati_loader_versioni(tmp_path):
    csv_valido = tmp_path / "foods.csv"
    scrivi_csv_versione(csv_valido, [
        {"Codice Alimento": "000001", "Nome": "Mela", "Nota": ""},
        {"Codice Alimento": "000002", "Nome": "Pera", "Nota": "Italia"},
    ])
    csv_senza_chiave = tmp_path / "senza_chiave.csv"
    scrivi_csv_versione(csv_senza_chiave, [{"Nome": "Mela"}])
    csv_duplicato = tmp_path / "duplicato.csv"
    scrivi_csv_versione(csv_duplicato, [
        {"Codice Alimento": "000001", "Nome": "Mela"},
        {"Codice Alimento": "000001", "Nome": "Pera"},
    ])
    json_valido = tmp_path / "langual.json"
    json_valido.write_text(
        json.dumps({"000001": {"FRUTTA": "A0001"}}), encoding="utf-8"
    )
    json_non_valido = tmp_path / "langual_lista.json"
    json_non_valido.write_text("[]", encoding="utf-8")
    return {
        "csv_valido": csv_valido,
        "csv_senza_chiave": csv_senza_chiave,
        "csv_duplicato": csv_duplicato,
        "json_valido": json_valido,
        "json_non_valido": json_non_valido,
    }


# CSV nutrizionali per _carica_composizione.
@pytest.fixture
def dati_loader_composizione(tmp_path):
    valido = tmp_path / "valido.csv"
    righe = [
        {
            "codice_alimento": "000001",
            "descrizione": "Proteine",
            "unita_misura": "g",
            "tipo_nutriente": "corponutriente",
            "valore_100g": "10",
        },
        {
            "codice_alimento": "000001",
            "descrizione": "Calcio",
            "unita_misura": "mg",
            "tipo_nutriente": "corpominerali",
            "valore_100g": "20",
        },
    ]
    scrivi_csv_versione(valido, righe)
    senza_identita = tmp_path / "senza_identita.csv"
    scrivi_csv_versione(senza_identita, [{"descrizione": "Proteine"}])
    duplicato = tmp_path / "duplicato.csv"
    scrivi_csv_versione(duplicato, [righe[0], righe[0]])
    return {
        "valido": valido,
        "righe": righe,
        "senza_identita": senza_identita,
        "duplicato": duplicato,
    }


# Dizionari e composizioni per i confronti semantici di version_comparison.
@pytest.fixture
def dati_confronti_versioni():
    identita_proteine = ("Proteine", "g", "corponutriente")
    identita_calcio = ("Calcio", "mg", "corpominerali")
    identita_ferro = ("Ferro", "mg", "corpominerali")
    return {
        "dizionario_precedente": {"a": "1", "b": "2", "ignorato": "x"},
        "dizionario_corrente": {"b": "3", "c": "4", "ignorato": "y"},
        "composizione_precedente": {
            identita_proteine: {
                "codice_alimento": "000001",
                "descrizione": "Proteine",
                "unita_misura": "g",
                "tipo_nutriente": "corponutriente",
                "valore_100g": "10",
            },
            identita_calcio: {
                "codice_alimento": "000001",
                "descrizione": "Calcio",
                "unita_misura": "mg",
                "tipo_nutriente": "corpominerali",
                "valore_100g": "20",
            },
        },
        "composizione_corrente": {
            identita_proteine: {
                "codice_alimento": "000001",
                "descrizione": "Proteine",
                "unita_misura": "g",
                "tipo_nutriente": "corponutriente",
                "valore_100g": "11",
            },
            identita_ferro: {
                "codice_alimento": "000001",
                "descrizione": "Ferro",
                "unita_misura": "mg",
                "tipo_nutriente": "corpominerali",
                "valore_100g": "5",
            },
        },
    }


# Directory candidate per il test di _ultimo_snapshot.
@pytest.fixture
def directory_snapshot_versioni(tmp_path):
    directory = tmp_path / "snapshots"
    directory.mkdir()
    for nome in ["2026-01-01", "2026-02-01"]:
        snapshot = directory / nome
        snapshot.mkdir()
        (snapshot / "manifest_snapshot.json").write_text("{}", encoding="utf-8")
    incompleto = directory / "2026-03-01"
    incompleto.mkdir()
    nascosto = directory / ".temporaneo"
    nascosto.mkdir()
    (nascosto / "manifest_snapshot.json").write_text("{}", encoding="utf-8")
    return {"directory": directory, "ultimo": directory / "2026-02-01"}


# Dati correnti e snapshot per genera_confronto_versione_precedente.
@pytest.fixture
def scenario_confronto_versione(tmp_path):
    raw = tmp_path / "raw"
    html_correnti = raw / "html"
    html_correnti.mkdir(parents=True)
    percorso_links = raw / "food_links.json"
    links_correnti = [
        "https://example.test/alimenti/001",
        "https://new.test/alimenti/002",
        "https://example.test/alimenti/003",
        "https://example.test/alimenti/005",
    ]
    percorso_links.write_text(json.dumps(links_correnti), encoding="utf-8")
    (html_correnti / "001.html").write_text("uguale", encoding="utf-8")
    (html_correnti / "002.html").write_text("nuova versione", encoding="utf-8")
    (html_correnti / "003.html").write_text("nuovo", encoding="utf-8")

    snapshots = tmp_path / "snapshots"
    snapshot = snapshots / "2026-01-01"
    html_precedenti = snapshot / "html"
    html_precedenti.mkdir(parents=True)
    (snapshot / "manifest_snapshot.json").write_text("{}", encoding="utf-8")
    links_precedenti = [
        "https://example.test/alimenti/001",
        "https://old.test/alimenti/002",
        "https://example.test/alimenti/004",
        "https://example.test/alimenti/005",
    ]
    (snapshot / "food_links.json").write_text(
        json.dumps(links_precedenti), encoding="utf-8"
    )
    (html_precedenti / "001.html").write_text("uguale", encoding="utf-8")
    (html_precedenti / "002.html").write_text("vecchia versione", encoding="utf-8")
    (html_precedenti / "004.html").write_text("rimosso", encoding="utf-8")
    return {
        "raw": raw,
        "percorso_links": percorso_links,
        "html_correnti": html_correnti,
        "snapshots": snapshots,
        "snapshot": snapshot,
        "report": tmp_path / "report.json",
    }


# Dati estratti correnti e archiviati per approfondisci_confronto_dati_estratti.
@pytest.fixture
def scenario_approfondimento_versione(tmp_path):
    raw = tmp_path / "raw"
    composizioni = raw / "composizioni"
    composizioni.mkdir(parents=True)
    anagrafica = raw / "foods.csv"
    langual = raw / "langual.json"
    righe_correnti = [
        {"Codice Alimento": "002", "Nome": "Pera nuova"},
        {"Codice Alimento": "003", "Nome": "Mela"},
    ]
    scrivi_csv_versione(anagrafica, righe_correnti)
    langual.write_text(
        json.dumps({"002": {"FRUTTA": "A0001"}, "003": {"FRUTTA": "A0002"}}),
        encoding="utf-8",
    )

    def riga_composizione(codice, valore):
        return {
            "codice_alimento": codice,
            "descrizione": "Proteine",
            "unita_misura": "g",
            "tipo_nutriente": "corponutriente",
            "valore_100g": valore,
        }

    scrivi_csv_versione(
        composizioni / "alimento_002.csv", [riga_composizione("002", "11")]
    )
    scrivi_csv_versione(
        composizioni / "alimento_003.csv", [riga_composizione("003", "8")]
    )

    snapshots = tmp_path / "snapshots"
    snapshot = snapshots / "2026-01-01"
    snapshot_composizioni = snapshot / "composizioni"
    snapshot_composizioni.mkdir(parents=True)
    scrivi_csv_versione(
        snapshot / "foods.csv", [{"Codice Alimento": "002", "Nome": "Pera"}]
    )
    (snapshot / "langual.json").write_text(
        json.dumps({"002": {"FRUTTA": "A0001"}}), encoding="utf-8"
    )
    scrivi_csv_versione(
        snapshot_composizioni / "alimento_002.csv",
        [riga_composizione("002", "10")],
    )
    report = {
        "confronto_completato": True,
        "snapshot_precedente": "2026-01-01",
        "html": {
            "nuovi": ["003"],
            "modificati": [{"codice": "002"}],
            "rimossi": ["004"],
        },
    }
    return {
        "raw": raw,
        "anagrafica": anagrafica,
        "langual": langual,
        "composizioni": composizioni,
        "snapshots": snapshots,
        "report": report,
        "percorso_report": tmp_path / "approfondimento.json",
    }


# Argomenti CLI e valori attesi per i test del limite in data_extraction.main.
@pytest.fixture
def argomenti_main_limitati():
    return {
        "argv": ["--modalita-link", "esistenti", "--limite", "3"],
        "chiamata_attesa": {
            "consenti_risultati_parziali": False,
            "modalita_link": "esistenti",
            "limite": 3,
        },
    }


# Cataloghi JSON per i test di _carica_codici_link della pipeline.
@pytest.fixture
def cataloghi_pipeline(tmp_path):
    valido = tmp_path / "food_links.json"
    valido.write_text(
        json.dumps([
            "https://example.test/alimenti/000001",
            "https://example.test/alimenti/PC2/",
        ]),
        encoding="utf-8",
    )
    vuoto = tmp_path / "food_links_vuoto.json"
    vuoto.write_text("[]", encoding="utf-8")
    return {
        "valido": valido,
        "vuoto": vuoto,
        "codici": ["000001", "PC2"],
    }


# Sorgente e destinazione per i test di _copia_file_snapshot.
@pytest.fixture
def dati_copia_snapshot(tmp_path):
    raw = tmp_path / "raw"
    sorgente = raw / "food_data" / "foods.csv"
    sorgente.parent.mkdir(parents=True)
    sorgente.write_text("Codice Alimento\n000001\n", encoding="utf-8")
    snapshot = tmp_path / "snapshot"
    return {
        "raw": raw,
        "sorgente": sorgente,
        "snapshot": snapshot,
        "destinazione": snapshot / "food_data" / "foods.csv",
    }


# Directory temporanea e finale per _pubblica_directory_snapshot.
@pytest.fixture
def directory_pubblicazione_snapshot(tmp_path):
    temporanea = tmp_path / ".snapshot.tmp"
    finale = tmp_path / "snapshot-finale"
    temporanea.mkdir()
    (temporanea / "manifest_snapshot.json").write_text("{}", encoding="utf-8")
    return {"temporanea": temporanea, "finale": finale}


# Dataset completo usato dai test di _crea_snapshot e crea_snapshot_iniziale.
@pytest.fixture
def scenario_snapshot_pipeline(tmp_path):
    raw = tmp_path / "raw"
    errors = raw / "errors"
    food_data = raw / "food_data"
    html = raw / "html_foods"
    composizioni = raw / "composition"
    snapshots = tmp_path / "snapshots"
    for directory in (errors, food_data, html, composizioni):
        directory.mkdir(parents=True, exist_ok=True)

    codici = ["000001", "000002"]
    links = [f"https://example.test/alimenti/{codice}" for codice in codici]
    percorsi = {
        "FOOD_LINKS_FILE": raw / "food_links.json",
        "FOOD_LINKS_CODICI_INVALIDI": errors / "link_invalidi.json",
        "DOWNLOAD_ERRORS_FILE_HTML": errors / "download_html.json",
        "FOODS_FILE": food_data / "foods.csv",
        "FOOD_LANGUAL_FILE": food_data / "langual.json",
        "FOOD_IMPORT_ERRORS_FILE": errors / "food_import_errors.json",
        "VERSION_COMPARISON_FILE": raw / "version_comparison.json",
        "IMPORT_SUMMARY_FILE": raw / "import_summary.json",
        "HTML_FOODS_DIR": html,
        "COMPOSITION_DIR": composizioni,
        "RAW_DATA_DIR": raw,
        "SNAPSHOTS_DIR": snapshots,
        "PERCORSO_LINK": raw / "food_links.json",
        "PERCORSO_RIEPILOGO": raw / "import_summary.json",
    }
    percorsi["FOOD_LINKS_FILE"].write_text(json.dumps(links), encoding="utf-8")
    for nome in (
        "FOOD_LINKS_CODICI_INVALIDI",
        "DOWNLOAD_ERRORS_FILE_HTML",
        "FOOD_LANGUAL_FILE",
        "FOOD_IMPORT_ERRORS_FILE",
        "VERSION_COMPARISON_FILE",
    ):
        percorsi[nome].write_text("{}", encoding="utf-8")
    percorsi["FOODS_FILE"].write_text(
        "Codice Alimento,Nome\n000001,Mela\n000002,Pera\n",
        encoding="utf-8",
    )
    for codice in codici:
        (html / f"{codice}.html").write_text(codice, encoding="utf-8")
        (composizioni / f"alimento_{codice}.csv").write_text(
            f"codice_alimento\n{codice}\n", encoding="utf-8"
        )

    riepilogo = {
        "stato_pipeline": "completata",
        "modalita_link": "aggiorna",
        "hash_lista_link": "sha256:prova",
        "link_totali": 2,
        "download_html_completo": True,
        "anagrafiche_valide": 2,
        "composizioni_importate": 2,
        "batch_composizione_pubblicato": True,
        "snapshot_precedente_confrontato": None,
    }
    percorsi["IMPORT_SUMMARY_FILE"].write_text(
        json.dumps(riepilogo), encoding="utf-8"
    )
    return {
        "percorsi": percorsi,
        "codici": codici,
        "riepilogo": riepilogo,
    }


# Risultato del download per _crea_riepilogo_download_interrotto.
@pytest.fixture
def risultato_download_interrotto(tmp_path):
    return {
        "modalita_link": "esistenti",
        "esecuzione_limitata": True,
        "limite_alimenti": 2,
        "percorso_links": tmp_path / "food_links.json",
        "hash_lista_link": "sha256:prova",
        "lista_link_aggiornata": False,
        "dati_sorgente_aggiornati": False,
        "cache_link_offline_usata": False,
        "html_scaricati": 0,
        "html_gia_presenti": 1,
        "cache_html_non_validi": [{"codice": "000002"}],
        "codici_download_falliti": ["000002"],
        "codici_link_non_validi": [],
        "html_totali": 2,
        "percorso_codici_invalidi": None,
        "percorso_errori": tmp_path / "download_errors.json",
    }


# Risultati simulati delle fasi per il test limitato di esegui_pipeline.
@pytest.fixture
def scenario_pipeline_limitata(tmp_path):
    download = {
        "download_completo": True,
        "modalita_link": "aggiorna",
        "esecuzione_limitata": True,
        "limite_alimenti": 2,
        "percorso_links": tmp_path / "food_links.json",
        "hash_lista_link": "sha256:limitato",
        "lista_link_aggiornata": False,
        "dati_sorgente_aggiornati": True,
        "cache_link_offline_usata": False,
        "html_scaricati": 2,
        "html_gia_presenti": 0,
        "cache_html_non_validi": [],
        "codici_download_falliti": [],
        "codici_link_non_validi": [],
        "html_totali": 2,
        "percorso_codici_invalidi": tmp_path / "link_invalidi.json",
        "percorso_errori": tmp_path / "download_errors.json",
    }
    anagrafica = {
        "alimenti": [
            {"Codice Alimento": "000001"},
            {"Codice Alimento": "000002"},
        ],
        "langual": {"000001": {"FRUTTA": "A0001"}, "000002": {}},
        "errori": [],
        "percorso_langual": tmp_path / "langual.json",
        "percorso_errori": tmp_path / "anagrafica_errors.json",
    }
    composizione = {
        "codici_importati": ["000001", "000002"],
        "codici_elaborati": ["000001", "000002"],
        "batch_pubblicato": True,
        "errori": [],
        "percorso_errori": tmp_path / "composizione_errors.json",
    }
    return {
        "codici_catalogo": ["000001", "000002", "000003"],
        "download": download,
        "anagrafica": anagrafica,
        "composizione": composizione,
    }
