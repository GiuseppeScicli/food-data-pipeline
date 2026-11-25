# PCA in grammi: i tre macronutrienti definiscono il profilo nutrizionale

## Obiettivo di questa analisi nel racconto

La PCA **non standardizzata** serve a **dimostrare** una tesi: proteine, lipidi
e carboidrati disponibili sono le grandezze che definiscono il profilo
nutrizionale di un alimento. Le altre due variabili quantitative disponibili per
tutti, alcool e fibra, contano pochissimo. Per questo il clustering usa solo i
tre macronutrienti.

La dimostrazione funziona proprio perché i valori **non** sono standardizzati:
in grammi per 100 g ogni nutriente pesa per quanto varia davvero negli alimenti.
Una variabile che varia poco non può "rubare" una componente.

## Dati

- 779 alimenti non cotti, **bevande alcoliche comprese**: senza di loro
  l'alcool sarebbe diverso da zero per un solo alimento.
- 5 variabili in g/100 g: proteine, lipidi, carboidrati disponibili, alcool,
  fibra totale.
- 24 valori di fibra imputati con la mediana della categoria. È l'unica
  imputazione del progetto, accettabile perché la fibra pesa circa l'1 % della
  varianza.

## Risultati

### Peso di ogni nutriente nella varianza totale

| Nutriente | Media (g) | Dev. standard (g) | Quota della varianza |
|---|---:|---:|---:|
| Carboidrati disponibili | 15,8 | 23,9 | **54,0 %** |
| Lipidi | 11,5 | 19,1 | **34,4 %** |
| Proteine | 11,0 | 10,0 | **9,5 %** |
| Fibra totale | 1,9 | 3,7 | 1,3 % |
| Alcool | 0,3 | 2,7 | 0,7 % |

### Componenti

| Componente | Varianza spiegata | Cumulata | Coincide con |
|---|---:|---:|---|
| PC1 | 56,7 % | 56,7 % | carboidrati (loading 0,95) |
| PC2 | 32,5 % | 89,2 % | lipidi (0,96) |
| PC3 | 9,0 % | **98,2 %** | proteine (0,99) |
| PC4 | 1,1 % | 99,3 % | fibra (0,99) |
| PC5 | 0,7 % | 100 % | alcool (0,99) |

## Interpretazione

1. **Tre componenti spiegano il 98,2 % della variabilità, e ognuna coincide
   quasi con un solo macronutriente.** È la dimostrazione cercata: lo spazio
   nutrizionale degli alimenti è, di fatto, tridimensionale, e le sue tre
   dimensioni sono proteine, lipidi e carboidrati. Fibra e alcool insieme
   aggiungono meno del 2 %.
2. **L'ordine delle componenti segue l'ordine delle varianze**: prima i
   carboidrati, poi i lipidi, poi le proteine. Le proteine contano meno non
   perché siano meno importanti dal punto di vista nutrizionale, ma perché
   variano meno in grammi (deviazione standard 10 g contro 24 g dei
   carboidrati). È il motivo per cui è stata fatta anche l'analisi
   standardizzata (vedi [PCA standardizzata](04_pca_standardizzata.md)).
3. **Il biplot ha la forma di una V**:
   - a destra, lungo i carboidrati: cereali (punteggio medio PC1 ≈ 48), dolci,
     fino a zucchero, fecola e frutta disidratata;
   - in alto a sinistra, lungo i lipidi: oli e grassi (PC2 ≈ 76), frutta secca,
     burro e margarine;
   - **al vertice**: gli alimenti ricchi d'acqua, con valori bassi di tutto
     (verdura, frutta fresca, pesce e carni fresche, bevande alcoliche);
   - lungo il braccio sinistro: carni conservate, formaggi, uova, cioè alimenti
     sia grassi sia proteici;
   - i dolci stanno tra i due bracci, perché hanno sia carboidrati sia grassi.
4. **La terza dimensione (proteine) separa ciò che il piano schiaccia**:
   nel biplot 3D si staccano verso l'alto l'isolato proteico di soia
   (PC3 ≈ 75), lo stoccafisso (≈ 68), l'uovo in polvere, ciccioli e bottarga.
   Il braccio "formaggi e salumi" si solleva: sono alimenti ricchi sia di grassi
   sia di proteine.
5. **Effetto acqua (contenuto, non profilo).** In grammi un alimento acquoso ha
   tutti i valori bassi e finisce al vertice, qualunque sia la ripartizione dei
   suoi nutrienti: pesce magro e zucchine sono vicini. È il limite principale
   dell'analisi in grammi e anticipa il comportamento del clustering.

## Messaggio per la slide

> "Il 98 % delle differenze nutrizionali tra 779 alimenti si spiega con tre
> sole grandezze: carboidrati, lipidi e proteine. Fibra e alcool aggiungono
> meno del 2 %."

## Materiale per la presentazione

| Slide | Elemento | Percorso | Cosa evidenziare |
|---|---|---|---|
| Tesi: i 3 macro bastano | Grafico della varianza spiegata | `data/analysis/macronutrienti/pca/grafici/varianza_spiegata.png` | La cumulata che arriva al 98 % alla terza componente; le ultime due barre quasi invisibili |
| Tesi: i 3 macro bastano | Tabella delle componenti (versione ridotta: componente, %, nutriente) | Tabella "Componenti" qui sopra, oppure foglio `Loadings` di `data/analysis/macronutrienti/pca/loadings.xlsx` | La diagonale di loadings ≈ 0,95–0,99: una componente = un nutriente |
| Peso dei nutrienti | Tabella delle quote di varianza | Tabella "Peso di ogni nutriente" | Le proteine al 9,5 %: prepara il confronto con lo standardizzato |
| La mappa degli alimenti | Biplot PC1–PC2 | `data/analysis/macronutrienti/pca/grafici/biplot_pc1_pc2.png` | La forma a V: annotare a mano i bracci "carboidrati" e "grassi" e il vertice "acquosi" |
| (demo dal vivo o video) | Biplot 3D interattivo | `data/analysis/macronutrienti/pca/grafici/biplot_3d_pc1_pc2_pc3.html` | Ruotare per mostrare gli alimenti proteici che si staccano su PC3. In PowerPoint serve uno screenshot o una registrazione dello schermo |

Fonte: [Risultati della PCA dei macronutrienti](../../analisi_macronutrienti/pca/03_risultati.md).

---

[Indice dei macronutrienti](README.md) · Successivo: [Clustering in grammi](02_clustering_grammi.md)
