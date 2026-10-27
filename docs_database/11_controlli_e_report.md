# Controlli e report degli importatori

## Ambito dello step 6

Lo step 6 rafforza `import_corpi_crea.py` e `import_valori_crea.py` prima del
caricamento applicativo. Il modulo condiviso
`database/seeds/report_importazione.py` gestisce metadati, riconciliazione dei
piani e pubblicazione atomica dei report. I due importatori iniziali
dell'anagrafica e dei cataloghi conservano il loro comportamento.

## Controlli prima delle scritture

Entrambi gli importatori verificano sorgente, riferimenti e porzioni prima di
modificare gli oggetti. Per ogni tabella il piano deve soddisfare:

```text
previsti = da_creare + da_aggiornare + invariati
```

L'importatore dei valori riconcilia anche:

```text
righe_sorgente = misurazioni_uniche + copie_identiche_accorpate
```

La somma di numeri, tracce, risultati qualitativi e celle vuote di ogni campo
deve coincidere con le righe sorgente. Questi controlli sono eseguiti dopo una
validazione sorgente senza errori: un batch con righe non valide viene già
bloccato e descritto nel report.

Il `Corponutriente` obbligatorio viene verificato per tutti gli alimenti
selezionati, anche senza righe della classe macro. Una quantità numerica
`NaN` non viene interpretata come una cella vuota; la porzione mancante usa
soltanto le rappresentazioni di assenza previste dal parser.

## Controlli dopo le scritture, prima del commit

Nel caricamento effettivo viene eseguito un `flush` dentro la transazione.
Gli importatori rileggono poi le colonne dal database e le confrontano con il
piano, includendo i record che risultavano invariati. La lettura non riusa i
valori degli oggetti ORM già in memoria: rileva quindi anche alterazioni
operate dal database, per esempio tramite un trigger.

Per i corpi vengono confrontati alimento, riferimento e porzione. Per i
valori vengono confrontati corpo, elemento, tecnica e tutti gli otto campi
di contenuto: risultati numerici e testuali, limiti, risultati per porzione,
origine e referenze.

Una differenza blocca il commit e provoca rollback completo. Il report
registra tabella, chiave, contenuto atteso e contenuto trovato. I record
preesistenti relativi agli alimenti selezionati ma assenti dalla nuova
sorgente sono conteggiati come `fuori_sorgente` e conservati.

In dry-run non vengono effettuati scritture, flush o commit: la verifica della
persistenza è marcata `non_eseguito`, con motivo `simulazione`. Restano attivi
tutti i controlli di sorgente, riferimenti e piano.

## Struttura dei report

I percorsi restano:

```text
data/raw/crea/summary/database_corpi_import.json
data/raw/crea/summary/database_valori_import.json
```

Oltre ai conteggi precedenti, ciascun nuovo report contiene:

| Campo | Significato |
|---|---|
| `versione_report` | Versione della struttura, attualmente `1` |
| `id_esecuzione` | UUID della singola esecuzione |
| `importatore` | `corpi_crea` oppure `valori_crea` |
| `modalita` | `simulazione` oppure `importazione` |
| `esecuzione_limitata` | Indica l'uso di `--limite` |
| `inizio_utc`, `fine_utc`, `durata_secondi` | Tempi dell'esecuzione |
| `fase` | Ultima fase raggiunta; `completato` in caso di successo |
| `controlli` | Esiti dei controlli e differenze riscontrate |
| `numero_avvisi`, `avvisi_per_tipo` | Conteggio e classificazione degli avvisi |
| `numero_errori` | Numero delle anomalie bloccanti riportate |
| `esito_transazione` | `non_avviata`, `sola_lettura`, `commit` o `rollback` |

Gli indicatori `commit_eseguito` e `rollback_eseguito` restano disponibili.
`sola_lettura` indica un dry-run completato, con la transazione di lettura
chiusa tramite rollback. I conteggi `creati` e `aggiornati` sono zero senza
un commit confermato.

Le fasi distinguono validazione sorgente, verifica database, verifica piano,
scrittura, verifica della persistenza e commit. In caso di errore resta
indicata la fase in cui l'esecuzione si è interrotta. Gli errori dei corpi
includono alimento, file, riga e valori sorgente quando disponibili. I report
dei valori mantengono i conteggi inizializzati anche prima dell'estrazione.

## Pubblicazione atomica e errori del report

Il JSON viene scritto integralmente in un temporaneo nella stessa directory
e poi pubblicato con sostituzione atomica. Non sono ammessi valori JSON non
standard come `NaN`. Il temporaneo viene ripulito al termine.

Se la pubblicazione fallisce, il precedente report non viene sostituito da
un JSON parziale. L'errore indica che il precedente report non appartiene
alla nuova esecuzione.

Un errore del report dopo un commit non viene dichiarato come rollback:
viene sollevato `ErroreScritturaReport`, con l'esito della transazione nel
messaggio e il riepilogo nell'attributo `riepilogo`. Se è già fallita
l'importazione, l'errore originale viene propagato con una nota sul report
non salvato, senza essere mascherato.

## Verifiche automatiche

Sono stati superati 100 test: 33 per i corpi, 60 per i valori e sette per i
report. Oltre ai casi precedenti, sono stati verificati:

- alterazioni dei corpi e dei valori tramite trigger, rilevate prima del commit;
- rollback di aggiornamenti già inviati quando il commit fallisce;
- report non scrivibile dopo un commit riuscito;
- conservazione dell'errore originale quando fallisce anche il report;
- conservazione del precedente report e rimozione dei temporanei;
- obbligatorietà del corpo nutriente anche senza righe macro;
- conservazione e segnalazione dei record fuori sorgente;
- tracciamento della fase, dell'esito della transazione e degli avvisi.

```powershell
python -m pytest tests/database/seeds -q
```

## Verifica completa su PostgreSQL

Il 27 ottobre 2026 è stato creato uno schema PostgreSQL isolato con tabelle
e sequenze proprie, copiando anagrafica e cataloghi applicativi. Sono stati
usati i 900 CSV di composizione validati dalla pipeline; il parser HTML era
già stato verificato sull'intero dataset negli step precedenti.

Per entrambi gli importatori sono stati eseguiti dry-run, importazione e
riesecuzione, verificando riconciliazione dei piani e contenuto persistito:

- 2.607 corpi facoltativi previsti e verificati;
- 28.818 righe sorgente, 11 copie identiche accorpate e 28.807 misurazioni;
- tutti i 123 elementi e le 38 tecniche risolti;
- nessuna creazione o modifica alla riesecuzione;
- 21 avvisi dei valori: sette risultati fuori limite, una porzione assente e
  13 risultati per porzione senza metadati;
- nessun errore e tutti i controlli di persistenza superati.

Le sessioni di prova erano vincolate a una transazione esterna: il commit dei
singoli importatori rilasciava un savepoint. Al termine il rollback esterno
ha rimosso l'intero schema di verifica. Il confronto prima/dopo ha confermato
che contenuti delle tabelle pubbliche, revisione Alembic e sequenze applicative
sono rimasti invariati.

Il report completo distingue esplicitamente questo contesto di prova:

```text
data/raw/crea/summary/database_step6_verifica_controlli.json
```

Il successivo [caricamento applicativo dello step 7](12_caricamento_applicativo.md)
è stato completato: simulazione e importazione dei corpi, poi dei valori,
seguite dalle riesecuzioni che ne hanno confermato l'idempotenza.
