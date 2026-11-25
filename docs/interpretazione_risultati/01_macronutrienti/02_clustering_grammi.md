# Clustering in grammi: gerarchico complete e k-means

## Obiettivo

Raggruppare i 766 alimenti non cotti (bevande alcoliche escluse) in base al
**contenuto** di proteine, lipidi e carboidrati disponibili in g/100 g, con
due metodi dai criteri diversi: gerarchico con linkage completo e k-means.

## Gerarchico complete

### Come si divide (lettura dall'alto)

| K | Che cosa si separa | R² |
|---:|---|---:|
| 2 | 116 alimenti ricchi di carboidrati dal resto (650) | 0,44 |
| 3 | 94 alimenti grassi o grassi e proteici | 0,66 |
| 4 | 2 alimenti estremi: isolato proteico di soia e stoccafisso (~83 g di proteine) | 0,67 |
| 5 | Dai grassi si staccano 21 oli e grassi quasi puri (~97 g di lipidi) | 0,76 |
| 6 | Dai ricchi di carboidrati si staccano 19 zuccheri e amidi quasi puri (~85 g) | 0,77 |
| 7 | Dal grande gruppo residuo (554) escono 75 alimenti a carboidrati intermedi (~33 g): ricette, dolci, cereali | 0,84 |
| 13 | Il grande gruppo (448) finalmente si dimezza: 242 acquosi (verdure, frutta, latte) + 206 proteici magri (pesce, carni fresche, frattaglie; ~19 g di proteine) | 0,94 |

**Medie dei cluster a K = 6** (g/100 g):

| Cluster | n | Proteine | Lipidi | Carboidrati | Lettura |
|---:|---:|---:|---:|---:|---|
| 1 | 554 | 10,0 | 5,9 | 7,8 | Tutto ciò che è acquoso: verdure, frutta, pesce, carni fresche, latte… |
| 2 | 97 | 10,2 | 9,0 | 63,3 | Cereali e dolci |
| 3 | 73 | 24,0 | 37,7 | 1,9 | Formaggi, salumi, frutta secca |
| 4 | 2 | 83,3 | 2,1 | 2,8 | Isolato di soia, stoccafisso |
| 5 | 21 | 0,2 | 97,4 | 0,1 | Oli e grassi |
| 6 | 19 | 4,7 | 1,1 | 84,6 | Zucchero, amidi, farine raffinate |

### Interpretazione

- Il complete riconosce bene gli **estremi**, cioè alimenti quasi
  monocomponente: oli (cluster con una sola categoria), zuccheri, i due
  alimenti iperproteici.
- Paga questa precisione con un **grande gruppo residuo** di 554 alimenti
  (più di due terzi) fino a K = 6, e di 448 fino a K = 12. Dentro convivono
  zucchine e merluzzo, fragole e petto di pollo: alimenti nutrizionalmente
  diversissimi, accomunati solo dall'avere "poco di tutto" in grammi (effetto
  acqua).
- I guadagni di omogeneità più forti (le riduzioni di W più grandi) sono a
  K = 2, 3, 5, 7 e 13. Quasi tutti, tranne K = 5, riguardano proprio il grande
  gruppo residuo.
- Il gruppo dei **proteici magri** che il complete separa a K = 13 (206
  alimenti) ha la stessa numerosità e la stessa composizione di quello che il
  k-means separa già a K = 5 (206 alimenti). I due metodi trovano lo stesso
  gruppo, ma il complete ci arriva otto cluster dopo. È la chiave per leggere
  la [stabilità](03_stabilita_grammi.md).

## K-means

### Come si divide

| K | R² | Partizione |
|---:|---:|---|
| 2 | 0,48 | 618 / 148 (ricchi di carboidrati) |
| 3 | 0,72 | si separano i grassi (44) |
| 4 | 0,81 | 466 / 149 / 28 / 123 |
| 5 | 0,85 | **il grande gruppo si divide in acquosi (280) e proteici magri (206)** |
| 6 | 0,89 | compare un gruppo a carboidrati intermedi (74) |

Il "gomito" della varianza è a **K = 3–4**: oltre K = 6 ogni cluster in più
spiega meno di 1,5 punti di R².

**Centroidi a K = 6** (g/100 g):

| Cluster | n | Proteine | Lipidi | Carboidrati | Profilo |
|---:|---:|---:|---:|---:|---|
| 1 | 254 | 2,7 | 1,8 | 7,8 | Acquosi (verdure 95, frutta 77) |
| 2 | 98 | 7,9 | 6,5 | 69,8 | Ricchi di carboidrati (cereali 55, dolci 22) |
| 3 | 28 | 2,1 | 90,3 | 1,6 | Grassi (oli 21) |
| 4 | 111 | 21,2 | 30,6 | 2,2 | Proteici e grassi (formaggi 40, salumi 36) |
| 5 | 201 | 19,7 | 6,0 | 1,0 | Proteici magri (pesce 71, carni fresche 62, frattaglie 20) |
| 6 | 74 | 9,7 | 10,1 | 39,6 | Carboidrati intermedi (dolci, cereali, ricette, legumi) |

