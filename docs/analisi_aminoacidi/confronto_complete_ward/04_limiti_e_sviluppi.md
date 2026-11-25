# Limiti e possibili estensioni

## Limiti

- A K piccoli l'accordo è basso perché il linkage completo isola alimenti
  poco proteici con profilo estremo (banane, macadamia, uva) che Ward lascia
  nei gruppi grandi: dipende dalla sensibilità di complete agli estremi più
  che da una struttura diversa.
- ARI e quota concordante sono dominati dai cluster grandi: vanno letti insieme
  all'AMI e alle tabelle di contingenza.
- Il confronto dice quanto i due metodi concordano, non quale partizione sia
  "giusta".
- La pagina 3D mostra le prime tre componenti (66,4 % della varianza): due
  alimenti vicini nel grafico possono essere lontani sulle componenti successive.
- Valgono i limiti dei dati della [PCA](../pca/04_limiti_e_sviluppi.md) e del
  [clustering](../clustering_gerarchico/05_limiti_e_sviluppi.md): campione non
  casuale, dati composizionali, tracce convenzionali.

## Possibili estensioni

- Confronto con il k-means sugli stessi valori standardizzati.
- Stabilità dei cluster con ricampionamento (bootstrap) degli alimenti.

## Storia delle versioni

| Versione | Data | Modifiche |
|---|---|---|
| 1 | 25 novembre 2026 | Prima versione: complete vs ward, K = 2..65, pagina 3D sugli assi PC1–PC3, con il procedimento comune ai minerali. |
| 2 (attuale) | 25 novembre 2026 | Bevande alcoliche escluse dai dati (142 alimenti invece di 154): scompare l'accordo perfetto artificiale a K = 2. |

---

[Indice del confronto](README.md)
