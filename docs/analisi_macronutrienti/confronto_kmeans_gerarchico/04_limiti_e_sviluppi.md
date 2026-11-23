# Limiti e possibili estensioni

## Limiti

- **Accordo non è qualità**: ARI e AMI dicono quanto i due metodi si somigliano,
  non quale partizione sia migliore né quale K scegliere.
- **Un solo linkage**: il confronto usa solo `complete`. Con `ward`, che come il
  k-means minimizza la varianza intracluster, l'accordo sarebbe probabilmente
  diverso.
- **Una sola soluzione k-means**: il k-means dipende da `random_state` e può
  fermarsi in un ottimo locale; il confronto usa la soluzione dell'Excel del
  k-means, senza misurarne la stabilità.
- **Sensibilità ai cluster sbilanciati**: l'ARI è dominato dai cluster grandi;
  per questo è affiancato dall'AMI (vedi [Metodo](02_metodo.md#adjusted-mutual-information-ami)).
  La quota concordante non è corretta per il caso.
- **Soglie di lettura convenzionali**: "forte", "buono", "moderato", "scarso"
  sono un aiuto alla lettura, non un test statistico.
- **Stessi limiti dei dati** dei due metodi: contenuto e non profilo, nessuna
  standardizzazione, fibra e alcool esclusi.

## Possibili estensioni

- Confronto con altri linkage del gerarchico (`ward`, `average`), aggiungendo un
  parametro `--metodo`.
- Stabilità del k-means: ARI tra soluzioni con `random_state` diversi, come
  riferimento per giudicare l'accordo con il gerarchico.
- Indici di qualità per la scelta di K (silhouette, Calinski–Harabasz,
  Davies–Bouldin), da leggere insieme all'accordo tra metodi.
- Elenco degli alimenti che cambiano gruppo tra i due metodi per i K di interesse.

## Storia delle versioni

| Versione | Confronto | Alimenti | Note |
|---|---|---:|---|
| 1 (attuale) | k-means (versione 1) contro gerarchico `complete` (versione 2), K = 2..16 | 766 | Prima versione: ARI, AMI, quota concordante, matrici 15 × 15, contingenze, grafico di ARI e AMI. |

---

[Indice del confronto](README.md)
