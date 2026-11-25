# Aminoacidi essenziali: stabilità (complete contro Ward)

## Risultati

| K | ARI | AMI | Quota concordante | Lettura |
|---|---:|---:|---:|---|
| 2 | 0,00 | 0,00 | 52 % | Nessun accordo: il complete stacca le banane, Ward divide 73 contro 69 |
| 3 | 0,15 | 0,31 | 57 % | Entrambi staccano 7–8 frutti e verdure poco proteiche |
| 4 | 0,09 | 0,23 | 47 % | Minimo |
| 5–7 | 0,19–0,30 | 0,41–0,44 | 56–63 % | Scarso o moderato |
| 8 | 0,57 | 0,67 | 66 % | Da qui buono |
| **9–10** | **0,77–0,78** | 0,77 | 82–85 % | **Massimo prima dei K grandi**: stesse famiglie nei due metodi |
| 11–65 | 0,43–0,85 | 0,71–0,88 | — | Buono, con picco a K = 63 (ARI 0,85, AMI 0,88) |

Abbinamenti deboli (Jaccard < 0,2): 160 su 2 144, al massimo 2 per K fino a
K = 16.

## Interpretazione

1. **A K basso i due linkage non concordano**, perché il complete spende le
   prime divisioni su singoli alimenti poco proteici (banane, macadamia, uva),
   mentre Ward divide subito animale e vegetale. È lo stesso meccanismo visto
   nei macronutrienti.
2. **Un gruppo è riconosciuto da entrambi fin da K = 3**: frutta e verdure poco
   proteiche (uva, pomodori, pesche, cavolo, porcini, asparagi, peperoni). È un
   gruppo stabile, ma dovuto più all'incertezza dei profili con poche proteine
   che a una vera "famiglia proteica".
3. **A K = 9–10 l'accordo diventa alto (ARI 0,77–0,78)**: entrambe le
   partizioni distinguono *carni e pesce*, *uova e latticini*, *legumi*,
   *cereali e frutta secca*, *frutta e verdure*. Sono i gruppi stabili degli
   aminoacidi, e coincidono con le famiglie note della qualità proteica.
4. **È l'area con la stabilità più alta a K fini** (ARI fino a 0,85): con
   pochi alimenti, molto caratterizzati per tipo di proteina, la struttura è
   netta.
5. **Cautela**: 142 alimenti sono pochi, e a K alti un cluster contiene 2–3
   alimenti. L'accordo a K = 50–65 è meno informativo di quello a K = 9–10.

## Conclusione

Le famiglie della qualità proteica (animali, uova e latticini, legumi, cereali
e frutta secca, vegetali poco proteici) sono **stabili**: compaiono con
entrambi i metodi a partire da K = 9. Le prime divisioni del complete,
invece, sono anomalie dovute ad alimenti poco proteici, non gruppi.

## Messaggio per la slide

> "A K = 9–10 complete e Ward concordano (ARI 0,78) sulle famiglie della
> qualità proteica: animali, uova e latticini, legumi, cereali, vegetali."

## Materiale per la presentazione

| Slide | Elemento | Percorso | Cosa evidenziare |
|---|---|---|---|
| ARI/AMI per K | Grafico a linee | `data/analysis/aminoacidi/clustering_confronto/grafici/ari_ami_per_k.png` | Partenza da zero, picco a K = 9–10 |
| Le famiglie stabili | Coppie abbinate a K = 10 | Foglio `K=10` di `data/analysis/aminoacidi/clustering_confronto/abbinamenti_cluster_K2_K65.xlsx` | Le coppie con Jaccard alto = gruppi stabili |
| (approfondimento) | Matrici ARI/AMI | Fogli `Matrice ARI` e `Matrice AMI` di `data/analysis/aminoacidi/clustering_confronto/confronto_complete_ward_K2_K65.xlsx` | — |
| (demo) | Coppie in 3D sulle componenti PCA | `data/analysis/aminoacidi/clustering_confronto/grafici/confronto_3d_K2_K16.html` | Assi = PC1–PC3 (66 % della varianza) |

Fonte: [Risultati del confronto degli aminoacidi](../../analisi_aminoacidi/confronto_complete_ward/03_risultati.md).

---

[Indice degli aminoacidi](README.md) · Precedente: [Clustering](02_clustering.md)
