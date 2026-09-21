import re
from pathlib import Path

from bs4 import BeautifulSoup

import pandas as pd

from ...project_path import (
    FOOD_DATA_DIR,
    FOOD_IMPORT_ERRORS_FILE,
    FOOD_LANGUAL_FILE,
    FOODS_FILE,
    HTML_FOODS_DIR,
)
from ..utils.utils import normalizza_spazi, salva_json


CODICE_LANGUAL_PATTERN = re.compile(r"[A-Z]\d{4}", re.IGNORECASE)


def _estrai_codici_langual(soup, link, errori):
    """Estrae la mappa ``descrizione: codice`` dalla sezione LanguaL.

    Le anomalie LanguaL non invalidano l'anagrafica: vengono registrate nello
    stesso report diagnostico e la funzione conserva tutte le associazioni
    valide che riesce a leggere. In caso di descrizioni duplicate viene tenuto
    il primo codice, evitando una sovrascrittura silenziosa nel dizionario.
    """
    sezione_langual = soup.select_one("div.langual")
    if sezione_langual is None:
        errori.append({
            "link": str(link),
            "tabella_attesa": "div.langual",
            "tipo_errore": "sezione_langual_mancante",
            "messaggio": (
                "La sezione LanguaL non e presente; per l'alimento viene "
                "salvato un dizionario vuoto."
            ),
        })
        return {}

    codici_langual = {}
    elementi_langual = sezione_langual.select("i.postag")

    if not elementi_langual:
        errori.append({
            "link": str(link),
            "tabella_attesa": "div.langual i.postag",
            "tipo_errore": "codici_langual_mancanti",
            "messaggio": (
                "La sezione LanguaL non contiene codici; per l'alimento "
                "viene salvato un dizionario vuoto."
            ),
        })
        return codici_langual

    for posizione, elemento in enumerate(elementi_langual, start=1):
        # data-content contiene la descrizione leggibile del descrittore. La
        # normalizzazione rende stabile la chiave anche se l'HTML contiene
        # spazi finali, tabulazioni o ritorni a capo.
        descrizione = normalizza_spazi(elemento.get("data-content", ""))

        # Nel sito il codice visibile e preceduto da una barra verticale
        # (es. "| A0125"). La barra e solo presentazione e non fa parte del
        # codice LanguaL, quindi viene eliminata prima della validazione.
        testo_codice = normalizza_spazi(elemento.get_text(" ", strip=True))
        codice = testo_codice.removeprefix("|").strip().upper()

        if not descrizione:
            errori.append({
                "link": str(link),
                "tabella_attesa": "div.langual i.postag[data-content]",
                "tipo_errore": "descrizione_langual_mancante",
                "riga_tabella": posizione,
                "valore_trovato": codice or None,
                "messaggio": (
                    "La voce LanguaL non contiene data-content ed e stata "
                    "ignorata."
                ),
            })
            continue

        if not codice:
            errori.append({
                "link": str(link),
                "tabella_attesa": "div.langual i.postag",
                "tipo_errore": "codice_langual_mancante",
                "riga_tabella": posizione,
                "chiave": descrizione,
                "messaggio": (
                    "La voce LanguaL non contiene un codice ed e stata "
                    "ignorata."
                ),
            })
            continue

        # I codici osservati nel catalogo CREA sono composti da una lettera e
        # quattro cifre. Un testo diverso viene segnalato e non entra nel JSON,
        # per evitare di scambiare etichette o markup anomalo per un codice.
        if CODICE_LANGUAL_PATTERN.fullmatch(codice) is None:
            errori.append({
                "link": str(link),
                "tabella_attesa": "div.langual i.postag",
                "tipo_errore": "formato_codice_langual_non_valido",
                "riga_tabella": posizione,
                "chiave": descrizione,
                "valore_trovato": codice,
                "messaggio": (
                    "Il codice LanguaL non rispetta il formato atteso "
                    "(una lettera e quattro cifre) ed e stato ignorato."
                ),
            })
            continue

        if descrizione in codici_langual:
            errori.append({
                "link": str(link),
                "tabella_attesa": "div.langual i.postag",
                "tipo_errore": "descrizione_langual_duplicata",
                "riga_tabella": posizione,
                "chiave": descrizione,
                "valore_atteso": codici_langual[descrizione],
                "valore_trovato": codice,
                "messaggio": (
                    "La descrizione data-content e duplicata; il primo "
                    "codice e stato conservato."
                ),
            })
            continue

        codici_langual[descrizione] = codice

    return codici_langual



