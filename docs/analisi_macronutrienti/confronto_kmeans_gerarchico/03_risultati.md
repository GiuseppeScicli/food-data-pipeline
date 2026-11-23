# Risultati dell'esecuzione

Esecuzione del 23 novembre 2026 su `nutrizione_db`, 766 alimenti, K da 2 a 16.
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

## Matrici ARI e AMI

Fuori diagonale emerge lo sfasamento tra i due metodi: le partizioni k-means da
K = 6 a 11 somigliano di più alle partizioni gerarchiche da K = 13 a 16 (ARI
0,78–0,84) che a quelle con lo stesso K. Il massimo della matrice ARI è 0,84
(k-means K = 11 contro gerarchico K = 13–16). In altre parole, il gerarchico ha
bisogno di più cluster per arrivare alla stessa suddivisione dei gruppi
principali, perché spende i primi cluster per isolare pochi alimenti estremi.

## Coppie abbinate

Su 135 coppie (K = 2..16), 18 sono deboli (Jaccard < 0,2): nessuna a K = 2 e 3,
una o due per ogni K successivo. Coinvolgono sempre un cluster gerarchico
piccolo, da 2 a 19 alimenti, abbinato a un cluster k-means che quel gruppo non
lo isola. Per esempio, a K = 6:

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
k-means con K intermedio (6–11) hanno un corrispondente gerarchico a K più alto.
La scelta di K resta da fare con indici di qualità (vedi
[Limiti e sviluppi](04_limiti_e_sviluppi.md)).

---

[Indice del confronto](README.md)
