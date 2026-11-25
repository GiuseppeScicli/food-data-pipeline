# Risultati dell'esecuzione

Esecuzione del 25 novembre 2026 sul database operativo, in sola lettura: 433
alimenti, cinque vitamine standardizzate, K da 2 a 65. Verifiche con i due
`fusioni_clustering.csv`: `coincide`. I valori esatti sono in
`data/analysis/vitamine/clustering_confronto/riepilogo.json`.

## ARI e AMI per K

| K | ARI | AMI | Quota concordante | Lettura |
|---|---|---|---|---|
| 2 | 1,000 | 1,000 | 100 % | Identiche: i 4 fegati e l'olio di fegato di merluzzo contro gli altri 428. |
| 3 | 0,067 | 0,170 | 69,5 % | Minimo: complete stacca germe e crusca di frumento, Ward divide i 428 in 294 e 134. |
| 4 | 0,128 | 0,287 | 68,6 % | Entrambi staccano i vegetali più ricchi di vitamina C (12 in complete, 8 in Ward). |
| 6 | 0,111 | 0,226 | 68,1 % | |
| 8 | 0,252 | 0,424 | 72,3 % | |
| 10 | 0,240 | 0,393 | 67,7 % | Complete ha ancora un gruppo di 388 alimenti, Ward il più grande di 254. |
| 12 | 0,488 | 0,561 | 72,5 % | Complete divide il suo grande gruppo (340 + 48). |
| 15 | 0,353 | 0,577 | 55,7 % | |
| 20 | 0,429 | 0,682 | 60,7 % | |
| 25 | 0,513 | 0,718 | 64,9 % | |
| 29 | 0,545 | 0,756 | 68,8 % | Massimo dell'ARI escluso K = 2. |
| 30 | 0,542 | 0,764 | 70,9 % | |
| 40 | 0,474 | 0,773 | 65,8 % | |
| 50 | 0,529 | 0,807 | 69,7 % | |
| 52 | 0,530 | 0,810 | 69,5 % | Massimo dell'AMI escluso K = 2. |
| 65 | 0,447 | 0,764 | 65,1 % | |

Per intervalli: da K = 3 a 9 ARI tra 0,07 e 0,25 e AMI tra 0,17 e 0,42; da
K = 10 a 30 ARI tra 0,23 e 0,54 e AMI tra 0,39 e 0,76; da K = 31 a 65 ARI tra
0,40 e 0,54 e AMI tra 0,74 e 0,81. Il riepilogo indica come K con ARI e AMI
massimi K = 2, dove l'accordo è perfetto perché entrambi i metodi staccano per
primi gli stessi 5 alimenti estremi (vedi [Metodo](02_metodo.md)).

## Lettura

- I due linkage concordano sugli alimenti estremi: i 4 fegati e l'olio di
  fegato di merluzzo (separati a K = 2), germe e crusca di frumento, i
  vegetali più ricchi di vitamina C, il piccolo gruppo di alimenti ricchi di
  vitamine B (rene, cuori, lievito, latte e uova in polvere).
- A K piccoli il disaccordo viene dal grande gruppo di complete (426 alimenti
  a K = 3, 388 a K = 10), che Ward divide subito in carni, pesce e cereali da
  un lato e frutta, verdure, oli e latticini dall'altro.
- L'accordo resta moderato anche a K grandi (ARI mai sopra 0,55 dopo K = 2),
  più basso che negli aminoacidi (ARI fino a 0,82) e paragonabile ai minerali:
  con cinque vitamine poco correlate e molto asimmetriche i gruppi interni
  sono poco netti. L'AMI, meno sensibile ai cluster grandi, sale fino a 0,81.
- Abbinamenti deboli (Jaccard < 0,2): 312 su 2 144 coppie, al massimo 4 per K
  fino a K = 16.

Le composizioni dei cluster abbinati sono nell'[Excel degli abbinamenti](06_excel.md)
e nella pagina 3D.

---

[Indice del confronto](README.md)