def importazione_alimenti(
    codici_alimento=None,
    restituisci_dettagli=False,
    cartella_html=HTML_FOODS_DIR,
    cartella_destinazione=FOOD_DATA_DIR,
):
    """Estrae le anagrafiche, limitandole opzionalmente ai codici richiesti.

    Quando ``codici_alimento`` è ``None`` viene mantenuto il comportamento
    autonomo originale e sono letti tutti gli HTML disponibili. La pipeline
    completa passa invece i codici dei link correnti, così i file obsoleti
    presenti nella cache locale non vengono considerati validi per inerzia.
    """
    # I default centralizzati puntano sempre al repository. I parametri restano
    # sovrascrivibili per test e utilizzi che richiedono directory alternative.
    cartella_html = Path(cartella_html)
    cartella_destinazione = Path(cartella_destinazione)
    percorso_alimenti = cartella_destinazione / FOODS_FILE.name
    percorso_langual = cartella_destinazione / FOOD_LANGUAL_FILE.name
    # Nell'albero applicativo i dati e gli errori sono separati. Per una
    # destinazione personalizzata (tipicamente nei test) conserviamo invece il
    # comportamento storico e scriviamo tutti gli output nella stessa cartella.
    percorso_errori = (
        FOOD_IMPORT_ERRORS_FILE
        if cartella_destinazione == FOOD_DATA_DIR
        else cartella_destinazione / FOOD_IMPORT_ERRORS_FILE.name
    )

    # Path.glob() non garantisce un ordine stabile tra sistemi operativi o
    # esecuzioni. Ordinare per nome rende prevedibili sia l'importazione sia
    # l'ordine degli oggetti prodotti nel report finale.
    links_disponibili = sorted(
        cartella_html.glob("*.html"),
        key=lambda percorso: percorso.name.lower()       #nome_file.html
    )

    # Gli errori rilevati durante la lettura dei singoli file vengono aggiunti
    # piu avanti. Inizializzare qui la lista permette di registrarvi anche gli
    # HTML richiesti ma del tutto assenti, che non entreranno mai nel ciclo.
    errori = []

    # Il confronto avviene sullo stem, cioè sul nome del file senza ".html",
    # perché corrisponde esattamente al codice ricavato dal link CREA. Il set
    # rende efficiente la selezione anche con l'intero catalogo alimentare.
    if codici_alimento is not None:
        codici_richiesti = {str(codice) for codice in codici_alimento}

        # Il solo filtro dei file disponibili elimina gli HTML obsoleti, ma non
        # rende visibili i codici richiesti per i quali il file non esiste. La
        # differenza insiemistica individua esplicitamente queste assenze prima
        # che i file presenti vengano elaborati.
        codici_presenti = {link.stem for link in links_disponibili}       #nome_file senza .html
        codici_mancanti = sorted(codici_richiesti - codici_presenti)

        # Una riga distinta per codice rende il report operativo: oltre al
        # conteggio complessivo, indica esattamente quale HTML deve essere
        # riscaricato. L'ordinamento garantisce un CSV stabile tra esecuzioni.
        for codice in codici_mancanti:
            percorso_mancante = cartella_html / f"{codice}.html"
            errori.append({
                "link": str(percorso_mancante),
                "tipo_errore": "html_mancante",
                "valore_atteso": codice,
                "messaggio": (
                    "Il file HTML richiesto non è presente nella cache locale."
                )
            })

        links = [
            link for link in links_disponibili
            if link.stem in codici_richiesti
        ]
    else:
        links = links_disponibili

    numero_alimenti = len(links)

    lista_alimenti = []

    # Il JSON usa il Codice Alimento come chiave esterna e, per ciascun
    # alimento, contiene il dizionario {descrizione data-content: codice
    # LanguaL}. Tenerlo separato dal CSV evita colonne ripetute o valori
    # serializzati dentro una singola cella dell'anagrafica.
    langual_per_alimento = {}
    for contatore, link in enumerate(links[:], start=1):   #limitazione

        # Ogni alimento viene elaborato in modo indipendente. Un'eccezione non
        # prevista (lettura del file, codifica o struttura HTML anomala) viene
        # associata al file corrente e non interrompe gli alimenti successivi.
        try:
            with link.open("r", encoding="utf-8") as file:
                soup = BeautifulSoup(file, "html.parser")
                tabella = soup.find("table", class_="tablesorter")

            # Alcune pagine possono essere state scaricate correttamente ma non
            # contenere la struttura attesa (ad esempio una pagina di errore del sito).
            # In questo caso registriamo un errore strutturato e continuiamo con il
            # file successivo, evitando che un solo HTML interrompa l'importazione.
            if tabella is None:
                errori.append({
                    "link": str(link),
                    "tabella_attesa": "table.tablesorter",
                    "tipo_errore": "tabella_mancante",
                    "messaggio": "La tabella degli alimenti non è presente nella pagina HTML."
                })
                print(
                    f"Estrazione alimenti: {contatore}/{numero_alimenti} - "
                    f"tabella mancante in {link}"
                )
                continue

            # Separiamo la ricerca del titolo dalla lettura del testo: find()
            # restituisce None se la struttura HTML cambia o il titolo manca.
            # Il controllo esplicito evita quindi di chiamare get_text() su None
            # e permette di registrare un errore specifico e comprensibile.
            tag_nome_alimento = tabella.find(
                "h1",
                class_="article-title"
            )

            if tag_nome_alimento is None:
                errori.append({
                    "link": str(link),
                    "tabella_attesa": "table.tablesorter",
                    "tipo_errore": "titolo_alimento_mancante",
                    "messaggio": (
                        "Il tag h1.article-title non è presente "
                        "nella tabella dell'alimento."
                    )
                })
                print(
                    f"Estrazione alimenti: {contatore}/{numero_alimenti} - "
                    f"titolo alimento mancante in {link}"
                )
                continue

            nome_alimento = tag_nome_alimento.get_text(strip=True)

            dizionario = {"nome_alimento": f"{nome_alimento}"}

            righe = tabella.find_all("tr")[1:]

            for numero_riga, riga in enumerate(righe, start=2):
                contenuto_riga = riga.find_all("td")

                # Una riga della tabella potrebbe essere vuota oppure avere una
                # struttura diversa da quella prevista. Verifichiamo quindi che
                # siano presenti esattamente le due celle necessarie prima di
                # accedere agli indici 0 e 1, evitando un IndexError. La riga non
                # valida viene registrata e l'estrazione prosegue dalla successiva.
                if len(contenuto_riga) != 2:
                    errori.append({
                        "link": str(link),
                        "tabella_attesa": "table.tablesorter",
                        "tipo_errore": "numero_celle_non_valido",
                        "riga_tabella": numero_riga,
                        "messaggio": (
                            f"Numero di celle <td>: {len(contenuto_riga)}; "
                            "numero richiesto: 2."
                        )
                    })
                    continue

                chiave = contenuto_riga[0].get_text(strip=True)
                valore = contenuto_riga[1].get_text(strip=True)

                # Assegnare nuovamente una chiave già presente sostituirebbe
                # silenziosamente il primo valore nel dizionario. Rileviamo il
                # duplicato, salviamo entrambi i valori nel report e conserviamo
                # il primo, così l'anomalia non altera dati già estratti.
                if chiave in dizionario:
                    errori.append({
                        "link": str(link),
                        "tabella_attesa": "table.tablesorter",
                        "tipo_errore": "chiave_duplicata",
                        "riga_tabella": numero_riga,
                        "chiave": chiave,
                        "valore_atteso": dizionario[chiave],
                        "valore_trovato": valore,
                        "messaggio": (
                            "La chiave è già presente; "
                            "il primo valore è stato conservato."
                        )
                    })
                    continue

                dizionario[chiave] = valore

            # Il nome del file identifica l'alimento che la pagina dovrebbe
            # contenere. Confrontarlo con il codice dichiarato nell'HTML consente
            # di rilevare file salvati con un nome errato o download riferiti a
            # un alimento diverso. Il confronto è testuale per preservare gli
            # zeri iniziali dei codici.
            codice_file = link.stem
            codice_html = dizionario.get("Codice Alimento")

            if codice_html is None:
                errori.append({
                    "link": str(link),
                    "tabella_attesa": "table.tablesorter",
                    "tipo_errore": "codice_alimento_mancante",
                    "chiave": "Codice Alimento",
                    "valore_atteso": codice_file,
                    "messaggio": (
                        "Il codice alimento non è presente nella tabella; "
                        "l'alimento non è stato importato."
                    )
                })
                continue

            if codice_html != codice_file:
                errori.append({
                    "link": str(link),
                    "tabella_attesa": "table.tablesorter",
                    "tipo_errore": "codice_alimento_non_corrispondente",
                    "chiave": "Codice Alimento",
                    "valore_atteso": codice_file,
                    "valore_trovato": codice_html,
                    "messaggio": (
                        "Il codice dichiarato nell'HTML non coincide con il "
                        "nome del file; l'alimento non è stato importato."
                    )
                })
                continue

            # L'estrazione LanguaL avviene soltanto dopo aver verificato
            # l'identita dell'alimento. In questo modo il JSON non associa mai
            # i descrittori a un nome file che non coincide col codice HTML.
            langual_per_alimento[codice_html] = _estrai_codici_langual(
                soup,
                link,
                errori,
            )
            lista_alimenti.append(dizionario)

        # Il confine dell'eccezione coincide con un singolo alimento: salviamo
        # il tipo tecnico dell'errore per facilitare la diagnosi e passiamo al
        # file seguente. Exception non intercetta interruzioni come Ctrl+C.
        except Exception as errore:
            errori.append({
                "link": str(link),
                "tabella_attesa": "table.tablesorter",
                "tipo_errore": "errore_elaborazione_alimento",
                "messaggio": f"{type(errore).__name__}: {errore}"
            })
            print(
                f"Estrazione alimenti: {contatore}/{numero_alimenti} - "
                f"errore durante l'elaborazione di {link}: {errore}"
            )
            continue

        print(
            f"Estrazione alimenti: {contatore}/{numero_alimenti} "
            f"({contatore / numero_alimenti:.1%})"
        )


    df_alimenti = pd.DataFrame(lista_alimenti)

    # In un clone nuovo le directory di dati ed errori potrebbero non esistere.
    # Tutti gli output condividono la stessa directory, quindi è sufficiente
    # crearla una volta prima delle scritture. exist_ok=True rende l'operazione
    # sicura anche nelle esecuzioni successive, quando la cartella è già presente.
    percorso_alimenti.parent.mkdir(parents=True, exist_ok=True)
    percorso_errori.parent.mkdir(parents=True, exist_ok=True)

    df_alimenti.to_csv(
        percorso_alimenti,
        index=False,
        encoding="utf-8"
    )

    # Il file viene riscritto anche quando non sono stati importati alimenti:
    # cosi un risultato vecchio non puo essere confuso con l'esecuzione
    # corrente. ensure_ascii=False mantiene leggibili le descrizioni LanguaL.
    salva_json(langual_per_alimento, percorso_langual)

    # Il report viene scritto anche quando non ci sono errori: in questo modo
    # un file prodotto da un'esecuzione precedente non resta erroneamente valido.
    salva_json(errori, percorso_errori)

    # Il valore di ritorno storico resta disponibile per i chiamanti che usano
    # direttamente la funzione. La pipeline richiede invece anche gli errori e
    # il percorso del report, evitando di dover rileggere il JSON appena scritto.
    if restituisci_dettagli:
        return {
            "alimenti": lista_alimenti,
            "langual": langual_per_alimento,
            "percorso_langual": percorso_langual,
            "errori": errori,
            "percorso_errori": percorso_errori,
        }

    return lista_alimenti
