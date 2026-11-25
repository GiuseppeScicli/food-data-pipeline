# Semantica: stabilità (k-means contro complete) e qualità dei cluster

## Accordo tra i due metodi

| K | ARI | AMI | Quota concordante |
|---:|---:|---:|---:|
| 2 | 0,25 | 0,21 | 75 % |
| 4 | **0,49** | 0,41 | 69 % |
| 6 | 0,41 | 0,49 | 56 % |
| 10 | 0,30 | 0,50 | 44 % |
| 20 | 0,32 | 0,54 | 46 % |
| 30 | 0,35 | 0,58 | 49 % |
| 40 | 0,42 | 0,57 | 53 % |
| 55 | 0,48 | **0,62** | 61 % |
| 65 | 0,37 | 0,55 | 57 % |

- **ARI moderato a tutti i K** (0,25–0,49, mediana 0,36), massimo a K = 4.
- **AMI buono da K = 7** (0,50–0,62, mediana 0,56).
- **Mai forte.**

**Gruppi su cui concordano**: le grandi famiglie a K = 4 (salato/umami,
Jaccard 0,77; frutta, 0,56), e a K = 20 farine e cereali (Jaccard 0,75) e
bevande alcoliche (0,65). Nessuna coppia ha Jaccard ≥ 0,8 a K = 20.

## Qualità delle partizioni: silhouette coseno

Qui il progetto ha aggiunto un indice di qualità interna, che manca nelle aree
nutrizionali: la **silhouette**. Va da −1 a 1; valori vicini a 0 indicano
cluster sovrapposti.

| K | Silhouette k-means | Silhouette gerarchico |
|---:|---:|---:|
| 2 | **0,152** | 0,071 |
| 4 | 0,147 | 0,089 |
| 10 | 0,102 | 0,102 |
| 20 | 0,094 | 0,064 |
| 40 | 0,101 | 0,098 |
| 65 | 0,117 | **0,120** |

- **Silhouette sempre tra 0,06 e 0,15**: cluster distinguibili ma molto
  sovrapposti.
- Il k-means è migliore fino a K ≈ 40; il gerarchico oltre K ≈ 45. Oltre
  K ≈ 54 il k-means resta in ottimi locali, con W più alto del gerarchico in
  alcuni K.
- **Nessun K emerge** come scelta naturale.

## Interpretazione

1. **Le grandi famiglie di sapore sono la parte stabile del risultato.**
   Salato/umami e frutta sono riconosciute da entrambi i metodi già a K = 4,
   insieme ad alcuni gruppi piccoli e netti (farine e cereali, bevande
   alcoliche, succhi e conserve di pomodoro).
2. **La struttura fine è fragile.** ARI moderato e silhouette bassa dicono che,
   oltre le grandi famiglie, la posizione di una chiave dipende dal metodo e dal
   K scelto. È coerente con le similarità concentrate (0,51–0,96, mediana 0,66):
   tutte le chiavi sono vicine, e piccole differenze nel testo spostano una
   chiave di cluster.
3. **Confronto con le aree nutrizionali.** L'accordo semantico (ARI
   0,25–0,49) è simile a quello di vitamine e minerali e più basso di
   macronutrienti e aminoacidi a K intermedio. Con una differenza: qui non c'è
   un gruppo di estremi che "gonfia" l'accordo a K = 2, quindi la stabilità
   misurata riguarda davvero la massa delle chiavi.
4. **AMI > ARI anche qui**: i gruppi piccoli e medi coincidono, i gruppi grandi
   e misti sono divisi in modo diverso.

## Messaggio per la slide

> "I due metodi concordano sulle grandi famiglie di sapore, ma la silhouette
> (≤ 0,15) dice che i gruppi sono sovrapposti: il sapore è un continuum più che
> un insieme di categorie nette."

## Materiale per la presentazione

| Slide | Elemento | Percorso | Cosa evidenziare |
|---|---|---|---|
| ARI/AMI semantici | Grafico a linee | `data/analysis/semantica/clustering_confronto/complete/grafici/ari_ami_per_k.png` | ARI sempre moderato, AMI sopra 0,5 da K = 7 |
| Qualità per K | Grafico di W, R² e silhouette dei due metodi | `data/analysis/semantica/clustering_confronto/complete/grafici/qualita_per_k.png` | Silhouette piatta tra 0,06 e 0,15 |
| Gruppi concordanti | Coppie abbinate a K = 4 e K = 20 | Fogli `K=4`, `K=20` di `data/analysis/semantica/clustering_confronto/complete/abbinamenti_cluster_K2_K65.xlsx` | Salato (0,77), farine (0,75), bevande alcoliche (0,65) |
| (approfondimento) | Matrici ARI/AMI | `data/analysis/semantica/clustering_confronto/complete/confronto_kmeans_gerarchico_K2_K65.xlsx` | — |

Fonte: [Risultati del confronto semantico](../../analisi_semantica/confronto_kmeans_gerarchico/03_risultati.md).

---

[Indice della semantica](README.md) · Precedente: [Clustering](03_clustering.md) · Successivo: [Risposta alla domanda](05_conclusione.md)
