# Analisi delle componenti principali (PCA) sulle vitamine

Questa analisi descrive come gli alimenti non cotti dell'anagrafica CREA si
dispongono rispetto a cinque vitamine: tiamina, riboflavina, niacina, Vitamina
A retinolo equivalente e Vitamina C, per 100 g di parte edibile. È costruita
come le PCA di [minerali](../../analisi_minerali/pca/README.md) e
[aminoacidi](../../analisi_aminoacidi/pca/README.md):

- le variabili sono **standardizzate** (PCA sulla matrice di correlazione),
  senza trasformazioni preliminari;
- **non c'è imputazione**: si usano solo gli alimenti con tutte e cinque le vitamine;
- le **tracce** valgono 0,0001 come nelle altre analisi;
- **nessuna categoria è esclusa**.

Il modulo è in [`analisi/vitamine/pca/`](../../../analisi/vitamine/pca/) e
legge i dati direttamente dal database, in sola lettura.

## Stato attuale

- Versione 1: cinque vitamine standardizzate, `sklearn.decomposition.PCA` con
  tutte e cinque le componenti.
- Alimenti: 900 in anagrafica, 121 cotti esclusi, 779 non cotti, **433 usati**;
  346 esclusi per dati (72 senza alcuna vitamina, 274 con almeno una delle
  cinque mancante).
- PC1 spiega il 41,3 % della varianza, PC1 + PC2 il 65,7 %, le prime tre
  l'83,2 %. PC1 (vitamine B e A) è dominata dai fegati; PC2 oppone vitamine C
  e A a tiamina e niacina, cioè vegetali freschi contro cereali e carni.
- Varianza totale = 5 (numero di variabili), uguale alla somma delle varianze spiegate.
- Output dell'ultima esecuzione (25 novembre 2026): biplot PC1–PC2, biplot 3D
  interattivo PC1–PC2–PC3 (HTML), grafico della varianza spiegata, CSV dei
  punteggi e delle componenti, riepilogo, errori.

## Indice

1. [Obiettivo e dati](01_obiettivo_e_dati.md): alimenti, variabili e loro
   copertura, tracce, esclusioni.
2. [Metodo](02_metodo.md): standardizzazione, PCA, controlli, grafici.
3. [Risultati dell'esecuzione](03_risultati.md): distribuzioni, varianza
   spiegata, componenti, lettura del biplot.
4. [Limiti e possibili estensioni](04_limiti_e_sviluppi.md), con la storia
   delle versioni.
5. [Esecuzione e output](05_esecuzione_e_output.md): comando, struttura del
   modulo, file prodotti.
6. [Test](06_test.md).

A ogni nuova esecuzione vanno aggiornati questo stato e [Risultati](03_risultati.md).

## Comandi rapidi

```bash
python -m analisi.vitamine.pca.pca
python -m pytest tests/analisi/vitamine -q
```

## Componenti principali

```text
analisi/vitamine/caricamento.py
analisi/vitamine/comune.py
analisi/vitamine/pca/grafici.py
analisi/vitamine/pca/pca.py
tests/analisi/vitamine/
data/analysis/vitamine/pca/
```
