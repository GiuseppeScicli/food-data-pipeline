# Risultati dell'esecuzione

Esecuzione del 25 novembre 2026 sul database operativo, in sola lettura: 154
alimenti, nove variabili standardizzate, K da 2 a 65. Verifiche con i due
`fusioni_clustering.csv`: `coincide`. I valori esatti sono in
`data/analysis/aminoacidi/clustering_confronto/riepilogo.json`.

## ARI e AMI per K

| K | ARI | AMI | Quota concordante | Lettura |
|---|---|---|---|---|
| 2 | 1,000 | 1,000 | 100 % | Identiche: 12 bevande contro 142 altri alimenti. |
| 3 | 0,266 | 0,463 | 70,1 % | Complete stacca le banane; Ward divide i 142 in 97 e 45. |
| 4 | 0,186 | 0,379 | 61,0 % | Minimo: complete stacca 8 tra frutta e verdure, Ward i legumi con i formaggi. |
| 5 | 0,254 | 0,497 | 61,7 % | Gli 8 tra frutta e verdure ora sono anche in Ward. |
| 6 | 0,330 | 0,503 | 63,0 % | |
| 8 | 0,428 | 0,610 | 63,6 % | |
| 9 | 0,577 | 0,700 | 71,4 % | Complete divide il suo grande gruppo: da qui accordo buono. |
| 10 | 0,543 | 0,710 | 68,8 % | |
| 15 | 0,600 | 0,785 | 73,4 % | |
| 20 | 0,635 | 0,801 | 72,7 % | |
| 25 | 0,705 | 0,810 | 79,2 % | |
| 30 | 0,695 | 0,798 | 77,3 % | |
| 40 | 0,761 | 0,853 | 85,7 % | |
| 50 | 0,685 | 0,820 | 78,6 % | |
| 65 | 0,818 | 0,869 | 89,6 % | Massimi di ARI e AMI (escluso K = 2). |

Per intervalli: da K = 3 a 9 ARI tra 0,19 e 0,58; da K = 10 a 33 ARI tra 0,54
e 0,73, AMI tra 0,71 e 0,83; da K = 34 a 65 ARI tra 0,65 e 0,82, AMI tra 0,80 e
0,87. Il riepilogo indica come K con ARI e AMI massimi K = 2, dove l'accordo è
perfetto per costruzione (vedi [Metodo](02_metodo.md)); il massimo sui K
successivi è a K = 65.

## Lettura

- I due linkage concordano sul gruppo delle bevande con sole tracce, che resta
  intatto a ogni K, e sugli 8 tra frutta e verdure poco proteiche (uva,
  arance, pomodori, asparagi di bosco, cavolo cappuccio, funghi porcini,
  peperoni, pesche), che complete separa a K = 4 e Ward a K = 5.
- A K piccoli il disaccordo viene dal grande gruppo di complete (141 alimenti a
  K = 3, 112 a K = 6), che Ward divide subito per tipo di alimento: carni e
  pesce, cereali e frutta secca, legumi con formaggi.
- Complete isola alimenti singoli (banane a K = 3, macadamia a K = 5, uva a
  K = 7) che Ward lascia nei gruppi grandi più a lungo; le banane sono isolate
  anche da Ward da K = 7.
- Rispetto ai minerali l'accordo è più alto e arriva prima (ARI ≥ 0,5 da K = 9
  invece che da K ≈ 45): il profilo degli aminoacidi ha gruppi più netti.
- Abbinamenti deboli (Jaccard < 0,2): 172 su 2 144 coppie, al massimo 3 per K
  fino a K = 16.

Le composizioni dei cluster abbinati sono nell'[Excel degli abbinamenti](06_excel.md)
e nella pagina 3D.

---

[Indice del confronto](README.md)
