# Analisi delle componenti principali (PCA) sui minerali

Questa analisi descrive come gli alimenti non cotti dell'anagrafica CREA si
dispongono rispetto a cinque minerali: calcio, ferro, fosforo, potassio e
sodio. È costruita come la [PCA dei macronutrienti](../../analisi_macronutrienti/pca/README.md),
con due differenze di metodo:

- i minerali sono **standardizzati** (PCA sulla matrice di correlazione),
  perché in mg hanno scale molto diverse;
- **non c'è imputazione**: si usano solo gli alimenti con tutti e cinque i
  valori.

Il modulo è in [`analisi/minerali/pca/`](../../../analisi/minerali/pca/) e legge
i dati direttamente dal database, in sola lettura.

## Stato attuale

- Versione 1: cinque variabili (mg per 100 g) standardizzate,
  `sklearn.decomposition.PCA` con tutte e cinque le componenti.
- Alimenti: 900 in anagrafica, 121 cotti esclusi, 779 non cotti, **484 usati**;
  295 esclusi per dati (106 senza alcun minerale, 189 con almeno uno dei cinque
  mancante).
- PC1 spiega il 40,3 % della varianza, PC1 + PC2 il 63,5 %, le prime tre l'82,7 %.
- Varianza totale = 5 (numero di minerali), uguale alla somma delle varianze spiegate.
- Output dell'ultima esecuzione (25 novembre 2026): biplot PC1–PC2, biplot 3D
  interattivo PC1–PC2–PC3 (HTML), grafico della varianza spiegata, CSV dei
  punteggi e delle componenti, riepilogo, errori.

## Indice

1. [Obiettivo e dati](01_obiettivo_e_dati.md): alimenti, variabili, copertura,
   tracce, esclusioni.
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
python -m analisi.minerali.pca.pca
python -m pytest tests/analisi/minerali/pca -q
```

## Componenti principali

```text
analisi/minerali/pca/caricamento.py
analisi/minerali/pca/calcolo.py
analisi/minerali/pca/grafici.py
analisi/minerali/pca/pca.py
tests/analisi/minerali/pca/
data/analysis/minerali/pca/
```
