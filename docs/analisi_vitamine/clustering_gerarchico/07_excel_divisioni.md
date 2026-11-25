# Excel delle divisioni

File di sola visualizzazione, rigenerato a ogni esecuzione di
`excel_cluster`: non va modificato a mano.

```bash
python -m analisi.vitamine.clustering.gerarchico.excel_cluster --k-min 2 --k-max 65 --metodo complete
python -m analisi.vitamine.clustering.gerarchico.excel_cluster --tutti
```

Il file è in `<cartella del metodo>/fusioni_clustering/`, uno per linkage
(`complete`, `ward`).

## Fogli

- **Storia**: identico a quello dei macronutrienti. Una riga per K: cluster
  diviso, figli, distanza, W prima e dopo, riduzione di W, R².
- **K=2 … K=65**: un foglio per partizione.
  - Righe 1–3: titolo, frase della divisione, variazione di W e R².
  - Elenco degli alimenti, ordinato per cluster: cluster (colorato come nei
    dendrogrammi), codice, nome, categoria, le cinque vitamine **standardizzate**
    (`z …`, i valori usati nel clustering) e i cinque **valori originali**
    (colonne come `Tiamina (mg/100 g)` e
    `Vitamina A retinolo equivalente (µg/100 g)`).
  - Riepilogo per cluster, a destra: numero, alimenti, medie z, varianze z,
    varianza totale e deviazione standard totale intragruppo (z), medie dei
    valori originali, origine del cluster (invariato, resta dopo la divisione,
    nuovo).

Differenza rispetto ai macronutrienti: medie e varianze del riepilogo sono sui
valori standardizzati, perché è su questi che si calcolano W e le distanze
(W = Σ (n_k / n) · varianza totale intragruppo). Le medie originali servono per
leggere i cluster nelle unità del CREA.

## Controlli

Prima di scrivere il file (codice dei macronutrienti):

- a ogni K ogni alimento sta in un solo cluster;
- tra K − 1 e K cambia un solo cluster, diviso in sé stesso e nel cluster K;
- le composizioni coincidono con `fusioni_clustering.csv` della stessa
  cartella. Se il CSV manca il file è generato e la mancanza segnalata; se è
  diverso l'esecuzione si ferma senza scrivere.

Nell'ultima esecuzione le composizioni coincidono con il CSV (65 fogli).

---

[Indice del clustering](README.md)
