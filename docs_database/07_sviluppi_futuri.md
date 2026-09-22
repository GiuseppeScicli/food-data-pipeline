# Sviluppi futuri

Le prossime due implementazioni completano il popolamento e rendono il processo
verificabile in modo sistematico.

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

### Mappatura prevista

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
6. convertire `valore_100g` in numero;
7. inserire o aggiornare la combinazione corpo–elemento–tecnica;
8. conservare origine e referenze;
9. segnalare separatamente valori testuali o non convertibili.

### Decisioni ancora necessarie

- trattamento delle righe testuali come `Aminoacido limitante = Lisina`;
- eventuale persistenza di `min` e `max`;
- regola definitiva per valori vuoti;
- comportamento quando la stessa combinazione elemento–tecnica cambia valore
  tra due versioni della fonte.

## 2. Sicurezza e verifica dell'importazione completa

L'importatore finale dovrà offrire:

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

Il report dovrà contenere almeno:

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

Al termine occorrerà verificare:

- confronto tra i 900 alimenti sorgente e i 900 alimenti inseriti;
- presenza di un `Corponutriente` per ogni alimento;
- assenza di corpi facoltativi vuoti;
- conteggio di corpi, elementi, tecniche e valori;
- assenza di duplicati;
- assenza di valori collegati ad alimenti inesistenti;
- corrispondenza dei conteggi tra sorgente, importatore e database;
- elenco completo e motivato delle righe scartate.

Questa seconda implementazione non è un controllo accessorio: costituisce la
garanzia che il database popolato rappresenti effettivamente il dataset CREA
validato e non soltanto un caricamento tecnicamente riuscito.
