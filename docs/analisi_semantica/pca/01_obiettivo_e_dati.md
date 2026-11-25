# Obiettivo e dati

## Obiettivo

Misurare come si distribuisce la varianza degli embedding delle chiavi tra le
componenti principali e quante componenti servono per conservarne l'80, il 90 e
il 95 %. Il risultato indica se e quanto si possono ridurre le dimensioni prima
di altre analisi (per esempio il clustering semantico).

## Dati

Gli stessi del [clustering gerarchico semantico](../clustering_gerarchico/01_obiettivo_e_dati.md),
letti con la stessa funzione `carica_embedding_chiavi`:

- tabelle `chiave`, `embedding_chiave` (un modello), `chiave_alimento`, in sola lettura;
- un vettore per chiave, rinormalizzato a norma 1 in float64;
- le chiavi senza embedding sono escluse e registrate in `errori.json`
  (`senza_descrizione`, `descrizione_senza_embedding`);
- embedding incoerenti (testo non allineato, impronta, dimensione, digest,
  valori non finiti, vettore nullo) **bloccano** l'esecuzione.

Con il modello `qwen3-embedding:4b` la matrice è 464 chiavi × 2560 dimensioni.
