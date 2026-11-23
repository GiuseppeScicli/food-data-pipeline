# Esecuzione e output

## Esecuzione

Dalla radice del repository, con l'ambiente del progetto attivo e `DATABASE_URL`
configurata (la lettura avviene in una transazione di sola lettura):

```bash
python -m analisi.macro.clustering.confronto_kmeans_vs_gerarchico.confronto
python -m analisi.macro.clustering.confronto_kmeans_vs_gerarchico.confronto --k-min 2 --k-max 16
python -m analisi.macro.clustering.confronto_kmeans_vs_gerarchico.confronto --cartella-output <cartella>
python -m analisi.macro.clustering.confronto_kmeans_vs_gerarchico.confronto --csv-kmeans <partizioni_kmeans.csv> --csv-gerarchico <fusioni_clustering.csv>
```

Conviene eseguire prima i due clustering, così le partizioni ricalcolate possono
essere verificate sui CSV salvati ([Obiettivo e dati](01_obiettivo_e_dati.md#controlli-prima-del-confronto)).

L'output predefinito è `data/analysis/macronutrienti/clustering_confronto/`,
esclusa da Git come tutta la cartella `data/`. Una nuova esecuzione sovrascrive
i file. Tempo indicativo: circa 11 s (quasi tutto per ricalcolare il k-means con
`n_init = 50`).

`k_min` e `k_max` devono rispettare 2 ≤ `k_min` ≤ `k_max` ≤ 65 (colori della
palette) e `k_max` < numero di alimenti; altrimenti lo stato è `non_eseguito`.

## Struttura del modulo

| File | Responsabilità |
|---|---|
| `calcolo.py` | Etichette dalle composizioni, ARI, AMI, tabella di contingenza, abbinamento ungherese e quota concordante, lettura convenzionale, confronto per K, matrici K × K. |
| `excel_confronto.py` | Excel di sola visualizzazione ([Excel del confronto](06_excel.md)). |
| `grafici.py` | Grafico di ARI e AMI al variare di K. |
| `confronto.py` | Ricalcolo e verifica delle partizioni dei due metodi, orchestrazione, JSON, riga di comando. |

Caricamento dei dati, calcolo e verifica delle partizioni, helper di stile
dell'Excel e palette sono riusati dai moduli del k-means e del gerarchico, che
non sono modificati.

## File prodotti

| File | Contenuto |
|---|---|
| `confronto_kmeans_gerarchico_K2_K16.xlsx` | Excel con 5 fogli ([Excel del confronto](06_excel.md)). |
| `grafici/ari_ami_per_k.png` | ARI e AMI al variare di K. |
| `riepilogo.json` | `stato` (`completato`, `non_eseguito`, `fallito`) e `motivo`, data, commit Git, K, linkage, parametri del k-means, definizione degli indici, versione di scikit-learn, numero di alimenti, `verifiche` sui CSV, `indici_per_k` (ARI, AMI, letture, quota, numerosità), K con ARI e AMI massimi, numero di fogli dell'Excel, percorsi. Scritto anche in caso di errore. |

`commit_git` è il commit corrente, con il suffisso `-dirty` se ci sono modifiche
non committate ai file tracciati; per un risultato tracciabile conviene eseguire
il confronto dopo il commit del codice.

## Grafico di ARI e AMI

- ARI in blu e AMI in arancio (due colori della `PALETTE` dei cluster), linee
  con marcatori, valore di ogni punto e legenda;
- asse X: K da 2 a 16, una tacca per K;
- asse Y fisso da 0 a 1 (esteso sotto lo 0 solo se un indice è negativo), così
  grafici di esecuzioni diverse sono confrontabili;
- linee tratteggiate grigie alle soglie di lettura 0,2, 0,5 e 0,8.

---

[Indice del confronto](README.md)
