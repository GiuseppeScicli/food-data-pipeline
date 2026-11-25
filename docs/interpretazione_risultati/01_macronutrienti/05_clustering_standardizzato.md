# Clustering standardizzato: k-means e gerarchico complete sugli z-score

## Obiettivo

Ripetere gli stessi due clustering sugli stessi 766 alimenti, con proteine,
lipidi e carboidrati **standardizzati**. Lo scopo è verificare se i gruppi
diventano **più omogenei dal punto di vista nutrizionale**, cioè più vicini a
famiglie di alimenti che un nutrizionista riconoscerebbe. Stessi parametri
dell'analisi in grammi (k-means++, 50 avvii, seme 42; linkage completo).

## K-means standardizzato

| K | 2 | 3 | 4 | 5 | 6 | 8 | 10 | 12 |
|---|---|---|---|---|---|---|---|---|
| R² | 0,32 | 0,54 | **0,75** | 0,81 | 0,84 | 0,88 | 0,90 | 0,92 |

Il gomito è a **K = 4**. Già a **K = 2 i proteici si separano dai vegetali**
(in grammi la prima divisione era "ricchi di carboidrati contro il resto").

**Gruppi a K = 5** (medie in g/100 g):

| Gruppo | n | Proteine / lipidi / carboidrati | Categorie prevalenti |
|---|---:|---|---|
| Acquosi, poco energetici | 290 | 3,0 / 3,2 / 9,6 | verdure 95, frutta 81, ricette 31, latte e yogurt 22 |
| Proteici magri | 227 | 18,3 / 8,2 / 1,5 | pesce 74, carni fresche 62, carni trasformate 24, frattaglie 21 |
| Amidacei e zuccherini | 140 | 9,1 / 7,7 / 63,0 | cereali 68, dolci 29, frutta (disidratata) 13, legumi 9 |
| Grassi | 29 | 2,4 / 89,2 / 1,7 | oli e grassi 21, frutta secca 6 |
| Proteici e grassi | 80 | 27,4 / 31,5 / 3,0 | salumi 30, formaggi 29, frutta secca 6 |

A K = 6 compare il gruppo dei due alimenti iperproteici (isolato di soia e
stoccafisso, ~83 g di proteine).

## Gerarchico complete standardizzato

| K | Che cosa si separa | R² |
|---:|---|---:|
| 2 | Isolato di soia e stoccafisso (n = 2) contro tutti gli altri | 0,05 |
| 3 | Grassi e proteici: salumi, formaggi e oli (129) | 0,30 |
| 4 | Gli oli si staccano (34) | 0,44 |
| 5 | Amidacei e zuccherini (157); il gruppo grande scende a 478 | 0,70 |
| 6 | **Legumi secchi** (13: 9 legumi, ~24 g di proteine e ~49 g di carboidrati) | 0,72 |
| 7–10 | Piccoli gruppi: salumi molto proteici (29), zuccheri e farine (32), frutta secca (13), 2 estremi | 0,73–0,76 |
| 11 | **Proteici magri** (165: pesce 63, carni fresche 62, frattaglie 18) escono dal gruppo grande | 0,87 |

I salti maggiori della distanza di fusione indicano **K = 5** (+30 % verso
K = 4) e **K = 3** (+22 %).

## Interpretazione

1. **Il k-means standardizzato dà i gruppi più leggibili di tutta l'analisi dei
   macronutrienti.** Cinque famiglie con un'identità nutrizionale netta, già
   riconoscibili a K = 4: acquosi, proteici (magri e grassi insieme), amidacei,
   grassi.
2. **Le proteine diventano un criterio di separazione primario.** Il gruppo dei
   proteici magri compare a K = 2 (in grammi a K = 5) ed è più compatto sul
   contenuto proteico: deviazione standard delle proteine 4,1 g contro 7,7 g
   del gruppo corrispondente in grammi a K = 5.
3. **Il complete standardizzato resta sensibile agli estremi**, anzi di più:
   con lo z-score i due alimenti iperproteici diventano lontanissimi da tutti
   e la prima divisione (K = 2) li isola soli (R² = 0,05). La partizione
   diventa informativa solo da K = 5.
4. **Ma il complete standardizzato trova un gruppo che in grammi non esiste: i
   legumi secchi** (K = 6). In grammi restavano con i cereali, perché hanno
   molti carboidrati. Standardizzando, il loro contenuto proteico intermedio
   (~24 g) li rende un gruppo a sé. È un risultato nutrizionalmente corretto:
   i legumi sono la principale fonte proteica vegetale.
5. **Il grande gruppo residuo del complete si divide prima**: i proteici magri
   escono a K = 11 (in grammi a K = 13).

## Messaggio per la slide

> "Con i valori standardizzati il k-means separa subito animale e vegetale e
> trova cinque famiglie nutrizionali nette. Il gerarchico isola gli estremi, ma
> scopre un gruppo invisibile in grammi: i legumi."

## Materiale per la presentazione

| Slide | Elemento | Percorso | Cosa evidenziare |
|---|---|---|---|
| K-means z: il gomito | Varianza intracluster | `data/analysis/macronutrienti/standardizzato/clustering_kmeans/grafici/indicatori_varianza.png` | Gomito a K = 4 |
| K-means z: le cinque famiglie | Tabella dei gruppi a K = 5 | Tabella qui sopra; foglio `K=5` di `data/analysis/macronutrienti/standardizzato/clustering_kmeans/partizioni/composizione_cluster_K2_K65_kmeans.xlsx` (contiene categoria, valori z e grammi per alimento, medie in grammi per cluster) | Un'etichetta parlante e un'icona per gruppo |
| Complete z: le divisioni | Dendrogrammi a K = 5 e K = 6 | `data/analysis/macronutrienti/standardizzato/clustering_gerarchico/complete/dendrogrammi/dendrogramma_5_cluster.png`, `.../dendrogramma_6_cluster.png` | Il ramo dei legumi che compare a K = 6 |
| Complete z: indicatori | Distanze di fusione | `data/analysis/macronutrienti/standardizzato/clustering_gerarchico/complete/grafici/indicatori_distanze.png` | I salti a K = 3 e K = 5 |
| (demo) K-means z in 3D | Grafico con cursore | `data/analysis/macronutrienti/standardizzato/clustering_kmeans/grafici/kmeans_3d_K2_K16.html` | Assi in z-score (anche negativi): mostrare K = 2 con la separazione animale/vegetale |

Fonte: [Risultati standardizzati](../../analisi_macronutrienti/standardizzato/03_risultati.md).
Le categorie prevalenti e il gruppo dei proteici magri a K = 11 sono letti
dalle partizioni salvate (`partizioni_kmeans.csv`, `fusioni_clustering.csv`)
incrociate con la categoria in `valori_alimenti.csv`, senza ricalcolare i
clustering.

---

[Indice dei macronutrienti](README.md) · Precedente: [PCA standardizzata](04_pca_standardizzata.md) · Successivo: [Stabilità standardizzata](06_stabilita_standardizzata.md)
