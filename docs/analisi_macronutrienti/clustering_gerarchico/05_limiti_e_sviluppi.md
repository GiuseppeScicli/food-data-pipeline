# Limiti e possibili estensioni

## Limiti

- **Contenuto, non profilo**: i gruppi risentono dell'acqua (vedi [Variabili](01_obiettivo_e_dati.md#variabili)).
- **Peso delle variabili**: senza standardizzazione le proteine incidono meno
  di carboidrati e lipidi (vedi [Nessuna standardizzazione](02_metodo.md#nessuna-standardizzazione)).
- **Variabili ridotte**: fibra e alcool non partecipano; alimenti che differiscono
  soprattutto per la fibra (per esempio legumi secchi e cereali integrali rispetto
  ai raffinati) possono risultare più vicini di quanto lo siano davvero.
- **Valori puntuali**: si usa il valore medio CREA; la variabilità tra campioni
  (minimo e massimo) non è considerata.
- **Nessuna validazione della partizione**: correlazione cofenetica (quanto il
  dendrogramma conserva le distanze originali), indice di silhouette e stabilità
  rispetto a ricampionamenti non sono calcolati. Sono le estensioni più utili
  per confermare la scelta di K.
- **Sensibilità al metodo**: i risultati dipendono dal linkage; il confronto con
  `ward` o `average` si ottiene rilanciando con `--metodo`. L'accordo con il
  k-means (ARI e AMI per K = 2..65) è misurato in
  [Confronto k-means vs gerarchico](../confronto_kmeans_gerarchico/README.md).

## Storia delle versioni

| Versione | Variabili | Alimenti esclusi oltre ai cotti | Alimenti usati | Motivo del cambiamento |
|---|---|---|---:|---|
| 1 | Proteine, Lipidi, Carboidrati disponibili, Alcool, Fibra totale | 24 senza la riga della fibra (quasi tutti prodotti industriali) | 755 | Prima versione. |
| 2 (attuale) | Proteine, Lipidi, Carboidrati disponibili | 13 della categoria `Bevande alcoliche` | 766 | Bevande alcoliche fuori dal perimetro; alcool quasi costante senza di esse; fibra di peso trascurabile e causa di esclusioni non casuali (vedi [Variabili](01_obiettivo_e_dati.md#variabili)). |

Dalla versione 2 è disponibile anche l'[Excel delle divisioni](07_excel_divisioni.md).
I risultati della versione 1 sono stati sovrascritti nella cartella di output;
quelli della versione attuale sono in [Risultati](04_risultati.md).

---

[Indice del clustering gerarchico](README.md)
