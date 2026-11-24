# Excel del confronto

File: `data/analysis/macronutrienti/clustering_confronto/confronto_kmeans_gerarchico_K2_K65.xlsx`.

È di sola visualizzazione, generato dal codice e sovrascritto a ogni esecuzione.
Viene scritto solo se tutte le verifiche sono superate.

## Fogli

- **ARI e AMI per K**: una riga per K con `K`, `ARI`, `Lettura ARI`, `AMI`,
  `Lettura AMI`, `Quota concordante` e le numerosità dei cluster di ciascun
  metodo, nell'ordine di numero del cluster. Le celle di ARI e AMI sono colorate
  con la stessa scala delle matrici. Le righe 2–3 spiegano indici e soglie.
- **Matrice ARI**: K del k-means sulle righe, K del gerarchico sulle colonne
  (64 × 64). Colori da mappa di calore dal bianco (0 o meno) al blu (1), testo
  bianco da 0,6 in su; diagonale (stesso K) in grassetto con bordo nero.
- **Matrice AMI**: stesso formato della Matrice ARI.
- **Contingenze**: una tabella per K, una sotto l'altra. Titolo con ARI, AMI e
  quota; righe = cluster k-means, colonne = cluster gerarchici, con numeri e
  colori degli Excel dei due metodi; totali di riga e di colonna. Le celle
  dell'abbinamento uno a uno usato per la quota concordante sono in grassetto
  con bordo.
- **Metadati**: data, commit, K, alimenti, parametri dei due metodi, variabili,
  definizione degli indici, soglie di lettura, versione di scikit-learn, esiti
  delle verifiche sui CSV.

I numeri dei cluster nelle contingenze sono quelli dei due Excel
(`composizione_cluster_K2_K65_kmeans.xlsx` e
`composizione_cluster_K2_K65_gerarchico.xlsx`): lo stesso numero nei due metodi
non indica lo stesso gruppo.

---

[Indice del confronto](README.md)
