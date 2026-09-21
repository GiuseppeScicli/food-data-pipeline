"""Orchestra la pipeline di estrazione dei dati alimentari CREA.

Le fasi non sono indipendenti: ogni passaggio usa esclusivamente l'output
validato dal precedente. In particolare, la composizione nutrizionale viene
estratta soltanto per i codici che hanno superato l'importazione anagrafica.
"""

import json
import shutil
import time
import uuid
from datetime import datetime
from pathlib import Path

from ..extraction_phases.import_anagrafica_alimenti import importazione_alimenti
from ..extraction_phases.import_composizione_alimenti import importa_dati_alimenti
from ..extraction_phases.import_html_alimenti import (
    MODALITA_LINK_AGGIORNA,
    MODALITA_LINK_AMMESSE,
    MODALITA_LINK_ESISTENTI,
    pagine_html_foods,
)
from ..utils.utils import (
    carica_link_per_codice,
    ricostruisci_percorso_relativo,
    salva_json,
)
from ...project_path import (
    COMPOSITION_DIR,
    DOWNLOAD_ERRORS_FILE_HTML,
    FOOD_IMPORT_ERRORS_FILE,
    FOOD_LANGUAL_FILE,
    FOOD_LINKS_CODICI_INVALIDI,
    FOOD_LINKS_FILE,
    FOODS_FILE,
    HTML_FOODS_DIR,
    IMPORT_SUMMARY_FILE,
    RAW_DATA_DIR,
    SNAPSHOTS_DIR,
    VERSION_COMPARISON_FILE,
)
from ..extraction_phases.version_comparison import (
    approfondisci_confronto_dati_estratti,
    genera_confronto_versione_precedente,
)

PERCORSO_LINK = FOOD_LINKS_FILE
PERCORSO_RIEPILOGO = IMPORT_SUMMARY_FILE


def _carica_codici_link():
    """Ricava i codici dalla lista di link salvata dalla fase precedente.

    ``pagine_html_foods()`` aggiorna questo file dalla fonte CREA oppure lo
    valida senza modificarlo in modalità ``esistenti``. Leggerlo soltanto dopo
    questa fase garantisce quindi che anagrafica e HTML facciano riferimento
    allo stesso insieme di alimenti.
    """
    link_per_codice = carica_link_per_codice(PERCORSO_LINK)
    if not link_per_codice:
        raise ValueError("La lista dei link CREA e vuota o non valida.")

    # Il codice è l'ultimo segmento del link ed è mantenuto come stringa per
    # non perdere gli zeri iniziali (ad esempio "000020") e per supportare i
    # codici con prefisso "PC" o "PE".
    return list(link_per_codice)


def _copia_file_snapshot(percorso_sorgente, cartella_snapshot):
    """Copia un file obbligatorio preservandone il percorso relativo."""
    percorso_sorgente = Path(percorso_sorgente)
    if not percorso_sorgente.is_file():
        raise FileNotFoundError(
            f"File obbligatorio assente durante lo snapshot: {percorso_sorgente}"
        )

    destinazione = ricostruisci_percorso_relativo(
        percorso_sorgente,
        RAW_DATA_DIR,
        cartella_snapshot,
    )
    destinazione.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(percorso_sorgente, destinazione)


def _pubblica_directory_snapshot(percorso_temporaneo, percorso_finale):
    """Rinomina la directory, tollerando blocchi transitori di Windows."""
    tentativi = 5
    for numero_tentativo in range(1, tentativi + 1):
        try:
            percorso_temporaneo.replace(percorso_finale)
            return
        except PermissionError:
            if numero_tentativo == tentativi:
                raise
            # OneDrive, antivirus e indicizzatori possono trattenere per pochi
            # istanti un file appena copiato. La rinomina resta atomica: viene
            # soltanto ritentata senza rendere visibile una directory parziale.
            time.sleep(0.1)


