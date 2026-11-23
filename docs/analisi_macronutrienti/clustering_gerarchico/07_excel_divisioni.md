# Excel delle divisioni

```bash
python -m analisi.macro.clustering.gerarchico.excel_cluster
python -m analisi.macro.clustering.gerarchico.excel_cluster --k-min 2 --k-max 16 --metodo complete
```

Il file è
`data/analysis/macronutrienti/clustering_gerarchico/<metodo>/fusioni_clustering/composizione_cluster_K{min}_K{max}_gerarchico.xlsx`.
Serve **solo per la visualizzazione**: è generato dal codice, sovrascritto a ogni
esecuzione e non va modificato a mano. Il comando è separato dal clustering:
richiede pochi secondi perché ricalcola solo il linkage, non i dendrogrammi.

Fogli:

| Foglio | Contenuto |
|---|---|
| `Storia` | Una riga per K: cluster diviso e numerosità, cluster che resta e nuovo cluster K con le numerosità, distanza, W prima e dopo, riduzione di W, R². |
| `K=2` … `K=16` | In alto la frase della divisione (per esempio "il cluster 2 (116 alimenti) si divide nel cluster 2 (97) e nel nuovo cluster 6 (19) alla distanza 67,37"), W e R². A sinistra l'elenco degli alimenti ordinato per cluster: cluster, codice, nome, proteine, lipidi, carboidrati. A destra il riepilogo per cluster: numerosità, medie dei tre nutrienti, origine (`invariato`, cluster che resta dopo la divisione, nuovo cluster). |

Il numero di cluster è sempre su sfondo colorato con lo stesso colore dei
dendrogrammi.

Controlli eseguiti **prima** di scrivere il file (se uno fallisce non viene scritto
nulla):

- a ogni K ogni alimento sta in un solo cluster e i cluster sono K, non vuoti;
- tra K − 1 e K cambia un solo cluster; i cluster j e K ricompongono il cluster j
  di K − 1 e il numero j resta al figlio più numeroso;
- le composizioni coincidono con `fusioni_clustering.csv` della stessa cartella.
  Se non coincidono i dati sono cambiati dopo l'ultimo clustering e va rieseguito
  `clustering_gerarchico`. Se il CSV non esiste il file viene generato e la
  mancanza è segnalata.

---

[Indice del clustering gerarchico](README.md)
