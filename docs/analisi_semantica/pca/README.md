# PCA semantica delle chiavi

Analisi delle componenti principali degli embedding delle chiavi degli alimenti
(nome + descrizione del sapore). Serve a capire **quante dimensioni** servono
davvero per descrivere gli embedding, non a interpretare le singole componenti:
per questo non c'è biplot (frecce dei loadings), ma i grafici della varianza
spiegata e una proiezione 3D interattiva delle chiavi su PC1–PC3.

Segue la [PCA dei macronutrienti](../../analisi_macronutrienti/pca/README.md),
di cui riusa il calcolo (`esegui_pca`), e legge gli embedding come il
[clustering gerarchico semantico](../clustering_gerarchico/README.md)
(`carica_embedding_chiavi`, database in sola lettura).

Il modulo è in [`analisi/semantica/pca/`](../../../analisi/semantica/pca/), gli
output in `data/analysis/semantica/pca/`.

## Stato attuale

- Esecuzione del 25 novembre 2026: 464 chiavi (899 alimenti), modello
  `qwen3-embedding:4b`, 2560 dimensioni, 464 componenti.
- Esclusa "Dolce verde" (senza descrizione, 1 alimento).
- Varianza cumulata: **80 % con 92 componenti, 90 % con 159, 95 % con 226**.

## Indice

1. [Obiettivo e dati](01_obiettivo_e_dati.md)
2. [Metodo](02_metodo.md)
3. [Risultati](03_risultati.md)
4. [Limiti e sviluppi](04_limiti_e_sviluppi.md)
5. [Esecuzione e output](05_esecuzione_e_output.md)
6. [Test](06_test.md)

A ogni nuova esecuzione vanno aggiornati questo stato e i [Risultati](03_risultati.md).

## Comandi rapidi

```bash
python -m analisi.semantica.pca.pca
python -m pytest tests/analisi/semantica/pca -q
```
