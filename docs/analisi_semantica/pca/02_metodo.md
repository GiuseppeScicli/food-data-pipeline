# Metodo

## PCA

`analisi.macro.pca.calcolo.esegui_pca`, la stessa dei macronutrienti:
`sklearn.decomposition.PCA` con `svd_solver="full"` e tutte le componenti, sui
vettori **centrati e non standardizzati** (matrice di covarianza, denominatore
n − 1). A ogni esecuzione si verifica che la somma delle varianze spiegate sia
uguale alla varianza totale.

Perché non si standardizza:

- le dimensioni di un embedding non sono grandezze con unità diverse, ma
  coordinate dello stesso spazio: dividerle per la loro deviazione standard
  darebbe lo stesso peso a dimensioni quasi costanti e rumorose;
- i vettori hanno norma 1, quindi la distanza euclidea vale √(2 − 2·coseno) e la
  geometria della PCA è coerente con la distanza coseno del clustering.

## Numero di componenti

Le componenti sono min(chiavi, dimensioni) = 464. Dopo la centratura il rango è
al più 463, quindi l'ultima componente ha varianza praticamente nulla
(≈ 10⁻³¹): è attesa, non un errore.

`componenti_per_soglia` restituisce, per ogni soglia (80, 90, 95 %), il primo
numero di componenti la cui varianza cumulata la raggiunge, con una tolleranza
di 10⁻¹² per gli arrotondamenti.

## Grafici

Con centinaia di componenti un grafico con una barra etichettata per ognuna
sarebbe illeggibile, quindi i grafici sono due:

- `varianza_spiegata.png`: lo stesso stile dei macronutrienti, limitato alle
  prime N componenti (default 30). La cumulata è quella vera troncata a N:
  l'ultimo punto è la quota spiegata dalle prime N, non il 100 %. Le etichette
  della cumulata sono mostrate ogni 5 componenti; per PC1 barra e cumulata
  coincidono e resta solo l'etichetta della cumulata.
- `varianza_cumulata.png`: curva cumulata su tutte le componenti con le soglie
  80 / 90 / 95 % e il numero di componenti che le raggiunge.

## Punteggi

`punteggi.csv` contiene le coordinate delle chiavi sulle prime 10 componenti.
Il segno di ogni componente è arbitrario (come in ogni PCA): conta la posizione
relativa delle chiavi, non il segno.
