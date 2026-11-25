# Esecuzione e output

## Comando

Dalla radice del repository, con `DATABASE_URL` configurata (`.env`):

```bash
python -m analisi.aminoacidi.pca.pca
python -m analisi.aminoacidi.pca.pca --cartella-output <dir>
```

Il database è letto in sola lettura (`SET TRANSACTION READ ONLY` su
PostgreSQL). A fine esecuzione stampa alimenti usati, esclusi, quota di PC1 e
di PC1 + PC2 e la cartella di output.

## Struttura del modulo

| File | Ruolo |
|---|---|
| `analisi/aminoacidi/caricamento.py` | Lettura, somme, tracce, esclusioni (condiviso con il clustering). |
| `analisi/aminoacidi/comune.py` | Adattamenti agli aminoacidi delle funzioni comuni (`errori.json`, statistiche descrittive, standardizzazione) e descrizione degli alimenti con sole tracce (condiviso con clustering e confronto). |
| `analisi/comune/output.py`, `analisi/comune/statistiche.py` | Funzioni comuni a minerali e aminoacidi: JSON, file degli errori, statistiche descrittive, parametri di standardizzazione. |
| `analisi/aminoacidi/pca/grafici.py` | Titoli e note dei grafici; il disegno è quello dei macronutrienti. |
| `analisi/aminoacidi/pca/pca.py` | Orchestrazione, CSV, riepilogo, riga di comando. |

Riusati senza modifiche: `_converti` e le costanti del caricamento dei
macronutrienti, `standardizza` ed `esegui_pca_standardizzata` della PCA dei
minerali, `biplot`, `biplot_3d` e `grafico_varianza_spiegata` della PCA dei
macronutrienti.

## File prodotti

In `data/analysis/aminoacidi/pca/` (ignorata da Git, come tutto `data/`):

| File | Contenuto |
|---|---|
| `punteggi.csv` | Per alimento: codice, nome, categoria, valori originali, valori standardizzati (`z <variabile>`), punteggi PC1..PC9. |
| `componenti.csv` | Per componente: varianza spiegata, percentuali, `loading <variabile>`, `correlazione <variabile>`. |
| `loadings.xlsx` | Per confrontare le componenti: fogli `Loadings` e `Correlazioni` (una riga per variabile, una colonna per componente, % di varianza sotto il nome, celle colorate in base al valore assoluto) e foglio `Varianza`. Fasce: correlazioni 0,3 / 0,5 / 0,7; loadings 1, 1,5 e 2 volte 1/√p (massimo 0,95), perché la loro scala dipende dal numero di variabili. Stessi valori di `componenti.csv`. |
| `errori.json` | Alimenti esclusi: una voce per valore problematico, con aminoacido, motivo e valore originale; conteggi per motivo e per aminoacido. |
| `riepilogo.json` | Stato (`completato`, `non_eseguito`, `fallito`), parametri, conteggi (con `categorie_escluse` e `numero_alimenti_esclusi_per_categoria`), tracce, alimenti con sole tracce, statistiche descrittive (con mediana e alimenti con tracce per variabile, come nei minerali), standardizzazione, matrice di correlazione, risultati, gruppi etichettati del biplot. |
| `grafici/biplot_pc1_pc2.png` | Biplot PC1–PC2. |
| `grafici/biplot_3d_pc1_pc2_pc3.html` | Biplot 3D interattivo. |
| `grafici/varianza_spiegata.png` | Varianza spiegata e cumulata. |

`riepilogo.json` è scritto anche se l'esecuzione si interrompe, con lo stato e
il motivo.

---

[Indice della PCA](README.md)
