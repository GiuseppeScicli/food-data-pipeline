# Architettura e moduli

## Vista generale

```mermaid
flowchart LR
    CLI[main.py] --> PIPE[pipeline.py]
    PIPE --> HTML[import_html_alimenti.py]
    PIPE --> ANA[import_anagrafica_alimenti.py]
    PIPE --> COMP[import_composizione_alimenti.py]
    PIPE --> VER[version_comparison.py]
    HTML --> PATH[project_path.py]
    ANA --> PATH
    COMP --> PATH
    VER --> PATH
    PIPE --> PATH
    HTML --> UTIL[utils.py]
    ANA --> UTIL
    COMP --> UTIL
    VER --> UTIL
    PIPE --> UTIL
```

## `data_extraction/main.py`

È l'entry point dell'applicazione. Si occupa esclusivamente di:

- definire e validare gli argomenti della riga di comando;
- supportare sia l'avvio come modulo sia l'avvio diretto come script;
- passare le opzioni a `esegui_pipeline`.

Non contiene regole di estrazione o trasformazione.

## `data_extraction/project_path.py`

Centralizza tutti i percorsi persistenti. Gli altri moduli importano queste
costanti invece di ricostruire manualmente directory e nomi dei file.

Le radici principali sono:

- `PROJECT_ROOT`: root del repository;
- `DATA_DIR`: directory generale dei dati;
- `RAW_DATA_DIR`: dati CREA correnti;
- `SNAPSHOTS_DIR`: versioni complete archiviate.

## `import_html_alimenti.py`

Gestisce catalogo e cache HTML.

- `_carica_link_locali_rigidi`: valida il catalogo locale senza rete.
- `_calcola_hash_lista_link`: calcola un hash stabile che include l'ordine.
- `get_food_links_Crea`: legge la pagina indice, filtra i link alimento e
  segnala i percorsi con codice non valido.
- `food_links_json_aggiornato`: confronta catalogo locale e catalogo online.
- `_valida_html_alimento`: controlla anagrafica, codice e composizione.
- `pagine_html_foods`: orchestra aggiornamento dei link, cache, download,
  validazione e report degli errori.

Le modalità disponibili sono `aggiorna` ed `esistenti`. Il parametro `limite`
riduce il numero di link elaborati dopo il caricamento del catalogo.

## `import_anagrafica_alimenti.py`

Estrae informazioni descrittive e codici LanguaL dagli HTML validati.

- `_estrai_codici_langual`: legge le associazioni descrizione/codice, conserva
  quelle valide e registra anomalie non bloccanti.
- `importazione_alimenti`: seleziona gli HTML richiesti, valida la tabella,
  verifica la corrispondenza tra nome file e codice dichiarato e produce
  `foods.csv`, `food_langual.json` e il report degli errori.

Un alimento con anagrafica non valida non viene passato alla composizione.

## `import_composizione_alimenti.py`

Estrae e pubblica i dati nutrizionali.

- `_estrai_metadati_porzione`: interpreta quantità e unità della porzione.
- `estrazione_dati_alimento`: valida intestazioni, righe, classi nutrizionali e
  crea un `DataFrame` senza scrivere su disco.
- `salva_dati_alimento`: salva un singolo CSV.
- `importa_dati_alimento`: combina estrazione e persistenza.
- `salva_errori_importazione`: salva il riepilogo JSON degli errori.
- `_pubblica_batch_atomico`: sostituisce la directory ufficiale mantenendo la
  versione precedente in caso di errore.
- `importa_dati_alimenti`: elabora il batch, mostra l'avanzamento e pubblica
  solo se tutti gli alimenti sono validi.

## `version_comparison.py`

Confronta i dati correnti con l'ultimo snapshot pubblicato.

Il primo livello confronta:

- link aggiunti, rimossi o modificati;
- HTML nuovi, rimossi o modificati tramite SHA-256 byte per byte.

Il secondo livello, eseguito solo per HTML nuovi o modificati, confronta:

- campi dell'anagrafica;
- associazioni LanguaL;
- nutrienti identificati da descrizione, unità e tipo nutriente.

## `extraction_procedure/pipeline.py`

È l'orchestratore. Stabilisce l'ordine delle fasi, interrompe le esecuzioni non
complete quando richiesto, costruisce il riepilogo, avvia il confronto e crea
gli snapshot. Non contiene parser HTML o trasformazioni nutrizionali.

## `utils/utils.py`

Contiene operazioni condivise e indipendenti dalla singola fase:

- normalizzazione degli spazi;
- scrittura JSON UTF-8;
- estrazione del codice da un link;
- caricamento e indicizzazione del catalogo;
- ricostruzione di percorsi relativi dentro uno snapshot.

