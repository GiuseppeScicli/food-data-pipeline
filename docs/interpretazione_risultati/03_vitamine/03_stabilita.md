# Vitamine: stabilità (complete contro Ward)

## Risultati

| K | ARI | AMI | Quota concordante | Lettura |
|---|---:|---:|---:|---|
| **2** | **1,00** | **1,00** | 100 % | Identiche: i 4 fegati e l'olio di fegato di merluzzo contro gli altri 428 |
| 3–10 | 0,07–0,25 | 0,17–0,42 | 66–72 % | Scarso o moderato |
| 11–12 | 0,47–0,49 | 0,55–0,56 | 73 % | Il complete divide finalmente il suo grande gruppo |
| 13–30 | 0,23–0,54 | 0,47–0,76 | 47–71 % | Moderato, AMI in crescita |
| 31–65 | 0,40–0,54 | 0,74–0,81 | 62–72 % | ARI moderato, AMI buono |

Massimo dell'ARI escluso K = 2: 0,545 a K = 29. Massimo dell'AMI escluso
K = 2: 0,81 a K = 52. Abbinamenti deboli: 312 su 2 144.

## Interpretazione

1. **L'accordo perfetto a K = 2 è reale ma poco informativo.** Entrambi i
   metodi isolano gli stessi 5 alimenti estremi, ed è un risultato stabile.
   Ma separare 5 alimenti da 428 dice poco sulla struttura degli alimenti
   comuni.
2. **Dopo K = 2 l'accordo crolla (ARI 0,07 a K = 3)** e resta moderato a tutti
   i K: l'ARI non supera mai 0,55. Tra le aree nutrizionali è quella con la
   stabilità più bassa insieme ai minerali.
3. **Il motivo è nei dati, non nei metodi.** Cinque vitamine poco correlate tra
   loro, con distribuzioni molto asimmetriche: oltre agli estremi, la massa
   degli alimenti non ha confini netti, e due criteri diversi la tagliano in
   modi diversi.
4. **L'AMI più alto dell'ARI** (fino a 0,81) dice ancora una volta che i
   **gruppi piccoli coincidono** (fegati, germe e crusca, vegetali ricchi di
   vitamina C, alimenti ricchi di vitamine B), mentre la grande massa è divisa
   in modo diverso.

## Conclusione

Nelle vitamine sono **stabili gli alimenti eccezionali**, non le famiglie di
alimenti comuni. Il risultato robusto è un elenco di "super-fonti" per
vitamina; una tassonomia completa degli alimenti per profilo vitaminico,
invece, non emerge in modo stabile.

## Messaggio per la slide

> "Stabili gli estremi (ARI = 1 a K = 2), instabile tutto il resto (ARI ≤ 0,55):
> le vitamine identificano le super-fonti, non famiglie di alimenti."

## Materiale per la presentazione

| Slide | Elemento | Percorso | Cosa evidenziare |
|---|---|---|---|
| ARI/AMI per K | Grafico a linee | `data/analysis/vitamine/clustering_confronto/grafici/ari_ami_per_k.png` | Il punto a 1,0 a K = 2 e il crollo immediato |
| Gli estremi concordanti | Coppie abbinate a K = 4–6 | Fogli `K=4`… di `data/analysis/vitamine/clustering_confronto/abbinamenti_cluster_K2_K65.xlsx` | Fegati, germe/crusca, vitamina C con Jaccard alto |
| (approfondimento) | Matrici | `data/analysis/vitamine/clustering_confronto/confronto_complete_ward_K2_K65.xlsx` | — |
| (demo) | Coppie in 3D | `data/analysis/vitamine/clustering_confronto/grafici/confronto_3d_K2_K16.html` | — |

Fonte: [Risultati del confronto delle vitamine](../../analisi_vitamine/confronto_complete_ward/03_risultati.md).

---

[Indice delle vitamine](README.md) · Precedente: [Clustering](02_clustering.md)
