# Risultati dell'esecuzione

Esecuzione del 25 novembre 2026: gerarchico `complete` (distanza coseno) contro
k-means euclideo su vettori a norma 1, 464 chiavi, K = 2..65, scikit-learn 1.9.1.
Le partizioni ricalcolate coincidono con `partizioni_kmeans.csv` e con
`fusioni_clustering.csv` (verifiche `coincide`). Durata 4 min 5 s (quasi tutta per
ricalcolare il k-means). Commit registrato `24b53c8-dirty`: il codice del
confronto non era ancora versionato.

## Accordo

| K | ARI | AMI | Quota concordante |
| ---: | ---: | ---: | ---: |
| 2 | 0,248 | 0,212 | 75,0 % |
| 3 | 0,252 | 0,217 | 60,1 % |
| 4 | **0,490** | 0,413 | 68,8 % |
| 5 | 0,310 | 0,390 | 48,7 % |
| 6 | 0,412 | 0,485 | 56,0 % |
| 10 | 0,299 | 0,502 | 44,0 % |
| 20 | 0,318 | 0,543 | 45,9 % |
| 30 | 0,352 | 0,581 | 48,9 % |
| 40 | 0,421 | 0,570 | 52,8 % |
| 50 | 0,372 | 0,563 | 49,8 % |
| 55 | 0,482 | **0,624** | 61,4 % |
| 65 | 0,371 | 0,547 | 56,7 % |

- **ARI moderato** per tutti i K (0,25–0,49, mediana 0,36); massimo a K = 4.
- **AMI buono** da K = 7 in poi (0,50–0,62, mediana 0,56); massimo a K = 55.
- Come nei macronutrienti, AMI più alto dell'ARI indica che molti gruppi piccoli e
  medi coincidono, mentre i gruppi grandi sono divisi in modo diverso.
- La quota concordante resta intorno al 45–60 %: circa metà delle chiavi cade
  nello stesso cluster dopo l'abbinamento.

**K = 4.** Le grandi famiglie si corrispondono in parte: il gruppo salato
(k-means 205 chiavi, *Salsiccia*; gerarchico 203) ha Jaccard 0,77; frutta (79,
*Frutta*) e frutta fresca del gerarchico (63, *Pera*) 0,56. Divergono il gruppo dei
latticini e dolci del gerarchico (112, *Latteria*) e quello di cereali e legumi
(86, *Quinoa*), che il k-means ricompone in modo diverso (109, *Mais dolce*; 71,
*Carciofo*).

**Coppie abbinate deboli** (Jaccard < 0,2): 1 a K = 5, 4 a K = 10 e 20, 8 a K = 30,
11 a K = 40, 17 a K = 50, 14 a K = 65. A K = 20 nessuna coppia ha Jaccard ≥ 0,8;
le più simili sono farine e cereali (k-means *Farina*, 32 chiavi; gerarchico
*Frumento*, 24; Jaccard 0,75) e bevande alcoliche (*Aperitivo a base di vino*,
16 e 17; 0,65).

## Qualità delle partizioni

| K | W k-means | W gerarchico | Silhouette k-means | Silhouette gerarchico |
| ---: | ---: | ---: | ---: | ---: |
| 2 | 0,301 | 0,317 | **0,152** | 0,071 |
| 4 | 0,282 | 0,294 | 0,147 | 0,089 |
| 10 | 0,252 | 0,266 | 0,102 | 0,102 |
| 20 | 0,231 | 0,244 | 0,094 | 0,064 |
| 30 | 0,217 | 0,224 | 0,094 | 0,084 |
| 40 | 0,205 | 0,210 | 0,101 | 0,098 |
| 50 | 0,195 | 0,196 | 0,097 | 0,115 |
| 60 | 0,185 | 0,185 | 0,099 | 0,117 |
| 65 | 0,179 | 0,180 | 0,117 | **0,120** |

- **Silhouette bassa per entrambi i metodi** (sempre tra 0,06 e 0,15): i cluster
  sono distinguibili ma molto sovrapposti, coerentemente con similarità coseno
  concentrate tra 0,51 e 0,96. Nessun K emerge nettamente.
- Il **k-means è migliore fino a K ≈ 40** (silhouette più alta in 37 K su 64, W più
  basso fino a K = 53); il **gerarchico è migliore oltre K ≈ 45** per silhouette e,
  a partire da K ≈ 54, anche per W.
- **Avvisi**: a K = 54 e da 57 a 64 il W del k-means supera quello del gerarchico
  (scarti tra 0,0001 e 0,0017). Il k-means è rimasto in un ottimo locale:
  la partizione del gerarchico è una soluzione migliore per il suo stesso criterio.
  A K = 55, 56 e 65 il k-means torna uguale o di poco sotto.

## Lettura

- I due metodi concordano sulle **grandi famiglie di sapore** (salato/umami,
  frutta) e su diversi gruppi piccoli e netti (farine e cereali, bevande
  alcoliche), ma dividono in modo diverso i gruppi grandi e
  misti. L'accordo è moderato (ARI) o buono (AMI), mai forte.
- Fino a K ≈ 40 il k-means dà partizioni più compatte e più bilanciate; ad alto K
  le 50 inizializzazioni non bastano e il gerarchico, annidato, è competitivo o migliore.
- Nessuno dei due indica un K ottimale: la scelta di K resta guidata
  dall'interpretabilità dei gruppi.

---

[Indice del confronto](README.md)
