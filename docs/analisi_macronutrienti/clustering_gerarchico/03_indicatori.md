# Indicatori e come leggerli

Per ogni fusione, cioè per ogni K da n − 1 a 1, il CSV `fusioni_clustering.csv`
riporta la partizione risultante e i seguenti indicatori. I grafici li mostrano
per K da 1 a 65.

## Distanza di fusione

È la distanza (in grammi) alla quale si uniscono i due cluster dell'iterazione,
cioè l'altezza del nodo nel dendrogramma. Insieme alla variazione assoluta e
percentuale rispetto alla fusione precedente indica **quanto erano diversi i
gruppi appena uniti**. Un salto netto tra K e K − 1 indica che si stanno unendo
gruppi chiaramente distinti: è un segnale per fermarsi a K.

## Varianza intracluster, tra cluster e totale

Con n alimenti, cluster C_1..C_K, centroidi c_k e centroide globale c:

- varianza intracluster  W = (1/n) · Σ_k Σ_{i∈C_k} ‖x_i − c_k‖²
- varianza tra cluster   B = (1/n) · Σ_k |C_k| · ‖c_k − c‖²
- varianza totale        T = (1/n) · Σ_i ‖x_i − c‖²

W misura la dispersione **dentro** i gruppi (più è bassa, più i gruppi sono
omogenei); B la separazione **tra** i gruppi. La quota spiegata dalla
partizione è R² = B / T = 1 − W / T.

Unire due cluster a e b fa aumentare W di (|a|·|b| / (|a| + |b|)) · ‖c_a − c_b‖² / n,
una quantità mai negativa: **W cresce sempre al diminuire di K**. Il criterio del
**gomito** cerca il K oltre il quale una ulteriore fusione fa crescere W molto
più delle precedenti: le variazioni assolute e percentuali di W lo rendono
visibile. Alla prima fusione le variazioni percentuali valgono 0 per
convenzione, perché la varianza e la distanza precedenti sono zero.

## Controllo di coerenza T = W + B

Per qualsiasi partizione vale l'identità T = W + B (scomposizione della devianza
totale). T non dipende dalla partizione, quindi a ogni fusione W + B deve dare
sempre lo stesso valore. Il modulo calcola T una volta e lo confronta con W + B
a ogni fusione, con una tolleranza relativa di 10⁻⁹. Se il controllo fallisce
l'esecuzione si interrompe e il riepilogo registra lo stato `fallito`: è il
segnale di un errore nella composizione dei cluster o nel calcolo dei centroidi.
Lo scarto massimo osservato è riportato nel riepilogo.

## Bilanciamento

Per ogni partizione: numerosità di ogni cluster, media, deviazione standard,
minimo e massimo, coefficiente di variazione (deviazione standard / media) e
rapporto massimo/minimo. Un minimo pari a 1 segnala alimenti isolati (valori
estremi); un coefficiente di variazione alto indica un cluster molto grande
accanto a tanti piccoli.

## Scelta di K

Non esiste un criterio unico e automatico. Si consiglia di considerare insieme:

1. i salti della distanza di fusione;
2. il gomito della varianza intracluster;
3. il bilanciamento (evitare partizioni con un solo cluster enorme o troppi
   cluster di un elemento, a meno che non siano davvero alimenti anomali);
4. l'interpretabilità dei gruppi, leggendo i nomi degli alimenti nel CSV e i
   colori nei dendrogrammi.

## Numerazione e colori dei cluster

Passando da K − 1 a K cluster si divide un solo cluster. Il figlio più numeroso
conserva il numero (e il colore) del padre; l'altro prende il numero K. A parità
di numerosità prevale il figlio che contiene l'alimento con l'indice minore.
Così un cluster che non si divide conserva numero e colore in tutti i
dendrogrammi, e le colonne `composizione_cluster` e
`numero_osservazioni_per_cluster` del CSV seguono la stessa numerazione.

## Lettura dall'alto: le divisioni

L'algoritmo procede dal basso (fusioni, da n cluster a 1), ma per capire i gruppi
conviene leggere il dendrogramma dall'alto: si parte da un solo cluster e a ogni
K **un cluster si divide in due**. È lo stesso evento della fusione da K a K − 1,
letto al contrario. Con la regola della [numerazione](#numerazione-e-colori-dei-cluster), passando da K − 1 a K:

- il cluster diviso, con numero j, conserva il numero j per il figlio più
  numeroso;
- l'altro figlio diventa il **nuovo cluster K**;
- tutti gli altri cluster restano identici, con lo stesso numero e lo stesso
  colore.

La distanza della divisione è l'altezza del nodo che si divide. La **riduzione di
W** misura quanto la divisione rende i gruppi più omogenei, cioè quanto scende la
varianza intracluster, e R² = B / T la quota di varianza spiegata dopo la
divisione.

Queste divisioni, da K = 2 a K = 65, sono raccolte in un file Excel di sola
visualizzazione ([Excel delle divisioni](07_excel_divisioni.md)), utile per seguire la storia di un cluster da un
foglio all'altro; per ogni cluster riporta anche centroide, varianze dei
nutrienti, varianza e deviazione standard totali intragruppo.

Le divisioni da K = 2 a 16 dell'esecuzione attuale sono in [Risultati](04_risultati.md#divisioni-da-k--2-a-16).

---

[Indice del clustering gerarchico](README.md)
