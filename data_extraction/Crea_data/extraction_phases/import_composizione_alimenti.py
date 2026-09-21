import re
import shutil
import tempfile
import uuid
import warnings
from pathlib import Path

import pandas as pd
from bs4 import BeautifulSoup

from ...project_path import (
    COMPOSITION_DATA_DIR,
    COMPOSITION_ERRORS_FILE,
    HTML_FOODS_DIR,
)
from ..utils.utils import normalizza_spazi, salva_json


# Lo schema di output appartiene alla nostra applicazione, non alla pagina HTML.
# La sesta intestazione contiene la grammatura (ad esempio "Porzione 80 g"):
# usarla come nome di colonna produrrebbe uno schema diverso per ogni alimento.
COLONNE_NUTRIZIONALI = [
    "descrizione",
    "unita_misura",
    "valore_100g",
    "min",
    "max",
    "valore_porzione",
    "origine_dato",
    "metodiche",
    "referenze",
]

# L'ordine dell'HTML viene comunque validato per evitare associazioni errate.
# La posizione 5 è controllata separatamente perché contiene dati variabili.
INTESTAZIONI_ATTESE = [
    "Descrizione Nutriente",
    "Unità di Misura",
    "Valore per 100 g",
    "Min.",
    "Max.",
    None,
    "Origine Dato",
    "Metodiche",
    "Referenze",
]

PATTERN_INTESTAZIONE_PORZIONE = re.compile(
    r"""
    ^                       # Inizio dell'intestazione: non accettiamo prefissi.
    Valore\s+per\s+Porzione # Testo fisso; \s+ tollera uno o più spazi/newline.
    (?:                     # Blocco facoltativo con i dettagli della porzione.
        \s+                 # Separatore tra il testo fisso e la quantità.
        (\d+(?:[.,]\d+)?)   # Quantità: intera o decimale, con punto o virgola.
        \s*                 # L'unità può essere unita al numero o separata.
        ([^\d\s]+)          # Unità: caratteri non numerici e senza whitespace.
    )?                      # Consente anche il solo "Valore per Porzione".
    $                       # Fine: impedisce di ignorare testo non riconosciuto.
    """,
    re.IGNORECASE | re.VERBOSE,
)

CARTELLA_DATI_ALIMENTI = COMPOSITION_DATA_DIR
PERCORSO_ERRORI_IMPORTAZIONE = COMPOSITION_ERRORS_FILE


def _estrai_metadati_porzione(intestazioni, codice_alimento):
    """Estrae una sola quantità/unità coerente dalle intestazioni della tabella."""
    porzioni = set()
    intestazione_senza_dettagli = False

    for colonne in intestazioni:
        testo = normalizza_spazi(colonne[5])  #colonna nome = Valore per Porzione 80 g -----------> è problematica
        # Alcune sezioni lasciano vuota la colonna: la porzione può essere
        # dichiarata in un'altra sezione della stessa tabella.
        if not testo:
            continue

        corrispondenza = PATTERN_INTESTAZIONE_PORZIONE.fullmatch(testo)
        if corrispondenza is None:
            raise ValueError(
                f"Intestazione della porzione non riconosciuta per l'alimento "
                f"{codice_alimento}: '{testo}'."
            )

        quantita, unita = corrispondenza.groups()
        if quantita is None:
            intestazione_senza_dettagli = True
            continue

        # La virgola decimale viene normalizzata; l'unità resta testuale per
        # supportare eventuali future unità diverse dai grammi.
        porzioni.add((float(quantita.replace(",", ".")), unita))

    if len(porzioni) > 1:  #le diverse colonne 5  hanno diversa porzione dell'intestazione. es. (porzione per 50 g), (porzione per 80 ml)
        dettagli = ", ".join(f"{q:g} {u}" for q, u in sorted(porzioni))  #g in {q:g} elimina decimali inutili in q
        raise ValueError(
            f"Porzioni discordanti nelle intestazioni dell'alimento "
            f"{codice_alimento}: {dettagli}."
        )
    if porzioni: #1 sola versione di porzione
        return next(iter(porzioni))  #prendi primo elemento prodotto dall'iteratore, tutta la tupla

    if intestazione_senza_dettagli:
        warnings.warn(
            f"Quantità della porzione non indicata per l'alimento "
            f"{codice_alimento}; i relativi metadati saranno vuoti.",
            stacklevel=2,
        )
    return pd.NA, pd.NA


