# Verifica finale del dataset CREA

## Esito dello step 8

Verifica conclusiva completata il 27 ottobre 2026: nessuna differenza fra
database applicativo e sorgenti, nessun duplicato nel database, nessun
riferimento orfano e nessun corpo facoltativo privo di misurazioni.

Tutti gli otto step del popolamento sono completati. Gli avvisi descrivono
caratteristiche già note della fonte e sono distinti dagli errori di verifica.
Le classificazioni LanguaL rimangono escluse dall'intervento.

## Verificatore indipendente

Lo script `database/checks/verifica_dataset_crea.py` legge direttamente
`foods.csv` e i 900 CSV di composizione con `csv.DictReader`. Ricostruisce i
dati attesi con una propria normalizzazione e conversione dei numeri tramite
`Decimal`, senza importare o chiamare i convertitori degli script di seed.

I modelli SQLAlchemy vengono usati per il solo confronto dello schema. I
dati effettivi sono letti dalle tabelle tramite reflection e confrontati per
chiavi naturali, senza dipendere dagli ID assegnati in fase di importazione.

Su PostgreSQL la verifica usa una transazione `REPEATABLE READ`, protetta
in sola lettura e chiusa con rollback. Vengono controllati il flag reale
`transaction_read_only`, i contenuti delle tabelle, le sequenze e la stabilità
dei CSV. Non vengono eseguiti importazioni, correzioni o cancellazioni.

## Copertura e conteggi

| Oggetto | Sorgente attesa | Database |
|---|---:|---:|
| Alimenti | 900 | 900 |
| `corponutriente` | 900 | 900 |
| Corpi facoltativi | 2.607 | 2.607 |
| Elementi nei sette cataloghi | 123 | 123 |
| Tecniche | 38 | 38 |
| Misurazioni uniche | 28.807 | 28.807 |

Le 28.818 righe di composizione corrispondono a 28.807 misurazioni uniche e
11 copie identiche accorpate. Non sono risultate righe non valide, conflitti
fra duplicati o misurazioni scartate per conversione. Le copie accorpate
sono elencate nel report con file, alimento e numeri di riga.

I 23 confronti per tabella sono tutti superati: anagrafica, sette corpi,
sette cataloghi, sette tabelle dei valori e tecniche. Vengono cercati anche
record mancanti e record in eccesso, senza limitarsi al confronto dei totali.

## Campi confrontati

- Anagrafica: nomi, categoria, informazioni, parte edibile e numero campioni.
- Corpi: alimento, riferimento `100 g`, quantità e unità della porzione.
- Cataloghi e tecniche: descrizioni, unità e convenzione `Non specificata`.
- Misurazioni: alimento, elemento, tecnica e tutti gli otto campi di
  contenuto, compresi origine e referenze.

Sono state verificate anche l'esclusività dei campi numerico/testuale,
l'ammissibilità dei testi, la finitezza dei numeri e l'ordine `min <= max`
quando entrambi i limiti sono presenti. Lo zero resta distinto da `NULL`.
I risultati per porzione sono confrontati con la fonte senza ricalcolarli.

## Profilo delle misurazioni persistite

Il profilo del database coincide con quello delle sorgenti deduplicate:

| Campo | Numeri | Tracce `tr` | Risultati qualitativi | Celle vuote |
|---|---:|---:|---:|---:|
| Risultato per 100 g | 27.734 | 895 | 178 | 0 |
| Risultato per porzione | 18.605 | 621 | 1 | 9.580 |
| Minimo | 93 | 0 | 0 | 28.714 |
| Massimo | 96 | 0 | 0 | 28.711 |

I risultati qualitativi comprendono i nomi dell'aminoacido limitante. Le
differenze rispetto ai conteggi grezzi sono dovute soltanto alle 11 copie
identiche, comprese dieci righe con risultato per porzione vuoto.

## Integrità relazionale

Sono stati confermati:

