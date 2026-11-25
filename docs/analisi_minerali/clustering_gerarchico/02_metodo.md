# Metodo

## Standardizzazione

Ogni minerale è trasformato in `z = (x − media) / deviazione standard`
(deviazione standard con denominatore n − 1), con la stessa funzione della PCA
(`analisi.minerali.pca.calcolo.standardizza`). Senza standardizzazione il
sodio porterebbe da solo il 70 % della varianza totale e dominerebbe le
distanze; con la standardizzazione ogni minerale pesa 1/5. Medie e deviazioni
standard usate sono in `riepilogo.json` (`standardizzazione`).

La distanza euclidea sui cinque valori standardizzati è uguale a quella sui
cinque punteggi della PCA: il clustering usa tutta l'informazione, non solo le
prime componenti.

## Distanza e linkage

Distanza euclidea; matrice di linkage di SciPy (`scipy.cluster.hierarchy.linkage`)
con due metodi, eseguiti separatamente e salvati in cartelle diverse.

- **`complete`** (linkage completo, come nei macronutrienti): la distanza tra
  due cluster è la massima distanza tra un alimento dell'uno e uno dell'altro.
  Produce gruppi compatti, ma è sensibile agli alimenti estremi: chi è molto
  lontano da tutti resta isolato fino alle ultime fusioni e, letto dall'alto,
  viene staccato nelle prime divisioni.
- **`ward`**: a ogni passo unisce i due cluster il cui accorpamento aumenta di
  meno la varianza intracluster W. Tende a formare gruppi di numerosità più
  equilibrata ed è il metodo coerente con l'indicatore W = Σ (n_k / n) ·
  varianza del cluster. L'altezza di fusione di Ward non è una distanza tra
  alimenti ma una misura dell'aumento di varianza: va letta come tale nei
  grafici delle distanze.

Il calcolo degli indicatori (W, B, T, R², bilanciamento), la verifica T = W + B
a ogni fusione, i dendrogrammi colorati e l'Excel delle divisioni sono quelli
del [clustering dei macronutrienti](../../analisi_macronutrienti/clustering_gerarchico/02_metodo.md),
applicati ai valori standardizzati. Le due partizioni sono poi confrontate nel
[confronto complete vs ward](../confronto_complete_ward/README.md).

---

[Indice del clustering](README.md)
