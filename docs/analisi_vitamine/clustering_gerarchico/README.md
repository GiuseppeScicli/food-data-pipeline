# Clustering gerarchico sulle vitamine

Questa analisi raggruppa gli alimenti non cotti dell'anagrafica CREA in base a
cinque vitamine (tiamina, riboflavina, niacina, Vitamina A retinolo
equivalente, Vitamina C, per 100 g), con un clustering gerarchico
agglomerativo. È costruita come i clustering di
[minerali](../../analisi_minerali/clustering_gerarchico/README.md) e
[aminoacidi](../../analisi_aminoacidi/clustering_gerarchico/README.md): riusa
calcolo degli indicatori, grafici, dendrogrammi e verifiche dell'Excel del
[clustering dei macronutrienti](../../analisi_macronutrienti/clustering_gerarchico/README.md),
con le variabili **standardizzate** come nella [PCA delle vitamine](../pca/README.md).

Il modulo è in [`analisi/vitamine/clustering/gerarchico/`](../../../analisi/vitamine/clustering/gerarchico/)
e legge i dati direttamente dal database, in sola lettura.

## Stato attuale

- Versione 1: cinque vitamine standardizzate, distanza euclidea, linkage
  completo e Ward (`--tutti`); nessuna categoria esclusa.
- Alimenti: gli stessi della PCA, **433 usati**; 121 cotti e 346 esclusi per dati.
- Scomposizione della varianza T = W + B verificata a tutte le 432 fusioni,
  per entrambi i linkage.
- Output dell'ultima esecuzione (25 novembre 2026), per ciascun linkage: CSV
  delle fusioni, CSV dei valori originali e standardizzati, 3 grafici degli
  indicatori, 64 dendrogrammi (K = 2..65) ed Excel delle divisioni da K = 2 a
  65, verificato contro il CSV.
- Per entrambi i linkage la prima divisione stacca i quattro fegati e l'olio di
  fegato di merluzzo (R² = 0,31); poi complete stacca solo piccoli gruppi
  estremi fino a K = 10, mentre Ward divide subito carni, pesce e cereali da
  frutta, verdure e latticini. La scelta di K e l'interpretazione dei gruppi
  restano da fare: vedi [Risultati](04_risultati.md) e
  [Confronto complete vs ward](../confronto_complete_ward/README.md).

## Indice

1. [Obiettivo e dati](01_obiettivo_e_dati.md).
2. [Metodo](02_metodo.md): standardizzazione, distanza, linkage.
3. [Indicatori](03_indicatori.md).
4. [Risultati dell'esecuzione](04_risultati.md).
5. [Limiti e possibili estensioni](05_limiti_e_sviluppi.md), con la storia
   delle versioni.
6. [Esecuzione e output](06_esecuzione_e_output.md).
7. [Excel delle divisioni](07_excel_divisioni.md).
8. [Test](08_test.md).

A ogni nuova esecuzione vanno aggiornati questo stato e [Risultati](04_risultati.md).

## Comandi rapidi

```bash
python -m analisi.vitamine.clustering.gerarchico.clustering_gerarchico --tutti
python -m analisi.vitamine.clustering.gerarchico.excel_cluster --tutti
python -m pytest tests/analisi/vitamine -q
```

## Componenti principali

```text
analisi/vitamine/caricamento.py
analisi/vitamine/comune.py
analisi/vitamine/clustering/gerarchico/clustering_gerarchico.py
analisi/vitamine/clustering/gerarchico/excel_cluster.py
tests/analisi/vitamine/clustering/gerarchico/
analisi/comune/output.py
analisi/comune/statistiche.py
data/analysis/vitamine/clustering_gerarchico/{complete,ward}/
```
