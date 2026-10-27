# Qualità e decisioni sui dati

## Principi adottati

### Fedeltà alla fonte

I valori non vengono dedotti quando la fonte non fornisce informazioni
sufficienti. Questo principio ha portato a usare `NULL` per numeri di campioni
descrittivi e `Non specificata` per unità e metodiche assenti.

### Distinzione tra zero e dato mancante

`0` indica un valore noto e pari a zero. Un campo vuoto non deve essere
trasformato automaticamente in zero, perché significherebbe dichiarare
l'assenza dell'elemento senza evidenza.

### Conservazione degli identificativi

I codici alimento restano stringhe. Convertirli in interi eliminerebbe gli zeri
iniziali e renderebbe impossibile rappresentare codici come `PC0001`.

### Normalizzazione controllata

La normalizzazione riguarda spazi, percentuali e coppie quantità/unità. Non
vengono tradotte o rinominate automaticamente descrizioni scientifiche e
metodiche.

## Idempotenza

Gli importatori verificano l'esistenza dei record prima di crearli:

- l'anagrafica viene aggiornata tramite la chiave primaria;
- il corpo nutriente viene creato soltanto se assente;
- cataloghi e tecniche vengono confrontati tramite il nome univoco.

Una seconda esecuzione non deve aumentare il numero di record.
Per i futuri importatori dei valori, la chiave sarà corpo + elemento + tecnica:
le copie identiche nello stesso batch verranno accorpate, i conflitti nello
stesso batch bloccheranno l'importazione e le variazioni tra batch successivi
aggiorneranno i record esistenti. Le regole complete sono definite in
[Regole di importazione dei valori](08_regole_importazione_valori.md).

## Atomicità

Ogni importatore utilizza una singola transazione. Un errore prima del commit
produce un rollback e impedisce un caricamento parziale.

## Tracciabilità

Ogni fase produce un report JSON con conteggi e anomalie. I report permettono
di distinguere:

- dati importati;
- dati già esistenti;
- dati mancanti;
- valori non convertibili;
- convenzioni applicate.

## Limiti conosciuti

- I numeri di campioni descrittivi non sono conservati integralmente nel
  database: rimangono disponibili nella fonte e nel report.
- Le unità mancanti sono marcate come `Non specificata`, non dedotte.
- I campi testuali per ammettere `tr` e l'aminoacido limitante, anche nei
  risultati per porzione, sono presenti nei modelli e nel database dopo la
  migrazione `9c4a2f0d7e61`; l'importatore è implementato nello step 5 e il
  caricamento rimane da eseguire.
- I campi `min`, `max` e `valore_porzione` sono presenti nelle sette tabelle
  `valore_*`, ma non sono ancora popolati. L'importazione conserverà il valore
  per porzione fornito dalla fonte senza ricalcolarlo.
- Il dataset verificato contiene 11 copie identiche da accorpare e sette
  risultati fuori dai limiti disponibili da conservare con avviso: sei con
  entrambi i limiti dichiarati e uno con il solo massimo. Il dettaglio è
  riportato nelle regole di importazione.