def _crea_snapshot(riepilogo, codici_alimento):
    """Pubblica in modo atomico una copia coerente dell'aggiornamento."""
    # Materializza subito l'iterabile: gli stessi codici servono sia per
    # selezionare gli HTML sia per compilare il manifest dello snapshot.
    codici_alimento = list(codici_alimento)
    creato_il = datetime.now().astimezone()
    id_snapshot = creato_il.strftime("%Y-%m-%d_%H%M%S_%f")
    percorso_finale = SNAPSHOTS_DIR / id_snapshot
    percorso_temporaneo = (
        SNAPSHOTS_DIR / f".{id_snapshot}.tmp-{uuid.uuid4().hex}"
    )

    if percorso_finale.exists():
        raise FileExistsError(
            f"Esiste gia uno snapshot con identificativo {id_snapshot}."
        )

    SNAPSHOTS_DIR.mkdir(parents=True, exist_ok=True)
    percorso_temporaneo.mkdir()

    dati_snapshot = {
        "snapshot_creato": True,
        "id_snapshot": id_snapshot,
        "percorso_snapshot": str(percorso_finale),
        "motivo_snapshot_non_creato": None,
    }
    riepilogo_snapshot = {**riepilogo, **dati_snapshot}

    try:
        # Questi file descrivono il catalogo e le due fasi di estrazione. Sono
        # obbligatori: uno snapshot parziale sarebbe difficile da distinguere
        # da una versione completa e quindi non viene mai pubblicato.
        for percorso in (
            FOOD_LINKS_FILE,
            FOOD_LINKS_CODICI_INVALIDI,
            DOWNLOAD_ERRORS_FILE_HTML,
            FOODS_FILE,
            FOOD_LANGUAL_FILE,
            FOOD_IMPORT_ERRORS_FILE,
            VERSION_COMPARISON_FILE,
        ):
            _copia_file_snapshot(percorso, percorso_temporaneo)

        # Si archiviano soltanto gli HTML appartenenti al catalogo corrente;
        # eventuali file obsoleti rimasti nella cache non entrano nello snapshot.
        for codice in codici_alimento:
            _copia_file_snapshot(
                HTML_FOODS_DIR / f"{codice}.html",
                percorso_temporaneo,
            )

        if not COMPOSITION_DIR.is_dir():
            raise FileNotFoundError(
                "Directory delle composizioni assente durante lo snapshot: "
                f"{COMPOSITION_DIR}"
            )
        destinazione_composizione = ricostruisci_percorso_relativo(
            COMPOSITION_DIR,
            RAW_DATA_DIR,
            percorso_temporaneo,
        )
        destinazione_composizione.parent.mkdir(parents=True, exist_ok=True)
        shutil.copytree(COMPOSITION_DIR, destinazione_composizione)

        salva_json(
            riepilogo_snapshot,
            ricostruisci_percorso_relativo(
                IMPORT_SUMMARY_FILE,
                RAW_DATA_DIR,
                percorso_temporaneo,
            ),
        )
        salva_json(
            {
                "versione_manifest": 1,
                "id_snapshot": id_snapshot,
                "creato_il": creato_il.isoformat(timespec="microseconds"),
                "modalita_link": riepilogo["modalita_link"],
                "hash_lista_link": riepilogo["hash_lista_link"],
                "link_totali": riepilogo["link_totali"],
                "codici_alimento": list(codici_alimento),
                "snapshot_precedente": riepilogo[
                    "snapshot_precedente_confrontato"
                ],
                "metodo_confronto_html": "sha256_byte_per_byte",
            },
            percorso_temporaneo / "manifest_snapshot.json",
        )

        # La rinomina tra directory sorelle rende visibile lo snapshot soltanto
        # quando ogni copia e ogni file di metadati sono stati completati.
        _pubblica_directory_snapshot(percorso_temporaneo, percorso_finale)
    except Exception:
        if percorso_temporaneo.exists():
            # L'errore originale è più utile di un eventuale secondo errore
            # causato dal tentativo di pulizia della cartella temporanea.
            shutil.rmtree(percorso_temporaneo, ignore_errors=True)
        raise

    return dati_snapshot


