# Importazione dei corpi nutrizionali facoltativi

## Obiettivo e stato

Lo script `database/seeds/import_corpi_crea.py` realizza lo step 4: prepara i
corpi nutrizionali necessari alle successive misurazioni. Il caricamento
effettivo dei 2.607 corpi è stato eseguito nello step 7, come descritto in
[Caricamento applicativo](12_caricamento_applicativo.md).

Nello step 6 sono stati aggiunti riconciliazione dei piani, verifica dei dati
persistiti prima del commit e report atomici. Il dettaglio è descritto in
[Controlli e report](11_controlli_e_report.md).

`Corponutriente` è già stato creato dall'importazione dell'anagrafica: questo
script ne controlla la presenza e la coerenza, senza crearlo o modificarlo.
Non vengono importati valori nutrizionali o classificazioni LanguaL.

## Tabelle interessate

| Classe CREA | Tabella | Corpi importati per i 900 alimenti attuali |
|---|---|---:|
| `corpominerali` | `corpominerale` | 765 |
| `corpovitamine` | `corpovitamine` | 809 |
| `corpoaminoacidi` | `corpoaminoacidi` | 207 |
| `corpograssi` | `corpograssi` | 281 |
| `corpozuccheri` | `corpozuccheri` | 50 |
| `corpoaltri` | `corpoaltri` | 495 |
| Totale | | 2.607 |

Un corpo viene creato solo quando la composizione dell'alimento contiene
almeno una riga della relativa classe. Più righe della stessa classe,
comprese eventuali copie identiche, richiedono un solo corpo per alimento.
I conteggi sono un riferimento del dataset attuale, non limiti imposti alle
versioni future.

## Riutilizzo degli importatori esistenti

- `leggi_anagrafica()` legge e valida `foods.csv`, conserva i codici come
  stringhe e interpreta la porzione dichiarata nell'anagrafica.
- `estrazione_dati_alimento()` rilegge la composizione dagli HTML locali
  usando la stessa estrazione validata dell'importatore dei cataloghi, senza
  riscrivere i CSV della pipeline.
- `SessionLocal` e i percorsi centralizzati mantengono la stessa impostazione
  degli altri script in `database/seeds`; i report usano il salvataggio
  atomico condiviso introdotto nello step 6.

Lo script richiede quindi anagrafica e HTML già disponibili localmente e
l'anagrafica già importata nel database. Non effettua download.

## Validazione delle porzioni

Ogni corpo contiene il riferimento `100 g` e quantità/unità della porzione
standard dichiarata dalla fonte. Prima di pianificare scritture vengono
verificati:

- codice alimento e classe di ogni riga della composizione;
- presenza delle colonne necessarie e composizione non vuota;
- quantità positiva e finita, unità compatibile con il campo di 10 caratteri;
- coerenza della porzione tra tutte le righe e con l'anagrafica sorgente;
- esistenza dell'alimento e del relativo `Corponutriente` nel database;
- coerenza del riferimento e della porzione del `Corponutriente` già caricato.

Quantità e unità entrambe mancanti rimangono `NULL` e generano un avviso per
alimento. Una coppia incompleta o una discordanza blocca l'importazione.
Un `Corponutriente` non coerente richiede la verifica e l'eventuale
riesecuzione dell'importatore dell'anagrafica.

## Transazione e riesecuzione

Tutti i riferimenti nel database vengono verificati prima di applicare il
piano. Le modifiche appartengono a una sola transazione: un errore provoca
rollback completo. La chiave `codice_alimento`, univoca in ciascun corpo,
permette di riconoscere i record esistenti.

Alla riesecuzione vengono aggiornati i soli metadati dei corpi presenti nella
sorgente che differiscono dai dati attuali. I corpi già coerenti restano
invariati. I corpi preesistenti di classi assenti dalla nuova sorgente non
vengono cancellati automaticamente.

## Comandi operativi

Simulazione completa, con lettura e validazione dei riferimenti nel database:

```powershell
python -m database.seeds.import_corpi_crea --dry-run
```

Simulazione dei primi dieci alimenti nell'ordine di `foods.csv`:

```powershell
python -m database.seeds.import_corpi_crea --dry-run --limite 10
```

Caricamento effettivo, eseguito nello step 7:

```powershell
python -m database.seeds.import_corpi_crea
```

Il limite deve essere maggiore di zero. La simulazione non aggiunge oggetti
alla sessione, non modifica record e non esegue commit; la transazione di
lettura viene chiusa con rollback.

## Report

Il report è scritto anche in caso di errore, prima di propagare l'eccezione:

```text
data/raw/crea/summary/database_corpi_import.json
```

Contiene stato, modalità, limite, alimenti analizzati e trovati,
`corponutriente_verificati`, avvisi ed errori, esito di commit/rollback e
conteggi per tabella:

- `corpi_previsti`: corpi richiesti dalla composizione selezionata;
- `corpi_da_creare` e `corpi_da_aggiornare`: operazioni pianificate;
- `corpi_invariati`: corpi presenti e già coerenti;
- `corpi_creati` e `corpi_aggiornati`: operazioni confermate dal commit.

In simulazione o dopo rollback i conteggi delle operazioni confermate sono
zero. Ogni esecuzione sostituisce il report precedente, come negli altri
importatori.

## Verifiche automatiche

I 33 casi in `tests/database/seeds/test_import_corpi_crea.py` verificano su
SQLite isolato creazione selettiva, metadati, idempotenza, aggiornamenti,
simulazione senza istruzioni di scrittura, rollback dopo insert già eseguiti,
riferimenti mancanti o discordanti, porzioni assenti o non valide, limite e
composizioni incomplete e messaggi CLI. I test non si collegano al PostgreSQL
applicativo.

Comprendono anche controlli con trigger, errori di salvataggio del report,
porzioni numeriche non finite e record preesistenti fuori sorgente.

```powershell
python -m pytest tests/database/seeds/test_import_corpi_crea.py -q
```

## Simulazione sul dataset reale

Il 27 ottobre 2026 è stata eseguita una simulazione completa, usando una
connessione PostgreSQL in sola lettura:

- 900 alimenti analizzati e trovati nel database;
- 900 `Corponutriente` verificati;
- 2.607 corpi da creare, con la ripartizione indicata nella tabella iniziale;
- nessun corpo da aggiornare e nessun errore;
- un avviso per la porzione non dichiarata dell'alimento `009110`;
- zero operazioni confermate e nessun commit.

Il confronto dei contenuti delle 23 tabelle applicative e della revisione
Alembic, prima e dopo il dry-run, ha confermato che il database è rimasto
invariato. Il report è stato salvato nel percorso indicato sopra. Il
caricamento applicativo successivo è documentato nello step 7.
