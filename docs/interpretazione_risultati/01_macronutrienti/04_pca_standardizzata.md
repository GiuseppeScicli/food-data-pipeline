# PCA standardizzata: che cosa cambia quando le proteine contano quanto gli altri

## Obiettivo nel racconto

In grammi le proteine pesano circa il 10 % della varianza e restano in terza
componente. Standardizzando (z-score) ogni macronutriente ha varianza 1 e pesa
1/3: la domanda diventa **com'è fatto lo spazio nutrizionale se le tre
grandezze hanno pari dignità**. Questa PCA prepara il clustering
standardizzato, che lavora sugli stessi valori.

## Dati

- 766 alimenti, gli stessi del clustering (non cotti, bevande alcoliche
  escluse).
- **3 variabili**: proteine, lipidi, carboidrati disponibili, in z-score.
  Alcool e fibra sono esclusi: standardizzati, l'alcool (zero quasi ovunque)
  prenderebbe da solo una componente, e la fibra richiederebbe l'imputazione.

## Risultati

Correlazioni tra i nutrienti: deboli (proteine–lipidi 0,10,
proteine–carboidrati −0,21, lipidi–carboidrati −0,15).

| Componente | % varianza | Autovalore | Struttura | Lettura |
|---|---:|---:|---|---|
| PC1 | 43,7 % | 1,31 | carboidrati +0,64 contro proteine −0,59 e lipidi −0,50 | **Vegetale amidaceo/zuccherino contro animale e grasso** |
| PC2 | 30,3 % | 0,91 | lipidi +0,83 contro proteine −0,54 | **Grassi contro proteici magri** |
| PC3 | 26,0 % | 0,78 | tutti positivi | **Densità complessiva**: alimenti secchi contro acquosi |

## Interpretazione

1. **Lo spazio diventa davvero tridimensionale.** In grammi due componenti
   spiegavano l'89 %; standardizzate ne spiegano il 74 %, e la terza conserva il
   26 %. Nessuna direzione domina, perché i tre nutrienti sono quasi
   indipendenti tra loro. Solo PC1 supera il criterio di Kaiser.
2. **Le componenti non sono più "un nutriente ciascuna", ma contrasti con un
   significato alimentare.** PC1 contrappone il mondo dei carboidrati (cereali,
   dolci, frutta) a quello di proteine e grassi (carni, pesce, formaggi). PC2
   separa all'interno degli alimenti animali i grassi dai magri: è proprio la
   distinzione che in grammi si perdeva.
3. **PC3 ritrova l'effetto acqua come asse a sé.** La densità complessiva (tutti
   i nutrienti insieme) diventa una componente separata. In grammi, invece,
   l'acqua "schiacciava" tutti gli alimenti acquosi al vertice della V.
4. **Le due PCA non si contraddicono, rispondono a domande diverse.** La PCA in
   grammi risponde a "quali nutrienti fanno la differenza in quantità?"
   (carboidrati e lipidi). La PCA standardizzata risponde a "quali *contrasti*
   tra nutrienti distinguono gli alimenti?" (vegetale contro animale, grasso
   contro magro).

## Messaggio per la slide

> "Standardizzando, le proteine smettono di essere un comprimario: la prima
> componente diventa 'vegetale contro animale', la seconda 'grasso contro
> magro'."

## Materiale per la presentazione

| Slide | Elemento | Percorso | Cosa evidenziare |
|---|---|---|---|
| Grammi contro z-score | Due grafici di varianza spiegata affiancati | `data/analysis/macronutrienti/pca/grafici/varianza_spiegata.png` e `data/analysis/macronutrienti/standardizzato/pca/grafici/varianza_spiegata.png` | 57/33/9 % contro 44/30/26 %: in grammi la varianza è concentrata, standardizzata è distribuita |
| Le nuove componenti | Tabella dei loadings | Foglio `Loadings` (o `Correlazioni`) di `data/analysis/macronutrienti/standardizzato/pca/loadings.xlsx` | Segni opposti su PC1 (carboidrati contro proteine e lipidi) e su PC2 (lipidi contro proteine) |
| La nuova mappa | Biplot PC1–PC2 standardizzato | `data/analysis/macronutrienti/standardizzato/pca/grafici/biplot_pc1_pc2.png` | Confrontarlo con la V del biplot in grammi: le frecce dei tre nutrienti sono ora di lunghezza simile |
| (demo) | Biplot 3D | `data/analysis/macronutrienti/standardizzato/pca/grafici/biplot_3d_pc1_pc2_pc3.html` | PC3 = densità |

Fonte: [Risultati standardizzati, sezione PCA](../../analisi_macronutrienti/standardizzato/03_risultati.md#pca).

---

[Indice dei macronutrienti](README.md) · Precedente: [Stabilità in grammi](03_stabilita_grammi.md) · Successivo: [Clustering standardizzato](05_clustering_standardizzato.md)
