# Stabilità standardizzata: k-means contro gerarchico complete sugli z-score

## Risultati

| K | ARI | AMI | Quota concordante | Lettura |
|---|---:|---:|---:|---|
| 2 | 0,00 | 0,00 | 56 % | Nessun accordo: il complete isola 2 alimenti, il k-means divide animale e vegetale |
| 3–4 | 0,07–0,11 | 0,23–0,32 | 56–57 % | Scarso |
| 5–7 | 0,49–0,50 | 0,64–0,66 | 63–68 % | Moderato/buono: entrambi hanno separato grassi, proteici e grassi, amidacei |
| 8–10 | 0,40–0,44 | 0,60–0,62 | 54–59 % | Moderato |
| **11** | **0,69** | 0,73 | 73 % | Il complete separa i proteici magri (165) |
| 15–18 | 0,70–0,72 | 0,74–0,77 | 74–76 % | **Massimo**: ARI 0,72 a K = 16 |
| 20–65 | 0,45–0,56 | 0,73–0,78 | 58–69 % | Stabile, buono per l'AMI |

AMI massimo 0,78 a K = 52.

## Interpretazione

1. **A K basso i due metodi non sono d'accordo, ma per un motivo noto.** Con lo
   z-score i due alimenti iperproteici (isolato di soia e stoccafisso) sono
   lontanissimi da tutto, e il complete li isola alla prima divisione. Il
   k-means, che minimizza la varianza, non sacrifica un cluster per due
   alimenti e divide subito animale e vegetale. L'ARI ≈ 0 a K = 2 non vuol dire
   "gruppi casuali": vuol dire che i due metodi rispondono a domande diverse
   (*chi è anomalo?* contro *quali sono le grandi famiglie?*).
2. **Da K = 5 l'accordo diventa moderato-buono (ARI ~0,50, AMI ~0,65)**:
   grassi, proteici e grassi, amidacei sono riconosciuti da entrambi.
3. **Il salto a K = 11 conferma il meccanismo.** L'ARI passa da 0,40 a 0,69
   esattamente quando il complete separa i proteici magri dal suo grande gruppo
   residuo. Da lì in poi le due partizioni descrivono le stesse famiglie.
4. **Il picco (0,70–0,72 a K = 15–18) è un po' più alto che in grammi nello
   stesso intervallo** (0,62–0,68), ma oltre K = 20 l'ARI standardizzato
   (0,45–0,56) resta un po' sotto quello in grammi (media 0,57). L'AMI è
   simile nei due casi (~0,75).

## Confronto della stabilità: grammi contro standardizzato

| Intervallo | ARI grammi | ARI standardizzato | Chi è più stabile |
|---|---|---|---|
| K = 2–4 | 0,65–0,80 | 0,00–0,11 | **Grammi**, nettamente |
| K = 5–10 | 0,31–0,43 | 0,40–0,50 | Standardizzato, di poco |
| K = 11–18 | 0,36–0,68 | 0,59–0,72 | Standardizzato |
| K = 20–65 | 0,46–0,68 (media 0,57) | 0,45–0,56 | Grammi, di poco |

**Lettura.** In grammi la struttura grossolana (carboidrati, grassi, resto) è
così marcata che qualunque metodo la trova. Standardizzando, a K basso il
risultato dipende molto dal metodo, perché due outlier "esplodono". A K
intermedio, invece, i due metodi convergono di più sulle famiglie
nutrizionali. **Stabilità e omogeneità nutrizionale sono due criteri
diversi**: il confronto tra le due versioni è nel file
[Confronto dell'omogeneità](07_confronto_omogeneita.md).

## Messaggio per la slide

> "Standardizzando, a K basso i metodi divergono a causa di due alimenti
> estremi; da K = 5 convergono, e a K = 11–18 concordano più che in grammi."

## Materiale per la presentazione

| Slide | Elemento | Percorso | Cosa evidenziare |
|---|---|---|---|
| ARI/AMI standardizzati | Grafico a linee | `data/analysis/macronutrienti/standardizzato/clustering_confronto/grafici/ari_ami_per_k.png` | Partenza da zero, salto a K = 5 e a K = 11 |
| Grammi contro z: stabilità | I due grafici ARI/AMI affiancati, stessa scala 0–1 | `data/analysis/macronutrienti/clustering_confronto/grafici/ari_ami_per_k.png` + quello sopra | Il grammi parte alto e scende, lo standardizzato parte da zero e sale |
| Tabella di confronto | ARI per intervalli | Tabella "Confronto della stabilità" qui sopra | Una riga per fascia di K |
| (approfondimento) | Matrice ARI e abbinamenti | `data/analysis/macronutrienti/standardizzato/clustering_confronto/confronto_kmeans_gerarchico_K2_K65.xlsx` (foglio `Matrice ARI`), `.../abbinamenti_cluster_K2_K65.xlsx` | — |
| (demo) | Coppie in 3D | `data/analysis/macronutrienti/standardizzato/clustering_confronto/grafici/confronto_3d_K2_K16.html` | K = 2: la coppia "2 alimenti contro proteici" |

Fonte: [Risultati standardizzati, sezione Confronto](../../analisi_macronutrienti/standardizzato/03_risultati.md#confronto-k-means-vs-gerarchico);
valori per K in `data/analysis/macronutrienti/standardizzato/clustering_confronto/riepilogo.json`.

---

[Indice dei macronutrienti](README.md) · Precedente: [Clustering standardizzato](05_clustering_standardizzato.md) · Successivo: [Confronto dell'omogeneità](07_confronto_omogeneita.md)
