# Importazione dei valori nutrizionali CREA

## Obiettivo e prerequisiti

Lo script `database/seeds/import_valori_crea.py` realizza lo step 5 e importa
le misurazioni nelle sette tabelle `valore_*`. Riutilizza `leggi_anagrafica()`,
`estrazione_dati_alimento()`, la mappatura dei cataloghi, la validazione delle
porzioni e le utilità dei precedenti importatori.

Legge anagrafica e HTML locali senza effettuare download o riscrivere i CSV.
L'esecuzione richiede:

- schema aggiornato alla revisione `9c4a2f0d7e61`;
- anagrafica, sette cataloghi e tecniche già caricati;
- `Corponutriente` presente per ogni alimento;
- corpi facoltativi richiesti dalla composizione già creati tramite
  `import_corpi_crea.py`.

Anche il dry-run verifica questi riferimenti e li segnala come errori se
mancano. L'importatore dei valori non crea alimenti, elementi, tecniche o
corpi. Il caricamento delle 28.807 misurazioni nel database applicativo è
stato eseguito nello step 7, come descritto in
[Caricamento applicativo](12_caricamento_applicativo.md).
Nello step 6 sono stati rafforzati [controlli e report](11_controlli_e_report.md),
con riconciliazione dei piani, verifica della persistenza e report atomici.

## Tabelle e conteggi attesi

| Classe CREA | Tabella | Misurazioni uniche nel dataset attuale |
|---|---|---:|
| `corponutriente` | `valore_macronutriente` | 9.963 |
| `corpominerali` | `valore_minerale` | 4.733 |
| `corpovitamine` | `valore_vitamina` | 3.744 |
| `corpoaminoacidi` | `valore_aminoacido` | 3.964 |
| `corpograssi` | `valore_grasso` | 5.636 |
| `corpozuccheri` | `valore_zucchero` | 219 |
| `corpoaltri` | `valore_altro` | 548 |
| Totale | | 28.807 |

I conteggi derivano dalle 28.818 righe dei 900 alimenti, dopo l'accorpamento
di 11 copie identiche. Non sono limiti imposti alle versioni future.

## Risultati e metadati

Le [regole di conversione](08_regole_importazione_valori.md) sono applicate
separatamente al risultato per 100 g e a quello per porzione:

- i numeri finiti, compreso lo zero, usano i campi numerici;
- `tr` usa il corrispondente campo testuale;
- i nomi nella riga `Aminoacido limitante` usano i campi testuali, senza
  richiedere un catalogo diverso per ogni nome;
- una cella vuota corrisponde a entrambi i campi della coppia impostati a
  `NULL`;
- testi non previsti nelle righe quantitative, numeri non finiti o non
  rappresentabili come `Float` bloccano l'importazione.

I limiti sono nullable e possono essere presenti singolarmente. `min > max`
è un errore; un risultato fuori da uno dei limiti disponibili viene
conservato con avviso. Il risultato per porzione è quello fornito dalla
fonte, senza ricalcoli. Origine e referenze vengono conservate normalizzando
soltanto gli spazi.

Le righe prive di entrambi i risultati vengono comunque conservate, insieme
agli eventuali limiti e metadati. Un risultato per porzione senza quantità e
unità dichiarate viene conservato con un avviso, senza attribuirgli una
porzione dedotta.

## Duplicati, aggiornamenti e atomicità

La chiave di una misurazione è corpo + elemento + tecnica. Nello stesso
batch, copie equivalenti dopo la normalizzazione di tutti i contenuti vengono
accorpate. Contenuti discordanti con la stessa chiave producono un errore
con entrambe le posizioni e i valori sorgente nel report.

Tra esecuzioni successive i record vengono creati, aggiornati o riconosciuti
come invariati. Una variazione da numero a testo, o viceversa, azzera il campo
alternativo; una cella divenuta vuota aggiorna a `NULL` i campi precedenti.
Misurazioni assenti dal nuovo batch non vengono cancellate automaticamente.
Tecniche diverse conservano misurazioni distinte dello stesso elemento.

