# Risultati dell'esecuzione

Esecuzione del 24 novembre 2026 su `nutrizione_db`, 766 alimenti, K da 2 a 65
(la prima esecuzione, del 23 novembre, arrivava a K = 16: i valori da 2 a 16
sono identici).
Verifiche: partizioni coincidenti con `partizioni_kmeans.csv` e con
`fusioni_clustering.csv` (`complete`). scikit-learn 1.9.1.

## ARI e AMI per K

| K | ARI | AMI | Quota concordante | Numerosità k-means | Numerosità gerarchico |
|---:|---:|---:|---:|---|---|
| 2 | 0,804 | 0,708 | 95,8 % | 618, 148 | 650, 116 |
| 3 | 0,646 | 0,598 | 88,9 % | 573, 149, 44 | 556, 116, 94 |
| 4 | 0,648 | 0,619 | 84,6 % | 466, 149, 28, 123 | 554, 116, 94, 2 |
| 5 | 0,358 | 0,554 | 63,3 % | 280, 141, 28, 111, 206 | 554, 116, 73, 2, 21 |
| 6 | 0,309 | 0,528 | 55,1 % | 254, 98, 28, 111, 201, 74 | 554, 97, 73, 2, 21, 19 |
| 7 | 0,433 | 0,636 | 58,9 % | 236, 64, 28, 110, 200, 59, 69 | 479, 97, 73, 2, 21, 19, 75 |
| 8 | 0,423 | 0,650 | 59,1 % | 234, 64, 22, 102, 193, 59, 69, 23 | 479, 97, 50, 2, 21, 19, 75, 23 |
| 9 | 0,426 | 0,664 | 58,7 % | 230, 64, 21, 102, 195, 59, 69, 24, 2 | 479, 97, 50, 2, 21, 19, 71, 23, 4 |
| 10 | 0,423 | 0,665 | 57,6 % | 229, 66, 22, 103, 194, 56, 53, 22, 2, 19 | 479, 82, 50, 2, 21, 19, 71, 23, 4, 15 |
| 11 | 0,481 | 0,700 | 60,8 % | 229, 71, 23, 56, 184, 56, 49, 22, 2, 19, 55 | 448, 82, 50, 2, 21, 19, 71, 23, 4, 15, 31 |
| 12 | 0,359 | 0,651 | 53,7 % | 152, 61, 22, 46, 179, 49, 51, 22, 2, 18, 68, 96 | 448, 70, 50, 2, 21, 19, 71, 23, 4, 15, 31, 12 |
| 13 | 0,678 | 0,784 | 76,4 % | 152, 33, 21, 46, 179, 44, 34, 23, 2, 16, 68, 94, 54 | 242, 70, 50, 2, 21, 19, 71, 23, 4, 15, 31, 12, 206 |
| 14 | 0,672 | 0,775 | 76,1 % | 151, 26, 21, 44, 180, 43, 38, 17, 2, 18, 67, 95, 56, 8 | 242, 70, 50, 2, 21, 19, 71, 16, 4, 15, 31, 12, 206, 7 |
| 15 | 0,635 | 0,788 | 72,6 % | 150, 29, 18, 48, 152, 43, 33, 17, 2, 18, 35, 95, 58, 10, 58 | 242, 70, 50, 2, 21, 19, 40, 16, 4, 15, 31, 12, 206, 7, 31 |
| 16 | 0,640 | 0,803 | 76,0 % | 150, 32, 21, 48, 153, 39, 31, 17, 2, 16, 35, 89, 57, 8, 55, 13 | 242, 70, 48, 2, 21, 19, 40, 16, 4, 15, 31, 12, 206, 7, 31, 2 |

Numerosità nell'ordine di numero del cluster, come negli Excel dei due metodi.

Da K = 17 a 65 (le numerosità sono nel foglio "ARI e AMI per K" e in
`riepilogo.json`):

<details>
<summary>Tabella K = 17..65</summary>

