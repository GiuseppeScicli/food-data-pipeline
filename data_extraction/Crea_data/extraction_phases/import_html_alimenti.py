import hashlib
import json
import re
import time
from datetime import datetime
from pathlib import Path
from urllib.parse import urljoin, urlparse

import requests
from bs4 import BeautifulSoup

from ...project_path import (
    DOWNLOAD_ERRORS_FILE_HTML,
    FOOD_LINKS_CODICI_INVALIDI,
    FOOD_LINKS_FILE,
    HTML_FOODS_DIR,
)
from ..utils.utils import salva_json as scrivi_json

BASE_URL = "https://www.alimentinutrizione.it"
LIST_URL = f"{BASE_URL}/tabelle-nutrizionali/ricerca-per-alimento"

HEADERS = {
    "User-Agent": "scopo didattico- ricerca dati alimentari con attribuzione CREA"
}

MODALITA_LINK_AGGIORNA = "aggiorna"
MODALITA_LINK_ESISTENTI = "esistenti"
MODALITA_LINK_AMMESSE = {
    MODALITA_LINK_AGGIORNA,
    MODALITA_LINK_ESISTENTI,
}
PATTERN_CODICE_ALIMENTO = re.compile(
    r"\d+|PC\d+|PE\d+",
    re.IGNORECASE,
)


def _carica_link_locali_rigidi(percorso_links):
    """Carica e valida la lista locale senza effettuare richieste di rete."""
    try:
        with percorso_links.open("r", encoding="utf-8") as file:
            links = json.load(file)
    except FileNotFoundError as errore:
        raise RuntimeError(
            "Modalita link 'esistenti': food_links.json non disponibile."
        ) from errore
    except json.JSONDecodeError as errore:
        raise RuntimeError(
            "Modalita link 'esistenti': food_links.json non contiene JSON valido."
        ) from errore

    if not isinstance(links, list) or not links:
        raise RuntimeError(
            "Modalita link 'esistenti': la lista locale deve essere non vuota."
        )

    links_non_validi = []
    codici = []
    for indice, link in enumerate(links):
        if not isinstance(link, str):
            links_non_validi.append({"indice": indice, "valore": link})
            continue

        url = urlparse(link)
        codice = link.rstrip("/").split("/")[-1]
        if (
            url.scheme not in {"http", "https"}
            or not url.netloc
            or PATTERN_CODICE_ALIMENTO.fullmatch(codice) is None
        ):
            links_non_validi.append({"indice": indice, "valore": link})
        else:
            codici.append(codice.lower())

    if links_non_validi:
        raise RuntimeError(
            "Modalita link 'esistenti': food_links.json contiene link non validi "
            f"({links_non_validi})."
        )

    if len(set(links)) != len(links):
        raise RuntimeError(
            "Modalita link 'esistenti': food_links.json contiene duplicati."
        )

    if len(set(codici)) != len(codici):
        raise RuntimeError(
            "Modalita link 'esistenti': piu link identificano lo stesso "
            "codice alimento."
        )

    return links


def _calcola_hash_lista_link(links):
    """Calcola un'impronta stabile della lista, includendone anche l'ordine."""
    contenuto = json.dumps(
        links,
        ensure_ascii=False,
        separators=(",", ":"),
    ).encode("utf-8")
    return f"sha256:{hashlib.sha256(contenuto).hexdigest()}"


