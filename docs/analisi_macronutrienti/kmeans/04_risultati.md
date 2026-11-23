# Risultati dell'esecuzione

Esecuzione del 23 novembre 2026 sul database `nutrizione_db` (sola lettura),
versione 1, parametri predefiniti.

## Conteggi

| Voce | Valore |
|---|---:|
| Alimenti in anagrafica | 900 |
| Cotti esclusi | 121 |
| Bevande alcoliche escluse | 13 |
| Esclusi per dati | 0 |
| **Alimenti usati** | **766** |
| Controllo alimenti con il gerarchico | coincidono |
| Varianza totale T | 1045,48 |
| Avvisi (W non decrescente) | nessuno |

## Indicatori per K

W e R² della partizione; "Cambiano" = alimenti con numero di cluster diverso
rispetto a K − 1; numerosità nell'ordine dei numeri di cluster.

| K | W | R² | Cambiano | Numerosità per cluster |
|---:|---:|---:|---:|---|
| 1 | 1045,48 | 0,000 | – | 766 |
| 2 | 542,71 | 0,481 | 148 | 618, 148 |
| 3 | 294,85 | 0,718 | 45 | 573, 149, 44 |
| 4 | 203,28 | 0,806 | 123 | 466, 149, 28, 123 |
| 5 | 152,73 | 0,854 | 217 | 280, 141, 28, 111, 206 |
| 6 | 119,90 | 0,885 | 79 | 254, 98, 28, 111, 201, 74 |
| 7 | 104,62 | 0,900 | 91 | 236, 64, 28, 110, 200, 59, 69 |
| 8 | 91,51 | 0,913 | 33 | 234, 64, 22, 102, 193, 59, 69, 23 |
| 9 | 80,80 | 0,923 | 7 | 230, 64, 21, 102, 195, 59, 69, 24, 2 |
| 10 | 72,15 | 0,931 | 28 | 229, 66, 22, 103, 194, 56, 53, 22, 2, 19 |
| 11 | 64,11 | 0,939 | 66 | 229, 71, 23, 56, 184, 56, 49, 22, 2, 19, 55 |
| 12 | 58,19 | 0,944 | 139 | 152, 61, 22, 46, 179, 49, 51, 22, 2, 18, 68, 96 |
| 13 | 52,89 | 0,949 | 65 | 152, 33, 21, 46, 179, 44, 34, 23, 2, 16, 68, 94, 54 |
| 14 | 49,05 | 0,953 | 28 | 151, 26, 21, 44, 180, 43, 38, 17, 2, 18, 67, 95, 56, 8 |
| 15 | 45,76 | 0,956 | 78 | 150, 29, 18, 48, 152, 43, 33, 17, 2, 18, 35, 95, 58, 10, 58 |
| 16 | 42,66 | 0,959 | 46 | 150, 32, 21, 48, 153, 39, 31, 17, 2, 16, 35, 89, 57, 8, 55, 13 |

W(17) = 40,73 (solo per la variazione a K = 16).

Osservazioni, senza ancora una scelta di K:

- la riduzione di W è forte fino a K = 3–4 (R² da 0,48 a 0,81) e poi rallenta:
  oltre K = 6 ogni cluster in più spiega meno di 1,5 punti di R²;
- da K = 9 compare un cluster di 2 alimenti (cluster 9), che resta stabile fino a 16;
- i valori alti di "Cambiano" (per esempio 217 a K = 5 e 139 a K = 12) indicano
  riorganizzazioni ampie, tipiche delle partizioni non annidate.

## Centroidi a K = 6 (g per 100 g)

| Cluster | Alimenti | Proteine | Lipidi | Carboidrati disponibili | Profilo |
|---:|---:|---:|---:|---:|---|
| 1 | 254 | 2,7 | 1,8 | 7,8 | Poveri di tutti e tre i macronutrienti (alimenti ricchi d'acqua) |
| 2 | 98 | 7,9 | 6,5 | 69,8 | Ricchi di carboidrati |
| 3 | 28 | 2,1 | 90,3 | 1,6 | Quasi solo lipidi |
| 4 | 111 | 21,2 | 30,6 | 2,2 | Proteine e lipidi elevati |
| 5 | 201 | 19,7 | 6,0 | 1,0 | Proteici e magri |
| 6 | 74 | 9,7 | 10,1 | 39,6 | Carboidrati intermedi |

I profili descrivono solo i centroidi; l'interpretazione per alimenti e
categorie resta da fare consultando l'Excel.

---

[Indice del k-means](README.md)
