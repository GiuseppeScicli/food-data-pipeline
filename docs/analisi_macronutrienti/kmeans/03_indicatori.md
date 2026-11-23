# Indicatori e numerazione dei cluster

## Varianza intracluster, tra cluster e totale

Stesse formule del gerarchico (vedi
[Indicatori del gerarchico](../clustering_gerarchico/03_indicatori.md)),
calcolate con le stesse funzioni:

- W = (1/n) · Σ_k Σ_{i∈C_k} ||x_i − c_k||²
- B = (1/n) · Σ_k |C_k| · ||c_k − c||²
- T = W + B, verificata a ogni K
- R² = B / T: quota della varianza totale spiegata dalla partizione.

I centroidi c_k sono le medie dei membri. Come controllo, W non deve superare
l'inerzia di KMeans divisa per n (`scarto_relativo_inerzia`: al massimo
4·10⁻⁶ di T nell'esecuzione attuale).

## Variazioni di W come nel gerarchico

Nel gerarchico la riga con K cluster descrive la fusione che porta da K + 1 a
K cluster, quindi:

- variazione assoluta a K = W(K) − W(K + 1);
- variazione percentuale a K = (W(K) − W(K + 1)) / W(K + 1) · 100.

Il k-means usa la **stessa definizione** perché i grafici siano confrontabili
punto per punto; per questo si calcola anche K = 66. Dove W non diminuisce
(K = 63 → 64) la variazione a K = 63 è negativa. Il foglio "Riepilogo"
dell'Excel mostra invece la riduzione passando da K − 1 a K
(W prima − W dopo), come il foglio "Storia" del gerarchico.

## Bilanciamento

Numerosità per cluster, media, deviazione standard, minimo, massimo,
coefficiente di variazione e rapporto massimo/minimo, come nel gerarchico.

## Numerazione e colori dei cluster

Le etichette prodotte da KMeans sono arbitrarie e cambiano da un K all'altro.
Per renderle confrontabili al crescere di K:

1. K = 1: un solo cluster, numero 1.
2. Per ogni K ≥ 2 si costruisce la tabella di sovrapposizione (alimenti in
   comune) tra i K cluster nuovi e i K − 1 cluster precedenti.
3. Con l'assegnazione ungherese (`scipy.optimize.linear_sum_assignment`) si
   abbinano uno a uno K − 1 cluster nuovi ai cluster precedenti, massimizzando
   il totale degli alimenti in comune. Ogni cluster abbinato prende numero e
   colore del cluster precedente.
4. Il cluster rimasto senza abbinamento prende il numero K.

Da K = 1 a K = 2 la regola coincide con quella del gerarchico: il cluster più
numeroso resta il numero 1. I colori sono la `PALETTE` del gerarchico (colore j
per il cluster j), uguali in Excel e grafico 3D.

La numerazione è confrontabile con il K precedente dello stesso metodo; non
garantisce che lo stesso numero indichi lo stesso gruppo nel k-means e nel
gerarchico. Il confronto tra metodi, indipendente dalla numerazione, è in
[Confronto k-means vs gerarchico](../confronto_kmeans_gerarchico/README.md).

Indicatori di continuità:

- `alimenti_che_cambiano_cluster`: alimenti con numero diverso rispetto a K − 1
  (compresi quelli che passano nel cluster nuovo);
- `origine_cluster`: per ogni cluster, il cluster di K − 1 da cui proviene il
  maggior numero di alimenti, gli alimenti in comune e la numerosità.

## Grafici degli indicatori

- `indicatori_varianza.png` e `indicatori_bilanciamento.png`: stessi pannelli,
  stile e dimensioni del gerarchico (prodotti dalla stessa funzione
  `grafici_indicatori`), con l'asse K = 1..65 identico a quello del gerarchico.
- `indicatori_distanze.png` non è prodotto: la distanza di fusione non esiste
  nel k-means.

---

[Indice del k-means](README.md)