| K | ARI | AMI | Quota concordante |
|---:|---:|---:|---:|
| 17 | 0,623 | 0,778 | 72,3 % |
| 18 | 0,682 | 0,822 | 76,2 % |
| 19 | 0,582 | 0,778 | 65,7 % |
| 20 | 0,639 | 0,787 | 73,5 % |
| 21 | 0,570 | 0,781 | 67,2 % |
| 22 | 0,608 | 0,799 | 67,9 % |
| 23 | 0,601 | 0,788 | 66,2 % |
| 24 | 0,501 | 0,737 | 60,2 % |
| 25 | 0,526 | 0,736 | 57,8 % |
| 26 | 0,504 | 0,753 | 60,8 % |
| 27 | 0,547 | 0,765 | 64,5 % |
| 28 | 0,518 | 0,743 | 61,5 % |
| 29 | 0,490 | 0,731 | 58,1 % |
| 30 | 0,496 | 0,722 | 62,0 % |
| 31 | 0,457 | 0,714 | 53,0 % |
| 32 | 0,484 | 0,741 | 61,9 % |
| 33 | 0,461 | 0,734 | 56,7 % |
| 34 | 0,607 | 0,752 | 64,4 % |
| 35 | 0,606 | 0,758 | 65,1 % |
| 36 | 0,521 | 0,757 | 61,2 % |
| 37 | 0,566 | 0,745 | 62,9 % |
| 38 | 0,624 | 0,763 | 65,4 % |
| 39 | 0,633 | 0,767 | 66,8 % |
| 40 | 0,643 | 0,774 | 66,1 % |
| 41 | 0,538 | 0,753 | 60,6 % |
| 42 | 0,605 | 0,771 | 66,4 % |
| 43 | 0,638 | 0,780 | 65,5 % |
| 44 | 0,644 | 0,789 | 67,4 % |
| 45 | 0,670 | 0,792 | 69,2 % |
| 46 | 0,548 | 0,756 | 62,3 % |
| 47 | 0,568 | 0,776 | 65,1 % |
| 48 | 0,527 | 0,764 | 63,2 % |
| 49 | 0,548 | 0,780 | 63,8 % |
| 50 | 0,523 | 0,768 | 61,4 % |
| 51 | 0,655 | 0,783 | 68,7 % |
| 52 | 0,553 | 0,780 | 62,8 % |
| 53 | 0,501 | 0,760 | 61,5 % |
| 54 | 0,532 | 0,770 | 63,1 % |
| 55 | 0,597 | 0,792 | 65,9 % |
| 56 | 0,524 | 0,775 | 62,8 % |
| 57 | 0,528 | 0,771 | 63,3 % |
| 58 | 0,511 | 0,763 | 59,9 % |
| 59 | 0,579 | 0,796 | 66,8 % |
| 60 | 0,616 | 0,802 | 68,8 % |
| 61 | 0,596 | 0,788 | 68,5 % |
| 62 | 0,603 | 0,808 | 71,4 % |
| 63 | 0,645 | 0,823 | 73,5 % |
| 64 | 0,571 | 0,783 | 69,3 % |
| 65 | 0,602 | 0,799 | 70,4 % |

</details>

ARI massimo 0,804 a K = 2; AMI massimo 0,823 a K = 63.

![ARI e AMI al variare di K](../../../data/analysis/macronutrienti/clustering_confronto/grafici/ari_ami_per_k.png)

*Il grafico è in `data/`, esclusa da Git: il collegamento funziona solo in locale dopo l'esecuzione.*

## Lettura

- **K = 2–4: accordo buono o forte.** A K = 2 entrambi i metodi separano gli
  alimenti ricchi di carboidrati (centroide k-means circa 9 g di proteine, 8 di
  lipidi, 62 di carboidrati) dal resto: ARI 0,80, il 95,8 % degli alimenti nello
  stesso gruppo. A K = 3 il k-means isola anche gli alimenti molto grassi
  (centroide circa 76 g di lipidi) e l'accordo resta buono (ARI 0,65).
- **K = 5–12: l'accordo cala (ARI 0,31–0,48) ma l'AMI resta 0,53–0,70.** Il
  gerarchico con linkage completo continua a isolare piccoli gruppi
  (cluster di 2, 4, 15, 19, 21 alimenti) e mantiene un grande cluster di
  554–448 alimenti. Il k-means invece divide in sottogruppi di dimensioni medie
  la parte non ricca di carboidrati né molto grassa (a K = 5, centroidi circa:
  3 g di proteine, 3 di lipidi e 10 di carboidrati per 280 alimenti acquosi;
  19, 6 e 1 g per 206 alimenti proteici e magri; 21, 31 e 2 g per 111 alimenti
  proteici e grassi). Molte coppie risultano discordanti e l'ARI, dominato dal
  grande cluster, scende; l'AMI, meno sensibile allo squilibrio, mostra che la
  struttura dei gruppi minori resta in buona parte condivisa.
