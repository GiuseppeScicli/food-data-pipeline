# Analisi delle componenti principali (PCA) sugli aminoacidi essenziali

Questa analisi descrive come gli alimenti non cotti dell'anagrafica CREA si
dispongono rispetto al profilo degli aminoacidi essenziali: nove variabili, in
g per 100 g di proteine. È costruita come la
[PCA dei minerali](../../analisi_minerali/pca/README.md), a sua volta derivata
dalla [PCA dei macronutrienti](../../analisi_macronutrienti/pca/README.md):

- le variabili sono **standardizzate** (PCA sulla matrice di correlazione);
- **non c'è imputazione**: si usano solo gli alimenti con tutte le componenti;
- le **tracce** valgono 0,0001 come nei macronutrienti.

Il modulo è in [`analisi/aminoacidi/pca/`](../../../analisi/aminoacidi/pca/) e
legge i dati direttamente dal database, in sola lettura.

## Stato attuale

- Versione 2: nove variabili standardizzate (sette aminoacidi e due somme),
  `sklearn.decomposition.PCA` con tutte e nove le componenti, **bevande
  alcoliche escluse** (proteine in tracce: profilo non definito).
- Alimenti: 900 in anagrafica, 121 cotti esclusi, 779 non cotti, 13 bevande
  alcoliche escluse per categoria, **142 usati**; 624 esclusi per dati (587
  senza alcun aminoacido, 37 con almeno una componente mancante).
- PC1 spiega il 36,8 % della varianza, PC1 + PC2 il 53,9 %, le prime tre il
  66,4 %. PC1 separa frutta e verdure poco proteiche da uova, latte, carni e
  pesce; PC2 è la lisina (proteine animali) contro i cereali.
- Varianza totale = 9 (numero di variabili), uguale alla somma delle varianze spiegate.
- Output dell'ultima esecuzione (25 novembre 2026): biplot PC1–PC2, biplot 3D
  interattivo PC1–PC2–PC3 (HTML), grafico della varianza spiegata, CSV dei
  punteggi e delle componenti, riepilogo, errori.

## Indice

1. [Obiettivo e dati](01_obiettivo_e_dati.md): alimenti, variabili, somme,
   tracce, esclusioni, copertura.
2. [Metodo](02_metodo.md): standardizzazione, PCA, controlli, grafici.
3. [Risultati dell'esecuzione](03_risultati.md): varianza spiegata, componenti,
   lettura del biplot.
4. [Limiti e possibili estensioni](04_limiti_e_sviluppi.md), con la storia
   delle versioni.
5. [Esecuzione e output](05_esecuzione_e_output.md): comando, struttura del
   modulo, file prodotti.
6. [Test](06_test.md).

A ogni nuova esecuzione vanno aggiornati questo stato e [Risultati](03_risultati.md).

## Comandi rapidi

```bash
python -m analisi.aminoacidi.pca.pca
python -m pytest tests/analisi/aminoacidi -q
```

## Componenti principali

```text
analisi/aminoacidi/caricamento.py
analisi/aminoacidi/comune.py
analisi/aminoacidi/pca/grafici.py
analisi/aminoacidi/pca/pca.py
tests/analisi/aminoacidi/
data/analysis/aminoacidi/pca/
```
