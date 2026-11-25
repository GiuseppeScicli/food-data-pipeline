# Metodo

## Indici di accordo

Sono quelli del confronto dei macronutrienti, con le stesse funzioni
(`analisi/macro/clustering/confronto_kmeans_vs_gerarchico/calcolo.py`); la loro
definizione e lettura sono in
[Metodo del confronto dei macronutrienti](../../analisi_macronutrienti/confronto_kmeans_gerarchico/02_metodo.md):

- **ARI** (Adjusted Rand Index): accordo sulle coppie di chiavi (insieme o separate
  in entrambi i metodi), corretto per il caso; 1 identiche, circa 0 casuali;
- **AMI** (Adjusted Mutual Information, media aritmetica): informazione condivisa
  corretta per il caso, stessa scala;
- **quota concordante**: chiavi nello stesso cluster dopo l'abbinamento uno a uno
  dei cluster (assegnazione ungherese), non corretta per il caso;
- **matrici ARI e AMI** di ogni K del k-means contro ogni K del gerarchico,
  **tabelle di contingenza** e **coppie abbinate** con indice di Jaccard
  (debole se < 0,2).

Lettura convenzionale (non statistica): forte ≥ 0,8; buono ≥ 0,5; moderato ≥ 0,2;
scarso < 0,2.

## Indicatori di qualità aggiunti

Gli indici di accordo dicono *quanto* i metodi coincidono, non *quale* raggruppa
meglio. Per questo, per ogni K e per ciascun metodo, si calcolano:

### W e R² sui vettori a norma 1

Stesse formule dei due clustering. Il k-means minimizza W, quindi a parità di K
ci si aspetta W(k-means) ≤ W(gerarchico). Se non succede (oltre una tolleranza
relativa di 10⁻⁹) il K è segnalato in `avvisi` e nell'Excel come **possibile
ottimo locale** del k-means: le 50 inizializzazioni non hanno trovato una
soluzione migliore di quella del gerarchico. Il gerarchico `complete` non
ottimizza W, quindi un suo W più alto è atteso e non indica un errore.

Poiché W dipende solo dalle similarità coseno
(vedi [Metodo del k-means semantico](../clustering_kmeans/02_metodo.md#metrica-k-means-euclideo-su-vettori-a-norma-1)),
è un criterio comune ai due metodi.

### Silhouette coseno

Per ogni chiave i:

```text
s(i) = (b(i) − a(i)) / max(a(i), b(i))
```

con a(i) distanza coseno media dalle altre chiavi del suo cluster e b(i) la minima,
fra gli altri cluster, della distanza coseno media dalle chiavi di quel cluster.
s(i) = 0 per una chiave sola nel suo cluster. La silhouette della partizione è la
media su tutte le chiavi, tra −1 e 1: valori alti indicano cluster compatti e ben
separati, valori vicini a 0 cluster sovrapposti. È definita per 2 ≤ K ≤ n − 1.
Calcolata con `sklearn.metrics.silhouette_score(metric="cosine")`; un test la
confronta con un calcolo a mano.

A differenza di W, la silhouette non premia automaticamente un K più alto: è un
aiuto per la scelta di K, da leggere insieme agli altri indicatori.

### Similarità tra i centroidi delle coppie abbinate

Per ogni coppia di cluster abbinati, la similarità coseno tra i due centroidi
(medie dei vettori a norma 1). Sostituisce, nell'Excel degli abbinamenti, i
centroidi dei macronutrienti, che qui avrebbero 2560 dimensioni senza significato.

## Criteri diversi dei due metodi

- **k-means** (euclideo su norma 1): minimizza la dissimilarità coseno media
  dentro i cluster, pesata per numerosità.
- **gerarchico `complete`** (coseno): a ogni passo unisce i cluster con la minima
  distanza coseno *massima* tra i membri; produce partizioni annidate.

Un accordo moderato è quindi atteso anche con dati ben strutturati, e le
distanze coseno tra le chiavi sono concentrate in un intervallo stretto
(similarità tra 0,51 e 0,96, mediana 0,66), il che rende le partizioni sensibili
al criterio scelto.

---

[Indice del confronto](README.md)
