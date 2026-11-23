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
| Avvisi (W non decrescente) | 1: da K = 63 a K = 64 |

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

### K da 17 a 65

Delle numerosità sono riportati minimo e massimo; le partizioni complete
sono nel CSV.

| K | W | R² | Cambiano | Minimo | Massimo |
|---:|---:|---:|---:|---:|---:|
| 17 | 40,73 | 0,961 | 46 | 2 | 152 |
| 18 | 38,96 | 0,963 | 77 | 2 | 153 |
| 19 | 36,97 | 0,965 | 141 | 2 | 142 |
| 20 | 35,50 | 0,966 | 149 | 2 | 142 |
| 21 | 33,89 | 0,968 | 173 | 2 | 131 |
| 22 | 31,81 | 0,970 | 130 | 2 | 139 |
| 23 | 30,90 | 0,970 | 69 | 2 | 138 |
| 24 | 29,30 | 0,972 | 182 | 2 | 113 |
| 25 | 28,58 | 0,973 | 173 | 2 | 126 |
| 26 | 27,08 | 0,974 | 184 | 2 | 111 |
| 27 | 26,29 | 0,975 | 108 | 2 | 122 |
| 28 | 25,13 | 0,976 | 105 | 2 | 112 |
| 29 | 24,31 | 0,977 | 121 | 2 | 113 |
| 30 | 23,50 | 0,978 | 154 | 2 | 108 |
| 31 | 22,68 | 0,978 | 166 | 2 | 113 |
| 32 | 21,69 | 0,979 | 178 | 1 | 111 |
| 33 | 20,78 | 0,980 | 147 | 2 | 114 |
| 34 | 20,36 | 0,981 | 169 | 2 | 108 |
| 35 | 19,56 | 0,981 | 91 | 2 | 110 |
| 36 | 18,86 | 0,982 | 158 | 2 | 76 |
| 37 | 18,34 | 0,982 | 176 | 2 | 104 |
| 38 | 17,65 | 0,983 | 134 | 1 | 108 |
| 39 | 17,28 | 0,983 | 118 | 2 | 110 |
| 40 | 16,67 | 0,984 | 116 | 1 | 108 |
| 41 | 16,39 | 0,984 | 198 | 1 | 71 |
| 42 | 15,91 | 0,985 | 211 | 2 | 100 |
| 43 | 15,47 | 0,985 | 177 | 1 | 96 |
| 44 | 14,89 | 0,986 | 184 | 1 | 92 |
| 45 | 14,72 | 0,986 | 149 | 1 | 107 |
| 46 | 14,12 | 0,986 | 172 | 1 | 70 |
| 47 | 13,81 | 0,987 | 159 | 1 | 74 |
| 48 | 13,42 | 0,987 | 163 | 1 | 69 |
| 49 | 13,26 | 0,987 | 178 | 1 | 74 |
| 50 | 12,89 | 0,988 | 133 | 1 | 61 |
| 51 | 12,65 | 0,988 | 194 | 1 | 108 |
| 52 | 12,30 | 0,988 | 169 | 1 | 67 |
| 53 | 12,16 | 0,988 | 159 | 1 | 68 |
| 54 | 11,96 | 0,989 | 150 | 1 | 68 |
| 55 | 11,73 | 0,989 | 146 | 1 | 74 |
| 56 | 11,39 | 0,989 | 145 | 1 | 67 |
| 57 | 11,15 | 0,989 | 133 | 1 | 73 |
| 58 | 10,90 | 0,990 | 145 | 1 | 66 |
| 59 | 10,77 | 0,990 | 135 | 1 | 73 |
| 60 | 10,54 | 0,990 | 105 | 1 | 74 |
| 61 | 10,34 | 0,990 | 172 | 1 | 74 |
| 62 | 10,09 | 0,990 | 181 | 1 | 66 |
| 63 | 9,82 | 0,991 | 150 | 1 | 71 |
| 64 | 9,88 | 0,991 | 145 | 1 | 66 |
| 65 | 9,63 | 0,991 | 151 | 1 | 70 |

W(66) = 9,57 (solo per la variazione a K = 65).

Osservazioni, senza ancora una scelta di K:

- la riduzione di W è forte fino a K = 3–4 (R² da 0,48 a 0,81) e poi rallenta:
  oltre K = 6 ogni cluster in più spiega meno di 1,5 punti di R²;
- da K = 9 compare un cluster di 2 alimenti (cluster 9), che resta stabile fino a 16;
- i valori alti di "Cambiano" (per esempio 217 a K = 5 e 139 a K = 12) indicano
  riorganizzazioni ampie, tipiche delle partizioni non annidate;
- oltre K = 30 R² supera 0,98 e compaiono cluster di un solo alimento (minimo 1
  quasi sempre da K = 38);
- W non diminuisce da K = 63 a 64 (unico avviso): ottimo locale del k-means,
  visibile come variazione negativa a K = 63 nel grafico della varianza.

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
