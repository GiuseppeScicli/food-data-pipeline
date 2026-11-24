# Analisi semantica degli alimenti

Analisi basate sul significato dei testi associati agli alimenti, invece che sui
loro valori nutrizionali. Il codice è in [`analisi/semantica/`](../../analisi/semantica/),
gli output in `data/analysis/semantica/`.

| Analisi | Stato | Documentazione |
| --- | --- | --- |
| Embedding delle chiavi (nome + descrizione del sapore) con un modello locale | generati il 24 novembre 2026; importazione nel database (`embedding_chiave`) pronta, da applicare | [embedding](embedding/README.md), [tabella nel database](../database/16_embedding_chiavi.md) |

Le analisi successive (similarità, clustering, confronto con i cluster dei
macronutrienti) leggeranno gli embedding dal database, che dopo l'importazione è
la fonte principale, e scriveranno in
sottocartelle dedicate di `data/analysis/semantica/`.
