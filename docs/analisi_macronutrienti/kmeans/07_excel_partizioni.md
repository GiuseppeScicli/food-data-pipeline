# Excel delle partizioni

File: `data/analysis/macronutrienti/clustering_kmeans/partizioni/composizione_cluster_K2_K65_kmeans.xlsx`.

Ha la stessa struttura dell'Excel del gerarchico
(`clustering_gerarchico/complete/fusioni_clustering/composizione_cluster_K2_K65_gerarchico.xlsx`,
vedi [Excel delle divisioni](../clustering_gerarchico/07_excel_divisioni.md)) per
il confronto diretto. È di sola visualizzazione, generato dal codice e
sovrascritto a ogni esecuzione.

## Fogli

- **Riepilogo** (al posto di "Storia"): una riga per K con `K`, `W prima`
  (K − 1 cluster), `W dopo` (K cluster), `Riduzione di W` e `R²`. Le colonne
  del gerarchico legate alle divisioni (cluster diviso, distanza) non hanno
  equivalente nel k-means.
- **K=2 … K=65**: come nel gerarchico.
  - righe 1–3: titolo, numero di alimenti che cambiano cluster rispetto a K − 1,
    variazione di W e R²;
  - colonne A–F: elenco degli alimenti ordinato per cluster (numero colorato),
    codice, nome e i tre macronutrienti;
  - a destra: riepilogo per cluster con numerosità, centroide (medie dei
    nutrienti), varianza di ogni nutriente, varianza totale intragruppo,
    deviazione standard totale intragruppo (varianze di popolazione, divisore
    n_k, definite come nel [gerarchico](../clustering_gerarchico/07_excel_divisioni.md#varianze-di-ciascun-cluster);
    W = Σ (n_k / n) · varianza totale) e "Origine": `invariato` se il cluster coincide con quello di K − 1 con lo
    stesso numero, altrimenti il cluster di K − 1 da cui proviene in prevalenza
    (alimenti in comune su numerosità); il cluster K è indicato come `nuovo`.

Il file ha 65 fogli (`Riepilogo` e `K=2` … `K=65`). La generazione ricalcola il
k-means con `n_init = 50` per ogni K e richiede circa 45 s.

## Controlli prima della scrittura

Il comando ricalcola le partizioni con gli stessi parametri dello script
principale e non scrive nulla se una verifica fallisce:

1. a ogni K ci sono K cluster non vuoti e ogni alimento compare una sola volta;
2. la numerazione rispetta la regola: l'abbinamento "cluster j di K ↔ cluster j
   di K − 1" ha la massima sovrapposizione possibile;
3. le composizioni coincidono con le righe K = 1..65 di `partizioni_kmeans.csv`
   (che arriva a K = 65); se il CSV manca il file viene scritto e la mancanza
   segnalata. Basta ricalcolare fino al K massimo dell'Excel perché la numerazione di ogni K
   dipende solo dai K precedenti.

```bash
python -m analisi.macro.clustering.kmeans.excel_cluster
python -m analisi.macro.clustering.kmeans.excel_cluster --k-min 2 --k-max 65 --cartella <cartella>
```

---

[Indice del k-means](README.md)
