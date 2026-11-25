# Limiti e possibili estensioni

I limiti sui dati sono gli stessi della PCA (campione non casuale, unità non
registrata nel database, tracce convenzionali, dati composizionali): vedi
[Limiti della PCA](../pca/04_limiti_e_sviluppi.md). In più, per il clustering:

- **Bevande alcoliche.** Con profilo costante e lontano da tutti gli altri, le
  12 bevande formano sempre un cluster a sé e la prima divisione (R² = 0,60) le
  separa dal resto. Inoltre aumentano le deviazioni standard usate per
  standardizzare, quindi riducono le distanze tra gli altri alimenti.
- **Linkage completo e singoli alimenti.** Alcune delle prime divisioni
  staccano un solo alimento (banane a K = 3, macadamia a K = 5): il linkage
  completo è sensibile agli alimenti con profilo estremo.
- **Scelta di K.** Non è stata fatta: gli indicatori vanno letti insieme alla
  composizione dei gruppi nell'Excel.

## Possibili estensioni

- Variante senza le bevande alcoliche, o senza gli alimenti con sole tracce.
- Altri linkage (per esempio medio): oggi `--metodo` accetta solo `complete` e `ward`.
- Confronto dei cluster con l'aminoacido limitante e l'indice chimico.

## Storia delle versioni

| Versione | Data | Modifiche |
|---|---|---|
| 1 | 25 novembre 2026 | Prima versione: nove variabili standardizzate, distanza euclidea, linkage completo, bevande alcoliche incluse, Excel con valori standardizzati e originali. |
| 2 | 25 novembre 2026 | Linkage di Ward e opzione `--tutti`, controllo del metodo, riga di comando con `--cartella-base` come nei minerali; statistiche descrittive con mediana e tracce per variabile; funzioni comuni in `analisi/comune/`. |

---

[Indice del clustering](README.md)
