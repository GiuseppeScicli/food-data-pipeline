# Risultati

Esecuzione del 25/11/2026 con `esegui_tutto` (durata circa 6 minuti): 766
alimenti, nessuno escluso per dati, 13 bevande alcoliche escluse per categoria.
Tutte le verifiche interne sono superate: scomposizione T = W + B, alimenti del
k-means uguali a quelli del gerarchico, Excel e confronto coerenti con i CSV.

## PCA

Le correlazioni tra i tre nutrienti sono deboli (proteine–lipidi 0,10,
proteine–carboidrati −0,21, lipidi–carboidrati −0,15), quindi la varianza si
distribuisce su tutte e tre le componenti:

| Componente | % varianza | Autovalore | Lettura |
|---|---|---|---|
| PC1 | 43,7 % | 1,31 | carboidrati (+0,64) contro proteine (−0,59) e lipidi (−0,50): alimenti amidacei e zuccherini contro alimenti di origine animale e grassi |
| PC2 | 30,3 % | 0,91 | lipidi (+0,83) contro proteine (−0,54): grassi contro proteici magri |
| PC3 | 26,0 % | 0,78 | tutti positivi: densità complessiva di macronutrienti (alimenti secchi contro acquosi) |

Solo PC1 supera il criterio di Kaiser. In grammi PC1 + PC2 spiegavano l'89 % e
ogni componente coincideva quasi con un nutriente; standardizzati ne spiegano il
74 % e tutte e tre le componenti combinano più nutrienti.

## K-means

| K | 2 | 3 | 4 | 5 | 6 | 8 | 10 | 12 |
|---|---|---|---|---|---|---|---|---|
| R² | 0,32 | 0,54 | 0,75 | 0,81 | 0,84 | 0,88 | 0,90 | 0,92 |

Il gomito è a **K = 4**. A K = 5 i gruppi sono:

| Cluster | n | Proteine / lipidi / carboidrati (g) | Contenuto prevalente |
|---|---|---|---|
| Acquosi, poco energetici | 290 | 3,0 / 3,2 / 9,6 | verdure, frutta, ricette |
| Proteici magri | 227 | 18,3 / 8,2 / 1,5 | pesce, carni fresche, salumi magri |
| Amidacei e zuccherini | 140 | 9,1 / 7,7 / 63,0 | cereali, dolci, frutta disidratata |
| Grassi | 29 | 2,4 / 89,2 / 1,7 | oli, grassi, alcuni semi |
| Proteici e grassi | 80 | 27,4 / 31,5 / 3,0 | salumi, formaggi, frutta secca |

Differenza principale dai grammi: **i proteici magri si separano dai vegetali
già a K = 2** (in grammi solo a K = 5). A K = 6 compare il gruppo isolato di
isolato proteico di soia e stoccafisso (circa 83 g di proteine). Avviso: W non
diminuisce passando da K = 58 a K = 59 (ottimo locale del k-means, irrilevante
a K così alti).

## Gerarchico complete

Con i valori standardizzati il complete isola per primi gli estremi:

- K = 2: soia isolato proteico e stoccafisso (n = 2) contro tutto il resto;
- K = 3: alimenti grassi e proteici, cioè salumi, formaggi e oli (n = 129);
- K = 4: gli oli si staccano (n = 34);
- K = 5: gli amidacei e zuccherini si staccano (n = 157), il gruppo grande scende a 478;
- K = 6: legumi secchi (n = 13), che in grammi restavano con i cereali.

I salti maggiori della distanza di fusione suggeriscono di tagliare a **K = 5**
(+30 % verso K = 4) e K = 3 (+22 %). Il gruppo da 478 alimenti tiene ancora
insieme vegetali e proteici magri, come in grammi.

## Confronto k-means vs gerarchico

| K | ARI | AMI | Quota concordante |
|---|---|---|---|
| 2 | 0,00 | 0,00 | 56 % |
| 3–4 | 0,07–0,11 | 0,23–0,32 | 56–57 % |
| 5–7 | 0,49–0,50 | 0,64–0,66 | 63–68 % |
| 15 | **0,70** | 0,74 | 74 % |
| 20–65 | 0,46–0,55 | 0,74–0,77 | 61–66 % |

ARI massimo 0,72 a K = 16, AMI massimo 0,78 a K = 52. A K basso i metodi
non concordano: il complete isola i due alimenti estremi, il k-means divide
alimenti animali e vegetali. Da K = 5 in poi l'accordo è moderato o buono.

## Lettura complessiva

La standardizzazione fa contare le proteine e separa meglio i proteici magri, i
legumi e i gruppi grassi e proteici. Il k-means dà i gruppi più leggibili (K = 4–5).
Il complete standardizzato resta sensibile agli estremi (n = 2 a K = 2) e la sua
partizione diventa informativa solo da K = 5.
