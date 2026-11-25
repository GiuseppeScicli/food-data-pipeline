# Vitamine: PCA

## Obiettivo nel racconto

Capire come gli alimenti si differenziano per il contenuto di vitamine, con le
**cinque vitamine più rappresentate** nel database: tiamina (B1), riboflavina
(B2), niacina (B3), vitamina A (retinolo equivalente) e vitamina C.

## Dati e scelta delle variabili

- Le 22 vitamine del catalogo hanno coperture molto diverse. Sui 707 alimenti
  non cotti con dati vitaminici, la vitamina C è presente in 680, la vitamina A
  RE in 556, tiamina e riboflavina in circa 550, la niacina in 500, la vitamina
  E solo in 182, i folati in 100.
- Sono state scelte **le cinque con copertura ampia**, per avere un buon numero
  di alimenti senza imputare. Aggiungere anche solo la vitamina E farebbe
  scendere gli alimenti da **433 a 136**.
- **433 alimenti** non cotti con tutte e cinque. Nessuna categoria è esclusa:
  restano anche oli e bevande alcoliche. Le categorie più presenti sono verdure
  67, frutta 56, pesce 45, cereali 38.
- **Z-score**: senza standardizzazione la vitamina A RE (in µg, valori fino a
  18 000) porterebbe il **99,97 %** della varianza e la PCA sarebbe solo
  vitamina A.

## Risultati

| Componente | Autovalore | % | Cumulata | Lettura |
|---|---:|---:|---:|---|
| PC1 | 2,07 | 41,3 % | 41,3 % | **Vitamine B e A insieme**: riboflavina 0,86, vitamina A 0,74, niacina 0,73. In pratica: **i fegati** |
| PC2 | 1,22 | 24,4 % | 65,7 % | **Vitamine C e A contro tiamina e niacina**: vegetali freschi contro cereali integrali e maiale |
| PC3 | 0,87 | 17,5 % | 83,2 % | **Vitamina C e tiamina contro vitamina A** |

Due componenti superano il criterio di Kaiser.

## Interpretazione

1. **Le distribuzioni sono estremamente asimmetriche, ed è la chiave di tutta
   l'area.** La media della vitamina A RE è 34 volte la mediana. Più di metà
   degli alimenti ha vitamina C pari a 0 o in tracce. Pochi alimenti
   ricchissimi fissano la direzione delle componenti.
2. **PC1 è "l'asse dei fegati".** Fegato di bovino (12,1), suino (12,0), ovino
   (11,8), equino (10,0): nessun'altra categoria supera 0,9 di media, contro
   7,1 delle frattaglie. Seguono crusca e germe di frumento, lievito di birra,
   olio di fegato di merluzzo. La correlazione riboflavina–vitamina A (0,66)
   nasce soprattutto da loro.
3. **PC2 ha un significato alimentare chiaro**: da un lato frattaglie, verdure
   e frutta (vitamina C e carotenoidi), dall'altro carni trasformate, frutta
   secca, cereali e carni fresche (tiamina e niacina). È la differenza tra
   *vegetale fresco* e *fonti di vitamine B*.
4. **La vitamina C è quasi indipendente dalle altre**: va per conto suo, e PC3
   la isola (guava 6,3, peperoncini, ribes, peperoni gialli).
5. Nel biplot la maggior parte degli alimenti è **schiacciata vicino
   all'origine**: i 10 punti più lontani sono quasi tutti singoli alimenti
   estremi.

## Messaggio per la slide

> "Nelle vitamine pochi alimenti eccezionali (fegati, germe di grano, guava)
> dominano la struttura: la PCA distingue le fonti di vitamine B e A dai
> vegetali ricchi di vitamina C."

## Materiale per la presentazione

| Slide | Elemento | Percorso | Cosa evidenziare |
|---|---|---|---|
| Perché queste 5 vitamine | Tabella della copertura (5 + vitamina E e folati) | Sezione "Dati" | Il crollo a 136 alimenti con la vitamina E: giustifica la scelta |
| Asimmetria | Tabella media/mediana/massimo | [Risultati PCA vitamine](../../analisi_vitamine/pca/03_risultati.md#distribuzioni-e-peso-senza-standardizzazione) | Vitamina A: media 272 µg, mediana 8, massimo 18 000 |
| Componenti | Correlazioni | Foglio `Correlazioni` di `data/analysis/vitamine/pca/loadings.xlsx` | PC1 = B + A; PC2 = C/A contro B1/B3 |
| La mappa | Biplot PC1–PC2 | `data/analysis/vitamine/pca/grafici/biplot_pc1_pc2.png` | Nuvola compatta all'origine e fegati isolati |
| Varianza | Varianza spiegata | `data/analysis/vitamine/pca/grafici/varianza_spiegata.png` | 41 + 24 %, distribuita |
| (demo) | Biplot 3D | `data/analysis/vitamine/pca/grafici/biplot_3d_pc1_pc2_pc3.html` | PC3 = vitamina C |

Fonte: [Risultati della PCA delle vitamine](../../analisi_vitamine/pca/03_risultati.md).

---

[Indice delle vitamine](README.md) · Successivo: [Clustering](02_clustering.md)
