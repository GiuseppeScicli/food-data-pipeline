# Esecuzione e output

## Esecuzione

Dalla radice del repository, con l'ambiente del progetto attivo e `DATABASE_URL`
configurata (la lettura avviene in una transazione di sola lettura):

```bash
python -m analisi.macro.clustering.confronto_kmeans_vs_gerarchico.confronto
python -m analisi.macro.clustering.confronto_kmeans_vs_gerarchico.confronto --k-min 2 --k-max 65
python -m analisi.macro.clustering.confronto_kmeans_vs_gerarchico.confronto --cartella-output <cartella>
python -m analisi.macro.clustering.confronto_kmeans_vs_gerarchico.confronto --csv-kmeans <partizioni_kmeans.csv> --csv-gerarchico <fusioni_clustering.csv>
```

Conviene eseguire prima i due clustering, così le partizioni ricalcolate possono
essere verificate sui CSV salvati ([Obiettivo e dati](01_obiettivo_e_dati.md#controlli-prima-del-confronto)).

L'output predefinito è `data/analysis/macronutrienti/clustering_confronto/`,
esclusa da Git come tutta la cartella `data/`. Una nuova esecuzione sovrascrive
i file. Tempo indicativo con K fino a 65: circa 1–1,5 minuti (soprattutto per
ricalcolare il k-means con `n_init = 50` e scrivere l'Excel degli abbinamenti). Se uno dei due Excel è aperto, Windows ne blocca la scrittura e
l'esecuzione si chiude con stato `fallito` (`PermissionError`): chiudere il file
e rilanciare.

`k_min` e `k_max` devono rispettare 2 ≤ `k_min` ≤ `k_max` ≤ 65 (colori della
palette) e `k_max` < numero di alimenti; altrimenti lo stato è `non_eseguito`.
Il valore predefinito di `k_max` è 65 (`K_MAX_EXCEL` del k-means). La pagina 3D
copre solo i K fino a 16 (`K_MAX_3D`): il nome del file usa min(`k_max`, 16) e,
se `k_min` supera 16, la pagina non viene scritta (in `riepilogo.json`
`percorsi.html_3d` vale `null`).

## Struttura del modulo

| File | Responsabilità |
|---|---|
| `calcolo.py` | Etichette dalle composizioni, ARI, AMI, tabella di contingenza, abbinamento ungherese e quota concordante, lettura convenzionale, confronto per K, matrici K × K. |
| `excel_confronto.py` | Excel di sola visualizzazione ([Excel del confronto](06_excel.md)). |
| `grafici.py` | Grafico di ARI e AMI al variare di K. |
| `excel_abbinamenti.py` | Excel dei cluster abbinati uno accanto all'altro ([Excel degli abbinamenti](08_excel_abbinamenti.md)). |
| `grafici_interattivi.py` | Pagina HTML 3D con barra laterale ([Grafico 3D](09_grafico_3d.md)). |
| `stati.py` | Stati di un alimento in una coppia (in comune, solo k-means, solo gerarchico) e loro colori, condivisi da Excel e 3D. |
| `confronto.py` | Ricalcolo e verifica delle partizioni dei due metodi, orchestrazione, JSON, riga di comando. |

Caricamento dei dati, calcolo e verifica delle partizioni, helper di stile
dell'Excel e palette sono riusati dai moduli del k-means e del gerarchico, che
non sono modificati.

## File prodotti

| File | Contenuto |
|---|---|
| `confronto_kmeans_gerarchico_K2_K65.xlsx` | Excel con 5 fogli ([Excel del confronto](06_excel.md)). |
| `grafici/ari_ami_per_k.png` | ARI e AMI al variare di K. |
| `abbinamenti_cluster_K2_K65.xlsx` | Riepilogo delle 2144 coppie abbinate e un foglio per K con i cluster affiancati ([Excel degli abbinamenti](08_excel_abbinamenti.md)). |
| `grafici/confronto_3d_K2_K16.html` | Pagina 3D autonoma, una coppia alla volta, K = 2..16 anche quando il confronto arriva a 65 ([Grafico 3D](09_grafico_3d.md)). |
| `riepilogo.json` | `stato` (`completato`, `non_eseguito`, `fallito`) e `motivo`, data, commit Git, K, linkage, parametri del k-means, definizione degli indici, versione di scikit-learn, numero di alimenti, `verifiche` sui CSV, `indici_per_k` (ARI, AMI, letture, quota, numerosità), K con ARI e AMI massimi, numero di fogli dei due Excel, soglia di Jaccard, `abbinamenti_per_k` (per ogni coppia cluster, in comune, Jaccard, `debole`; numero di coppie deboli per K), percorsi. Scritto anche in caso di errore. |

`commit_git` è il commit corrente, con il suffisso `-dirty` se ci sono modifiche
non committate ai file tracciati; per un risultato tracciabile conviene eseguire
il confronto dopo il commit del codice.

## Grafico di ARI e AMI

- ARI in blu e AMI in arancio (due colori della `PALETTE` dei cluster), linee
  con marcatori, valore di ogni punto e legenda;
- asse X: K da 2 a 65, una tacca per K (con 64 punti alcune etichette dei
  valori si sovrappongono: i valori esatti sono nell'Excel);
- asse Y fisso da 0 a 1 (esteso sotto lo 0 solo se un indice è negativo), così
  grafici di esecuzioni diverse sono confrontabili;
- linee tratteggiate grigie alle soglie di lettura 0,2, 0,5 e 0,8.

---

[Indice del confronto](README.md)