- zero alimenti senza il corpo nutriente obbligatorio;
- zero corpi associati ad alimenti inesistenti;
- zero valori senza corpo, elemento o tecnica;
- zero duplicati nelle chiavi naturali delle tabelle;
- zero corpi facoltativi senza righe nella relativa tabella dei valori;
- zero coppie numerico/testuale non valide e zero numeri non finiti.

Una misurazione testuale o con risultato mancante non viene confusa con
l'assenza della riga. Il controllo dei corpi vuoti considera i collegamenti
alle misurazioni, non soltanto la presenza di un numero.

## Avvisi della fonte

Il report completo comprende 87 avvisi già noti:

| Tipo | Occorrenze | Trattamento verificato |
|---|---:|---|
| Numero campioni descrittivo | 66 | `NULL` nel campo numerico, testo originale nel report |
| Risultato fuori dai limiti disponibili | 7 | Risultato e limiti conservati |
| Porzione non dichiarata | 1 | Quantità e unità `NULL` per `009110` |
| Risultato per porzione senza metadati | 13 | Risultato conservato senza dedurre una porzione |

I 66 avvisi dell'anagrafica si aggiungono ai 21 avvisi nutrizionali del
caricamento. Non rappresentano nuove anomalie introdotte nello step 8.
La verifica certifica la fedeltà alla fonte e l'integrità del caricamento;
le incongruenze della fonte rimangono tracciate.

## Riconciliazione con lo step 7

Il verificatore confronta le impronte dei 1.801 file del manifest del
caricamento e lo stato finale delle tabelle e delle sequenze. Verifica anche
i sei report archiviati: identificativi, completamento, assenza di errori e
conteggi previsti, creati, aggiornati e invariati rispetto ai dati attesi.

Sono stati confermati gli stessi file e lo stesso stato del database
dell'esecuzione `53e47c72-b3ba-4a98-aa6e-a7421e31cc5b`, senza modifiche a dati,
sequenze o revisione Alembic. L'idempotenza delle riesecuzioni è documentata
anche nel [caricamento applicativo](12_caricamento_applicativo.md).

Dal 23 novembre 2026 il confronto con lo stato certificato è limitato alle 23
tabelle CREA (anagrafica, sette corpi, sette cataloghi, sette tabelle dei valori
e tecniche) e alle relative sequenze. `alembic_version` e le tabelle applicative
aggiunte in seguito, come `cottura_alimento`, sono escluse ed elencate nel
report in `tabelle_escluse`: una nuova migrazione non invalida più la
certificazione, mentre qualunque modifica, aggiunta o rimozione di righe nelle
tabelle CREA continua a farla fallire. La verifica rieseguita dopo la creazione
di `cottura_alimento` è risultata `verificato`, con zero errori e tutti i
controlli superati.

## Esecuzione e report

```powershell
python -m database.checks.verifica_dataset_crea
```

Il comando restituisce codice `0` quando la verifica è superata e `1` in
caso di non conformità o errore. Le opzioni `--anagrafica`, `--composizioni`
e `--report` permettono di indicare i percorsi dei file.

Il report JSON viene pubblicato atomicamente in:

```text
data/raw/crea/summary/database_verifica_finale.json
```

Contiene identificativo e tempi della verifica, confronti per tabella,
profili grezzi e deduplicati, duplicati sorgente, dettagli degli avvisi,
errori di integrità e risultato dei controlli di provenienza. Uno stato
`non_conforme` segnala differenze rilevate; `errore` indica che l'esecuzione
non ha potuto completare i controlli.

## Verifiche automatiche

I 29 test in `tests/database/checks/test_verifica_dataset_crea.py` usano
sorgenti e SQLite isolati. Verificano dataset conformi, tutti gli otto campi
alterati, righe mancanti o aggiuntive, orfani, duplicati anche senza vincoli,
numeri non finiti, sorgenti non valide e provenienza dei file e dei report.
Una prova controlla esplicitamente l'assenza di istruzioni di scrittura.

```powershell
python -m pytest tests/database/checks -q
```