Conversioni, duplicati, riferimenti, unità e metadati dei corpi vengono
controllati prima di applicare il piano. Le scritture appartengono a una
sola transazione, con rollback completo in caso di errore. Il dry-run esegue
gli stessi controlli senza modificare oggetti o eseguire commit.

## Comandi

Dopo l'importazione dei corpi, simulazione completa:

```powershell
python -m database.seeds.import_valori_crea --dry-run
```

Simulazione dei primi dieci alimenti nell'ordine dell'anagrafica:

```powershell
python -m database.seeds.import_valori_crea --dry-run --limite 10
```

Caricamento effettivo, eseguito nello step 7:

```powershell
python -m database.seeds.import_valori_crea
```

Il limite deve essere maggiore di zero. Il riepilogo CLI distingue operazioni
previste in simulazione da quelle confermate dopo il commit.

## Report

Ogni esecuzione, compresa una terminata con errore, salva:

```text
data/raw/crea/summary/database_valori_import.json
```

Il report include:

- alimenti analizzati e trovati, corpi verificati, elementi e tecniche risolti;
- righe sorgente, misurazioni uniche e righe prive di risultati;
- risultati numerici, tracce, risultati qualitativi e celle vuote per campo,
  conteggiati prima dell'accorpamento delle copie identiche;
- dettagli dei duplicati identici e dei conflitti;
- valori previsti, da creare, da aggiornare, invariati e confermati, per tabella;
- avvisi, errori e stato di commit/rollback.

I dettagli delle anomalie identificano alimento, classe, elemento, tecnica,
HTML sorgente, CSV corrispondente, riga e contenuti sorgente. La riga CSV
include l'intestazione ed è riferita all'ordine di esportazione della
composizione riletta dall'HTML corrente. Le righe testuali ammesse non sono
classificate come scarti.

## Verifiche automatiche

I 60 test in `tests/database/seeds/test_import_valori_crea.py` usano un database
SQLite isolato e verificano conversione e persistenza delle sette classi,
campi vuoti, risultati qualitativi, metadati, duplicati, aggiornamenti,
idempotenza, dry-run senza scritture, riferimenti non validi e rollback dopo
insert già eseguiti. Comprendono limiti singoli, risultati per porzione senza
metadati, composizioni incomplete, limite e CLI.

```powershell
python -m pytest tests/database/seeds/test_import_valori_crea.py -q
```

Sono stati eseguiti anche i test dei corpi e dei report: 100 test superati
complessivamente in `tests/database/seeds` dopo lo step 6.

## Verifica completa sui dati reali

Il 27 ottobre 2026 sono stati letti anagrafica e cataloghi dal PostgreSQL
applicativo tramite una connessione in sola lettura. Su una copia SQLite in
memoria sono stati creati i 2.607 corpi facoltativi e verificati dry-run,
importazione e riesecuzione dei valori. I 900 HTML sono stati estratti una
sola volta con il parser reale e riutilizzati nelle tre verifiche.

Risultati:

- 28.818 righe sorgente e 28.807 misurazioni uniche;
- 11 copie identiche accorpate e nessun conflitto;
- tutti i 123 elementi di catalogo e le 38 tecniche risolti;
- conteggi previsti in simulazione uguali a quelli importati nella copia;
- riesecuzione con tutte le 28.807 misurazioni invariate, senza nuovi record
  o aggiornamenti;
- risultati per porzione conservati anche quando diversi da un ricalcolo
  automatico, verificando per esempio la fibra solubile dell'alimento `000020`;
- 21 avvisi: sette risultati fuori dai limiti disponibili, una porzione
  assente e 13 risultati per porzione senza metadati nell'alimento `009110`.

I conteggi sorgente confermano 895 `tr` e 178 risultati qualitativi per 100 g,
oltre a 621 `tr` e un risultato qualitativo per porzione. Tutti sono stati
conservati nei campi corrispondenti.

Il confronto dei contenuti del PostgreSQL applicativo e della revisione
Alembic, prima e dopo la verifica, ha confermato che sono rimasti invariati.
Il report distingue esplicitamente le operazioni sulla copia isolata:

```text
data/raw/crea/summary/database_valori_step5_verifica_isolata.json
```

Questa verifica isolata dello step 5 ha preceduto il caricamento applicativo
eseguito nello step 7.
