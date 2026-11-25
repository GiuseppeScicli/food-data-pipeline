# Limiti e possibili estensioni

## Limiti

- **Criteri diversi**: il k-means minimizza W, il gerarchico `complete` la distanza
  coseno massima nei cluster. Un accordo moderato non indica un errore di uno dei due.
- **Ottimi locali del k-means**: ad alto K (54 e da 57 a 64) il confronto su W
  favorisce il gerarchico per un limite di ottimizzazione del k-means, non per una
  struttura migliore dei dati.
- **Silhouette bassa** per entrambi (0,06–0,15): con similarità così concentrate la
  silhouette distingue poco fra K diversi e non indica un K ottimale.
- **Quota concordante non corretta per il caso**: va letta insieme ad ARI e AMI.
- **Tempo**: il confronto ricalcola il k-means (circa 4 minuti) per verificare le
  partizioni rispetto ai CSV.
- **Un solo linkage per esecuzione**: per confrontare il k-means con `average` o
  altri metodi serve un'esecuzione con `--metodo` (output in una cartella per metodo).

## Possibili estensioni

- Confronto con il linkage `average`, meno sensibile alle coppie estreme.
- Confronto dei cluster semantici con i cluster dei macronutrienti (sugli alimenti,
  passando dalle chiavi agli alimenti associati).
- Altri indici per la scelta di K (Calinski–Harabasz, Davies–Bouldin, stabilità).
- Inizializzare il k-means con la partizione gerarchica per eliminare gli avvisi su W.

---

[Indice del confronto](README.md)
