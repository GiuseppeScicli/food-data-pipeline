# Analisi semantica degli alimenti

Analisi basate sul significato dei testi associati agli alimenti, invece che sui
loro valori nutrizionali. Il codice è in [`analisi/semantica/`](../../analisi/semantica/),
gli output in `data/analysis/semantica/`.

| Analisi | Stato | Documentazione |
| --- | --- | --- |
| Embedding delle chiavi (nome + descrizione del sapore) con un modello locale | generati e importati nel database (`embedding_chiave`, 464 righe) il 24 novembre 2026 | [embedding](embedding/README.md), [tabella nel database](../database/16_embedding_chiavi.md) |
| Clustering gerarchico delle chiavi sugli embedding, distanza coseno | eseguito il 25 novembre 2026 (`complete`, K = 2..65) | [clustering gerarchico](clustering_gerarchico/README.md) |

Le analisi successive (k-means, confronto con i cluster dei macronutrienti) leggeranno gli embedding dal database, che dopo l'importazione è
la fonte principale, e scriveranno in
sottocartelle dedicate di `data/analysis/semantica/`.
