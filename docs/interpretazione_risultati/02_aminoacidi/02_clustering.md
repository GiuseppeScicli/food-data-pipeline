# Aminoacidi essenziali: clustering gerarchico complete e Ward

## Obiettivo

Raggruppare i 142 alimenti per profilo di aminoacidi essenziali (nove
variabili standardizzate) con due linkage diversi: **complete**, che isola gli
estremi, e **Ward**, che forma gruppi equilibrati.

## Linkage completo

| K | Divisione | R² |
|---:|---|---:|
| 2 | Si stacca un solo alimento: le **banane** | 0,07 |
| 3 | 7 tra frutta e verdure poco proteiche (uva, pomodori, pesche, cavolo, porcini, asparagi, peperoni) | 0,21 |
| 4 | Si stacca la macadamia | 0,25 |
| 5 | 30 alimenti vegetali (12 cereali, 10 legumi, 5 frutta secca) escono dal grande gruppo | 0,39 |
| 8 | 23 tra cereali, formaggi, frutta secca, legumi, dolci | 0,55 |
| 9 | Da carni e pesce si separano uova, latte, frattaglie, formaggi | 0,62 |
| 10 | I vegetali si dividono in legumi + frutta secca (16) e cereali (14) | 0,67 |

## Linkage di Ward

| K | Divisione | R² |
|---:|---|---:|
| 2 | **Carni, pesce, uova, frattaglie (73) contro cereali, legumi, frutta secca, formaggi, vegetali (69)** | 0,23 |
| 3 | 8 frutta e verdure poco proteiche | 0,35 |
| 4 | Da animali: uova, pesce, frattaglie, latticini (21); restano 52 carni e pesce | 0,43 |
| 5 | Le banane | 0,49 |
| 6 | Vegetali divisi a metà: legumi e formaggi contro cereali e frutta secca | 0,55 |
| 8 | 13 legumi da soli | 0,63 |
| 10 | Si stacca l'uva | 0,69 |

## Interpretazione

1. **Ward produce subito gruppi nutrizionalmente sensati.** La prima divisione
   è *proteine animali contro proteine vegetali*: la distinzione più importante
   della qualità proteica. A K = 6 Ward ha già carni e pesce, uova e latticini,
   legumi, cereali e frutta secca, vegetali poco proteici.
2. **Il complete parte dagli alimenti anomali**: banane, macadamia e frutta e
   verdure poco proteiche, cioè proprio gli alimenti con il profilo più
   incerto (vedi [PCA](01_pca.md)). Fino a K = 4 il grande gruppo contiene
   ancora 133 alimenti su 142.
3. **A parità di K, Ward spiega più varianza** (R² 0,35 contro 0,21 a K = 3;
   0,55 contro 0,44 a K = 6). La differenza si chiude a K = 10 (0,69 contro
   0,67), quando anche il complete ha diviso la massa.
4. **I gruppi finali hanno un significato nutrizionale chiaro**: *carni e
   pesce*, *uova e latticini*, *legumi*, *cereali*, *frutta secca*, *vegetali
   poco proteici*. I legumi si separano dai cereali: hanno più lisina, il loro
   profilo è complementare.

## Messaggio per la slide

> "Il profilo di aminoacidi separa da solo proteine animali e vegetali (Ward,
> K = 2) e, con più gruppi, distingue legumi e cereali: le due fonti vegetali
> complementari."

## Materiale per la presentazione

| Slide | Elemento | Percorso | Cosa evidenziare |
|---|---|---|---|
| Ward: le prime divisioni | Dendrogramma Ward a K = 6 | `data/analysis/aminoacidi/clustering_gerarchico/ward/dendrogrammi/dendrogramma_6_cluster.png` | La prima biforcazione animale/vegetale |
| Complete: gli anomali | Dendrogramma complete a K = 5 | `data/analysis/aminoacidi/clustering_gerarchico/complete/dendrogrammi/dendrogramma_5_cluster.png` | I rami singoli (banane, macadamia) |
| R² a confronto | Grafici della varianza dei due metodi | `data/analysis/aminoacidi/clustering_gerarchico/ward/grafici/indicatori_varianza.png`, `.../complete/grafici/indicatori_varianza.png` | Ward più ripido a K piccoli |
| Tabelle delle divisioni | Le due tabelle qui sopra | Fogli `Storia` e `K=10` degli Excel `data/analysis/aminoacidi/clustering_gerarchico/{complete,ward}/fusioni_clustering/composizione_cluster_K2_K65_gerarchico.xlsx` | Ridurre a 5–6 righe |

Fonte: [Risultati del clustering degli aminoacidi](../../analisi_aminoacidi/clustering_gerarchico/04_risultati.md).

---

[Indice degli aminoacidi](README.md) · Precedente: [PCA](01_pca.md) · Successivo: [Stabilità](03_stabilita.md)
