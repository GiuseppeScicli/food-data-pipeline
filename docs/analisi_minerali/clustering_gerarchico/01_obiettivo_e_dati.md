# Obiettivo e dati

## Obiettivo

Raggruppare gli alimenti non cotti in base al contenuto di cinque minerali e
vedere quanto i gruppi dipendono dal metodo di fusione, confrontando il
linkage completo (`complete`, lo stesso dei macronutrienti) con il metodo di
Ward (`ward`).

## Alimenti

Esattamente gli stessi della [PCA dei minerali](../pca/01_obiettivo_e_dati.md):
il caricamento è la stessa funzione (`carica_dati_pca_minerali`), quindi
valgono le stesse regole.

- Alimenti non cotti (`cottura_alimento.stato_cottura = false`); nessuna
  categoria esclusa per scelta: le bevande alcoliche con tutti i minerali
  restano (sono 5).
- Nessuna imputazione: escluso chi non ha corpominerale (106) o ha almeno uno
  dei cinque minerali mancante (189).
- Tracce (`tr`) = 0,0001 mg.

Nell'ultima esecuzione: 900 alimenti in anagrafica, 121 cotti, 779 non cotti,
**484 utilizzati**, 295 esclusi per dati.

## Variabili

Calcio, Ferro, Fosforo, Potassio e Sodio (mg per 100 g di parte edibile),
standardizzati come nella PCA (vedi [Metodo](02_metodo.md)). La copertura degli
altri minerali è in [Obiettivo e dati della PCA](../pca/01_obiettivo_e_dati.md#copertura-dei-minerali).

---

[Indice del clustering](README.md)
