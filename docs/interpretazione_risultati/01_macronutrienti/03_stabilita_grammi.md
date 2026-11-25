# Stabilità in grammi: k-means contro gerarchico complete

## Domanda

I gruppi trovati in grammi sono **proprietà dei dati** o **artefatti del
metodo**? Se k-means e gerarchico complete, che hanno criteri diversi,
producono partizioni simili, i gruppi sono stabili.

## Risultati

| Intervallo di K | ARI | AMI | Quota concordante | Lettura |
|---|---|---|---|---|
| **2** | **0,804** | 0,708 | 95,8 % | Forte: entrambi separano i ricchi di carboidrati dal resto |
| 3–4 | 0,65 | 0,60–0,62 | 85–89 % | Buono: entrambi isolano anche i grassi |
| 5–12 | 0,31–0,48 | 0,53–0,70 | 54–63 % | ARI moderato, AMI buono |
| 13–16 | 0,64–0,68 | 0,78–0,80 | 73–76 % | Di nuovo buono: il complete divide il grande gruppo |
| 17–65 | 0,46–0,68 (media 0,57) | 0,71–0,82 (media 0,77) | 53–76 % | Stabile: buono per l'ARI, alto per l'AMI |

Massimi: ARI 0,804 a K = 2; AMI 0,823 a K = 63. Nella matrice K × K, ARI
massimo 0,853 (k-means K = 11 contro complete K = 22).

## Interpretazione

1. **La struttura di fondo è solida.** A K = 2–4 i due metodi sono d'accordo
   (ARI 0,65–0,80): la distinzione tra alimenti **ricchi di carboidrati**,
   **grassi** e **resto** non dipende dal metodo. È il risultato più robusto
   dei macronutrienti.
2. **Il calo a K = 5–12 non indica gruppi casuali, ma un ordine diverso di
   separazione.** L'ARI scende a 0,31–0,48, ma l'AMI resta 0,53–0,70: i gruppi
   piccoli e medi coincidono, mentre il grande gruppo residuo del complete (554
   → 448 alimenti) corrisponde a più gruppi del k-means (acquosi, proteici
   magri, carboidrati intermedi). È il caso tipico "AMI alto, ARI basso".
3. **La matrice K × K lo dimostra.** Le partizioni k-means con K = 6–11
   somigliano alle partizioni gerarchiche con K = 13–22 (ARI 0,79–0,85) più
   che a quelle con lo stesso K (0,31–0,48). In 61 K su 64 la partizione
   gerarchica più simile ha un K **più alto**. Il complete "spende" i primi
   cluster per isolare pochi alimenti estremi (isolato di soia e stoccafisso,
   oli puri, zuccheri puri) e arriva più tardi agli stessi gruppi del k-means.
   Esempio concreto: i 206 proteici magri compaiono a K = 5 nel k-means e a
   K = 13 nel complete.
4. **Le coppie deboli confermano la diagnosi.** Su 2 144 coppie abbinate, 375
   hanno Jaccard < 0,2. In 343 delle 357 coppie deboli da K = 17 in poi, il
   cluster del complete è il più piccolo dei due: sono gli alimenti estremi
   isolati, non gruppi in disaccordo.

## Conclusione

In grammi i gruppi principali sono **stabili**: ricchi di carboidrati, grassi,
proteici e grassi, proteici magri, acquosi. I due metodi differiscono
nell'ordine di separazione, non nella sostanza. Per una lettura per tipo di
alimento a K basso il k-means è più adatto; il complete serve soprattutto a
individuare gli alimenti anomali.

## Messaggio per la slide

> "I due algoritmi concordano sulla struttura di fondo (ARI 0,80 a K = 2).
> Dove l'ARI cala, l'AMI resta alto: stessi gruppi, separati in ordine
> diverso."

## Materiale per la presentazione

| Slide | Elemento | Percorso | Cosa evidenziare |
|---|---|---|---|
| ARI e AMI al variare di K | Grafico a linee | `data/analysis/macronutrienti/clustering_confronto/grafici/ari_ami_per_k.png` | Le tre fasi: alto (2–4), "valle" dell'ARI (5–12) con l'AMI che tiene, risalita (13+). Ritagliare a K = 2..30 se le etichette si sovrappongono |
| Lo sfasamento tra metodi | Matrice ARI K × K (heatmap) | Foglio `Matrice ARI` di `data/analysis/macronutrienti/clustering_confronto/confronto_kmeans_gerarchico_K2_K65.xlsx` (screenshot del blocco K = 2..22) | La "diagonale spostata" sopra la diagonale principale |
| Tabella sintetica | ARI/AMI per intervalli | Tabella "Risultati" qui sopra | Solo 4–5 righe |
| (approfondimento) Coppie abbinate | Excel affiancato | Foglio `K=6` di `data/analysis/macronutrienti/clustering_confronto/abbinamenti_cluster_K2_K65.xlsx` | Esempio di coppia debole: k-means 5 (201) ↔ complete 4 (2 alimenti) |
| (demo) Coppie in 3D | Pagina interattiva | `data/analysis/macronutrienti/clustering_confronto/grafici/confronto_3d_K2_K16.html` | Verde = in comune, blu = solo k-means, arancio = solo complete |

Fonte: [Risultati del confronto](../../analisi_macronutrienti/confronto_kmeans_gerarchico/03_risultati.md).

---

[Indice dei macronutrienti](README.md) · Precedente: [Clustering in grammi](02_clustering_grammi.md) · Successivo: [PCA standardizzata](04_pca_standardizzata.md)