#Estrazione link singolo alimento 
def get_food_links_Crea(salva_json=True):
    response = requests.get(LIST_URL, headers=HEADERS, timeout=20)  #richiesta get alla pagina
    response.raise_for_status()   #problemi?

    soup = BeautifulSoup(response.text, "html.parser")  # response.text as a nested data structure

    links = set()
    percorsi_esclusi = set()

    # Il set evita i duplicati, quindi non servono ulteriori controlli sui link ripetuti.
    for a in soup.find_all("a", href=True):        #per ogni link in soup, ogni link cè associato ad un alimento
        href = a["href"]                           #indirizzo associato al link a

        if "/tabelle-nutrizionali/" in href:
            full_url = urljoin(BASE_URL, href)   #creo  url completo

            # evita pagine non alimento
            codice = full_url.rstrip("/").split("/")[-1]             #prendo l'ultima parte del link: codice identificativo singolo alimento; rstrip("/") elimino l'ultima / sennò prenderei stringa vuota
            if PATTERN_CODICE_ALIMENTO.fullmatch(codice):           #\d+      → uno o più numeri, es. 007510          |        → oppure           PC\d+    → PC seguito da uno o più numeri, es. PC0048             |           → oppure           PE\d+    → PE seguito da uno o più numeri, es. PE0048
                links.add(full_url) 
            else:
                percorsi_esclusi.add((codice, full_url))

    links_list = sorted(links)
    codici_non_validi_list = [
        {"codice": codice, "url": url}
        for codice, url in sorted(percorsi_esclusi)
    ]

    # Evita di sovrascrivere un JSON valido se il sito cambia struttura
    # e non viene trovato alcun link.
    if not links_list:
        raise ValueError("Nessun link alimento trovato nella pagina CREA")

    if salva_json:
        percorso_json = FOOD_LINKS_FILE
        percorsi_esclusi_json = FOOD_LINKS_CODICI_INVALIDI
        scrivi_json(links_list, percorso_json)
        scrivi_json(codici_non_validi_list, percorsi_esclusi_json)

    print(f"Link validi trovati: {len(links_list)}")    
    print(f"Link con codice non valido trovati: {len(codici_non_validi_list)}")

    return links_list, codici_non_validi_list


def food_links_json_aggiornato(percorso_json=FOOD_LINKS_FILE):
    """Restituisce la terna con esito, link online e codici non validi.

    ``percorso_json`` deve coincidere con il file che il chiamante intende
    eventualmente aggiornare. Accettarlo esplicitamente evita di confrontare
    la cache globale quando ``pagine_html_foods`` sta lavorando su una cache
    personalizzata, per esempio durante un test o un'importazione isolata.
    """
    percorso_json = Path(percorso_json)

    # I link online vengono recuperati una sola volta e restituiti insieme
    # all'esito del confronto, cosi possono essere riutilizzati dal chiamante.
    links_online, codici_non_validi_online = get_food_links_Crea(salva_json=False)

    try:
        with percorso_json.open("r", encoding="utf-8") as file:
            links_json = json.load(file)
    except (FileNotFoundError, json.JSONDecodeError):
        return False, links_online, codici_non_validi_online

    # Un JSON vuoto o con una struttura errata non puo essere aggiornato.
    if not isinstance(links_json, list) or not links_json:
        return False, links_online, codici_non_validi_online
    if not all(isinstance(link, str) for link in links_json):
        return False, links_online, codici_non_validi_online

    # La lunghezza rileva eventuali duplicati; i set ignorano l'ordine dei link.
    aggiornato = (
        len(links_json) == len(links_online)
        and set(links_json) == set(links_online)
    )

    #boolean -- aggiornato True o False ;   lista link online
    return aggiornato, links_online, codici_non_validi_online



def _valida_html_alimento(contenuto_html, codice_atteso):
    """Restituisce il documento analizzato e l'eventuale motivo di invalidità."""
    soup = BeautifulSoup(contenuto_html, "html.parser")

    # La tabella anagrafica è indispensabile per identificare l'alimento e per
    # estrarne i metadati. Controllarla qui impedisce di considerare valida una
    # pagina di errore del server soltanto perché contiene testo HTML.
    tabella_anagrafica = next(
        (
            tabella
            for tabella in soup.find_all("table", class_="tablesorter")
            if "tblmain" not in tabella.get("class", [])    #class "tblmain tablesorter" tabella composizione; #class "tblmain" tabella anagrafica;
        ),
        None,
    )
    if tabella_anagrafica is None:
        return None, "tabella_anagrafica_mancante"

    # Il codice viene cercato per nome della chiave anziché per posizione: il
    # controllo resta valido anche se CREA riordina le righe della tabella.
    codice_html = None
    for riga in tabella_anagrafica.find_all("tr"):
        celle = riga.find_all("td")
        if len(celle) >= 2 and celle[0].get_text(strip=True) == "Codice Alimento":
            codice_html = celle[1].get_text(strip=True)
            break

    if codice_html is None:
        return None, "codice_alimento_mancante"

    # Il confronto è testuale per preservare gli zeri iniziali e rilevare file
    # salvati sotto il nome di un alimento diverso.
    if codice_html != str(codice_atteso):
        return None, "codice_alimento_non_corrispondente"

    # Anche la tabella nutrizionale deve essere presente: senza di essa il file
    # supererebbe l'anagrafica ma fallirebbe inevitabilmente nella composizione.
    if soup.find("table", class_="tblmain") is None:
        return None, "tabella_composizione_mancante"

    return soup, None



