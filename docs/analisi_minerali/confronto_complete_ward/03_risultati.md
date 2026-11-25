# Risultati dell'esecuzione

Esecuzione del 25 novembre 2026, 484 alimenti, K da 2 a 65. Verifiche:
partizioni ricalcolate uguali a `fusioni_clustering.csv` di entrambi i metodi
(`coincide`).

## ARI e AMI per K

| K | ARI | AMI | Quota concordante | Lettura |
|---|---|---|---|---|
| 2 | 0,01 | 0,01 | 80 % | scarso |
| 3 | 0,04 | 0,03 | 81 % | scarso |
| 4 | 0,15 | 0,16 | 82 % | scarso |
| 5 | 0,34 | 0,31 | 86 % | moderato |
| 6 | 0,11 | 0,19 | 58 % | scarso |
| 10 | 0,26 | 0,49 | 64 % | moderato |
| 11 | 0,41 | 0,64 | 70 % | moderato / buono |
| 12–33 | 0,20–0,27 | 0,51–0,64 | 42–53 % | moderato / buono |
| 34–44 | 0,40–0,53 | 0,68–0,75 | 58–65 % | moderato / buono |
| 45–62 | 0,57–0,65 | 0,77–0,81 | 67–73 % | buono / forte |
| 63–65 | 0,49–0,50 | 0,77–0,78 | 64–65 % | moderato / buono |

Massimi: ARI 0,646 e AMI 0,809, entrambi a K = 56.

## Lettura

- **Fino a K = 5 i metodi non si somigliano** (ARI ≤ 0,34), anche se la quota
  concordante supera l'80 %: complete stacca uno, due, otto, sedici alimenti
  estremi e lascia insieme gli altri; Ward divide subito 388 contro 96. La quota
  è alta solo perché il grande gruppo di complete contiene quasi tutto il
  gruppo di 388 di Ward: è il caso in cui la quota, non corretta per il caso,
  inganna.
- **A K = 6 l'accordo crolla** (ARI 0,11): Ward divide il gruppo di 388 in 262
  e 126, mentre complete continua a staccare piccoli gruppi.
- **Tra K = 10 e 33 l'AMI è buono (0,5–0,64) ma l'ARI resta basso (0,2–0,27)**:
  i gruppi piccoli e medi coincidono (milza; salsa di soia e minestrone; latte in
  polvere; formaggi stagionati; salumi; tè, pepe e caffè), mentre il grande
  gruppo di complete (339–400 alimenti) corrisponde a più cluster di Ward.
- **Da K ≈ 45 l'accordo è buono** (ARI circa 0,6, AMI circa 0,8): quando anche
  complete ha diviso il grande gruppo, le due partizioni fini sono simili.

## Abbinamenti

Su 2 144 coppie abbinate (K = 2..65), 345 sono deboli (Jaccard < 0,2); fino a
K = 16 sono 36 su 135. Nessuna coinvolge il grande gruppo di complete: sono
piccoli cluster di complete (pochi alimenti estremi) rimasti da abbinare a un
grande cluster di Ward, i cui alimenti stanno quasi tutti nel grande gruppo di
complete (per esempio a K = 11 un cluster complete di 2 alimenti abbinato al
cluster Ward di 126, senza alimenti in comune).

A K = 11 i gruppi piccoli e medi coincidono quasi tutti: milza (1 = 1), salsa
di soia e minestrone liofilizzato (2 = 2), fegati e caviale (5 = 5), salumi
(19 = 19), frutta secca e legumi (30 contro 33, Jaccard 0,91), tè, pepe, caffè,
soia e fagioli secchi (9 contro 8, Jaccard 0,89); il grande gruppo di complete (400) contiene i 262
alimenti del cluster vegetale di Ward e ne aggiunge altri 138. Il dettaglio è
nell'Excel degli abbinamenti e nella pagina 3D (K da 2 a 16).

## Indicazioni per la scelta di K

- Per gruppi interpretabili per tipo di alimento, Ward è più adatto a K bassi
  (5–10), complete serve soprattutto a individuare gli alimenti anomali.
- I gruppi su cui i due metodi concordano a ogni K (gli estremi e i salumi)
  sono i più robusti rispetto al metodo.

---

[Indice del confronto](README.md)
