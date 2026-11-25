# Semantica: PCA degli embedding

## Risultati

464 chiavi, 2560 dimensioni, 464 componenti possibili.

| Componenti | Varianza cumulata |
|---:|---:|
| 1 | 9,9 % |
| 2 | 14,8 % |
| 3 | 18,5 % |
| 10 | 34,6 % |
| 20 | 47,1 % |
| 50 | 67,0 % |
| 100 | 81,7 % |

| Soglia | Componenti necessarie |
|---|---:|
| 80 % | 92 |
| 90 % | 159 |
| 95 % | 226 |

## Interpretazione

1. **Non esistono pochi "assi del sapore" dominanti.** La prima componente
   spiega il 9,9 %, le prime tre il 18,5 %. Nei macronutrienti due componenti
   spiegavano l'89 %. Il sapore, così descritto, è un fenomeno **ad alta
   dimensionalità**: molte sfumature indipendenti (dolce, amaro, sapido, umami,
   aromatico, consistenza…) con peso simile.
2. **Ogni grafico 2D o 3D mostra una parte piccola della struttura.** La
   proiezione 3D rappresenta meno di un quinto della varianza. Va presentata
   come *illustrazione*, non come mappa fedele del sapore.
3. **La rappresentazione è però comprimibile.** 159 componenti (il 6 % delle
   2560 dimensioni) conservano il 90 % della varianza: l'informazione
   utile sta in uno spazio molto più piccolo di quello del modello. È
   un'indicazione, non applicata nei clustering.
4. **Varianza totale piccola (0,33)**: coerente con similarità concentrate.
   I vettori sono tutti vicini tra loro sulla sfera unitaria.

## Messaggio per la slide

> "Il sapore non si riduce a due o tre assi: la prima componente spiega solo il
> 10 %, servono 159 dimensioni per il 90 %. È un fenomeno ricco, non un
> semplice gradiente dolce–salato."

## Materiale per la presentazione

| Slide | Elemento | Percorso | Cosa evidenziare |
|---|---|---|---|
| Varianza cumulata | Grafico | `data/analysis/semantica/pca/grafici/varianza_cumulata.png` | Curva lenta; le soglie 80/90/95 % |
| Confronto con i macronutrienti | Due numeri affiancati: 2 componenti = 89 % (macro) contro 14,8 % (semantica) | Questo file e [PCA macro](../01_macronutrienti/01_pca_grammi.md) | Contrasto efficace in una slide |
| Varianza per componente | Grafico | `data/analysis/semantica/pca/grafici/varianza_spiegata.png` | Nessun "gomito" netto |
| (demo) | Proiezione 3D | `data/analysis/semantica/pca/grafici/proiezione_3d_pc1_pc2_pc3.html` | Dichiarare che mostra il 18,5 % della varianza |

Fonte: [Risultati della PCA semantica](../../analisi_semantica/pca/03_risultati.md).

---

[Indice della semantica](README.md) · Precedente: [Dati ed embedding](01_dati_ed_embedding.md) · Successivo: [Clustering](03_clustering.md)
