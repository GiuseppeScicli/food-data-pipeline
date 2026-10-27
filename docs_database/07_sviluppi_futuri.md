# Stato conclusivo del popolamento

Il caricamento applicativo e la verifica conclusiva sono stati completati.
Tutti gli otto step sono conclusi: 900 alimenti, 2.607 corpi facoltativi e
28.807 misurazioni sono stati confrontati con le sorgenti senza differenze.

Le decisioni dello step 1 sono state definite in
[Regole di importazione dei valori](08_regole_importazione_valori.md).
I modelli delle sette tabelle `valore_*` sono stati estesi nello step 2 con i
campi testuali, `min`, `max` e i risultati per porzione. Nello step 3 è stata
applicata la migrazione `9c4a2f0d7e61`: lo schema è allineato ai modelli.
Nello step 4 è stato implementato
[l'importatore dei corpi facoltativi](09_importazione_corpi.md), con report,
simulazione e verifiche automatiche. Nello step 5 è stato implementato anche
[l'importatore dei valori](10_importazione_valori.md), con supporto a risultati
testuali, limiti, valori per porzione e deduplicazione. Nello step 6 sono stati
rafforzati [controlli e report](11_controlli_e_report.md). Nello step 7 è stato
completato il [caricamento applicativo](12_caricamento_applicativo.md) nell'ordine
corpi, poi valori, seguito dalle riesecuzioni senza modifiche. Nello step 8 è
stata completata la [verifica finale indipendente](13_verifica_finale.md), con
zero errori e tutti i confronti per tabella superati.

## 1. Creazione dei corpi e importazione dei valori

### Regole funzionali

- `Corponutriente` deve esistere sempre. È già stato creato durante
  l'importazione dell'anagrafica.
- Gli altri corpi devono essere creati soltanto se la composizione contiene
  almeno una riga della relativa classe.
- Ogni `valore_100g` deve essere inserito nella tabella `Valore_*` corretta.
- `origine_dato` e `referenze` devono essere conservate.
- Una metodica vuota deve riferirsi alla tecnica convenzionale
  `Non specificata`, già presente nel catalogo.

### Mappatura utilizzata

```text
corponutriente   → Corponutriente   → Valore_macronutriente
corpominerali    → Corpominerale    → Valore_minerale
corpovitamine    → Corpovitamine    → Valore_vitamina
corpoaminoacidi  → Corpoaminoacidi  → Valore_aminoacido
corpograssi      → Corpograssi      → Valore_grasso
corpozuccheri    → Corpozuccheri    → Valore_zucchero
corpoaltri       → Corpoaltri       → Valore_altro
```

### Passaggi tecnici

1. leggere la composizione validata di ogni alimento;
2. recuperare l'alimento tramite `codice_alimento`;
3. raggruppare le righe per `tipo_nutriente`;
4. creare i soli corpi facoltativi presenti;
5. risolvere gli ID di elemento e tecnica dai cataloghi già popolati;
6. convertire i risultati numerici e conservare quelli testuali ammessi,
   includendo limiti e risultati per porzione;
7. inserire o aggiornare la combinazione corpo–elemento–tecnica;
8. conservare origine e referenze;
9. accorpare i duplicati identici, bloccare i conflitti nel batch e segnalare
   le anomalie senza scartare tracce o risultati qualitativi ammessi.

### Decisioni applicate nell'importazione

- ammettere `tr` e `Aminoacido limitante = Lisina` tramite campi testuali;
- conservare `min`, `max` e il risultato per porzione nelle tabelle dei valori;
- convertire le celle vuote in `NULL`, senza dedurre o ricalcolare risultati;
- aggiornare i record esistenti quando una nuova versione della fonte cambia
  il contenuto della stessa combinazione corpo–elemento–tecnica;
- conservare con avviso i risultati fuori dall'intervallo dichiarato;
- escludere le classificazioni LanguaL dall'intervento attuale.

Sono disponibili `database/seeds/import_corpi_crea.py`, per i sei corpi
facoltativi, e `database/seeds/import_valori_crea.py`, per le sette tabelle dei
valori. Il caricamento dello step 7 ha eseguito i due script in questo ordine.

## 2. Controlli implementati e verifica conclusiva

Gli importatori offrono già le seguenti funzionalità, rafforzate nello step 6:

### Modalità `--dry-run`

La pipeline legge, trasforma e valida tutti i dati senza scrivere nel database.
Deve produrre gli stessi conteggi previsti dall'importazione reale.

### Transazione unica

Tutte le modifiche devono appartenere a una sola transazione. Qualunque errore
deve provocare rollback completo, evitando corpi o valori parziali.

### Riesecuzione senza duplicati

L'importazione deve usare chiavi naturali e vincoli univoci già presenti:

```text
corpo + elemento + tecnica
```

Una seconda esecuzione deve aggiornare o riconoscere i record esistenti senza
crearli nuovamente.

### Report JSON finale

I report contengono:

- numero di alimenti sorgente;
- numero di alimenti trovati nel database;
- corpi creati ed esistenti per categoria;
- elementi e tecniche risolti;
- valori creati, aggiornati e invariati;
- righe scartate con codice alimento e motivazione;
- valori testuali o non numerici;
- errori di chiave esterna o riferimenti mancanti;
- esito del commit o del rollback.

### Controlli conclusivi

La verifica indipendente dello step 8 ha confermato:

- confronto tra i 900 alimenti sorgente e i 900 alimenti inseriti;
- presenza di un `Corponutriente` per ogni alimento;
- assenza di corpi facoltativi vuoti;
- conteggio di corpi, elementi, tecniche e valori;
- assenza di duplicati;
- assenza di valori collegati ad alimenti inesistenti;
- corrispondenza dei conteggi tra sorgente, importatore e database;
- elenco completo e motivato delle righe scartate.

Il report conclusivo documenta l'uguaglianza fra sorgenti, conteggi degli
importatori e contenuti del database. Le 11 copie identiche sono le sole
righe accorpate; nessuna misurazione è stata scartata per conversione.
I 66 avvisi anagrafici e i 21 avvisi nutrizionali sono conservati nel report.
