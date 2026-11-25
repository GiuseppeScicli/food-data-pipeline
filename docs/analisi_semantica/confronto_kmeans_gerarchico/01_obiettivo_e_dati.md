# Obiettivo e dati

## Obiettivo

Misurare, per ogni K da 2 a 65, quanto si somigliano le partizioni delle chiavi
prodotte dal [k-means semantico](../clustering_kmeans/README.md) e dal
[clustering gerarchico semantico](../clustering_gerarchico/README.md), e quale dei
due raggruppa meglio le chiavi secondo indicatori comuni (W, R², silhouette coseno).
Segue l'impostazione del
[confronto dei macronutrienti](../../analisi_macronutrienti/confronto_kmeans_gerarchico/README.md),
di cui riusa gli indici.

## Dati

Gli embedding delle chiavi letti dal database in sola lettura, come nei due
clustering (464 chiavi con il modello `qwen3-embedding:4b`). Le partizioni sono
**ricalcolate** con le stesse funzioni e gli stessi parametri degli Excel dei due
metodi (`costruisci_partizioni` del k-means semantico, `costruisci_storia` del
gerarchico semantico), quindi hanno la stessa numerazione e gli stessi colori.

Prima del confronto si verifica che:

- a ogni K ogni metodo abbia K cluster non vuoti sulle stesse chiavi;
- le composizioni coincidano con `partizioni_kmeans.csv` del k-means e con
  `fusioni_clustering.csv` del gerarchico dello stesso metodo di linkage, se
  esistono. Se un file manca il confronto viene eseguito e la mancanza segnalata;
  se differiscono l'esecuzione si blocca senza scrivere Excel né grafici.

Il metodo di linkage del gerarchico è `complete` di default; con `--metodo` si
può confrontare il k-means con `single`, `average` o `weighted`. Gli output di
ogni metodo stanno in una sottocartella propria.

---

[Indice del confronto](README.md)
