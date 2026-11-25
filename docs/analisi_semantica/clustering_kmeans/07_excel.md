# Excel delle partizioni

`partizioni/composizione_cluster_K2_K65_kmeans.xlsx`, generato da
`python -m analisi.semantica.clustering_kmeans.excel_cluster` e sovrascritto a
ogni esecuzione: non va modificato a mano.

## Fogli

- **Riepilogo**: una riga per K con W prima (K − 1) e dopo (K), riduzione di W,
  R² e chiavi che cambiano cluster.
- **K=2 … K=65**: a sinistra l'elenco delle chiavi (cluster colorato, id, nome,
  alimenti), ordinate per cluster e nome; a destra il riepilogo per cluster con
  chiavi, alimenti, varianza e deviazione standard intragruppo, similarità coseno
  media, chiave rappresentativa con la sua similarità al centroide e origine
  rispetto a K − 1 ("invariato", "in prevalenza dal cluster j di K − 1 (m su n
  chiavi)", "nuovo, …" per il cluster K).

Struttura e colori sono quelli dell'Excel del k-means dei macronutrienti; le
colonne del riepilogo per cluster sono quelle dell'Excel del gerarchico semantico.

## Verifiche prima della scrittura

1. A ogni K ci sono K cluster non vuoti e ogni chiave compare in un solo cluster.
2. La numerazione segue l'abbinamento con K − 1 di massima sovrapposizione.
3. Le composizioni coincidono con `partizioni_kmeans.csv`, se presente; altrimenti
   l'Excel è scritto e la mancanza segnalata. Se differiscono non viene scritto nulla
   (`PartizioniNonCoerentiError`): va rieseguito `clustering_kmeans`.

---

[Indice del k-means semantico](README.md)