*Le categorie prevalenti sono lette dalle partizioni salvate in
`partizioni_kmeans.csv`, incrociate con la categoria di ogni alimento.*

### Interpretazione

- Il k-means produce **gruppi equilibrati e leggibili**, perché minimizza la
  varianza interna e non viene "distratto" dai singoli alimenti estremi.
- Ma in grammi i **proteici magri restano mescolati con i vegetali fino a
  K = 4**: a K = 4 il primo cluster (466 alimenti) contiene 95 verdure, 78
  frutti, 68 prodotti della pesca e 62 carni fresche. Si separano solo a K = 5.
  È la conseguenza diretta del peso basso delle proteine (circa il 10 % della
  varianza).
- Il cluster dei carboidrati intermedi (K = 6) è il più eterogeneo per
  categoria: è una fascia di passaggio, non una famiglia di alimenti.

## Lettura d'insieme

| | Gerarchico complete | K-means |
|---|---|---|
| Punto di forza | Individua gli alimenti anomali ed estremi | Gruppi bilanciati e interpretabili |
| Punto debole | Grande gruppo residuo eterogeneo fino a K = 12 | Partizioni non annidate: tra un K e l'altro molti alimenti cambiano gruppo |
| Grande gruppo a K = 6 | 554 alimenti | 254 alimenti |
| Proteici magri separati dai vegetali | solo a K = 13 | a K = 5 |

In grammi entrambi i metodi raggruppano per **quantità**, e le quantità sono
dominate da carboidrati e lipidi. I gruppi "naturali" che emergono sono:
ricchi di carboidrati, grassi, proteici e grassi, acquosi. Le proteine diventano
un criterio di separazione solo tardi.

## Messaggio per la slide

> "In grammi i gruppi seguono carboidrati e grassi. Il k-means trova cinque
> famiglie leggibili a K = 5; il gerarchico isola gli estremi e lascia un grande
> gruppo misto di alimenti acquosi."

## Materiale per la presentazione

| Slide | Elemento | Percorso | Cosa evidenziare |
|---|---|---|---|
| Gerarchico: come si divide | Dendrogramma a K = 6 | `data/analysis/macronutrienti/clustering_gerarchico/complete/dendrogrammi/dendrogramma_6_cluster.png` | Il ramo enorme del cluster 1 contro i rami sottili degli estremi |
| Gerarchico: indicatori | Distanze e varianza | `data/analysis/macronutrienti/clustering_gerarchico/complete/grafici/indicatori_distanze.png`, `.../indicatori_varianza.png` | I salti a K = 2, 3, 5, 7, 13 |
| Gerarchico: sbilanciamento | Bilanciamento | `data/analysis/macronutrienti/clustering_gerarchico/complete/grafici/indicatori_bilanciamento.png` | Minimo = 2 da K = 4, massimo > 400 fino a K = 12 |
| Gerarchico: chi c'è nei gruppi | Tabella delle medie a K = 6 | Tabella qui sopra; dettagli nel foglio `K=6` di `.../complete/fusioni_clustering/composizione_cluster_K2_K65_gerarchico.xlsx` | Il cluster 1 con 554 alimenti |
| K-means: il gomito | Varianza intracluster | `data/analysis/macronutrienti/clustering_kmeans/grafici/indicatori_varianza.png` | Il gomito a K = 3–4 |
| K-means: i profili | Tabella dei centroidi a K = 6 | Tabella qui sopra; foglio `K=6` di `data/analysis/macronutrienti/clustering_kmeans/partizioni/composizione_cluster_K2_K65_kmeans.xlsx` | Un'etichetta parlante per cluster |
| (demo) K-means 3D | Grafico interattivo con cursore K | `data/analysis/macronutrienti/clustering_kmeans/grafici/kmeans_3d_K2_K16.html` | Passare da K = 4 a K = 5 e mostrare il gruppo proteico che si stacca dai vegetali |

Fonti: [Risultati del gerarchico](../../analisi_macronutrienti/clustering_gerarchico/04_risultati.md),
[Risultati del k-means](../../analisi_macronutrienti/kmeans/04_risultati.md).

---

[Indice dei macronutrienti](README.md) · Precedente: [PCA in grammi](01_pca_grammi.md) · Successivo: [Stabilità in grammi](03_stabilita_grammi.md)
