# Obiettivo e dati

## Obiettivo

Misurare, per ogni K da 2 a 65, quanto si somigliano le partizioni degli
alimenti ottenute con il linkage `complete` e con il metodo di Ward sulle nove
variabili di aminoacidi essenziali standardizzate, e vedere quali cluster
coincidono e quali no.

## Cosa si confronta

- **Righe**: partizioni del [clustering gerarchico](../clustering_gerarchico/README.md)
  con linkage `complete`.
- **Colonne**: partizioni dello stesso clustering con linkage `ward`.
- Stessi 154 alimenti (quelli della [PCA degli aminoacidi](../pca/README.md),
  comprese le 12 bevande alcoliche con sole tracce), stessi valori
  standardizzati, stessa distanza euclidea: cambia solo il metodo di fusione.

Le partizioni sono ricalcolate dai dati con `costruisci_storia` dell'Excel del
clustering degli aminoacidi, quindi numeri e colori dei cluster coincidono con
quelli dei dendrogrammi e degli Excel delle divisioni.

## Controlli prima del confronto

- a ogni K ogni metodo ha K cluster non vuoti sugli stessi alimenti;
- la storia delle divisioni rispetta le regole di numerazione;
- le composizioni coincidono con `fusioni_clustering.csv` di ciascun metodo
  (`coincide`); se il CSV non c'è il confronto viene eseguito e la mancanza
  segnalata (`assente`); se differiscono l'esecuzione si blocca.

Gli esiti sono in `riepilogo.json` (`verifiche`) e nel foglio "Metadati".

---

[Indice del confronto](README.md)
