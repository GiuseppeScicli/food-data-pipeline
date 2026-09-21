# Struttura dei dati

I percorsi sono definiti in `data_extraction/project_path.py`.

## Albero corrente

```text
data/
├── raw/
│   └── crea/
│       ├── links/
│       │   └── food_links.json
│       ├── html_foods/
│       │   └── <codice>.html
│       ├── food_data/
│       │   ├── foods.csv
│       │   └── food_langual.json
│       ├── composition/
│       │   └── data/
│       │       └── alimento_<codice>.csv
│       ├── errors/
│       │   ├── food_links_codici_invalidi.json
│       │   ├── download_errors_html.json
│       │   ├── food_import_errors.csv
│       │   └── composition_errors.json
│       ├── summary/
│       │   └── import_summary.json
│       └── version_comparison.json
└── snapshots/
    └── crea/
        └── <id_snapshot>/
            ├── manifest_snapshot.json
            └── ... copia relativa dei dati CREA ...
```

La pipeline crea automaticamente le directory padre quando salva i file. Un
file prodotto con la precedente configurazione dei percorsi non viene spostato
automaticamente: deve essere migrato o rigenerato.

## Catalogo dei link

`links/food_links.json` è una lista JSON ordinata di URL. Il codice alimento è
l'ultimo segmento di ogni URL. Sono vietati link vuoti, codici duplicati e
strutture JSON diverse da una lista.

L'ordine partecipa all'hash del catalogo e determina quali alimenti vengono
scelti da `--limite`.

## Cache HTML

Ogni file usa il codice come nome, per esempio `000020.html`. Il file è valido
solo se:

- contiene una tabella anagrafica `table.tablesorter` non identificata come
  tabella principale di composizione;
- contiene la riga `Codice Alimento` con valore uguale al nome del file;
- contiene la tabella nutrizionale `table.tblmain`.

## Anagrafiche

`food_data/foods.csv` contiene una riga per alimento e conserva il codice come
testo. Le colonne dipendono dai campi presenti nella tabella anagrafica CREA.

`food_data/food_langual.json` usa il codice alimento come chiave esterna e una
mappa `descrizione: codice LanguaL` come valore.

## Composizioni

Ogni alimento produce `composition/data/alimento_<codice>.csv`. Le colonne
normalizzate includono:

- codice alimento;
- descrizione e unità del nutriente;
- valore per 100 g, minimo, massimo e valore per porzione;
- quantità e unità della porzione;
- origine, metodiche, referenze e tipo nutriente.

La directory `data` viene sostituita come singolo batch atomico.

## Report degli errori

La directory `errors` è condivisa da tutte le fasi:

- `food_links_codici_invalidi.json`: percorsi dell'indice non riconosciuti come
  alimenti;
- `download_errors_html.json`: errori HTTP, cache mancanti o HTML non validi;
- `food_import_errors.csv`: anomalie dell'anagrafica e di LanguaL. Nonostante
  l'estensione storica `.csv`, il codice attuale lo serializza tramite
  `salva_json`, quindi il contenuto è JSON;
- `composition_errors.json`: errori puntuali e stato complessivo del batch.

I report vengono riscritti anche quando sono vuoti, evitando che un errore di
una vecchia esecuzione venga interpretato come corrente.

## Riepilogo

`summary/import_summary.json` descrive l'ultima esecuzione. Contiene stato,
modalità, conteggi, codici scartati, report associati, confronto, snapshot e
motivi per cui determinate operazioni non sono state eseguite.

## Snapshot

Gli snapshot replicano i percorsi relativi a `data/raw/crea` e aggiungono
`manifest_snapshot.json`. Una directory temporanea con nome iniziante per punto
non è considerata uno snapshot pubblicato.

Gli snapshot sono immutabili dal punto di vista della pipeline: una nuova
versione viene creata in una nuova directory identificata da data e ora.