- **K = 13–16: l'accordo risale (ARI 0,64–0,68, AMI 0,78–0,80).** A K = 13 il
  gerarchico divide finalmente il grande cluster (448 → 242 + 206) e le due
  partizioni tornano simili.
- **K = 17–65: accordo stabile, buono per l'ARI (0,46–0,68, media 0,57) e
  alto per l'AMI (0,71–0,82, media 0,77).** Il quadro non cambia più in modo
  netto: l'ARI oscilla da un K all'altro, scende sotto 0,5 tra K = 29 e 33
  e supera 0,6 in diversi K (34–35, 38–40, 42–45, 51, 60, 62–63, 65); l'AMI
  supera 0,8 a K = 18, 60, 62 e 63. La quota concordante resta tra 53 % e 76 %.

## Matrici ARI e AMI

Fuori diagonale emerge lo sfasamento tra i due metodi: le partizioni k-means da
K = 6 a 11 somigliano di più alle partizioni gerarchiche da K = 13 a 22 (ARI
0,79–0,85) che a quelle con lo stesso K (ARI 0,31–0,48). Il massimo della
matrice ARI (64 × 64) è 0,853 (k-means K = 11 contro gerarchico K = 22); nel
blocco K = 2..16 resta 0,84 (k-means K = 11 contro gerarchico K = 15). Il
massimo della matrice AMI è 0,830 (k-means K = 18 contro gerarchico K = 22). Per
61 dei 64 K del k-means la partizione gerarchica più simile (ARI massimo sulla
riga) ha un K più alto. In altre parole, il gerarchico ha
bisogno di più cluster per arrivare alla stessa suddivisione dei gruppi
principali, perché spende i primi cluster per isolare pochi alimenti estremi.

## Coppie abbinate

Su 2144 coppie (K = 2..65), 375 sono deboli (Jaccard < 0,2). Fino a K = 16 sono
18 su 135: nessuna a K = 2 e 3, una o due per ogni K successivo, sempre con un
cluster gerarchico piccolo, da 2 a 19 alimenti, abbinato a un cluster k-means
che quel gruppo non lo isola. Da K = 17 crescono con K (da 3 a 11 per K): il
cluster gerarchico coinvolto ha in mediana 2 alimenti (da 1 a 40), quello
k-means 17 (da 2 a 90); in 343 coppie deboli su 357 il cluster gerarchico è il
più piccolo dei due. Per esempio, a K = 6:

- cluster k-means 5 (201 alimenti) ↔ gerarchico 4 (2 alimenti, entrambi in
  comune): Jaccard 0,01;
- cluster k-means 6 (74 alimenti) ↔ gerarchico 6 (19 alimenti, nessuno in
  comune): Jaccard 0.

Sono la traccia, coppia per coppia, dello sfasamento descritto sopra: il
gerarchico spende cluster per pochi alimenti estremi, il k-means per dividere i
gruppi grandi. Le coppie con Jaccard alto mostrano invece i gruppi riconosciuti
da entrambi (a K = 2, Jaccard 0,95 e 0,78). L'elenco completo è nel foglio
"Riepilogo abbinamenti" e in `riepilogo.json`; le coppie si esplorano nel
[grafico 3D](09_grafico_3d.md).

## Conclusione provvisoria

I due metodi concordano sulla struttura di fondo (in particolare la separazione
degli alimenti ricchi di carboidrati) e, con abbastanza cluster, anche sui gruppi
intermedi; divergono nell'ordine con cui li separano. L'indicazione utile per la scelta di K è che le partizioni
k-means con K intermedio (6–11) hanno un corrispondente gerarchico a K più alto,
e lo sfasamento continua fino a K = 65: oltre K = 16 l'accordo resta stabile ma
non migliora, mentre aumentano le coppie deboli dovute ai piccoli cluster
isolati dal gerarchico.
La scelta di K resta da fare con indici di qualità (vedi
[Limiti e sviluppi](04_limiti_e_sviluppi.md)).

---

[Indice del confronto](README.md)
