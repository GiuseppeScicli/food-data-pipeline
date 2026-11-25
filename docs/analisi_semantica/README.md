# Analisi semantica degli alimenti

Analisi basate sul significato dei testi associati agli alimenti, invece che sui
loro valori nutrizionali. Il codice è in [`analisi/semantica/`](../../analisi/semantica/),
gli output in `data/analysis/semantica/`.

| Analisi | Stato | Documentazione |
| --- | --- | --- |
| Embedding delle chiavi (nome + descrizione del sapore) con un modello locale | generati e importati nel database (`embedding_chiave`, 464 righe) il 24 novembre 2026 | [embedding](embedding/README.md), [tabella nel database](../database/16_embedding_chiavi.md) |
| Clustering gerarchico delle chiavi sugli embedding, distanza coseno | eseguito il 25 novembre 2026 (`complete`, K = 2..65) | [clustering gerarchico](clustering_gerarchico/README.md) |
| PCA degli embedding delle chiavi (varianza spiegata, componenti per soglia) | eseguita il 25 novembre 2026: 90 % della varianza con 159 componenti su 2560 dimensioni | [PCA](pca/README.md) |
| K-means delle chiavi, euclideo su vettori a norma 1 | eseguito il 25 novembre 2026 (K = 1..65) | [k-means](clustering_kmeans/README.md) |
| Confronto k-means vs gerarchico: ARI, AMI, W, R², silhouette coseno | eseguito il 25 novembre 2026 (`complete`, K = 2..65) | [confronto](confronto_kmeans_gerarchico/README.md) |

Le analisi leggono gli embedding dal database, che dopo l'importazione è la fonte
principale, e scrivono in sottocartelle dedicate di `data/analysis/semantica/`.
Resta da fare il confronto con i cluster dei macronutrienti.
