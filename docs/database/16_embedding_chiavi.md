# Embedding delle chiavi

## Esito

Tabella `embedding_chiave` definita dalla migrazione `f6a2c8d4e1b5`, con il
modello `EmbeddingChiave`, l'importatore `database/seeds/import_embedding_chiavi.py`
e il controllo `database/checks/verifica_embedding_chiavi.py`.

Stato di `nutrizione_db` dopo la migrazione e l'importazione del 24 novembre 2026:

| Voce | Valore |
|---|---:|
| Righe di `embedding_chiave` (modello `qwen3-embedding:4b`) | 464 |
| Dimensione dei vettori | 2560 |
| Chiavi con descrizione senza embedding | 0 |
| Chiavi senza descrizione, e quindi senza embedding (`Dolce verde`) | 1 |
| Spazio occupato dalla tabella | circa 5,8 MB |

La simulazione e l'importazione hanno creato 464 righe; la riesecuzione ha
restituito 464 righe invariate. Il controllo `verifica_embedding_chiavi` è stato
superato e i vettori letti dal database sono identici, valore per valore, a
quelli del parquet. Digest del modello:
`df5bd2e3c74cd8d069d21dc038f1b359fcdc9458fce1c99bd43c9eb1518ff907`.

## Significato dei dati

Ogni riga è il vettore che un modello di embedding ha calcolato sul testo
`Alimento: {nome}. Sapore: {descrizione}` di una chiave. Serve a misurare la
somiglianza di sapore tra chiavi; gli alimenti ereditano il vettore della loro
chiave tramite `chiave_alimento`. Generazione, modello e scelte sono descritti in
[Embedding delle chiavi](../analisi_semantica/embedding/README.md).

**Dopo l'importazione la fonte principale è il database.** Il parquet
`data/analysis/semantica/embedding_chiavi.parquet` resta l'output della
generazione, da cui si reimporta.

## Struttura

| Colonna | Tipo | Significato |
| --- | --- | --- |
| `id_chiave` | `INTEGER`, FK `chiave.id` `ON DELETE CASCADE` | chiave a cui appartiene il vettore |
| `modello` | `VARCHAR` | modello Ollama (es. `qwen3-embedding:4b`) |
| `digest_modello` | `VARCHAR` | versione installata del modello |
| `dimensione` | `INTEGER` | numero di valori del vettore |
| `testo_embedding` | `VARCHAR` | testo esatto inviato al modello |
| `impronta` | `VARCHAR(64)` | SHA-256 di testo, modello e digest |
| `embedding` | `REAL[]` | vettore float32 a norma 1 |
| `creato_il` | `TIMESTAMP WITH TIME ZONE` | data della generazione |

Chiave primaria `(id_chiave, modello)`: più modelli possono affiancarsi per la
stessa chiave. Vincoli CHECK: `dimensione > 0`; modello, digest e testo non
vuoti; impronta di 64 caratteri; sull'array, solo PostgreSQL, una dimensione,
lunghezza uguale a `dimensione` e nessun `NULL`.

La cancellazione a cascata è voluta: l'importazione delle chiavi elimina le
chiavi non più usate e i loro embedding, dati derivati, se ne vanno con loro.

L'estensione pgvector non è installata: le similarità si calcolano in Python.
Con pgvector la colonna potrebbe diventare `vector(2560)` per ricerche in SQL.

## Importazione

```bash
python -m database.seeds.import_embedding_chiavi --dry-run
python -m database.seeds.import_embedding_chiavi
```

Opzioni `--parquet` e `--metadati` (default nei file di
`data/analysis/semantica/`). Il report è in
`data/analysis/semantica/report/embedding_chiavi_import.json`.

Regole bloccanti, nessuna scrittura se una è violata:

- metadati con modello, digest, dimensione e lo stesso template del codice;
- ogni chiave del parquet compare una volta ed esiste nel database con lo stesso
  nome e una descrizione;
- il testo ricostruito da nome e descrizione **attuali** coincide con
  `testo_embedding` e l'impronta ricalcolata con `impronta`: se una descrizione è
  cambiata dopo la generazione, l'importazione si ferma e l'embedding va rigenerato;
- ogni vettore ha la dimensione dichiarata, valori finiti e norma 1.

Le chiavi con descrizione assenti dal parquet sono un avviso. Le righe dello
stesso modello per chiavi non più nel parquet vengono eliminate; quelle di altri
modelli non vengono toccate. Tutto in una transazione: prima del commit la
tabella viene riletta e confrontata con il parquet. Una seconda esecuzione
identica restituisce tutto invariato.

## Controllo

```bash
python -m database.checks.verifica_embedding_chiavi
python -m database.checks.verifica_embedding_chiavi --modello qwen3-embedding:4b
```

In sola lettura, per ogni modello segnala: chiavi con descrizione senza
embedding, embedding non allineati a nome e descrizione attuali, impronte
alterate, lunghezze diverse da `dimensione`, valori non finiti, norme diverse da
1, dimensioni o digest diversi tra le righe. Le chiavi senza descrizione sono
un'informazione. Esce con codice 1 se trova problemi o se la tabella è vuota.

## Aggiornamento dopo una modifica delle chiavi

1. Importare le chiavi (`database/seeds/import_chiavi_alimenti.py`).
2. Rigenerare gli embedding: `python -m analisi.semantica.embedding.embedding`
   (ricalcola solo le chiavi con testo cambiato).
3. Importare gli embedding e lanciare il controllo.

Fra il passo 1 e il passo 3 il controllo segnala gli embedding non allineati.

## Test

```bash
python -m pytest tests/database/test_modello_embedding_chiave.py tests/database/seeds/test_import_embedding_chiavi.py tests/database/checks/test_verifica_embedding_chiavi.py -q
```

Su SQLite in memoria: vincoli generici, chiave esterna con cascata, più modelli
per chiave, migrazione conforme al modello con upgrade e downgrade, DDL
PostgreSQL compilato (`REAL[]` e vincolo sull'array), importazione,
idempotenza, aggiornamento, eliminazione, simulazione, rifiuti e controllo.
Non provati da pytest, per l'assenza di `TEST_DATABASE_URL`: il tipo `REAL[]`
e il vincolo sull'array eseguiti su PostgreSQL. Il SQL della migrazione è stato
generato in modalità offline (`alembic upgrade e5f1b9c3a7d2:f6a2c8d4e1b5 --sql`);
dopo l'applicazione a `nutrizione_db` il vincolo `ck_embedding_chiave_vettore`
è presente e lo schema non differisce dal modello.
