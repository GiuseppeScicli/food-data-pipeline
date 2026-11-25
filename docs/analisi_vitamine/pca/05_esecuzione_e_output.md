# Esecuzione e output

## Comando

Dalla radice del repository, con `DATABASE_URL` configurata (`.env`):

```bash
python -m analisi.vitamine.pca.pca
python -m analisi.vitamine.pca.pca --cartella-output <dir>
```

Il database è letto in sola lettura (`SET TRANSACTION READ ONLY` su
PostgreSQL). A fine esecuzione stampa alimenti usati, esclusi, quota di PC1 e
di PC1 + PC2 e la cartella di output.

## Struttura del modulo

| File | Ruolo |
|---|---|
| `analisi/vitamine/caricamento.py` | Lettura, tracce, esclusioni (condiviso con il clustering). |
| `analisi/vitamine/comune.py` | Adattamenti alle vitamine delle funzioni comuni (`errori.json` con `conteggio_per_vitamina`, statistiche descrittive, standardizzazione), etichette con l'unità per 100 g (`etichetta_per_100g`) e descrizione degli alimenti con sole tracce (condiviso con clustering e confronto). |
| `analisi/comune/output.py`, `analisi/comune/statistiche.py` | Funzioni comuni a minerali, aminoacidi e vitamine: JSON, file degli errori, statistiche descrittive, parametri di standardizzazione. Usate senza modifiche. |
| `analisi/vitamine/pca/grafici.py` | Titoli e note dei grafici; il disegno è quello dei macronutrienti. |
| `analisi/vitamine/pca/pca.py` | Orchestrazione, CSV, riepilogo, riga di comando. |

Riusati senza modifiche: `_converti` e le costanti del caricamento dei
macronutrienti, `standardizza` ed `esegui_pca_standardizzata` della PCA dei
minerali, `biplot`, `biplot_3d` e `grafico_varianza_spiegata` della PCA dei
macronutrienti.

## File prodotti

In `data/analysis/vitamine/pca/` (ignorata da Git, come tutto `data/`):

| File | Contenuto |
|---|---|
| `punteggi.csv` | Per alimento: codice, nome, categoria, valori originali, valori standardizzati (`z <vitamina>`), punteggi PC1..PC5. |
| `componenti.csv` | Per componente: varianza spiegata, percentuali, `loading <vitamina>`, `correlazione <vitamina>`. |
| `loadings.xlsx` | Per confrontare le componenti: fogli `Loadings` e `Correlazioni` (una riga per vitamina, una colonna per componente, % di varianza sotto il nome, celle colorate in base al valore assoluto) e foglio `Varianza`. Fasce: correlazioni 0,3 / 0,5 / 0,7; loadings 1, 1,5 e 2 volte 1/√p (massimo 0,95), perché la loro scala dipende dal numero di variabili. Stessi valori di `componenti.csv`. |
| `errori.json` | Alimenti esclusi: una voce per valore problematico, con vitamina, motivo e valore originale; conteggi per motivo e per vitamina. |
| `riepilogo.json` | Stato (`completato`, `non_eseguito`, `fallito`), parametri, conteggi, tracce per vitamina (`alimenti_con_tracce_per_vitamina`), alimenti con sole tracce, statistiche descrittive, standardizzazione, matrice di correlazione, risultati, gruppi etichettati del biplot. |
| `grafici/biplot_pc1_pc2.png` | Biplot PC1–PC2. |
| `grafici/biplot_3d_pc1_pc2_pc3.html` | Biplot 3D interattivo. |
| `grafici/varianza_spiegata.png` | Varianza spiegata e cumulata. |

`riepilogo.json` è scritto anche se l'esecuzione si interrompe, con lo stato e
il motivo.

---

[Indice della PCA](README.md)
