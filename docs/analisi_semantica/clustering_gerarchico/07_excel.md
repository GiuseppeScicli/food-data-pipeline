# Excel delle partizioni

`fusioni_clustering/composizione_cluster_K2_K65_gerarchico.xlsx`, generato da
`excel_cluster` e sovrascritto a ogni esecuzione: non va modificato a mano.
Struttura, numerazione e colori sono quelli dell'Excel dei macronutrienti.

## Fogli

- **Storia**: una riga per K con cluster diviso, numerosità del cluster diviso,
  del figlio che conserva il numero e del nuovo cluster, distanza coseno, W prima
  e dopo, riduzione di W, R².
- **K=2 … K=65** (65 fogli in tutto, con la Storia):
  - righe 1–3: divisione che ha prodotto la partizione, variazione di W, R²;
  - colonne A–D: elenco delle chiavi (cluster colorato, id, nome, numero di
    alimenti), ordinate per cluster e nome;
  - colonne F–N: riepilogo per cluster con chiavi, alimenti, varianza e
    deviazione standard intragruppo, similarità coseno media, chiave
    rappresentativa e sua similarità al centroide, origine (invariato, resta dopo
    la divisione, nuovo).

## Verifiche prima della scrittura

- a ogni K ogni chiave compare in un solo cluster;
- tra K − 1 e K cambia un solo cluster, che si divide nel cluster stesso e nel
  nuovo cluster K; il numero resta al figlio più numeroso;
- le composizioni coincidono con `fusioni_clustering.csv` della stessa cartella.
  Se il CSV manca l'Excel viene scritto e la mancanza segnalata; se differisce
  (dati cambiati dall'ultimo clustering) l'Excel non viene scritto.
