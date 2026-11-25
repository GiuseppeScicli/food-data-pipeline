# Excel del confronto e degli abbinamenti

Entrambi i file sono generati dal codice e sovrascritti a ogni esecuzione: non
vanno modificati a mano.

## Excel del confronto

`confronto_complete_ward_K2_K65.xlsx`:

- **ARI e AMI per K**: una riga per K con ARI, AMI, lettura convenzionale,
  quota concordante e numerosità dei cluster di `complete` e di `ward`;
  ARI e AMI colorati come una mappa di calore.
- **Matrice ARI** e **Matrice AMI**: ogni K di `complete` (righe) contro ogni K
  di `ward` (colonne); diagonale con bordo e in grassetto.
- **Contingenze**: una tabella per K, cluster `complete` sulle righe e `ward`
  sulle colonne, con numeri e colori degli Excel delle divisioni; in grassetto
  le celle dell'abbinamento uno a uno.
- **Metadati**: data, commit, K, alimenti, metodi, minerali, indici, versione di
  scikit-learn, esito delle verifiche con i due `fusioni_clustering.csv`.

## Excel degli abbinamenti

`abbinamenti_cluster_K2_K65.xlsx`:

- **Riepilogo abbinamenti**: una riga per coppia abbinata con K, cluster dei
  due metodi, numerosità, in comune, solo complete, solo ward, Jaccard, segnale
  di abbinamento debole (righe rosate) e **medie in mg per 100 g** dei cinque
  minerali per ciascuno dei due cluster.
- **K=2 … K=65**: un blocco per coppia, `complete` a sinistra e `ward` a
  destra. Prima gli alimenti in comune (stesso alimento sulla stessa riga), poi
  quelli solo complete e solo ward, in ordine di nome, con i valori in mg.

---

[Indice del confronto](README.md)
