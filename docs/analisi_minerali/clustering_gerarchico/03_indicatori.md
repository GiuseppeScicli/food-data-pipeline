# Indicatori

Gli indicatori sono gli stessi del clustering dei macronutrienti, con le stesse
formule e lo stesso codice: vedi
[Indicatori e come leggerli](../../analisi_macronutrienti/clustering_gerarchico/03_indicatori.md)
(distanza di fusione e sue variazioni, varianza intracluster W, tra cluster B,
totale T, R² = B / T, bilanciamento delle numerosità, numerazione dei cluster,
lettura del dendrogramma dall'alto).

Differenze di lettura dovute alla standardizzazione e ai due metodi:

- distanze e varianze sono in **unità di deviazione standard**, non in mg;
- le varianze di W, B e T hanno divisore n. Poiché la standardizzazione usa
  n − 1, la varianza totale è T = (n − 1) / n × 5: con 484 alimenti
  T = 483 / 484 × 5 = 4,990;
- ogni minerale contribuisce a T con la stessa quota, 1/5;
- nella colonna `distanza` del CSV e nel grafico delle distanze, per `ward`
  c'è l'altezza di fusione di Ward (aumento di varianza), non la distanza
  massima tra alimenti come per `complete`: i valori dei due metodi non sono
  confrontabili tra loro. W, B, T e R² invece sono calcolati allo stesso modo
  e si possono confrontare direttamente.

---

[Indice del clustering](README.md)
