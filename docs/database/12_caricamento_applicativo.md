# Caricamento applicativo CREA

## Esito

Caricamento completato il 27 ottobre 2026 sul database applicativo, con
esecuzione `53e47c72-b3ba-4a98-aa6e-a7421e31cc5b`. Sono stati inseriti 2.607
corpi facoltativi e 28.807 misurazioni, senza aggiornare record preesistenti.
Le sei fasi sono terminate senza errori.

| Fase | Risultato | Transazione |
|---|---|---|
| Simulazione corpi | 2.607 corpi da creare | Sola lettura |
| Importazione corpi | 2.607 creati, zero aggiornati | Commit |
| Simulazione valori | 28.807 valori da creare | Sola lettura |
| Importazione valori | 28.807 creati, zero aggiornati | Commit |
| Riesecuzione corpi | 2.607 invariati, zero creati o aggiornati | Commit |
| Riesecuzione valori | 28.807 invariati, zero creati o aggiornati | Commit |

Le simulazioni non hanno modificato il database. Entrambe le riesecuzioni
hanno lasciato identici contenuti e sequenze. Anagrafica, `corponutriente`,
cataloghi, tecniche e revisione Alembic sono rimasti uguali allo stato
iniziale. Anche i contenuti dei 1.801 file sorgente sono rimasti invariati.

## Conteggi finali

| Corpo | Record | Tabella dei valori | Misurazioni |
|---|---:|---|---:|
| `corponutriente` | 900, già presenti | `valore_macronutriente` | 9.963 |
| `corpominerale` | 765 | `valore_minerale` | 4.733 |
| `corpovitamine` | 809 | `valore_vitamina` | 3.744 |
| `corpoaminoacidi` | 207 | `valore_aminoacido` | 3.964 |
| `corpograssi` | 281 | `valore_grasso` | 5.636 |
| `corpozuccheri` | 50 | `valore_zucchero` | 219 |
| `corpoaltri` | 495 | `valore_altro` | 548 |
| Totale | 3.507, di cui 2.607 nuovi | | 28.807 |

Le 28.818 righe sorgente sono state riconciliate con le 28.807 misurazioni
uniche e le 11 copie identiche accorpate. Sono stati risolti tutti i 123
elementi dei cataloghi e le 38 tecniche. Le 13 tabelle precedentemente vuote
sono ora popolate.

## Avvisi conservati

L'importatore dei corpi ha segnalato una porzione assente per `009110`.
L'importatore dei valori ha prodotto 21 avvisi, senza scartare le relative
misurazioni:

- sette risultati fuori dai limiti disponibili, mantenuti come nella fonte;
- una porzione non dichiarata per `009110`;
- 13 risultati per porzione dello stesso alimento conservati senza dedurre
  quantità o unità della porzione.

Tracce, aminoacidi limitanti, limiti e risultati per porzione sono stati
conservati secondo le regole definite. Le verifiche del contenuto persistito
sono state superate prima dei commit.

## Procedura dello step 7

Lo step 7 esegue gli importatori sul database PostgreSQL locale
`nutrizione_db`, schema `public`. Prima del caricamento vengono verificati
la revisione Alembic `9c4a2f0d7e61`, l'allineamento con i modelli e lo stato
dei dati già presenti.

La sequenza è:

1. simulazione dei corpi facoltativi;
2. importazione dei corpi facoltativi;
3. simulazione dei valori nutrizionali;
4. importazione dei valori nutrizionali;
5. riesecuzione dell'importatore dei corpi;
6. riesecuzione dell'importatore dei valori.

Le chiamate usano le funzioni `importa_corpi()` e `importa_valori()`, prima
con `dry_run=True` e poi con i normali commit degli importatori. Le
simulazioni e i caricamenti verificano tutti i 900 alimenti, senza limite.

I comandi CLI equivalenti sono:

```powershell
python -m database.seeds.import_corpi_crea --dry-run
python -m database.seeds.import_corpi_crea
python -m database.seeds.import_valori_crea --dry-run
python -m database.seeds.import_valori_crea
python -m database.seeds.import_corpi_crea
python -m database.seeds.import_valori_crea
```

## Sorgenti e confronto fra le fasi

L'esecuzione registra le impronte SHA-256 di 1.801 file: `foods.csv`, 900 HTML
e 900 CSV di composizione. Il parser HTML reale estrae ogni alimento una
sola volta; le composizioni sono copiate e riutilizzate nelle fasi successive.
Le validazioni degli importatori restano attive in ciascuna chiamata.

Prima di ogni fase vengono controllate dimensione e data di modifica dei
file; al termine vengono confrontati nuovamente i contenuti con le impronte
iniziali. Il confronto permette di riferire simulazione, importazione e
riesecuzione allo stesso insieme di sorgenti.

Prima e dopo ogni fase viene acquisito lo stato del database: conteggi e
impronte dei contenuti delle tabelle, stato delle sequenze e revisione Alembic.
Le simulazioni devono lasciare invariato questo stato. Le riesecuzioni devono
confermare zero creazioni e zero aggiornamenti, senza modificare contenuti o
sequenze.

Anagrafica, `corponutriente`, cataloghi, tecniche e revisione Alembic vengono
confrontati con lo stato iniziale per verificarne la conservazione.

## Report e archivio delle fasi

Il riepilogo dell'esecuzione si trova in:

```text
data/raw/crea/summary/database_step7_importazione.json
```

Contiene identificativo, tempi, stato iniziale, stato finale, esiti e percorso
del report di ciascuna fase. Il manifest delle sorgenti e le copie dei sei
report sono conservati in una directory specifica dell'esecuzione:

```text
data/raw/crea/summary/database_step7/<id_esecuzione>/
```

I percorsi ordinari `database_corpi_import.json` e
`database_valori_import.json` mantengono l'esito dell'ultima chiamata del
rispettivo importatore. Per distinguere i record creati nel primo caricamento
da quelli invariati alla riesecuzione occorre consultare l'archivio delle fasi
o il riepilogo dello step 7.

La successiva [verifica conclusiva indipendente dello step 8](13_verifica_finale.md)
è stata completata senza differenze fra database e sorgenti, con controlli
di integrità superati e riconciliazione dei sei report di questo caricamento.
