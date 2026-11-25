# Obiettivo e dati

## Obiettivo

Individuare gruppi di chiavi con un **profilo di sapore simile**, leggendo il
dendrogramma dall'alto (da 2 a 65 cluster), per confrontarli in seguito con i
raggruppamenti sui macronutrienti.

L'unità di analisi è la **chiave**, non l'alimento: ogni chiave ha un solo
embedding, condiviso dagli alimenti che la usano. Il numero di alimenti di ogni
chiave è riportato come informazione (per cluster, nell'Excel e nel riepilogo)
ma non pesa nel clustering.

## Dati

Letti dal database in una transazione di sola lettura:

| Tabella | Uso |
| --- | --- |
| `embedding_chiave` | vettori del modello scelto (default `qwen3-embedding:4b`, 2560 dimensioni) |
| `chiave` | nome e descrizione, per verificare l'allineamento degli embedding |
| `chiave_alimento` | numero di alimenti per chiave |

I vettori sono rinormalizzati in float64 (norma 1) e ordinati per nome della chiave.

## Esclusioni

Una chiave senza embedding del modello è esclusa e registrata in `errori.json`:

| Motivo | Significato |
| --- | --- |
| `senza_descrizione` | la chiave non ha descrizione e quindi nessun embedding (oggi "Dolce verde") |
| `descrizione_senza_embedding` | la descrizione c'è ma l'embedding manca: rigenerare e importare |

## Blocchi

L'esecuzione si ferma, senza produrre output di clustering, se un embedding del
modello:

- non è allineato a nome e descrizione attuali (la descrizione è cambiata dopo l'import);
- ha un'impronta diversa da quella ricalcolata;
- ha lunghezza diversa dalla dimensione dichiarata, valori non finiti o norma nulla;
- ha digest o dimensione diversi dalle altre righe dello stesso modello.

Un clustering su embedding non aggiornati descriverebbe testi che non esistono più.
I problemi si risolvono rigenerando e importando gli embedding (vedi
[Embedding delle chiavi nel database](../../database/16_embedding_chiavi.md)).
