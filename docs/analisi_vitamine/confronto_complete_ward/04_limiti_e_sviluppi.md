# Limiti e possibili estensioni

## Limiti

- L'accordo perfetto a K = 2 è dovuto ai 5 alimenti con Vitamina A RE
  altissima (quattro fegati e olio di fegato di merluzzo), lontanissimi da
  tutti gli altri: non va letto come prova di struttura.
- ARI e quota concordante sono dominati dai cluster grandi: vanno letti insieme
  all'AMI e alle tabelle di contingenza.
- Il confronto dice quanto i due metodi concordano, non quale partizione sia
  "giusta".
- La pagina 3D mostra le prime tre componenti (83,2 % della varianza): due
  alimenti vicini nel grafico possono essere lontani sulle componenti successive.
- Valgono i limiti dei dati della [PCA](../pca/04_limiti_e_sviluppi.md) e del
  [clustering](../clustering_gerarchico/05_limiti_e_sviluppi.md): distribuzioni
  molto asimmetriche senza logaritmo, tracce e zeri, campione non casuale.

## Possibili estensioni

- Ripetere il confronto su `log1p` dei valori o senza gli alimenti estremi,
  per vedere se l'accordo tra i due linkage cresce.
- Confronto con il k-means sugli stessi valori standardizzati.
- Stabilità dei cluster con ricampionamento (bootstrap) degli alimenti.

## Storia delle versioni

| Versione | Data | Modifiche |
|---|---|---|
| 1 | 25 novembre 2026 | Prima versione: complete vs ward, K = 2..65, pagina 3D sugli assi PC1–PC3, con il procedimento comune a minerali e aminoacidi. |

---

[Indice del confronto](README.md)
