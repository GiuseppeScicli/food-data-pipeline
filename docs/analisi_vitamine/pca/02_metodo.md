# Metodo

## Standardizzazione

Ogni vitamina è trasformata in `z = (x − media) / deviazione standard`, con la
deviazione standard a denominatore n − 1 (`standardizza` della
[PCA dei minerali](../../analisi_minerali/pca/02_metodo.md), riusata senza
modifiche tramite `analisi/comune/statistiche.py`). Ogni variabile
standardizzata ha media 0 e varianza 1, quindi la PCA equivale a quella sulla
**matrice di correlazione**.

Perché: qui le unità sono addirittura diverse (mg per quattro vitamine, µg per
la Vitamina A RE) e le ampiezze differiscono di ordini di grandezza. Senza
standardizzazione la Vitamina A RE porterebbe praticamente tutta la varianza
(`quota_varianza_non_standardizzata` in `riepilogo.json`, vedi
[Risultati](03_risultati.md)). Con la standardizzazione ogni vitamina pesa allo
stesso modo e il risultato non dipende dalle unità.

Non si applica alcuna trasformazione prima dello z-score (niente logaritmo):
è una scelta esplicita, per coerenza con le analisi di minerali e aminoacidi.
Le conseguenze sulle distribuzioni molto asimmetriche sono descritte in
[Limiti](04_limiti_e_sviluppi.md).

Medie e deviazioni standard usate sono salvate in `riepilogo.json`
(`standardizzazione`), così i punteggi si possono ricalcolare. La stessa
standardizzazione è usata dal [clustering gerarchico](../clustering_gerarchico/02_metodo.md).

## PCA

`esegui_pca_standardizzata` della PCA dei minerali, che usa `esegui_pca` dei
macronutrienti (`sklearn.decomposition.PCA`, `svd_solver="full"`, tutte le
componenti). Controlli a ogni esecuzione:

- la somma delle varianze spiegate coincide con la varianza totale;
- la varianza totale è uguale al numero di variabili (5).

Se una variabile ha varianza nulla l'esecuzione si ferma (`VarianzaNullaError`)
e `riepilogo.json` registra lo stato `fallito`.

## Come leggere varianze, loadings e correlazioni

- La varianza spiegata di una componente è il suo autovalore della matrice di
  correlazione; con autovalore maggiore di 1 la componente spiega più di una
  singola variabile (criterio di Kaiser).
- I loadings (`loading <vitamina>` in `componenti.csv`) formano, per ogni
  componente, un vettore di lunghezza 1.
- Le correlazioni (`correlazione <vitamina>`) sono loading × √autovalore: la
  correlazione tra la vitamina e il punteggio della componente.

## Grafici

Stesso codice e costruzione della PCA di minerali e aminoacidi
([`analisi/vitamine/pca/grafici.py`](../../../analisi/vitamine/pca/grafici.py)
cambia solo titoli e note):

- **biplot PC1–PC2**: punti colorati per categoria, assi in scala uguale,
  frecce = loadings × un unico fattore (la più lunga è l'80 % della distanza
  dell'alimento più lontano), etichette per i 10 gruppi più lontani
  dall'origine;
- **biplot 3D PC1–PC2–PC3** (HTML, Plotly): al passaggio del mouse nome,
  categoria, valori originali (mg o µg per 100 g, l'unità è nel nome della
  vitamina) e punteggi;
- **varianza spiegata** al variare del numero di componenti.

Non ci sono valori imputati, quindi nessun simbolo di imputazione.

---

[Indice della PCA](README.md)
