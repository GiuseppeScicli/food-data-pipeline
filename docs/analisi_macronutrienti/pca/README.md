# Analisi delle componenti principali (PCA) sui macronutrienti

Questa analisi descrive come gli alimenti non cotti dell'anagrafica CREA si
dispongono rispetto a cinque macronutrienti (proteine, lipidi, carboidrati
disponibili, alcool, fibra totale). Usa un'analisi delle componenti principali
sui valori in grammi, senza standardizzazione. La documentazione descrive le
**scelte statistiche** con le loro motivazioni e i loro limiti, come leggere i
**grafici** e l'**uso tecnico** del modulo.

Il modulo è in [`analisi/macro/pca/`](../../../analisi/macro/pca/) e legge i dati
direttamente dal database, in sola lettura, con le stesse regole di base del
[clustering gerarchico](../clustering_gerarchico/README.md) (alimenti non cotti,
tracce, motivi di esclusione).

## Stato attuale

- Versione 2: cinque variabili (g per 100 g), dati centrati e non scalati,
  `sklearn.decomposition.PCA` con tutte e cinque le componenti.
- Alimenti: 900 in anagrafica, 121 cotti esclusi, **779 usati** (bevande
  alcoliche comprese), nessuno escluso per dati mancanti.
- Fibra totale imputata per **24 alimenti** con la mediana della loro categoria.
- PC1 spiega il 56,7 % della varianza, PC1 + PC2 l'89,2 %, le prime tre il 98,2 %.
- Somma delle varianze spiegate uguale alla varianza totale (scarto 4,5 · 10⁻¹³).
- Output dell'ultima esecuzione (23 novembre 2026): biplot PC1–PC2, biplot 3D
  interattivo PC1–PC2–PC3 (HTML), grafico della varianza spiegata, CSV dei
  punteggi e delle componenti, riepilogo.

## Indice

1. [Obiettivo e dati](01_obiettivo_e_dati.md): alimenti, variabili, tracce,
   dati mancanti e imputazione.
2. [Metodo](02_metodo.md): nessuna standardizzazione, PCA con scikit-learn,
   controllo della varianza, costruzione del biplot e del biplot 3D.
3. [Risultati dell'esecuzione](03_risultati.md): varianza spiegata, loadings,
   lettura del biplot e del biplot 3D, imputazioni.
4. [Limiti e possibili estensioni](04_limiti_e_sviluppi.md), con la storia
   delle versioni.
5. [Esecuzione e output](05_esecuzione_e_output.md): comando, struttura del
   modulo, file prodotti.
6. [Test](06_test.md).

I file da 1 a 4 descrivono le scelte e i risultati; i file 5 e 6 l'uso del
modulo. A ogni nuova esecuzione vanno aggiornati questo stato e
[Risultati](03_risultati.md); se cambiano le scelte, anche la storia delle versioni.

## Comandi rapidi

```bash
python -m analisi.macro.pca.pca
python -m pytest tests/analisi/macro/pca -q
```

## Componenti principali

```text
analisi/macro/pca/caricamento.py
analisi/macro/pca/calcolo.py
analisi/macro/pca/grafici.py
analisi/macro/pca/grafici_interattivi.py
analisi/macro/pca/pca.py
tests/analisi/macro/pca/
data/analysis/macronutrienti/pca/
```