def estrazione_dati_alimento(codice_alimento):

    # Costruiamo esplicitamente il percorso del file per poter verificare la
    # sua esistenza prima dell'apertura e restituire un errore che identifichi
    # sia l'alimento sia il percorso effettivamente cercato.
    percorso_html = HTML_FOODS_DIR / f"{codice_alimento}.html"

    if not percorso_html.is_file():
        raise FileNotFoundError(
            f"File HTML non trovato per l'alimento {codice_alimento}: "
            f"{percorso_html.resolve()}"
        )

    with percorso_html.open("r", encoding="utf-8") as file:
        soup = BeautifulSoup(file, "html.parser")

    tabella = soup.find("table", class_="tblmain")

    # BeautifulSoup restituisce None quando la tabella non è presente. La
    # verifica evita il successivo AttributeError su find_all e segnala subito
    # quale alimento contiene un HTML privo della tabella nutrizionale attesa.
    if tabella is None:
        raise ValueError(
            f"Tabella nutrizionale non trovata per l'alimento {codice_alimento}."
        )

    # Queste sono le sole classi che identificano una sezione nutrizionale
    # gestita dalla funzione. Una riga può avere anche classi CSS aggiuntive
    # (per esempio "morecat"), che non modificano il tipo di nutriente.
    classi_nutrizionali_valide = {
        "corponutriente",
        "corpominerali",
        "corpovitamine",
        "corpoaminoacidi",
        "corpograssi",
        "corpozuccheri",
        "corpoaltri",
    }

    # Selezioniamo le righe che il documento presenta come nutrizionali. La
    # validazione successiva controlla poi che la classe sia una di quelle
    # effettivamente supportate, invece di accettare qualunque prefisso "corpo".
    righe = tabella.find_all("tr", class_=re.compile(r"^corpo"))

    # Senza almeno una riga nutrizionale il DataFrame sarebbe vuoto e non
    # rappresenterebbe correttamente l'alimento richiesto.
    if not righe:
        raise ValueError(
            f"Nessuna riga nutrizionale trovata per l'alimento {codice_alimento}."
        )

    contenuto_righe = []

    for indice_riga, riga in enumerate(righe, start=1):
        classi_riga = riga.get("class", [])
        classi_valide_presenti = [
            nome_classe
            for nome_classe in classi_riga
            if nome_classe in classi_nutrizionali_valide
        ]
        classi_non_valide_presenti = [
            nome_classe
            for nome_classe in classi_riga
            if nome_classe not in classi_nutrizionali_valide
        ]

        # Una classe come "corposconosciuto" viene intercettata qui, prima che
        # possa essere salvata erroneamente nella colonna tipo_nutriente.
        if not classi_valide_presenti:
            classi_visualizzate = ", ".join(classi_riga) or "nessuna"
            raise ValueError(
                f"Classe nutrizionale non valida nella riga {indice_riga} "
                f"dell'alimento {codice_alimento}: {classi_visualizzate}."
            )

        if len(classi_valide_presenti) > 1:
            # Mostriamo soltanto le classi nutrizionali responsabili
            # dell'ambiguita: eventuali classi CSS accessorie, come "morecat",
            # non identificano il tipo di nutriente e non sono un errore.
            classi_visualizzate = ", ".join(classi_valide_presenti)
            raise ValueError(
                f"Più classi nutrizionali valide nella riga {indice_riga} "
                f"dell'alimento {codice_alimento}: {classi_visualizzate}. "
                "Ogni riga deve avere una sola classe nutrizionale."
            )

        if "morecat" in classi_non_valide_presenti:
            classi_non_valide_presenti.remove("morecat")


        if classi_non_valide_presenti:
            classi_visualizzate = ", ".join(classi_non_valide_presenti)
            raise ValueError(
                f"Classe nutrizionale non valida nella riga {indice_riga} "
                f"dell'alimento {codice_alimento}: {classi_visualizzate}."
            )
        

        celle = riga.find_all("td")

        # Le intestazioni descrivono nove campi: ogni riga deve quindi avere
        # esattamente nove celle prima di aggiungere il tipo di nutriente.
        if len(celle) != 9:
            raise ValueError(
                f"La riga nutrizionale {indice_riga} dell'alimento "
                f"{codice_alimento} deve contenere esattamente 9 celle; "
                f"trovate {len(celle)}."
            )

        contenuti_riga = [
            cella.get_text(" ", strip=True)
            for cella in celle
        ]

        contenuti_riga.append(classi_valide_presenti[0])

        contenuto_righe.append(contenuti_riga)



    #estrazione contenuto colonne
    intestazioni_colonne = tabella.select("tr.intestazione")

    nomi_colonne = []

    for intestazione in intestazioni_colonne:
        nomi_colonne_per_tabella = [
            th.get_text(" ", strip=True)
            for th in intestazione.find_all("th")
        ]

        nomi_colonne.append(nomi_colonne_per_tabella)

    # Ogni riga di intestazione deve fornire le 9 colonne previste dalla
    # tabella nutrizionale. Salviamo l'indice e la lunghezza delle sole liste
    # non valide, così l'eventuale errore indica esattamente dove intervenire.
    lunghezze_non_valide = [
        (indice, len(colonne))
        for indice, colonne in enumerate(nomi_colonne)
        if len(colonne) != 9
    ]

    # Se non è stata trovata alcuna intestazione, non è possibile costruire
    # correttamente il DataFrame né selezionare nomi_colonne[0].
    if not nomi_colonne:
        raise ValueError("nomi_colonne non contiene alcuna lista di intestazioni.")

    # Interrompiamo l'elaborazione prima di creare il DataFrame quando almeno
    # un'intestazione ha un numero di colonne diverso da quello atteso.
    if lunghezze_non_valide:
        # Produciamo un dettaglio leggibile, ad esempio:
        # "lista 1: 8 colonne, lista 3: 10 colonne".
        dettagli = ", ".join(
            f"lista {indice}: {lunghezza} colonne"
            for indice, lunghezza in lunghezze_non_valide
        )
        raise ValueError(
            "Ogni lista in nomi_colonne deve contenere esattamente 9 elementi; "
            f"trovati valori non validi ({dettagli})."
        )

    # Le celle vuote sono ammesse nelle intestazioni ripetute; ogni testo non
    # vuoto deve però mantenere il significato previsto per quella posizione.
    differenze_non_valide = []
    for indice_lista, colonne in enumerate(nomi_colonne):
        for indice_colonna, nome_atteso in enumerate(INTESTAZIONI_ATTESE):
            if nome_atteso is None:
                continue
            nome_corrente = normalizza_spazi(colonne[indice_colonna])
            if nome_corrente and nome_corrente != nome_atteso:
                differenze_non_valide.append(
                    (indice_lista, indice_colonna, nome_atteso, nome_corrente)
                )

    if differenze_non_valide:
        dettagli = "; ".join(
            f"lista {i}, posizione {j}: '{corrente}' invece di '{atteso}'"
            for i, j, atteso, corrente in differenze_non_valide
        )
        raise ValueError(f"Intestazioni HTML non valide ({dettagli}).")

    # Per ogni campo fisso deve esistere almeno una dicitura esplicita. Questo
    # consente le celle vuote nelle intestazioni ripetute senza accettare una
    # tabella dalla quale sia scomparsa del tutto la descrizione di un campo.
    posizioni_mai_definite = [
        indice
        for indice, nome_atteso in enumerate(INTESTAZIONI_ATTESE)
        if nome_atteso is not None
        and not any(normalizza_spazi(colonne[indice]) for colonne in nomi_colonne)
    ]
    if posizioni_mai_definite:
        posizioni = ", ".join(map(str, posizioni_mai_definite))
        raise ValueError(
            f"Intestazioni HTML mancanti nelle posizioni: {posizioni}."
        )

    porzione_quantita, porzione_unita = _estrai_metadati_porzione(
        nomi_colonne, codice_alimento
    )

    df = pd.DataFrame(
        contenuto_righe,
        columns=COLONNE_NUTRIZIONALI + ["tipo_nutriente"],
    )

    # I metadati sono ripetuti su ogni riga per rendere ciascun CSV
    # autosufficiente e concatenabile. Il codice resta una stringa, così gli
    # zeri iniziali dell'identificativo sorgente non vengono persi.
    df.insert(0, "codice_alimento", str(codice_alimento))
    df.insert(7, "porzione_quantita", porzione_quantita)
    df.insert(8, "porzione_unita", porzione_unita)

    # L'estrazione termina con la costruzione del DataFrame e non scrive file.
    # In questo modo la funzione può essere usata in test, notebook e pipeline
    # di composizione senza introdurre effetti collaterali sul filesystem.
    return df