def crea_snapshot_iniziale():
    """Archivia come baseline i primi dati CREA già validati dalla pipeline."""
    # La baseline deve essere unica: le versioni successive vengono create dalla
    # normale modalità "aggiorna" e collegate allo snapshot precedente.
    if SNAPSHOTS_DIR.is_dir() and any(
        percorso.is_dir() and not percorso.name.startswith(".")
        for percorso in SNAPSHOTS_DIR.iterdir()
    ):
        raise FileExistsError("La baseline CREA è già stata creata.")

    with IMPORT_SUMMARY_FILE.open(encoding="utf-8") as file_riepilogo:
        riepilogo = json.load(file_riepilogo)
    codici = _carica_codici_link()

    # Non si ripete lo scraping: si accetta soltanto l'output di una pipeline
    # completa, con HTML, anagrafiche e composizioni per l'intero catalogo.
    dati_completi = (
        riepilogo.get("stato_pipeline") == "completata"
        and riepilogo.get("download_html_completo") is True
        and riepilogo.get("anagrafiche_valide") == len(codici)
        and riepilogo.get("composizioni_importate") == len(codici)
        and riepilogo.get("batch_composizione_pubblicato") is True
    )
    if not dati_completi:
        raise ValueError("I dati correnti non sono idonei alla baseline.")

    riepilogo["baseline_iniziale"] = True
    riepilogo["snapshot_precedente_confrontato"] = None
    risultato = _crea_snapshot(riepilogo, codici)
    riepilogo.update(risultato)
    salva_json(riepilogo, PERCORSO_RIEPILOGO)
    return risultato


def _crea_riepilogo_download_interrotto(risultato_download):
    """Descrive una pipeline fermata prima delle fasi di estrazione.

    I valori delle fasi non eseguite sono ``None`` e non zero: zero potrebbe
    essere interpretato come l'esito effettivo di una fase completata senza
    risultati. Il report del download resta invece disponibile per individuare
    esattamente i codici che hanno causato l'interruzione.
    """
    return {
        "stato_pipeline": "interrotta_download_incompleto",
        "modalita_link": risultato_download["modalita_link"],
        "esecuzione_limitata": risultato_download["esecuzione_limitata"],
        "limite_alimenti": risultato_download["limite_alimenti"],
        "percorso_links": str(risultato_download["percorso_links"]),
        "hash_lista_link": risultato_download["hash_lista_link"],
        "lista_link_aggiornata": risultato_download["lista_link_aggiornata"],
        "dati_sorgente_aggiornati": risultato_download[
            "dati_sorgente_aggiornati"
        ],
        "snapshot_creato": False,
        "id_snapshot": None,
        "percorso_snapshot": None,
        "motivo_snapshot_non_creato": "pipeline_interrotta_download_incompleto",
        "errore_snapshot": None,
        "confronto_versione_generato": False,
        "confronto_versione_completato": False,
        "snapshot_precedente_confrontato": None,
        "percorso_confronto_versione": None,
        "motivo_confronto_non_eseguito": "download_incompleto",
        "errore_confronto_versione": None,
        "link_aggiunti": None,
        "link_rimossi": None,
        "link_modificati": None,
        "html_nuovi": None,
        "html_rimossi": None,
        "html_modificati": None,
        "confronto_dati_estratti_completato": False,
        "alimenti_approfonditi": None,
        "alimenti_con_dati_estratti_modificati": None,
        "alimenti_senza_dati_estratti_modificati": None,
        "motivo_confronto_dati_estratti_non_completato": "download_incompleto",
        "errore_confronto_dati_estratti": None,
        "download_html_completo": False,
        "cache_link_offline_usata": risultato_download[
            "cache_link_offline_usata"
        ],
        "html_scaricati": risultato_download["html_scaricati"],
        "html_gia_presenti": risultato_download["html_gia_presenti"],
        "cache_html_non_validi": risultato_download[
            "cache_html_non_validi"
        ],
        "codici_download_falliti": risultato_download[
            "codici_download_falliti"
        ],
        # I codici esclusi appartengono alla scansione della pagina indice.
        # Il nome storico codici_download_falliti comprende anche HTML locali
        # mancanti o non validi quando la rete e disabilitata.
        "codici_link_non_validi": risultato_download[
            "codici_link_non_validi"
        ],
        "link_totali": risultato_download["html_totali"],
        "anagrafiche_valide": None,
        "anagrafiche_non_valide": None,
        "alimenti_con_codici_langual": None,
        "alimenti_senza_codici_langual": None,
        "associazioni_langual": None,
        "percorso_langual": None,
        "composizioni_importate": None,
        "errori_composizione": None,
        "codici_validi": [],
        "codici_html_mancanti": [],
        "codici_scartati_anagrafica": [],
        "codici_falliti_composizione": [],
        "batch_composizione_pubblicato": None,
        "errori_batch_composizione": [],
        "report_errori": {
            "codici_link_non_validi": (
                str(risultato_download["percorso_codici_invalidi"])
                if risultato_download["percorso_codici_invalidi"] is not None
                else None
            ),
            "download_html": str(risultato_download["percorso_errori"]),
            "anagrafica": None,
            "composizione": None,
        },
    }


