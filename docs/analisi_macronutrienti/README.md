# Analisi dei macronutrienti

Analisi statistiche degli alimenti dell'anagrafica CREA basate sui
macronutrienti, con i dati letti dal database in sola lettura. Il codice è in
[`analisi/macro/`](../../analisi/macro/); i risultati in
`data/analysis/macronutrienti/` (esclusa da Git).

## Analisi

| Analisi | Stato | Documentazione |
|---|---|---|
| Clustering gerarchico su proteine, lipidi e carboidrati disponibili | Eseguito (versione 2) | [clustering_gerarchico/](clustering_gerarchico/README.md) |
| PCA su proteine, lipidi, carboidrati disponibili, alcool e fibra totale | Eseguita (versione 2) | [pca/](pca/README.md) |
| Clustering k-means su proteine, lipidi e carboidrati disponibili (K = 1..65) | Eseguito (versione 1) | [kmeans/](kmeans/README.md) |
| Confronto k-means vs gerarchico con ARI e AMI (K = 2..65) | Eseguito (versione 1) | [confronto_kmeans_gerarchico/](confronto_kmeans_gerarchico/README.md) |
| Le quattro analisi sopra su proteine, lipidi e carboidrati standardizzati | Eseguite (versione 1) | [standardizzato/](standardizzato/README.md) |
