# Limiti e possibili estensioni

I limiti sui dati sono gli stessi della PCA (campione non casuale, unità non
registrata nel database, tracce convenzionali, dati composizionali): vedi
[Limiti della PCA](../pca/04_limiti_e_sviluppi.md). In più, per il clustering:

- **Alimenti poco proteici.** Frutta e verdure con poche proteine hanno
  profili estremi e incerti: le banane, la macadamia e un gruppo di 7 tra
  frutta e verdure sono le prime divisioni del linkage completo.
- **Linkage completo e singoli alimenti.** Alcune delle prime divisioni
  staccano un solo alimento (banane a K = 2, macadamia a K = 4): il linkage
  completo è sensibile agli alimenti con profilo estremo, e fino a K = 4 il
  grande gruppo contiene ancora 133 alimenti su 142.
- **Scelta di K.** Non è stata fatta: gli indicatori vanno letti insieme alla
  composizione dei gruppi nell'Excel.

## Possibili estensioni

- Soglia minima di proteine al posto dell'esclusione per categoria.
- Validazione della partizione: correlazione cofenetica, silhouette, stabilità.
- Altri linkage (per esempio medio): oggi `--metodo` accetta solo `complete` e `ward`.
- Confronto dei cluster con l'aminoacido limitante e l'indice chimico.

## Storia delle versioni

| Versione | Data | Modifiche |
|---|---|---|
| 1 | 25 novembre 2026 | Prima versione: nove variabili standardizzate, distanza euclidea, linkage completo, bevande alcoliche incluse, Excel con valori standardizzati e originali. |
| 2 | 25 novembre 2026 | Linkage di Ward e opzione `--tutti`, controllo del metodo, riga di comando con `--cartella-base` come nei minerali; statistiche descrittive con mediana e tracce per variabile; funzioni comuni in `analisi/comune/`. |
| 3 (attuale) | 25 novembre 2026 | Bevande alcoliche escluse per categoria (proteine in tracce, profilo non definito), come nella PCA: 142 alimenti invece di 154. |

---

[Indice del clustering](README.md)
