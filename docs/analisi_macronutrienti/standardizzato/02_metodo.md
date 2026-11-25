# Metodo

## Standardizzazione

z = (x − media) / deviazione standard, con denominatore n − 1: è la funzione
`standardizza` della PCA dei minerali, la stessa usata per minerali, aminoacidi
e vitamine. Media e deviazione standard di ogni nutriente sono nel campo
`standardizzazione` di ogni `riepilogo.json`. PCA, gerarchico, k-means e
confronto usano gli stessi valori standardizzati, calcolati una volta in
`DatiMacroStandardizzati` ([`caricamento.py`](../../../analisi/macro/standardizzato/caricamento.py)).

## Riuso del codice in grammi

Le analisi standardizzate non duplicano i calcoli:

| Analisi | Calcolo riusato |
|---|---|
| PCA | `esegui_pca_standardizzata` (minerali), grafici della PCA in grammi con titoli e note propri |
| Gerarchico | `calcola_linkage`, `ricostruisci_fusioni_cluster`, grafici e dendrogrammi del gerarchico in grammi |
| K-means | `partizioni_kmeans` (stessi parametri: k-means++, n_init 50, random_state 42, numerazione con assegnazione ungherese), CSV e grafici del k-means in grammi |
| Confronto | `esegui_confronto` del confronto in grammi, applicato a `come_dati_z()`: gli stessi alimenti con le colonne "Proteine (z)", "Lipidi (z)", "Carboidrati disponibili (z)" |

Per il confronto, `esegui_confronto` ha tre argomenti facoltativi
(`descrizione_valori`, `nota_3d`, `riepilogo_aggiuntivo`) che dichiarano i
valori standardizzati nei metadati dell'Excel, nella pagina 3D e nel riepilogo.
I valori predefiniti lasciano invariato il confronto in grammi.

## Indicatori

Varianza intracluster W, varianza tra cluster B, R² e scomposizione T = W + B
sono quelli del clustering in grammi, calcolati sui valori standardizzati. Con
il divisore n, la varianza totale è (n − 1) / n × 3. Nella PCA la varianza
totale (divisore n − 1) è 3 e la varianza spiegata di una componente è il suo
autovalore della matrice di correlazione.

## Excel

Gli Excel del gerarchico e del k-means hanno la struttura di quelli in grammi
(foglio "Storia" o "Riepilogo", un foglio per K, stessi colori e numerazione).
Come per i minerali, il foglio di ogni K riporta:

- per alimento: categoria, valori standardizzati e valori in g per 100 g;
- per cluster: numerosità, medie e varianze dei valori standardizzati
  (varianze di popolazione, coerenti con W), varianza e deviazione standard
  totali intragruppo, medie in g per 100 g per leggere i cluster nelle unità CREA.

L'Excel degli abbinamenti del confronto riporta i valori standardizzati.

## Grafici 3D

I grafici 3D del k-means e del confronto mostrano i valori standardizzati,
negativi compresi: gli assi partono dal minimo (con un margine del 5 %) invece
che da 0. Con valori non negativi, come i grammi, gli assi partono ancora da 0
(`intervalli_assi`).