def salva_dati_alimento(
    df,
    codice_alimento,
    cartella_destinazione=CARTELLA_DATI_ALIMENTI,
):
    """Salva esplicitamente un DataFrame alimentare e restituisce il percorso."""
    # Path accetta sia oggetti Path sia stringhe, rendendo semplice scegliere
    # una cartella temporanea nei test o una destinazione diversa in produzione.
    cartella_destinazione = Path(cartella_destinazione)
    cartella_destinazione.mkdir(parents=True, exist_ok=True)

    # Convertiamo il codice in stringa anche nel nome del file per mantenere gli
    # eventuali zeri iniziali dell'identificativo fornito dal chiamante.
    percorso_file = cartella_destinazione / f"alimento_{codice_alimento}.csv"
    df.to_csv(percorso_file, index=False, encoding="utf-8")
    return percorso_file


def importa_dati_alimento(
    codice_alimento,
    cartella_destinazione=CARTELLA_DATI_ALIMENTI,
):
    """Estrae un alimento e ne richiede esplicitamente la persistenza su CSV."""
    # Questa funzione di comodo rende evidente, già dal nome, che l'operazione
    # completa include una scrittura. Il parsing puro resta disponibile tramite
    # estrazione_dati_alimento().
    df = estrazione_dati_alimento(codice_alimento)
    salva_dati_alimento(df, codice_alimento, cartella_destinazione)
    return df


