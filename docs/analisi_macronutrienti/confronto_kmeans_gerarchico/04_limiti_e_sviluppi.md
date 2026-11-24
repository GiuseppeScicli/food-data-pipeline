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
- **Abbinamento uno a uno**: l'assegnazione ungherese dà a ogni cluster un solo
  partner anche quando un cluster di un metodo corrisponde all'unione di più
  cluster dell'altro; le coppie deboli lo segnalano ma non mostrano le
  corrispondenze uno a molti, visibili solo nelle tabelle di contingenza.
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
- Corrispondenze uno a molti (un cluster di un metodo contro l'unione di più
  cluster dell'altro) nell'Excel degli abbinamenti e nel grafico 3D.

## Storia delle versioni

| Versione | Confronto | Alimenti | Note |
|---|---|---:|---|
| 1 (attuale) | k-means (versione 1) contro gerarchico `complete` (versione 2), K = 2..65 | 766 | Prima versione: ARI, AMI, quota concordante, matrici 15 × 15, contingenze, grafico di ARI e AMI. Aggiunti poi l'Excel degli abbinamenti e il grafico 3D delle coppie abbinate. Esteso il 24 novembre 2026 a K = 2..65 (matrici 64 × 64); la pagina 3D resta a K = 2..16. |

---

[Indice del confronto](README.md)
