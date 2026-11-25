# Minerali: clustering gerarchico complete e Ward

## Prime divisioni a confronto

| K | Complete | R² | Ward | R² |
|---:|---|---:|---|---:|
| 2 | 484 → 483 + 1 | 0,08 | 484 → 388 + 96 | 0,24 |
| 3 | 483 → 481 + 2 | 0,16 | 96 → 72 + 24 | 0,39 |
| 4 | 481 → 473 + 8 | 0,32 | 72 → 51 + 21 | 0,51 |
| 5 | 473 → 457 + 16 | 0,46 | 51 → 50 + 1 | 0,57 |
| 6 | 16 → 9 + 7 | 0,49 | 388 → 262 + 126 | 0,62 |
| 16 | 357 → 339 + 18 (il grande gruppo ha ancora 339 alimenti) | 0,82 | 33 → 18 + 15 | 0,85 |

## Complete a K = 5 (medie in mg/100 g)

| Cluster | n | Ca | Fe | P | K | Na | Contenuto |
|---:|---:|---:|---:|---:|---:|---:|---|
| 1 | 457 | 59 | 1 | 141 | 283 | 254 | Tutti gli altri |
| 2 | 1 | 12 | 42 | 250 | 429 | 85 | Milza di bovino (ferro massimo) |
| 3 | 2 | 70 | 3 | 185 | 580 | 5 660 | Salsa di soia, minestrone liofilizzato |
| 4 | 8 | 1 154 | 1 | 683 | 463 | 463 | Formaggi stagionati, latte in polvere |
| 5 | 16 | 125 | 10 | 508 | 1 121 | 199 | Tè in foglie, pepe, caffè, legumi secchi, frattaglie |

## Ward a K = 6 (medie in mg/100 g)

| Cluster | n | Ca | Fe | P | K | Na | Categorie principali |
|---:|---:|---:|---:|---:|---:|---:|---|
| 1 | 262 | 40 | 1 | 63 | 198 | 187 | Verdure, frutta, ricette |
| 2 | 50 | 96 | 6 | 362 | 884 | 180 | **Legumi, frutta secca, frutta essiccata** (potassio, ferro) |
| 3 | 24 | 706 | 0 | 494 | 237 | 625 | **Formaggi** (19) (calcio) |
| 4 | 21 | 18 | 1 | 211 | 603 | 2 315 | **Salumi** (18), salsa di soia, minestrone liofilizzato (sodio) |
| 5 | 1 | 12 | 42 | 250 | 429 | 85 | Milza di bovino |
| 6 | 126 | 45 | 2 | 217 | 298 | 103 | **Carni fresche, pesce, cereali** |

## Interpretazione

1. **Ward produce la classificazione minerale più leggibile del progetto
   insieme agli aminoacidi.** A K = 6 ogni gruppo ha un minerale "firma":
   calcio per i formaggi, sodio per i salumi, potassio e ferro per legumi e
   frutta secca, fosforo moderato per carni, pesce e cereali, valori bassi per
   verdura e frutta.
2. **Il complete isola gli estremi uno a uno** (milza, salsa di soia, formaggi
   stagionati, tè e spezie) e tiene un grande gruppo fino a K = 16 (339
   alimenti). Con distribuzioni a coda lunga, ogni alimento estremo "consuma"
   un cluster.
3. **La milza di bovino resta sola anche con Ward**: con 42 mg di ferro è
   davvero un caso unico.
4. **R² sempre maggiore con Ward** a parità di K (0,62 contro 0,49 a K = 6).
5. Dal punto di vista nutrizionale i gruppi di Ward corrispondono a messaggi
   pratici: fonti di calcio (formaggi), fonti di ferro e potassio (legumi,
   frutta secca), alimenti da limitare per il sodio (salumi, prodotti
   liofilizzati e salse).

## Messaggio per la slide

> "Con Ward ogni gruppo ha un minerale firma: calcio nei formaggi, sodio nei
> salumi, ferro e potassio in legumi e frutta secca."

## Materiale per la presentazione

| Slide | Elemento | Percorso | Cosa evidenziare |
|---|---|---|---|
| Ward: i gruppi firma | Tabella Ward a K = 6, meglio come heatmap delle medie standardizzate | Tabella qui sopra; foglio `K=6` di `data/analysis/minerali/clustering_gerarchico/ward/fusioni_clustering/composizione_cluster_K2_K65_gerarchico.xlsx` | Il minerale dominante per riga |
| Dendrogramma Ward | K = 6 | `data/analysis/minerali/clustering_gerarchico/ward/dendrogrammi/dendrogramma_6_cluster.png` | Rami equilibrati |
| Complete: gli estremi | Tabella complete a K = 5 + dendrogramma | `data/analysis/minerali/clustering_gerarchico/complete/dendrogrammi/dendrogramma_5_cluster.png` | 457 alimenti in un ramo solo |
| R² a confronto | Tabella delle prime divisioni | Tabella qui sopra; grafici `data/analysis/minerali/clustering_gerarchico/{complete,ward}/grafici/indicatori_varianza.png` | Ward sempre sopra |

Fonte: [Risultati del clustering dei minerali](../../analisi_minerali/clustering_gerarchico/04_risultati.md).

---

[Indice dei minerali](README.md) · Precedente: [PCA](01_pca.md) · Successivo: [Stabilità](03_stabilita.md)