def esegui_pipeline(
    consenti_risultati_parziali=False,
    modalita_link=MODALITA_LINK_AGGIORNA,
    limite=None,
):
    """Esegue l'intera pipeline e restituisce il riepilogo complessivo.

    Per impostazione predefinita, anche un solo HTML non scaricato interrompe
    l'importazione: le fasi successive non devono infatti produrre un dataset
    apparentemente valido ma incompleto. Impostando ``consenti_risultati_parziali``
    a ``True`` si abilita esplicitamente il precedente comportamento best effort.

    ``modalita_link="aggiorna"`` mantiene la sincronizzazione online e il
    download degli HTML. ``modalita_link="esistenti"`` usa esclusivamente il
    JSON e gli HTML locali, senza effettuare richieste di rete.

    ``limite`` elabora soltanto i primi N link. Le esecuzioni limitate non
    generano confronti di versione né snapshot, perché non rappresentano il
    catalogo completo.
    """
    if (
        limite is not None
        and (
            not isinstance(limite, int)
            or isinstance(limite, bool)
            or limite <= 0
        )
    ):
        raise ValueError("limite deve essere un intero maggiore di zero.")

    # Questa funzione gestisce già sia il recupero/aggiornamento dei link sia
    # il download degli HTML. Richiamare separatamente get_food_links_Crea()
    # produrrebbe una seconda richiesta inutile alla pagina indice del sito.
    print(
        "1/4 - Preparazione link e validazione iniziale degli HTML "
        f"(modalita: {modalita_link})"
    )
    risultato_download = pagine_html_foods(
        restituisci_dettagli=True,
        modalita_link=modalita_link,
        limite=limite,
    )
    download_completo = risultato_download["download_completo"]

    # Il valore False segnala che almeno una pagina non e' stata scaricata.
    # Il controllo precede volutamente la lettura dei link e ogni scrittura
    # delle fasi successive, cosi' un'esecuzione che richiede completezza si
    # arresta senza generare anagrafiche o composizioni solo parziali.
    if not download_completo and not consenti_risultati_parziali:
        # Il riepilogo precedente non deve sopravvivere a un'esecuzione
        # interrotta, altrimenti potrebbe essere scambiato per il risultato
        # corrente. Registriamo quindi la fase raggiunta prima di propagare
        # l'errore al chiamante.
        riepilogo = _crea_riepilogo_download_interrotto(
            risultato_download
        )
        salva_json(riepilogo, PERCORSO_RIEPILOGO)
        descrizione_incompletezza = (
            "Cache HTML locale incompleta"
            if modalita_link == MODALITA_LINK_ESISTENTI
            else "Download HTML incompleto"
        )
        raise RuntimeError(
            f"{descrizione_incompletezza}: pipeline interrotta. "
            "Per proseguire in modalita best effort, chiamare "
            "esegui_pipeline(consenti_risultati_parziali=True, "
            f"modalita_link={modalita_link!r})."
        )

    # In modalita best effort la prosecuzione e' una scelta esplicita del
    # chiamante; il riepilogo finale manterra' download_html_completo=False.
    if not download_completo:
        print(
            "Disponibilita HTML incompleta: proseguo con i risultati disponibili "
            "perche consenti_risultati_parziali=True."
        )

    codici_da_link = _carica_codici_link()
    if limite is not None:
        codici_da_link = codici_da_link[:limite]

    # Il confronto usa sempre l'ultimo snapshot pubblicato, mai una directory
    # temporanea. In modalita offline non viene prodotto: il report corrente
    # continua così a rappresentare l'ultimo vero aggiornamento online.
    report_confronto = None
    motivo_confronto_non_eseguito = None
    errore_confronto_versione = None
    if limite is not None:
        motivo_confronto_non_eseguito = "esecuzione_limitata"
    elif (
        modalita_link == MODALITA_LINK_AGGIORNA
        and not risultato_download["cache_link_offline_usata"]
    ):
        try:
            report_confronto = genera_confronto_versione_precedente()
        except (OSError, ValueError) as errore:
            # Un vecchio snapshot danneggiato non deve impedire la creazione
            # della nuova versione. Si salva un report esplicito, che entrerà
            # nello snapshot al posto di un confronto apparentemente valido.
            errore_confronto_versione = str(errore)
            report_confronto = {
                "versione_report": 1,
                "generato_il": datetime.now().astimezone().isoformat(
                    timespec="microseconds"
                ),
                "confronto_completato": False,
                "snapshot_precedente_disponibile": None,
                "snapshot_precedente": None,
                "percorso_snapshot_precedente": None,
                "metodo_confronto_html": "sha256_byte_per_byte",
                "errore": errore_confronto_versione,
                "link": None,
                "html": None,
            }
            salva_json(report_confronto, VERSION_COMPARISON_FILE)
    else:
        motivo_confronto_non_eseguito = (
            "modalita_link_esistenti"
            if modalita_link == MODALITA_LINK_ESISTENTI
            else "catalogo_online_non_disponibile"
        )

    # L'importazione anagrafica valida la struttura della pagina e verifica che
    # il "Codice Alimento" dichiarato nell'HTML coincida con il nome del file.
    # Gli alimenti che non superano tali controlli non entrano nella lista.
    print(
        "2/4 - Estrazione anagrafica, codici LanguaL e selezione "
        "dei codici validi"
    )
    risultato_anagrafica = importazione_alimenti(
        codici_da_link,
        restituisci_dettagli=True,
    )
    alimenti_validi = risultato_anagrafica["alimenti"]
    langual_per_alimento = risultato_anagrafica["langual"]

    # Questa lista è il confine tra anagrafica e composizione: non vengono
    # ricavati nuovamente i codici dai file presenti su disco, perché la cache
    # potrebbe contenere pagine vecchie o non valide.
    codici_validi = [
        str(alimento["Codice Alimento"])
        for alimento in alimenti_validi
    ]

    # Ogni alimento valido compare nel JSON LanguaL anche quando non possiede
    # associazioni utilizzabili: in quel caso il valore e un dizionario vuoto.
    # I tre conteggi distinguono quindi la copertura degli alimenti dal numero
    # complessivo di descrittori estratti, che puo essere molto maggiore.
    alimenti_con_codici_langual = sum(
        bool(codici_langual)
        for codici_langual in langual_per_alimento.values()
    )
    alimenti_senza_codici_langual = (
        len(codici_validi) - alimenti_con_codici_langual
    )
    associazioni_langual = sum(
        len(codici_langual)
        for codici_langual in langual_per_alimento.values()
    )

    # I codici scartati vengono calcolati rispetto ai link dell'esecuzione, non
    # rispetto ai file presenti nella cache. In questo modo l'elenco comprende
    # sia gli HTML assenti sia quelli presenti ma non validi.
    insieme_codici_validi = set(codici_validi)
    codici_scartati_anagrafica = list(dict.fromkeys(
        str(codice)
        for codice in codici_da_link
        if str(codice) not in insieme_codici_validi
    ))

    # Gli HTML mancanti sono un sottoinsieme degli scarti anagrafici. Il tipo
    # strutturato consente di distinguerli senza interpretare il messaggio umano.
    codici_html_mancanti = [
        str(errore["valore_atteso"])
        for errore in risultato_anagrafica["errori"]
        if errore.get("tipo_errore") == "html_mancante"
    ]

    # Passare esplicitamente i codici validi assicura che le composizioni siano
    # estratte per lo stesso identico insieme approvato dalla fase anagrafica.
    # La funzione batch continua sugli errori del singolo alimento e li include
    # nel proprio risultato, evitando di interrompere l'intera importazione.
    print("3/4 - Estrazione composizione per i codici validi")
    risultato_composizione = importa_dati_alimenti(codici_validi)

    # Gli errori complessivi del batch hanno codice nullo e non rappresentano
    # un alimento fallito. Separarli evita che il conteggio degli alimenti venga
    # gonfiato da batch_parziale_non_pubblicato o da errori di pubblicazione.
    errori_composizione_alimenti = [
        errore
        for errore in risultato_composizione["errori"]
        if errore.get("codice_alimento") is not None
    ]
    errori_batch_composizione = [
        errore
        for errore in risultato_composizione["errori"]
        if errore.get("codice_alimento") is None
    ]
    codici_falliti_composizione = list(dict.fromkeys(
        str(errore["codice_alimento"])
        for errore in errori_composizione_alimenti
    ))

    # Il dettaglio dei dati estratti viene calcolato solo dopo che anagrafica,
    # LanguaL e composizioni correnti sono completi. I codici da leggere sono
    # già limitati dal report agli HTML nuovi o con SHA-256 differente.
    errore_confronto_dati_estratti = None
    if report_confronto and report_confronto.get("confronto_completato"):
        output_estratti_completi = (
            download_completo
            and len(codici_validi) == len(codici_da_link)
            and risultato_composizione["batch_pubblicato"]
        )
        if output_estratti_completi:
            try:
                report_confronto = approfondisci_confronto_dati_estratti(
                    report_confronto
                )
            except (OSError, ValueError) as errore:
                errore_confronto_dati_estratti = str(errore)
                report_confronto["confronto_dati_estratti"] = {
                    "completato": False,
                    "motivo": "errore_confronto_dati_estratti",
                    "errore": errore_confronto_dati_estratti,
                }
                salva_json(report_confronto, VERSION_COMPARISON_FILE)
        else:
            report_confronto["confronto_dati_estratti"] = {
                "completato": False,
                "motivo": "output_estratti_incompleti",
                "errore": None,
            }
            salva_json(report_confronto, VERSION_COMPARISON_FILE)

    confronto_dati_estratti = (
        report_confronto.get("confronto_dati_estratti")
        if report_confronto is not None
        else None
    )

    # Il riepilogo distingue gli scarti anagrafici dagli errori di composizione:
    # sono problemi di due fasi diverse e richiedono controlli differenti.
    # L'elenco dei codici validi rende inoltre verificabile quale insieme sia
    # stato realmente passato all'estrazione nutrizionale.
    riepilogo = {
        "stato_pipeline": "completata",
        "modalita_link": risultato_download["modalita_link"],
        "esecuzione_limitata": limite is not None,
        "limite_alimenti": limite,
        "percorso_links": str(risultato_download["percorso_links"]),
        "hash_lista_link": risultato_download["hash_lista_link"],
        "lista_link_aggiornata": risultato_download["lista_link_aggiornata"],
        "dati_sorgente_aggiornati": risultato_download[
            "dati_sorgente_aggiornati"
        ],
        "snapshot_creato": False,
        "id_snapshot": None,
        "percorso_snapshot": None,
        "motivo_snapshot_non_creato": None,
        "errore_snapshot": None,
        "confronto_versione_generato": report_confronto is not None,
        "confronto_versione_completato": bool(
            report_confronto
            and report_confronto.get("confronto_completato", True)
        ),
        "snapshot_precedente_confrontato": (
            report_confronto.get("snapshot_precedente")
            if report_confronto is not None
            else None
        ),
        "percorso_confronto_versione": (
            str(VERSION_COMPARISON_FILE)
            if report_confronto is not None
            else None
        ),
        "motivo_confronto_non_eseguito": motivo_confronto_non_eseguito,
        "errore_confronto_versione": errore_confronto_versione,
        "link_aggiunti": (
            len(report_confronto["link"]["aggiunti"])
            if report_confronto is not None and report_confronto["link"]
            else None
        ),
        "link_rimossi": (
            len(report_confronto["link"]["rimossi"])
            if report_confronto is not None and report_confronto["link"]
            else None
        ),
        "link_modificati": (
            len(report_confronto["link"]["modificati"])
            if report_confronto is not None and report_confronto["link"]
            else None
        ),
        "html_nuovi": (
            len(report_confronto["html"]["nuovi"])
            if report_confronto is not None and report_confronto["html"]
            else None
        ),
        "html_rimossi": (
            len(report_confronto["html"]["rimossi"])
            if report_confronto is not None and report_confronto["html"]
            else None
        ),
        "html_modificati": (
            len(report_confronto["html"]["modificati"])
            if report_confronto is not None and report_confronto["html"]
            else None
        ),
        "confronto_dati_estratti_completato": bool(
            confronto_dati_estratti
            and confronto_dati_estratti.get("completato")
        ),
        "alimenti_approfonditi": (
            len(confronto_dati_estratti["codici_analizzati"])
            if confronto_dati_estratti
            and confronto_dati_estratti.get("completato")
            else None
        ),
        "alimenti_con_dati_estratti_modificati": (
            len(
                confronto_dati_estratti[
                    "codici_con_dati_modificati"
                ]
            )
            if confronto_dati_estratti
            and confronto_dati_estratti.get("completato")
            else None
        ),
        "alimenti_senza_dati_estratti_modificati": (
            len(
                confronto_dati_estratti[
                    "codici_senza_dati_modificati"
                ]
            )
            if confronto_dati_estratti
            and confronto_dati_estratti.get("completato")
            else None
        ),
        "motivo_confronto_dati_estratti_non_completato": (
            None
            if confronto_dati_estratti
            and confronto_dati_estratti.get("completato")
            else (
                confronto_dati_estratti.get("motivo")
                if confronto_dati_estratti is not None
                else motivo_confronto_non_eseguito
                or "confronto_hash_html_non_completato"
            )
        ),
        "errore_confronto_dati_estratti": errore_confronto_dati_estratti,
        "download_html_completo": download_completo,
        "cache_link_offline_usata": risultato_download[
            "cache_link_offline_usata"
        ],
        "html_scaricati": risultato_download["html_scaricati"],
        "html_gia_presenti": risultato_download["html_gia_presenti"],
        "cache_html_non_validi": risultato_download[
            "cache_html_non_validi"
        ],
        "codici_download_falliti": risultato_download[
            "codici_download_falliti"
        ],
        "codici_link_non_validi": risultato_download[
            "codici_link_non_validi"
        ],
        "link_totali": len(codici_da_link),
        "anagrafiche_valide": len(codici_validi),
        "anagrafiche_non_valide": len(codici_da_link) - len(codici_validi),
        "alimenti_con_codici_langual": alimenti_con_codici_langual,
        "alimenti_senza_codici_langual": alimenti_senza_codici_langual,
        "associazioni_langual": associazioni_langual,
        "percorso_langual": str(risultato_anagrafica["percorso_langual"]),
        "composizioni_importate": len(
            risultato_composizione["codici_importati"]
        ),
        "errori_composizione": len(errori_composizione_alimenti),
        "codici_validi": codici_validi,
        "codici_html_mancanti": codici_html_mancanti,
        "codici_scartati_anagrafica": codici_scartati_anagrafica,
        "codici_falliti_composizione": codici_falliti_composizione,
        "batch_composizione_pubblicato": risultato_composizione[
            "batch_pubblicato"
        ],
        "errori_batch_composizione": errori_batch_composizione,
        "report_errori": {
            "codici_link_non_validi": (
                str(risultato_download["percorso_codici_invalidi"])
                if risultato_download["percorso_codici_invalidi"] is not None
                else None
            ),
            "download_html": str(risultato_download["percorso_errori"]),
            "anagrafica": str(risultato_anagrafica["percorso_errori"]),
            "composizione": str(
                risultato_composizione["percorso_errori"]
            ),
        },
    }
    # Il file viene sempre sovrascritto con l'esito dell'ultima esecuzione, così
    # un riepilogo precedente non può essere scambiato per quello corrente.
    # Uno snapshot rappresenta una nuova versione affidabile soltanto quando
    # la fonte online ha prodotto cambiamenti e tutte le fasi hanno completato
    # lo stesso catalogo. Le esecuzioni offline, parziali o senza novita non
    # duplicano inutilmente i dati correnti.
    if limite is not None:
        motivo_snapshot_non_creato = "esecuzione_limitata"
    elif risultato_download["modalita_link"] != MODALITA_LINK_AGGIORNA:
        motivo_snapshot_non_creato = "modalita_link_esistenti"
    elif risultato_download["cache_link_offline_usata"]:
        motivo_snapshot_non_creato = "catalogo_online_non_disponibile"
    elif not risultato_download["dati_sorgente_aggiornati"]:
        motivo_snapshot_non_creato = "nessun_dato_sorgente_aggiornato"
    elif not download_completo:
        motivo_snapshot_non_creato = "html_incompleti"
    elif len(codici_validi) != len(codici_da_link):
        motivo_snapshot_non_creato = "anagrafiche_incomplete"
    elif not risultato_composizione["batch_pubblicato"]:
        motivo_snapshot_non_creato = "composizioni_non_pubblicate"
    else:
        motivo_snapshot_non_creato = None

    if motivo_snapshot_non_creato is None:
        try:
            riepilogo.update(_crea_snapshot(riepilogo, codici_da_link))
        except (OSError, ValueError) as errore:
            # I dati correnti sono già stati prodotti: un problema di
            # archiviazione non deve nasconderne il riepilogo. L'helper elimina
            # la directory temporanea, mentre qui si conserva la diagnosi.
            riepilogo["motivo_snapshot_non_creato"] = (
                "errore_creazione_snapshot"
            )
            riepilogo["errore_snapshot"] = str(errore)
            print(f"Snapshot non creato: {errore}")
    else:
        riepilogo["motivo_snapshot_non_creato"] = (
            motivo_snapshot_non_creato
        )

    salva_json(riepilogo, PERCORSO_RIEPILOGO)

    print("4/4 - Riepilogo complessivo")
    print(json.dumps(riepilogo, ensure_ascii=False, indent=2))
    print(f"Riepilogo salvato in: {PERCORSO_RIEPILOGO}")
    return riepilogo


