# Limiti e possibili estensioni

## Limiti

- **Stessi limiti dei dati della PCA**: 484 alimenti su 779 non cotti, esclusi
  in modo non casuale (nessun fast food, molti dolci, pesce e frutta esclusi);
  vedi [Limiti della PCA](../pca/04_limiti_e_sviluppi.md).
- **Code lunghe.** La standardizzazione non riduce l'asimmetria: pochi alimenti
  molto ricchi (milza, salsa di soia, latte in polvere) sono lontani da tutti.
  Con il linkage completo occupano le prime divisioni; anche Ward isola la milza.
- **Altezze non confrontabili.** La colonna `distanza` ha significati diversi
  nei due metodi (distanza massima per complete, aumento di varianza per Ward).
- **Sodio aggiunto.** I gruppi ad alto sodio dipendono dalla lavorazione (sale)
  più che dalla natura dell'alimento.

## Possibili estensioni

- Clustering su `log(x + c)` standardizzato, per attenuare l'effetto delle code.
- Scelta di K guidata dagli indicatori e dal confronto tra i metodi.
- K-means sugli stessi dati, confrontato con Ward.

## Storia delle versioni

| Versione | Data | Modifiche |
|---|---|---|
| 1 | 25 novembre 2026 | Prima versione: Ca, Fe, P, K, Na standardizzati, linkage complete e ward, stessi alimenti della PCA. |

---

[Indice del clustering](README.md)
