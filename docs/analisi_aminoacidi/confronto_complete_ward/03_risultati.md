# Risultati dell'esecuzione

Esecuzione del 25 novembre 2026 sul database operativo, in sola lettura: 142
alimenti (bevande alcoliche escluse), nove variabili standardizzate, K da 2 a
65. Verifiche con i due `fusioni_clustering.csv`: `coincide`. I valori esatti
sono in `data/analysis/aminoacidi/clustering_confronto/riepilogo.json`.

## ARI e AMI per K

| K | ARI | AMI | Quota concordante | Lettura |
|---|---|---|---|---|
| 2 | 0,001 | 0,001 | 52,1 % | Complete stacca le banane, Ward divide 73 contro 69. |
| 3 | 0,154 | 0,310 | 57,0 % | Entrambi staccano 7–8 tra frutta e verdure; il grande gruppo di complete (134) resta intero. |
| 4 | 0,092 | 0,226 | 46,5 % | Minimo: complete stacca la macadamia, Ward le uova con pesce e frattaglie. |
| 5 | 0,190 | 0,410 | 62,7 % | Complete separa 30 vegetali, Ward le banane. |
| 6 | 0,289 | 0,416 | 56,3 % | |
| 8 | 0,574 | 0,666 | 66,2 % | Da qui accordo buono. |
| 9 | 0,771 | 0,767 | 81,7 % | Complete divide carni e pesce come Ward a K = 4. |
| 10 | 0,784 | 0,773 | 85,2 % | |
| 15 | 0,532 | 0,711 | 71,1 % | |
| 20 | 0,532 | 0,722 | 64,8 % | |
| 25 | 0,548 | 0,745 | 69,0 % | |
| 30 | 0,563 | 0,775 | 73,9 % | |
| 40 | 0,514 | 0,746 | 71,1 % | |
| 50 | 0,718 | 0,840 | 84,5 % | |
| 63 | 0,851 | 0,876 | 93,0 % | Massimi di ARI e AMI. |
| 65 | 0,833 | 0,858 | 90,1 % | |

Per intervalli: da K = 2 a 7 ARI tra 0,00 e 0,48; a K = 8–10 tra 0,57 e 0,78;
da K = 11 a 65 ARI tra 0,43 e 0,85, AMI tra 0,71 e 0,88. Il riepilogo indica
come K con ARI e AMI massimi K = 63.

## Lettura

- Senza le bevande non c'è più l'accordo perfetto a K = 2 della versione 1, che
  era dovuto al gruppo di profili identici: l'accordo a K piccoli misura ora la
  differenza reale tra i due metodi, ed è basso.
- I due linkage concordano sul gruppo di frutta e verdure poco proteiche
  (uva, pomodori, pesche, cavolo cappuccio, funghi porcini, asparagi di bosco,
  peperoni; Ward vi aggiunge le arance), separato da entrambi a K = 3.
- A K piccoli il disaccordo viene dal grande gruppo di complete (134 alimenti
  a K = 3, 96 a K = 6), che Ward divide subito in proteine animali e vegetali.
- Complete isola alimenti singoli (banane a K = 2, macadamia a K = 4, uva a
  K = 7) che Ward stacca più tardi (banane a K = 5, uva a K = 10).
- A K = 9–10 l'accordo è il più alto prima dei K grandi (ARI 0,77–0,78): le due
  partizioni distinguono carni e pesce, uova e latticini, legumi, cereali e
  frutta secca, frutta e verdure.
- Abbinamenti deboli (Jaccard < 0,2): 160 su 2 144 coppie, al massimo 2 per K
  fino a K = 16.

Le composizioni dei cluster abbinati sono nell'[Excel degli abbinamenti](06_excel.md)
e nella pagina 3D.

---

[Indice del confronto](README.md)
