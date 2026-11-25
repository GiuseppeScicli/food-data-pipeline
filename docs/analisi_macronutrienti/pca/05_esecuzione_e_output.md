# Esecuzione e output

## Esecuzione

Dalla radice del repository, con l'ambiente del progetto attivo (servono
`scikit-learn` e `plotly`, presenti in `requirements.txt`) e `DATABASE_URL` configurata.
La lettura avviene in una transazione di sola lettura.

```bash
python -m analisi.macro.pca.pca
python -m analisi.macro.pca.pca --cartella-output <cartella>
```

L'output predefinito è `data/analysis/macronutrienti/pca/`, esclusa da Git come
tutta la cartella `data/`. Una nuova esecuzione sovrascrive i file della stessa
cartella.

## Struttura del modulo

| File | Responsabilità |
|---|---|
| `caricamento.py` | Lettura in sola lettura riusando query e conversioni del caricamento del clustering (senza modificarlo): non cotti, tracce, valori da imputare, esclusioni con motivo. Restituisce `DatiPCA`. |
| `calcolo.py` | Imputazione per mediana di categoria, PCA con controllo della varianza, fattore di scala delle frecce, gruppi di punti da etichettare. |
| `grafici.py` | Biplot PC1–PC2 (con controllo delle sovrapposizioni tra etichette) e grafico della varianza spiegata. |
| `grafici_interattivi.py` | Biplot 3D PC1–PC2–PC3 in HTML con Plotly. |
| `pca.py` | Orchestrazione, scrittura di CSV e JSON, riga di comando. |

Il calcolo (`esegui_analisi_pca`) riceve i dati già caricati e non accede al
database: si può usare e testare con qualsiasi tabella alimenti × nutrienti.

## File prodotti

| File | Contenuto |
|---|---|
| `punteggi.csv` | Una riga per alimento: codice, nome, categoria, `fibra_imputata` (vero/falso), i cinque valori usati (fibra già imputata), punteggi `PC1`..`PC5`. |
| `componenti.csv` | Una riga per componente: varianza spiegata, percentuale e percentuale cumulata, una colonna `loading <nutriente>` per nutriente. |
| `loadings.xlsx` | Per confrontare le componenti: foglio `Loadings` con una riga per nutriente e una colonna per componente (% di varianza sotto il nome, celle colorate in base al valore assoluto) e foglio `Varianza`. Fasce dei loadings: 1, 1,5 e 2 volte 1/√p (massimo 0,95). Stessi valori di `componenti.csv`; non c'è il foglio `Correlazioni` perché la PCA non è standardizzata. |
| `errori.json` | Alimenti esclusi per dati, con conteggio per motivo e descrizione dei motivi. |
| `riepilogo.json` | `stato` (`completato`, `non_eseguito`, `fallito`) e `motivo`; parametri; conteggi; `imputazione` (mediane per categoria, valori imputati); `statistiche_descrittive`; `risultati` (varianza totale, controllo, varianza e loadings per componente, medie); `biplot` (fattore delle frecce, gruppi etichettati); `biplot_3d` (creato o no, fattore delle frecce); percorsi. Scritto anche in caso di errore. |
| `grafici/biplot_pc1_pc2.png` | Biplot di PC1 e PC2 ([come è costruito](02_metodo.md#biplot-pc1pc2)). |
| `grafici/biplot_3d_pc1_pc2_pc3.html` | Biplot 3D interattivo di PC1, PC2 e PC3, file autonomo da aprire nel browser ([come è costruito](02_metodo.md#biplot-3d-pc1pc2pc3)). |
| `grafici/varianza_spiegata.png` | Varianza spiegata per componente e cumulata, da 1 a 5 componenti. |

---

[Indice della PCA](README.md)
