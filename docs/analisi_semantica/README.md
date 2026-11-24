# Analisi semantica degli alimenti

Analisi basate sul significato dei testi associati agli alimenti, invece che sui
loro valori nutrizionali. Il codice è in [`analisi/semantica/`](../../analisi/semantica/),
gli output in `data/analysis/semantica/`.

| Analisi | Stato | Documentazione |
| --- | --- | --- |
| Embedding delle chiavi (nome + descrizione del sapore) con un modello locale | codice e test pronti; primo lancio reale da eseguire | [embedding](embedding/README.md) |

Le analisi successive (similarità, clustering, confronto con i cluster dei
macronutrienti) useranno il parquet degli embedding e scriveranno in
sottocartelle dedicate di `data/analysis/semantica/`.
