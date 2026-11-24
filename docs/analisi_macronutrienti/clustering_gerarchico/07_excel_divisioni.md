# Excel delle divisioni

```bash
python -m analisi.macro.clustering.gerarchico.excel_cluster
python -m analisi.macro.clustering.gerarchico.excel_cluster --k-min 2 --k-max 65 --metodo complete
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
| `K=2` … `K=65` | In alto la frase della divisione (per esempio "il cluster 2 (116 alimenti) si divide nel cluster 2 (97) e nel nuovo cluster 6 (19) alla distanza 67,37"), W e R². A sinistra l'elenco degli alimenti ordinato per cluster: cluster, codice, nome, proteine, lipidi, carboidrati. A destra il riepilogo per cluster: numerosità, centroide (medie dei tre nutrienti), varianza di ogni nutriente, varianza totale intragruppo, deviazione standard totale intragruppo e origine (`invariato`, cluster che resta dopo la divisione, nuovo cluster); in riga 4 una nota ricorda la definizione delle varianze. |

Il file arriva a K = 65, come i dendrogrammi e i grafici degli indicatori (65
fogli: `Storia` e `K=2` … `K=65`); la generazione richiede circa 30 s.

## Varianze di ciascun cluster

Per ogni cluster k con n_k alimenti e centroide c_k (le medie riportate nel
foglio) si calcolano varianze **di popolazione**, cioè con divisore n_k:

- varianza di ogni nutriente j: (1/n_k) · Σ_{i∈C_k} (x_ij − c_kj)², in (g/100 g)²;
- varianza totale intragruppo: (1/n_k) · Σ_{i∈C_k} ‖x_i − c_k‖², somma delle
  tre varianze dei nutrienti;
- deviazione standard totale intragruppo: radice della varianza totale, in
  g/100 g. Si legge come la distanza quadratica media degli alimenti dal
  centroide del cluster.

Con questa definizione la W in cima al foglio è la media delle varianze totali
pesata sulle numerosità: W = Σ_k (n_k / n) · varianza totale_k. Un cluster di un
solo alimento ha varianze nulle. Le deviazioni standard dei singoli nutrienti
non sono riportate: non si sommano alla deviazione standard totale (si sommano
solo le varianze). La funzione di calcolo è `calcola_dispersione_cluster` in
`calcolo.py`, condivisa con l'Excel del k-means.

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
