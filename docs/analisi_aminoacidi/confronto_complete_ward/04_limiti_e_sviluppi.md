# Limiti e possibili estensioni

## Limiti

- L'accordo perfetto a K = 2 è dovuto alle 12 bevande con profilo identico
  (sole tracce): non va letto come prova di struttura. Lo stesso gruppo pesa
  su ARI e quota concordante a tutti i K.
- ARI e quota concordante sono dominati dai cluster grandi: vanno letti insieme
  all'AMI e alle tabelle di contingenza.
- Il confronto dice quanto i due metodi concordano, non quale partizione sia
  "giusta".
- La pagina 3D mostra le prime tre componenti (87,3 % della varianza): due
  alimenti vicini nel grafico possono essere lontani sulle componenti successive.
- Valgono i limiti dei dati della [PCA](../pca/04_limiti_e_sviluppi.md) e del
  [clustering](../clustering_gerarchico/05_limiti_e_sviluppi.md): campione non
  casuale, dati composizionali, tracce convenzionali.

## Possibili estensioni

- Variante senza le bevande con sole tracce, per misurare l'accordo sui soli
  142 alimenti con profilo completo.
- Confronto con il k-means sugli stessi valori standardizzati.
- Stabilità dei cluster con ricampionamento (bootstrap) degli alimenti.

## Storia delle versioni

| Versione | Data | Modifiche |
|---|---|---|
| 1 | 25 novembre 2026 | Prima versione: complete vs ward, K = 2..65, pagina 3D sugli assi PC1–PC3, con il procedimento comune ai minerali. |

---

[Indice del confronto](README.md)