def salva_errori_importazione(
    errori,
    cartella_errori=None,
):
    """Salva il riepilogo JSON degli errori e restituisce il relativo percorso."""
    # Senza override viene usato il percorso completo centralizzato. Accettare
    # ancora una directory esplicita mantiene compatibili test e chiamanti che
    # isolano l'importazione in una destinazione temporanea.
    percorso_file = (
        PERCORSO_ERRORI_IMPORTAZIONE
        if cartella_errori is None
        else Path(cartella_errori) / PERCORSO_ERRORI_IMPORTAZIONE.name
    )

    # Il contenitore mantiene separati i metadati del batch dall'elenco degli
    # errori. ensure_ascii=False conserva correttamente accenti e testi italiani.
    contenuto = {
        "totale_errori": len(errori),
        "errori": errori,
    }
    salva_json(contenuto, percorso_file)

    return percorso_file


def _pubblica_batch_atomico(cartella_temporanea, cartella_destinazione):
    """Sostituisce la destinazione conservandola in caso di errore."""
    cartella_temporanea = Path(cartella_temporanea)
    cartella_destinazione = Path(cartella_destinazione)
    cartella_precedente = (
        cartella_destinazione.parent
        / f".{cartella_destinazione.name}.precedente-{uuid.uuid4().hex}"
    )

    # Le rinomine avvengono tra directory sorelle e quindi sullo stesso
    # filesystem. Ogni rinomina è atomica: nessun lettore può osservare una
    # cartella contenente soltanto una parte dei CSV del nuovo batch.
    destinazione_spostata = False
    try:
        if cartella_destinazione.exists():
            cartella_destinazione.replace(cartella_precedente)
            destinazione_spostata = True

        cartella_temporanea.replace(cartella_destinazione)
    except Exception:
        # Se la pubblicazione fallisce dopo lo spostamento del batch precedente,
        # lo ripristiniamo immediatamente prima di propagare l'errore.
        if destinazione_spostata and cartella_precedente.exists():
            cartella_precedente.replace(cartella_destinazione)
        raise
    else:
        # Il backup viene eliminato soltanto quando il nuovo batch è diventato
        # la destinazione ufficiale e non è più necessario per il rollback.
        if cartella_precedente.exists():
            shutil.rmtree(cartella_precedente)


