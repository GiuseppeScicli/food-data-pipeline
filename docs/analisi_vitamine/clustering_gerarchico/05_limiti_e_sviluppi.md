# Limiti e possibili estensioni

I limiti sui dati sono gli stessi della PCA (distribuzioni molto asimmetriche
senza logaritmo, tracce e zeri, Vitamina A RE calcolata, campione non casuale,
stato di cottura preso dal database): vedi
[Limiti della PCA](../pca/04_limiti_e_sviluppi.md). In più, per il clustering:

- **Alimenti estremi.** Con lo z-score semplice i 5 alimenti con Vitamina A RE
  altissima (quattro fegati e olio di fegato di merluzzo) formano la prima
  divisione in entrambi i linkage (R² = 0,31), e altri piccoli gruppi estremi
  (germe e crusca di frumento, vegetali ricchissimi di vitamina C) seguono
  subito. Gonfiano anche le deviazioni standard usate per standardizzare, quindi
  riducono le distanze tra tutti gli altri alimenti.
- **Linkage completo e gruppo dominante.** Fino a K = 10 il linkage completo
  lascia insieme 388 alimenti su 433 e stacca solo gruppi piccoli: le prime
  partizioni dicono poco sulla maggior parte degli alimenti.
- **Zeri e tracce.** Molti alimenti hanno Vitamina C (249) o Vitamina A RE
  (178) a zero o in tracce: sono vicini tra loro su quella vitamina qualunque
  sia la differenza reale tra zero e tracce.
- **Scelta di K.** Non è stata fatta: gli indicatori vanno letti insieme alla
  composizione dei gruppi nell'Excel.

## Possibili estensioni

- Clustering su `log1p` dei valori, o con standardizzazione robusta, come
  analisi di sensibilità.
- Variante senza i 5 alimenti con Vitamina A RE altissima.
- Altri linkage (per esempio medio): oggi `--metodo` accetta solo `complete` e `ward`.

## Storia delle versioni

| Versione | Data | Modifiche |
|---|---|---|
| 1 | 25 novembre 2026 | Prima versione: cinque vitamine standardizzate, distanza euclidea, linkage completo e Ward (`--tutti`), nessuna categoria esclusa, Excel con valori standardizzati e originali, funzioni comuni di `analisi/comune/`. |

---

[Indice del clustering](README.md)
