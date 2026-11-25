# Indicatori

## Indicatori delle fusioni

Gli stessi del [clustering dei macronutrienti](../../analisi_macronutrienti/clustering_gerarchico/03_indicatori.md),
una riga per fusione in `fusioni_clustering.csv`:

- distanza di fusione (qui **coseno**) e sue variazioni assolute e percentuali;
- varianza intracluster W, sue variazioni, varianza tra cluster B, varianza totale T;
- composizione della partizione (id delle chiavi e nomi) e numerosità;
- bilanciamento: media, deviazione standard, minimo, massimo e coefficiente di
  variazione delle numerosità.

## Indicatori dei cluster

Per ogni cluster di ogni partizione (K = 2..65), in `riepilogo.json` e nell'Excel:

| Indicatore | Definizione |
| --- | --- |
| Chiavi | numero di chiavi nel cluster |
| Alimenti | somma degli alimenti collegati alle chiavi del cluster |
| Varianza totale intragruppo | (1/n_k) · Σ ‖x_i − c_k‖² sui vettori a norma 1; W = Σ (n_k / n) · varianza |
| Deviazione standard totale intragruppo | radice della varianza |
| Similarità coseno media | media del coseno tra tutte le coppie del cluster; vuota per un cluster di una chiave |
| Chiave rappresentativa | la chiave con il coseno più alto rispetto al centroide (normalizzato) |
| Similarità del rappresentante | quel coseno |

Le 2560 dimensioni dell'embedding non hanno un significato proprio: medie e
varianze per dimensione, presenti nell'Excel dei macronutrienti per ogni
nutriente, qui non sono riportate.

## Similarità tra tutte le coppie

`riepilogo.json` contiene la distribuzione delle similarità coseno tra tutte le
coppie di chiavi (minimo, quartili, mediana, media, massimo, deviazione
standard): è il termine di confronto per leggere la similarità media dei cluster.
