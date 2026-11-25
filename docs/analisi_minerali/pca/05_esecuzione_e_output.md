# Esecuzione e output

## Esecuzione

Dalla radice del repository, con l'ambiente del progetto attivo (servono
`scikit-learn` e `plotly`, presenti in `requirements.txt`) e `DATABASE_URL`
configurata. La lettura avviene in una transazione di sola lettura.

```bash
python -m analisi.minerali.pca.pca
python -m analisi.minerali.pca.pca --cartella-output <cartella>
```

L'output predefinito è `data/analysis/minerali/pca/`, esclusa da Git come
tutta la cartella `data/`. Una nuova esecuzione sovrascrive i file della stessa
cartella.

## Struttura del modulo

| File | Responsabilità |
|---|---|
| `caricamento.py` | Lettura in sola lettura di minerali, alimenti e corpominerali; riusa conversione dei valori, tracce e codici dei motivi del caricamento dei macronutrienti. Restituisce `DatiPCAMinerali`. |
| `calcolo.py` | Standardizzazione; PCA (riusa `esegui_pca` dei macronutrienti) con controllo che la varianza totale sia il numero di minerali; correlazioni minerale–componente. |
| `grafici.py` | Biplot PC1–PC2, biplot 3D e grafico della varianza: riusa i grafici della PCA dei macronutrienti cambiando titoli e note. |
| `pca.py` | Orchestrazione, scrittura di CSV e JSON, riga di comando. |

Per le note dei grafici, `biplot` (`analisi/macro/pca/grafici.py`) e
`biplot_3d` (`analisi/macro/pca/grafici_interattivi.py`) hanno un parametro
opzionale `nota_valori`; il valore predefinito è il testo di prima, quindi i
grafici della PCA dei macronutrienti non cambiano.

## File prodotti

| File | Contenuto |
|---|---|
| `punteggi.csv` | Una riga per alimento: codice, nome, categoria, i cinque valori in mg (tracce = 0,0001), i cinque valori standardizzati (`z <minerale>`), punteggi `PC1`..`PC5`. |
| `componenti.csv` | Una riga per componente: varianza spiegata (autovalore), percentuale e cumulata, `loading <minerale>` e `correlazione <minerale>`. |
| `loadings.xlsx` | Per confrontare le componenti: fogli `Loadings` e `Correlazioni` con una riga per minerale e una colonna per componente (sotto il nome, la % di varianza spiegata; celle colorate in base al valore assoluto) e foglio `Varianza`. Fasce: correlazioni 0,3 / 0,5 / 0,7; loadings 1, 1,5 e 2 volte 1/√p (massimo 0,95), perché la loro scala dipende dal numero di variabili. Stessi valori di `componenti.csv`. |
| `errori.json` | Alimenti esclusi: una voce per valore problematico (una sola per gli alimenti senza corpominerale), conteggi per motivo, per alimento e per minerale. |
| `riepilogo.json` | `stato` e `motivo`; parametri; conteggi (anche alimenti usati per categoria); `statistiche_descrittive` (con la quota di varianza che ogni minerale avrebbe senza standardizzazione); `standardizzazione` (medie e deviazioni standard); `matrice_correlazione`; `risultati`; `biplot`; `biplot_3d`; percorsi. Scritto anche in caso di errore. |
| `grafici/biplot_pc1_pc2.png` | Biplot di PC1 e PC2. |
| `grafici/biplot_3d_pc1_pc2_pc3.html` | Biplot 3D interattivo, file autonomo da aprire nel browser. |
| `grafici/varianza_spiegata.png` | Varianza spiegata per componente e cumulata. |

---

[Indice della PCA](README.md)
