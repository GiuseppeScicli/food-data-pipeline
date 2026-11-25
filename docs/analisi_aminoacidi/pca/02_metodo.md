# Metodo

## Standardizzazione

Ogni variabile è trasformata in `z = (x − media) / deviazione standard`, con la
deviazione standard a denominatore n − 1 (`standardizza` della
[PCA dei minerali](../../analisi_minerali/pca/02_metodo.md), riusata senza
modifiche). Ogni variabile standardizzata ha media 0 e varianza 1, quindi la
PCA equivale a quella sulla **matrice di correlazione**.

Perché: anche se l'unità è la stessa, le variabili hanno ampiezze molto
diverse. Senza standardizzazione la lisina porterebbe il 28,5 % della varianza
totale, fenilalanina + tirosina il 20,7 % e la leucina il 19,9 %, il triptofano
solo lo 0,5 % (`quota_varianza_non_standardizzata` in `riepilogo.json`). Con la
standardizzazione ogni variabile pesa allo stesso modo, e le somme non pesano
di più solo perché sono somme di due aminoacidi.

Medie e deviazioni standard usate sono salvate in `riepilogo.json`
(`standardizzazione`), così i punteggi si possono ricalcolare. La stessa
standardizzazione è usata dal [clustering gerarchico](../clustering_gerarchico/02_metodo.md).

## PCA

`esegui_pca_standardizzata` della PCA dei minerali, che usa `esegui_pca` dei
macronutrienti (`sklearn.decomposition.PCA`, `svd_solver="full"`, tutte le
componenti). Controlli a ogni esecuzione:

- la somma delle varianze spiegate coincide con la varianza totale;
- la varianza totale è uguale al numero di variabili (9).

Se una variabile ha varianza nulla l'esecuzione si ferma (`VarianzaNullaError`)
e `riepilogo.json` registra lo stato `fallito`.

## Come leggere varianze, loadings e correlazioni

- La varianza spiegata di una componente è il suo autovalore della matrice di
  correlazione; con autovalore maggiore di 1 la componente spiega più di una
  singola variabile (criterio di Kaiser).
- I loadings (`loading <variabile>` in `componenti.csv`) formano, per ogni
  componente, un vettore di lunghezza 1.
- Le correlazioni (`correlazione <variabile>`) sono loading × √autovalore: la
  correlazione tra la variabile e il punteggio della componente.

## Grafici

Stesso codice e costruzione della PCA dei minerali
([`analisi/aminoacidi/pca/grafici.py`](../../../analisi/aminoacidi/pca/grafici.py)
cambia solo titoli e note):

- **biplot PC1–PC2**: punti colorati per categoria, assi in scala uguale,
  frecce = loadings × un unico fattore (la più lunga è l'80 % della distanza
  dell'alimento più lontano), etichette per i 10 gruppi più lontani
  dall'origine;
- **biplot 3D PC1–PC2–PC3** (HTML, Plotly): al passaggio del mouse nome,
  categoria, valori originali in g per 100 g di proteine e punteggi;
- **varianza spiegata** al variare del numero di componenti.

Non ci sono valori imputati, quindi nessun simbolo di imputazione.

---

[Indice della PCA](README.md)
