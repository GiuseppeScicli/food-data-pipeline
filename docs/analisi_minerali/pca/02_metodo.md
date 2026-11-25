# Metodo

## Standardizzazione

Ogni minerale è trasformato in `z = (x − media) / deviazione standard`, con la
deviazione standard a denominatore n − 1 (lo stesso delle varianze di
scikit-learn). Ogni variabile standardizzata ha media 0 e varianza 1, quindi la
PCA equivale a quella sulla **matrice di correlazione**.

Perché: in mg i minerali hanno scale molto diverse. Senza standardizzazione il
sodio porterebbe da solo il 70 % della varianza totale e il ferro meno dello
0,01 % (`quota_varianza_non_standardizzata` in `riepilogo.json`): la prima
componente sarebbe quasi solo il sodio. Con la standardizzazione ogni minerale
pesa allo stesso modo e il risultato non dipende dall'unità di misura (mg o µg).

Medie e deviazioni standard usate sono salvate in `riepilogo.json`
(`standardizzazione`), così i punteggi si possono ricalcolare.

## PCA

Si usa `esegui_pca` della PCA dei macronutrienti (`sklearn.decomposition.PCA`,
`svd_solver="full"`, tutte le componenti) sui dati standardizzati. Controlli a
ogni esecuzione:

- la somma delle varianze spiegate coincide con la varianza totale;
- la varianza totale è uguale al numero di minerali (5), come deve essere per
  dati standardizzati.

Se un minerale ha varianza nulla l'esecuzione si ferma (`VarianzaNullaError`) e
`riepilogo.json` registra lo stato `fallito`.

## Come leggere varianze, loadings e correlazioni

- La varianza spiegata di una componente è il suo autovalore della matrice di
  correlazione. Una componente con autovalore maggiore di 1 spiega più di un
  singolo minerale (criterio di Kaiser).
- I loadings (`loading <minerale>` in `componenti.csv`) sono i coefficienti
  della combinazione lineare: per ogni componente formano un vettore di
  lunghezza 1.
- Le correlazioni (`correlazione <minerale>`) sono la correlazione tra il
  minerale e il punteggio della componente: loading × √autovalore. Per ogni
  minerale la somma dei quadrati sulle cinque componenti è 1.

## Biplot PC1–PC2

Stessa costruzione della [PCA dei macronutrienti](../../analisi_macronutrienti/pca/02_metodo.md),
con lo stesso codice: punti colorati per categoria, assi in scala uguale,
frecce = loadings × un unico fattore (la freccia più lunga è l'80 % della
distanza dell'alimento più lontano), etichette per i 10 gruppi di punti più
lontani dall'origine. Le unità sugli assi sono quelle dei dati standardizzati.
Non ci sono valori imputati, quindi nessun bordo nero.

## Biplot 3D PC1–PC2–PC3

Come nei macronutrienti: file HTML autonomo (Plotly), stessa scala sui tre
assi; al passaggio del mouse nome, categoria, **valori originali in mg** e
punteggi. Qui è più utile che nei macronutrienti, perché PC3 spiega ancora il
19 % della varianza ed è quasi solo sodio.

---

[Indice della PCA](README.md)
