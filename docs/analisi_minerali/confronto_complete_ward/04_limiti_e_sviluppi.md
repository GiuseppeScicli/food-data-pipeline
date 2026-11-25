# Limiti e possibili estensioni

## Limiti

- ARI e quota concordante sono dominati dal grande gruppo di complete: a K
  bassi la quota è alta e l'ARI basso per lo stesso motivo. Vanno letti
  insieme all'AMI e alle tabelle di contingenza.
- Il confronto dice quanto i due metodi concordano, non quale partizione sia
  "giusta": una concordanza alta non è una prova di struttura reale nei dati.
- La pagina 3D mostra le prime tre componenti (82,7 % della varianza): due
  alimenti vicini nel grafico possono essere lontani sulle componenti PC4 e PC5.
- Valgono i limiti dei dati della [PCA](../pca/04_limiti_e_sviluppi.md) e del
  [clustering](../clustering_gerarchico/05_limiti_e_sviluppi.md).

## Possibili estensioni

- Confronto con il k-means sugli stessi valori standardizzati.
- Stabilità dei cluster con ricampionamento (bootstrap) degli alimenti.

## Storia delle versioni

| Versione | Data | Modifiche |
|---|---|---|
| 1 | 25 novembre 2026 | Prima versione: complete vs ward, K = 2..65, pagina 3D sugli assi PC1–PC3. |
| 1.1 | 25 novembre 2026 | Procedimento e moduli di output spostati in `analisi/comune/confronto_linkage/`, condivisi con gli aminoacidi; output invariati. |

---

[Indice del confronto](README.md)
