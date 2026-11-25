# Macronutrienti: interpretazione dei risultati

## In una frase

Tre grandezze (carboidrati, lipidi, proteine) spiegano il 98 % delle differenze
nutrizionali tra gli alimenti. Raggruppando gli alimenti su di esse emergono
cinque famiglie stabili: **acquosi, proteici magri, proteici e grassi,
amidacei/zuccherini, grassi**. La versione standardizzata le separa prima e in
modo più pulito.

## Perché due livelli

| Livello | Domanda | File |
|---|---|---|
| **Grammi** (non standardizzato) | Quali nutrienti definiscono il profilo nutrizionale? La PCA in grammi lo dimostra: i 3 macro | [PCA](01_pca_grammi.md) · [Clustering](02_clustering_grammi.md) · [Stabilità](03_stabilita_grammi.md) |
| **Standardizzato** (z-score) | Se i tre macro pesano allo stesso modo, i gruppi diventano più omogenei dal punto di vista nutrizionale? | [PCA](04_pca_standardizzata.md) · [Clustering](05_clustering_standardizzato.md) · [Stabilità](06_stabilita_standardizzata.md) |
| **Confronto** | Quale versione dà i cluster più omogenei? | [Confronto dell'omogeneità](07_confronto_omogeneita.md) |

## Risultati chiave

1. **PCA in grammi**: PC1 ≈ carboidrati (56,7 %), PC2 ≈ lipidi (32,5 %),
   PC3 ≈ proteine (9,0 %), totale 98,2 %; fibra e alcool < 2 %.
2. **Clustering in grammi**: il k-means trova cinque famiglie a K = 5. Il
   complete isola gli estremi (isolato di soia e stoccafisso, oli puri,
   zuccheri) e conserva un grande gruppo misto di 554 alimenti.
3. **Stabilità in grammi**: forte a K = 2 (ARI 0,80), poi "AMI alto, ARI basso":
   stessi gruppi, separati in ordine diverso. I proteici magri compaiono a K = 5
   nel k-means e a K = 13 nel complete.
4. **PCA standardizzata**: PC1 = vegetale amidaceo contro animale e grasso,
   PC2 = grasso contro magro, PC3 = densità (acqua).
5. **Clustering standardizzato**: il k-means separa animale e vegetale già a
   K = 2, gomito a K = 4. Il complete isola prima i 2 estremi, ma trova i
   **legumi** (K = 6).
6. **Stabilità standardizzata**: nulla a K basso (ARI 0,00 a K = 2, per i 2
   estremi), massima a K = 15–18 (fino a 0,72).
7. **Verdetto**: lo standardizzato è più omogeneo dal punto di vista
   nutrizionale, soprattutto a K basso. Le due versioni convergono sulle stesse
   cinque famiglie a K = 5, segno che quelle famiglie sono robuste.

## Limiti da dichiarare

- **Contenuto, non profilo.** I valori sono per 100 g: l'acqua "diluisce" gli
  alimenti freschi, che finiscono vicini a prescindere dal profilo (latte
  intero e latte in polvere hanno un profilo simile ma sono lontani in grammi).
  Un'analisi sulle proporzioni o sull'energia è un'estensione possibile, non
  ancora fatta.
- **Variabili ridotte nel clustering.** Fibra e alcool sono esclusi (ma la PCA
  in grammi giustifica la scelta). Legumi e cereali integrali possono risultare
  più vicini ai raffinati di quanto siano.
- **Nessun K scelto in automatico** e nessun indice di validazione interna
  (silhouette, correlazione cofenetica) per i macronutrienti.
- **Valori medi CREA**, senza variabilità tra campioni.
- **Omogeneità valutata in modo qualitativo**: manca un indice numerico di
  purezza per categoria.

## Scaletta suggerita (8–10 slide)

1. Tesi: i tre macro bastano (varianza spiegata in grammi).
2. La mappa a V (biplot in grammi).
3. Clustering in grammi: cinque famiglie (k-means) e alimenti estremi (complete).
4. Stabilità in grammi: ARI/AMI, "stessi gruppi, ordine diverso".
5. Perché standardizzare: le proteine pesano il 10 %.
6. PCA standardizzata: vegetale/animale, grasso/magro.
7. Clustering standardizzato: separazione precoce e legumi.
8. Stabilità standardizzata a confronto con i grammi.
9. **Confronto dell'omogeneità: K = 4 e K = 5 affiancati.**
10. Verdetto e limiti.

## Fonti

[Analisi dei macronutrienti](../../analisi_macronutrienti/README.md) ·
[Analisi standardizzate](../../analisi_macronutrienti/standardizzato/README.md)

---

[Indice dell'interpretazione](../README.md) · Successivo: [Aminoacidi](../02_aminoacidi/README.md)
