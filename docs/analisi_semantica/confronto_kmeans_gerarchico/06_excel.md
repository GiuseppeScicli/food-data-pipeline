# Excel del confronto e degli abbinamenti

Entrambi i file sono generati da `confronto` e sovrascritti a ogni esecuzione: non
vanno modificati a mano. Numeri e colori dei cluster sono quelli degli Excel dei
due metodi.

## `confronto_kmeans_gerarchico_K2_K65.xlsx`

- **Indici per K**: una riga per K con ARI e AMI (mappa di calore e lettura),
  quota concordante, W, R² e silhouette dei due metodi, numerosità dei cluster.
  Le celle di K e W sono rosate quando il W del k-means supera quello del
  gerarchico (possibile ottimo locale).
- **Matrice ARI**, **Matrice AMI**: ogni K del k-means (righe) contro ogni K del
  gerarchico (colonne), diagonale in grassetto con bordo.
- **Contingenze**: una tabella per K, cluster k-means sulle righe e gerarchici
  sulle colonne, celle dell'abbinamento in grassetto.
- **Metadati**: parametri, modello, versioni, esiti delle verifiche e avvisi.

I fogli delle matrici, delle contingenze e dei metadati sono scritti dalle stesse
funzioni del confronto dei macronutrienti.

## `abbinamenti_cluster_K2_K65.xlsx`

- **Riepilogo abbinamenti**: una riga per coppia abbinata con chiavi dei due
  cluster, in comune, solo k-means, solo gerarchico, Jaccard, segnale di
  abbinamento debole (righe rosate), similarità coseno tra i centroidi e chiave
  rappresentativa di ciascun cluster.
- **K=2 … K=65**: un blocco per coppia; colonna "Stato" (in comune, solo k-means,
  solo gerarchico) e, ai due lati, cluster, id, nome della chiave e alimenti. Le
  chiavi in comune stanno sulla stessa riga.

---

[Indice del confronto](README.md)
