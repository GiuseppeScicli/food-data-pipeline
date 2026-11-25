# Excel delle divisioni

Un file per metodo:
`data/analysis/minerali/clustering_gerarchico/<metodo>/fusioni_clustering/composizione_cluster_K2_K65_gerarchico.xlsx`.
Stessa struttura dell'Excel dei macronutrienti e di quello degli aminoacidi.

## Fogli

- **Storia**: una riga per K con il cluster diviso, i due cluster che ne
  nascono, numerosità, distanza (o altezza di Ward) della fusione, W prima e
  dopo, riduzione di W e R².
- **K=2 … K=65**: a sinistra l'elenco degli alimenti per cluster (cluster,
  codice, nome, categoria, cinque valori standardizzati `z`, cinque valori in
  mg per 100 g); a destra il riepilogo per cluster:
  - numerosità;
  - media e varianza di ogni minerale standardizzato (varianze di popolazione,
    divisore n_k, coerenti con W);
  - varianza totale e deviazione standard totale intragruppo (z);
  - **media in mg per 100 g** di ogni minerale, per leggere i cluster nelle
    unità del CREA;
  - origine del cluster rispetto a K − 1 (invariato, resta dopo la divisione, nuovo).

Numeri e colori dei cluster sono quelli dei dendrogrammi e del CSV delle fusioni.

## Verifiche prima della scrittura

- a ogni K ogni alimento compare in un solo cluster;
- tra K − 1 e K cambia un solo cluster, diviso in sé stesso e nel nuovo cluster K;
- le composizioni coincidono con `fusioni_clustering.csv` dello stesso metodo,
  se esiste (altrimenti il file viene scritto e la mancanza segnalata).

Se una verifica fallisce il file non viene scritto.

## Comando

```bash
python -m analisi.minerali.clustering.gerarchico.excel_cluster --tutti
python -m analisi.minerali.clustering.gerarchico.excel_cluster --metodo ward --k-min 2 --k-max 20
```

---

[Indice del clustering](README.md)