def importa_dati_alimenti(
    codici_alimento,
    cartella_destinazione=CARTELLA_DATI_ALIMENTI,
    cartella_errori=None,
):
    """Importa e pubblica un batch solo quando tutti gli alimenti sono validi."""
    codici_alimento = list(codici_alimento)
    numero_alimenti = len(codici_alimento)

    cartella_destinazione = Path(cartella_destinazione)
    cartella_destinazione.parent.mkdir(parents=True, exist_ok=True)

    # La directory temporanea è creata accanto alla destinazione per garantire
    # che la successiva rinomina resti sullo stesso filesystem. I CSV diventano
    # visibili nella destinazione ufficiale soltanto a batch completato.
    cartella_temporanea = Path(tempfile.mkdtemp(
        prefix=f".{cartella_destinazione.name}.batch-",
        dir=cartella_destinazione.parent,
    ))

    codici_elaborati = []
    errori = []

    try:
        for contatore, codice_alimento in enumerate(codici_alimento, start=1):
            try:
                importa_dati_alimento(codice_alimento, cartella_temporanea)
                codici_elaborati.append(str(codice_alimento))
            except Exception as errore:
                # Continuiamo il tentativo per ottenere una diagnosi completa,
                # ma i file riusciti restano confinati nell'area temporanea.
                errori.append(
                    {
                        "codice_alimento": str(codice_alimento),
                        "tipo_errore": type(errore).__name__,
                        "messaggio": str(errore),
                    }
                )

            print(
                f"Importazione composizioni: {contatore}/{numero_alimenti} "
                f"({contatore / numero_alimenti:.1%})"
            )

        if not codici_elaborati and not errori:
            # Una sequenza di input vuota non rappresenta un nuovo dataset
            # completo. Pubblicare la directory temporanea in questo caso
            # cancellerebbe tutti i CSV dell'ultima esecuzione valida senza
            # che sia stato elaborato alcun alimento.
            errori.append(
                {
                    "codice_alimento": None,
                    "tipo_errore": "batch_vuoto_non_pubblicato",
                    "messaggio": (
                        "Il batch non contiene codici alimento: nessun dato "
                        "e stato pubblicato e l'ultima esecuzione completa e "
                        "stata mantenuta."
                    ),
                }
            )
            batch_pubblicato = False
        elif errori:
            # Un solo errore rende il batch parziale: nessun CSV temporaneo
            # viene pubblicato e l'ultima esecuzione completa resta invariata.
            # Questa voce distingue l'esito complessivo dagli errori puntuali.
            errori.append(
                {
                    "codice_alimento": None,
                    "tipo_errore": "batch_parziale_non_pubblicato",
                    "messaggio": (
                        "Il batch contiene errori: i risultati parziali sono "
                        "stati scartati e l'ultima esecuzione completa è stata "
                        "mantenuta."
                    ),
                }
            )
            batch_pubblicato = False
        else:
            try:
                _pubblica_batch_atomico(
                    cartella_temporanea,
                    cartella_destinazione,
                )
                batch_pubblicato = True
            except Exception as errore:
                # Anche un errore nello scambio delle directory viene riportato
                # esplicitamente, dopo il tentativo di ripristino del batch
                # precedente effettuato dalla funzione di pubblicazione.
                errori.append(
                    {
                        "codice_alimento": None,
                        "tipo_errore": "errore_pubblicazione_batch",
                        "messaggio": f"{type(errore).__name__}: {errore}",
                    }
                )
                batch_pubblicato = False
    finally:
        # Dopo una pubblicazione riuscita il percorso è già stato rinominato e
        # non esiste più. Negli altri casi eliminiamo i risultati parziali.
        if cartella_temporanea.exists():
            shutil.rmtree(cartella_temporanea)

    # Scriviamo sempre il riepilogo, anche quando è vuoto: l'esistenza del file
    # certifica che il batch è terminato e che non mancano log per errore.
    percorso_errori = salva_errori_importazione(errori, cartella_errori)

    return {
        # I codici importati sono soltanto quelli realmente pubblicati. I codici
        # riusciti durante un batch poi scartato restano disponibili separatamente
        # per diagnosi, senza essere presentati come output corrente.
        "codici_importati": codici_elaborati if batch_pubblicato else [],
        "codici_elaborati": codici_elaborati,
        "batch_pubblicato": batch_pubblicato,
        "errori": errori,
        "percorso_errori": percorso_errori,
    }

