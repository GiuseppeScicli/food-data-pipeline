# Limiti e possibili estensioni

## Limiti

- **Stessi limiti dei dati del gerarchico**: contenuto e non profilo, peso
  maggiore di carboidrati e lipidi senza standardizzazione, fibra e alcool
  esclusi, valori puntuali (vedi
  [Limiti del gerarchico](../clustering_gerarchico/05_limiti_e_sviluppi.md)).
- **Ottimi locali**: il k-means non garantisce la soluzione con W minima;
  `n_init = 50` riduce il rischio e l'avviso su W non decrescente lo rende
  visibile, ma non lo esclude: succede da K = 63 a 64. Aumentare `n_init`
  potrebbe eliminarlo, al costo di un calcolo più lungo.
- **Cluster sferici di varianza simile**: il k-means tende a formare gruppi
  compatti e di forma simile; gruppi allungati o molto diversi per dispersione
  (come gli alimenti quasi solo lipidici) possono essere divisi o accorpati in
  modo poco naturale.
- **Partizioni non annidate**: la numerazione segue il K precedente, ma un
  cluster con lo stesso numero può cambiare composizione in modo rilevante tra
  due K (vedi "Cambiano" in [Risultati](04_risultati.md)).
- **Dipendenza dalla versione**: a parità di `random_state` i risultati possono
  cambiare con un'altra versione di scikit-learn (esecuzione attuale: 1.9.1).
- **Nessuna validazione della partizione**: silhouette, Calinski–Harabasz,
  Davies–Bouldin e stabilità non sono calcolati.

## Possibili estensioni

- **Confronto con il gerarchico** (realizzato come analisi separata, con un
  proprio Excel invece di un foglio in quello del k-means): ARI, AMI e quota di
  alimenti nello stesso cluster dopo l'allineamento dei due metodi per ogni K,
  vedi [Confronto k-means vs gerarchico](../confronto_kmeans_gerarchico/README.md).
- Indici di qualità per la scelta di K (silhouette, Calinski–Harabasz, Davies–Bouldin).
- Stabilità delle partizioni al variare di `random_state`.

## Storia delle versioni

| Versione | Variabili | Alimenti usati | Note |
|---|---|---:|---|
| 1 (attuale) | Proteine, Lipidi, Carboidrati disponibili | 766 | Prima versione, allineata alla versione 2 del gerarchico: K = 1..65 per CSV e grafici, K = 2..16 per Excel e grafico 3D (Excel esteso poi a K = 2..65 con le varianze per cluster; il grafico 3D resta a 2..16). Sostituisce il prototipo `clustering/k-means/a.py`, rimosso (non escludeva i cotti e usava il nome come chiave). |

---

[Indice del k-means](README.md)
