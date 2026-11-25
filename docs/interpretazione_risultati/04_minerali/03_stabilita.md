# Minerali: stabilità (complete contro Ward)

## Risultati

| K | ARI | AMI | Quota concordante | Lettura |
|---|---:|---:|---:|---|
| 2–4 | 0,01–0,15 | 0,01–0,16 | 80–82 % | Scarso, nonostante una quota altissima |
| 5 | 0,34 | 0,31 | 86 % | Moderato |
| 6–9 | 0,11–0,16 | 0,19–0,33 | 58–60 % | L'accordo crolla: Ward divide i 388 |
| 10–11 | 0,26–0,41 | 0,49–0,64 | 64–70 % | Moderato/buono |
| 12–33 | 0,20–0,27 | 0,51–0,64 | 42–53 % | **ARI basso, AMI buono** |
| 34–44 | 0,40–0,53 | 0,68–0,75 | 58–65 % | Moderato/buono |
| 45–62 | 0,57–0,65 | 0,77–0,81 | 67–73 % | Buono/forte |
| 63–65 | 0,49–0,50 | 0,77–0,78 | 64–65 % | Moderato/buono |

Massimi: ARI 0,646 e AMI 0,809, entrambi a K = 56.

## Interpretazione

1. **Esempio da manuale di quota concordante ingannevole.** A K = 2–5 la quota
   supera l'80 %, ma l'ARI è quasi zero. Il grande gruppo del complete
   contiene quasi tutto il gruppo da 388 di Ward, quindi "molti alimenti sono
   nello stesso gruppo" solo perché il gruppo è enorme. Gli indici corretti per
   il caso (ARI, AMI) smascherano l'effetto. È un buon esempio da mostrare per
   giustificare la scelta delle metriche.
2. **Tra K = 12 e 33 i gruppi piccoli e medi coincidono (AMI 0,51–0,64), il
   grande gruppo no (ARI 0,20–0,27).** A K = 11, per esempio, coincidono quasi
   perfettamente milza (1 = 1), salsa di soia e minestrone (2 = 2), fegati e
   caviale (5 = 5), salumi (19 = 19), frutta secca e legumi (Jaccard 0,91), tè,
   pepe, caffè e legumi secchi (Jaccard 0,89).
3. **Da K ≈ 45 l'accordo diventa buono** (ARI ~0,6, AMI ~0,8): quando anche il
   complete ha spezzato il grande gruppo, le partizioni fini si somigliano.
4. **I gruppi più robusti sono gli estremi e i salumi**: concordano a ogni K.
   Il gruppo dei salumi, definito dal sodio, è il più stabile dei gruppi "veri",
   cioè con più di pochi alimenti.

## Conclusione

Nei minerali sono **stabili gli alimenti estremi e alcuni gruppi ben
caratterizzati** (salumi, frutta secca e legumi, formaggi stagionati). La
massa degli alimenti comuni è divisa in modo diverso dai due metodi. Per una
lettura per tipo di alimento conviene Ward a K = 5–10; il complete serve a
trovare gli alimenti anomali.

## Messaggio per la slide

> "Una quota dell'80 % con ARI ≈ 0: ecco perché servono indici corretti per il
> caso. Stabili i salumi, la frutta secca con i legumi e gli estremi."

## Materiale per la presentazione

| Slide | Elemento | Percorso | Cosa evidenziare |
|---|---|---|---|
| ARI/AMI per K | Grafico a linee | `data/analysis/minerali/clustering_confronto/grafici/ari_ami_per_k.png` | La lunga "valle" dell'ARI tra K = 12 e 33 con l'AMI sopra 0,5 |
| La trappola della quota | Tabella K = 2–5 con quota, ARI, AMI | Prime righe della tabella "Risultati" | Quota 80 % contro ARI 0,01: slide metodologica forte |
| Gruppi concordanti a K = 11 | Coppie abbinate | Foglio `K=11` di `data/analysis/minerali/clustering_confronto/abbinamenti_cluster_K2_K65.xlsx` | Salumi 19 = 19, frutta secca e legumi Jaccard 0,91 |
| (demo) | Coppie in 3D | `data/analysis/minerali/clustering_confronto/grafici/confronto_3d_K2_K16.html` | — |

Fonte: [Risultati del confronto dei minerali](../../analisi_minerali/confronto_complete_ward/03_risultati.md).

---

[Indice dei minerali](README.md) · Precedente: [Clustering](02_clustering.md)