#Estrazione pagina html di ogni alimento mediante link
def pagine_html_foods(
    restituisci_dettagli=False,
    cartella_html=HTML_FOODS_DIR,
    percorso_links=FOOD_LINKS_FILE,
    percorso_codici_invalidi=FOOD_LINKS_CODICI_INVALIDI,
    percorso_errori=DOWNLOAD_ERRORS_FILE_HTML,
    modalita_link=MODALITA_LINK_AGGIORNA,
    limite=None,
):
    if modalita_link not in MODALITA_LINK_AMMESSE:
        modalita_consentite = ", ".join(sorted(MODALITA_LINK_AMMESSE))
        raise ValueError(
            f"modalita_link non valida: {modalita_link!r}. "
            f"Valori ammessi: {modalita_consentite}."
        )
    if (
        limite is not None
        and (
            not isinstance(limite, int)
            or isinstance(limite, bool)
            or limite <= 0
        )
    ):
        raise ValueError("limite deve essere un intero maggiore di zero.")

    # I valori predefiniti sono assoluti e centralizzati; Path mantiene però la
    # possibilità di passare directory temporanee o destinazioni personalizzate.
    cartella_html = Path(cartella_html)
    cartella_html.mkdir(parents=True, exist_ok=True)  #crea il percorso se non esiste (Parents = True), se siste non solleva errore (exist_ok=True) 

    percorso_links = Path(percorso_links)
    percorso_codici_invalidi = Path(percorso_codici_invalidi)
    percorso_errori = Path(percorso_errori)

    # Questo indicatore distingue una normale esecuzione online dal recupero
    # della lista dei link dalla cache locale quando CREA non è raggiungibile.
    cache_link_offline_usata = False

    # In modalita offline non e possibile osservare i percorsi esclusi dalla
    # pagina indice corrente. La lista resta quindi vuota e il relativo report
    # non viene indicato come prodotto dall'esecuzione, anche se sul disco puo
    # essere presente un file appartenente a un precedente recupero online.
    codici_non_validi_online = []
    percorso_report_codici_invalidi = None
    lista_link_aggiornata = False

    if modalita_link == MODALITA_LINK_ESISTENTI:
        # Questa modalita e deliberatamente offline: il catalogo locale viene
        # validato ma mai aggiornato, neppure quando mancano file HTML.
        links_list = _carica_link_locali_rigidi(percorso_links)
        print("Uso esclusivo della lista link e degli HTML locali")
    else:
        try:
            # Il confronto e l'eventuale scrittura devono riferirsi allo stesso
            # identico file. In precedenza il confronto leggeva sempre la cache
            # globale, anche quando il chiamante passava ``percorso_links``.
            json_aggiornato, links_list, codici_non_validi_online = food_links_json_aggiornato(
                percorso_links
            )

            # Se il file manca, e danneggiato oppure non coincide con CREA,
            # viene riscritto usando i link online gia recuperati.
            if not json_aggiornato:
                scrivi_json(links_list, percorso_links)
                lista_link_aggiornata = True
                print("Lista dei link aggiornata")
            else:
                print("Lista dei link gia aggiornata")

            scrivi_json(codici_non_validi_online, percorso_codici_invalidi)
            percorso_report_codici_invalidi = percorso_codici_invalidi
            print("Lista dei codici non validi aggiornata")

        except requests.RequestException as errore:
            # Questo fallback appartiene alla modalita "aggiorna": deriva da
            # un errore di rete e resta distinto dalla scelta offline esplicita.
            cache_link_offline_usata = True
            try:
                with percorso_links.open("r", encoding="utf-8") as file:
                    links_list = json.load(file)
            except (FileNotFoundError, json.JSONDecodeError) as errore_json:
                raise RuntimeError(
                    "CREA non raggiungibile e JSON locale non disponibile"
                ) from errore_json

            if (
                not isinstance(links_list, list)
                or not links_list
                or not all(isinstance(link, str) for link in links_list)
            ):
                raise RuntimeError(
                    "CREA non raggiungibile e JSON locale non valido"
                ) from errore

            print(f"CREA non raggiungibile: uso la lista locale ({errore})")

    if limite is not None:
        links_list = links_list[:limite]

    hash_lista_link = _calcola_hash_lista_link(links_list)

    tot_esecuzioni = len(links_list)
    scaricati = 0
    gia_presenti = 0
    cache_non_validi = []
    errori = 0
    errori_download = []

    # enumerate tiene traccia dell'avanzamento anche quando un file viene
    # saltato oppure il suo download non riesce.
    for esecuzione, link in enumerate(links_list, start=1):

        codice = link.rstrip("/").split("/")[-1]  # codice identificativo alimento
        # Qui viene costruito solo il percorso; il file non viene ancora creato.
        file_html = cartella_html / f"{codice}.html"

        # In modalita "esistenti" un file assente e un dato indisponibile, non
        # un invito al download. Registrarlo qui garantisce che nessuna chiamata
        # HTTP possa essere raggiunta per errore in questa modalita.
        if (
            modalita_link == MODALITA_LINK_ESISTENTI
            and not file_html.is_file()
        ):
            errori += 1
            errori_download.append({
                "codice": codice,
                "link": link,
                "tipo_errore": "html_locale_mancante",
                "errore": "File HTML non presente nella cache locale.",
                "data_ultimo_tentativo": (
                    datetime.now().astimezone().isoformat(timespec="seconds")
                ),
            })
            print(
                f"HTML locale mancante per {codice}: "
                "download disabilitato dalla modalita 'esistenti'"
            )
            print(
                f"Stato importazione: {esecuzione}/{tot_esecuzioni} "
                f"({esecuzione / tot_esecuzioni:.1%})"
            )
            continue

        # Un file viene riutilizzato soltanto se contiene entrambe le tabelle e
        # dichiara lo stesso codice indicato dal nome. File vuoti, troncati o
        # pagine di errore restano nella cache fino a un download valido, ma non
        # impediscono più un nuovo tentativo di recupero.
        motivo_cache_non_valida = None
        if file_html.is_file():
            try:
                contenuto_cache = file_html.read_text(encoding="utf-8")
                _, motivo_cache_non_valida = _valida_html_alimento(
                    contenuto_cache,
                    codice,
                )
            except (OSError, UnicodeError) as errore_cache:
                motivo_cache_non_valida = (
                    f"errore_lettura_cache: {type(errore_cache).__name__}: "
                    f"{errore_cache}"
                )

            if motivo_cache_non_valida is None:
                gia_presenti += 1
                print(f"Stato importazione: {esecuzione}/{tot_esecuzioni} ({esecuzione / tot_esecuzioni:.1%})")
                continue

            cache_non_validi.append({
                "codice": codice,
                "motivo": motivo_cache_non_valida,
            })

            if modalita_link == MODALITA_LINK_ESISTENTI:
                errori += 1
                errori_download.append({
                    "codice": codice,
                    "link": link,
                    "tipo_errore": "html_locale_non_valido",
                    "errore": motivo_cache_non_valida,
                    "data_ultimo_tentativo": (
                        datetime.now().astimezone().isoformat(
                            timespec="seconds"
                        )
                    ),
                })
                print(
                    f"Cache HTML non valida per {codice} "
                    f"({motivo_cache_non_valida}): download disabilitato "
                    "dalla modalita 'esistenti'"
                )
                print(
                    f"Stato importazione: {esecuzione}/{tot_esecuzioni} "
                    f"({esecuzione / tot_esecuzioni:.1%})"
                )
                continue

            print(
                f"Cache HTML non valida per {codice} "
                f"({motivo_cache_non_valida}): tento un nuovo download"
            )

        try:
            response = requests.get(link, headers=HEADERS, timeout=20) #richiesta get alla pagina
            response.raise_for_status()   #problemi?
        except requests.RequestException as errore:
            # Un errore su una pagina non interrompe l'intero processo.
            errori += 1

            # Conserva i dati necessari per identificare l'alimento e capire
            # la causa dell'errore senza dover recuperare l'output del terminale.
            errori_download.append({
                "codice": codice,
                "link": link,
                "tipo_errore": type(errore).__name__,
                "errore": str(errore),
                "data_ultimo_tentativo": datetime.now().astimezone().isoformat(timespec="seconds"),
            })
            print(f"Errore durante il download di {link}: {errore}")
            print(f"Stato importazione: {esecuzione}/{tot_esecuzioni} ({esecuzione / tot_esecuzioni:.1%})")
            continue

        # La risposta viene validata completamente prima di aprire il file in
        # scrittura. Una pagina incompleta o di errore non può quindi sostituire
        # l'eventuale cache precedente, che resta disponibile per la diagnosi.
        soup, motivo_html_non_valido = _valida_html_alimento(
            response.text,
            codice,
        )
        if motivo_html_non_valido is not None:
            errori += 1
            errori_download.append({
                "codice": codice,
                "link": link,
                "tipo_errore": "html_scaricato_non_valido",
                "errore": motivo_html_non_valido,
                "data_ultimo_tentativo": datetime.now().astimezone().isoformat(timespec="seconds"),
            })
            print(
                f"HTML scaricato non valido per {codice}: "
                f"{motivo_html_non_valido}"
            )
            print(f"Stato importazione: {esecuzione}/{tot_esecuzioni} ({esecuzione / tot_esecuzioni:.1%})")
            continue

        # Solo il documento già validato raggiunge la scrittura. Se esiste una
        # cache non valida, questa viene sostituita esclusivamente a questo punto.
        with file_html.open("w", encoding="utf-8") as file:
            file.write(soup.prettify())

        scaricati += 1
        print(f"Stato importazione: {esecuzione}/{tot_esecuzioni} ({esecuzione / tot_esecuzioni:.1%})")

        # Evita di inviare richieste troppo ravvicinate al server.
        time.sleep(0.5)

    # Il file descrive soltanto gli errori dell'ultima esecuzione: quando un
    # download riesce, il relativo alimento scompare quindi dal registro.
    scrivi_json(errori_download, percorso_errori)

    print(f"Processo completato: {scaricati} file scaricati, {gia_presenti} gia presenti, {errori} errori")

    download_completo = errori == 0
    dati_sorgente_aggiornati = lista_link_aggiornata or scaricati > 0

    # Per compatibilità la funzione continua a restituire un booleano quando
    # chiamata senza opzioni. La pipeline usa invece i dettagli per costruire un
    # riepilogo diagnostico senza dedurre informazioni dai messaggi stampati.
    if restituisci_dettagli:
        return {
            "download_completo": download_completo,
            "modalita_link": modalita_link,
            "esecuzione_limitata": limite is not None,
            "limite_alimenti": limite,
            "percorso_links": percorso_links,
            "hash_lista_link": hash_lista_link,
            "lista_link_aggiornata": lista_link_aggiornata,
            "dati_sorgente_aggiornati": dati_sorgente_aggiornati,
            "cache_link_offline_usata": cache_link_offline_usata,
            "html_totali": tot_esecuzioni,
            "html_scaricati": scaricati,
            "html_gia_presenti": gia_presenti,
            "cache_html_non_validi": cache_non_validi,
            "codici_download_falliti": [
                errore["codice"] for errore in errori_download
            ],
            # Queste anomalie appartengono all'indice dei link e sono tenute
            # separate dagli errori relativi al download dei singoli HTML.
            "codici_link_non_validi": codici_non_validi_online,
            "percorso_codici_invalidi": percorso_report_codici_invalidi,
            "percorso_errori": percorso_errori,
        }

    return download_completo
