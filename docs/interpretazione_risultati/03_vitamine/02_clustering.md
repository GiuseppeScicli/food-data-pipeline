# Vitamine: clustering gerarchico complete e Ward

## Linkage completo

| K | Divisione | R² |
|---:|---|---:|
| 2 | 5 alimenti: i 4 fegati e l'olio di fegato di merluzzo | 0,31 |
| 3 | Germe e crusca di frumento | 0,38 |
| 4 | 12 verdure e frutti ricchissimi di vitamina C (guava, peperoncini, ribes…) | 0,52 |
| 5–6 | Separazioni interne agli estremi (olio di fegato di merluzzo; germe e crusca) | 0,56–0,58 |
| 7 | 9 alimenti ricchi di vitamine B (rene, cuori, lievito di birra, latte e uova in polvere, muesli) | 0,64 |
| 8 | 9 alimenti ricchi di tiamina (maiale, prosciutti crudi, farina di soia, alcune noci) | 0,69 |
| 10 | 8 alimenti ricchi di niacina (alici, sarda, tonno, arachidi) | 0,74 |
| 11 | **Solo ora** il grande gruppo (388) si divide | 0,82 |

## Linkage di Ward

| K | Divisione | R² |
|---:|---|---:|
| 2 | Gli stessi 5 (fegati e olio di fegato di merluzzo) | 0,31 |
| 3 | I 428 si dividono in 294 e **134 (carni fresche e trasformate, pesce, cereali, frutta secca)** | 0,48 |
| 4 | 8 vegetali ricchissimi di vitamina C | 0,61 |
| 5 | 44, soprattutto carni trasformate | 0,68 |
| 6 | 10 alimenti ricchi di vitamine B | 0,72 |
| 9 | 32 tra verdure e frutta | 0,83 |

## Interpretazione

1. **Entrambi i metodi partono dagli stessi estremi**: i fegati e l'olio di
   fegato di merluzzo (ricchissimi di vitamina A e B2), poi germe e crusca di
   frumento (vitamine B), poi i vegetali ricchissimi di vitamina C. Sono
   alimenti "eccezionali" per contenuto vitaminico e il loro isolamento è
   nutrizionalmente corretto.
2. **La differenza è nella massa degli alimenti.** Il complete continua a
   staccare piccoli gruppi di estremi e tiene **388 alimenti su 433 in un solo
   gruppo fino a K = 10**. Ward divide subito la massa in *carni, pesce e
   cereali* (fonti di vitamine B) contro *frutta, verdure, oli e latticini*.
3. **Ward spiega più varianza a parità di K** (R² 0,48 contro 0,38 a K = 3;
   0,83 contro 0,70 a K = 9).
4. **I gruppi interpretabili sono "per vitamina dominante"**: fonti di A
   (fegati), fonti di B1 (maiale, prosciutti), fonti di B3 (pesce azzurro,
   arachidi), fonti di B in generale (lievito, frattaglie), fonti di C
   (peperoni, peperoncini, agrumi, ribes). Il resto degli alimenti, con valori
   modesti di tutto, non forma gruppi netti.

## Messaggio per la slide

> "Le vitamine isolano bene gli alimenti eccezionali (fegati, germe di grano,
> vegetali ricchi di vitamina C), ma faticano a dividere la massa degli alimenti
> comuni."

## Materiale per la presentazione

| Slide | Elemento | Percorso | Cosa evidenziare |
|---|---|---|---|
| Gli estremi | Dendrogramma complete a K = 4 | `data/analysis/vitamine/clustering_gerarchico/complete/dendrogrammi/dendrogramma_4_cluster.png` | Tre rami sottili (fegati, germe/crusca, vitamina C) e un ramo enorme |
| Ward divide la massa | Dendrogramma Ward a K = 6 | `data/analysis/vitamine/clustering_gerarchico/ward/dendrogrammi/dendrogramma_6_cluster.png` | La divisione 294/134 a K = 3 |
| Sbilanciamento | Bilanciamento dei due metodi | `data/analysis/vitamine/clustering_gerarchico/{complete,ward}/grafici/indicatori_bilanciamento.png` | Massimo del complete > 380 fino a K = 10 |
| Gruppi per vitamina dominante | Tabella da costruire: gruppo → vitamina → esempi | Sezione "Interpretazione", punto 4; dettagli nei fogli `K=10` degli Excel `data/analysis/vitamine/clustering_gerarchico/{complete,ward}/fusioni_clustering/composizione_cluster_K2_K65_gerarchico.xlsx` | Un'icona per vitamina |

Fonte: [Risultati del clustering delle vitamine](../../analisi_vitamine/clustering_gerarchico/04_risultati.md).

---

[Indice delle vitamine](README.md) · Precedente: [PCA](01_pca.md) · Successivo: [Stabilità](03_stabilita.md)
