# Grafico 3D interattivo

File: `data/analysis/macronutrienti/clustering_kmeans/grafici/kmeans_3d_K2_K16.html`
(Plotly, sul modello del biplot 3D della [PCA](../pca/README.md)).

- **Un solo file per K = 2..16** (`K_MAX_3D`; l'Excel e il CSV arrivano a 65): un cursore sotto il grafico sceglie K; la
  vista (rotazione e zoom) resta la stessa quando si cambia K, così si vede
  quale gruppo si separa o quali alimenti si spostano.
- **Assi**: proteine, lipidi e carboidrati disponibili, cioè lo spazio in cui
  lavora il k-means. Titoli in nero e grassetto con l'unità ("Proteine
  (g/100 g)"), numeri delle tacche e linee degli assi in nero. Stessa scala sui
  tre assi e intervalli fissi per tutti i K.
- **Colori**: cluster j con il colore j della palette, come nell'Excel.
- **Centroidi**: rombi più grandi con bordo nero.
- **Legenda**: numerosità di ogni cluster; clic per nascondere un cluster,
  doppio clic per isolarlo.
- **Passaggio del mouse**: nome, codice, cluster e valori dei tre nutrienti.
- plotly.js è incorporato: il file (circa 8 MB) funziona senza connessione e
  può essere spostato da solo.

Lo spazio PC1–PC2–PC3 della PCA non è usato: la PCA usa cinque nutrienti e
include le bevande alcoliche, quindi dati diversi.

---

[Indice del k-means](README.md)
