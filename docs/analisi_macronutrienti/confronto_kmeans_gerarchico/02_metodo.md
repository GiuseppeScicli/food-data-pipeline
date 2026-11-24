# Metodo

Per ogni K le due partizioni sono trasformate in etichette sullo stesso ordine
dei codici alimento. Tutti gli indici sono **invarianti alla numerazione**: due
partizioni con gli stessi gruppi ma numeri diversi danno accordo perfetto.

## Adjusted Rand Index (ARI)

Considera tutte le coppie di alimenti (n(n − 1)/2, cioè 292 995 per n = 766)
e conta quante sono trattate allo stesso modo dai due metodi: insieme in
entrambi o separate in entrambi. Il Rand Index grezzo è corretto per il
valore atteso sotto partizioni casuali con le stesse numerosità:

ARI = (indice − indice atteso) / (indice massimo − indice atteso)

- 1: partizioni identiche (a meno della numerazione);
- circa 0: accordo pari a quello casuale;
- valori negativi: accordo inferiore al caso (raro).

Calcolato con `sklearn.metrics.adjusted_rand_score`.

## Adjusted Mutual Information (AMI)

Misura quanta informazione sulla partizione di un metodo dà la partizione
dell'altro (informazione mutua), corretta per il valore atteso sotto il caso e
normalizzata con la media aritmetica delle entropie
(`adjusted_mutual_info_score`, `average_method = "arithmetic"`). Stessa scala
dell'ARI: 1 identiche, circa 0 casuali.

**Perché entrambi.** L'ARI conta coppie, quindi è dominato dai cluster grandi:
se un metodo tiene unito un gruppo numeroso che l'altro divide, molte coppie
diventano discordanti e l'ARI scende molto. L'AMI ragiona in termini di
informazione ed è meno sensibile a questo squilibrio; resta alto se i gruppi
piccoli e medi coincidono. Un AMI alto con ARI basso indica quindi che la
struttura fine coincide ma un grande gruppo è trattato diversamente.

## Quota concordante

I cluster dei due metodi sono abbinati uno a uno massimizzando gli alimenti in
comune (assegnazione ungherese, `scipy.optimize.linear_sum_assignment`, sulla
tabella di contingenza). La quota è la somma degli alimenti in comune nelle
coppie abbinate divisa per n. È una misura intuitiva ("percentuale di alimenti
messi nello stesso gruppo"), ma **non corretta per il caso**: con un cluster
molto grande è alta anche per partizioni diverse. Va letta insieme ad ARI e AMI.

A differenza di ARI e AMI, per la quota non esiste una funzione pronta in
scikit-learn: è calcolata dal modulo (`quota_concordante` in `calcolo.py`)
componendo la tabella di contingenza, scritta nel modulo, e l'assegnazione
ungherese di SciPy. La stessa tabella si potrebbe ottenere con
`sklearn.metrics.cluster.contingency_matrix` o con `tabella_sovrapposizione` del
k-means; il risultato è verificato dai test su casi calcolati a mano.

Le coppie abbinate sono anche il punto di partenza dell'[Excel degli
abbinamenti](08_excel_abbinamenti.md) e del [grafico 3D](09_grafico_3d.md), dove
per ciascuna si calcola l'indice di Jaccard (in comune / unione) e si segnalano
le coppie deboli (Jaccard < 0,2).

## Tabelle di contingenza

Per ogni K, la cella (i, j) conta gli alimenti nel cluster k-means i e nel
cluster gerarchico j, con la numerazione degli Excel dei due metodi. Mostrano
*dove* i metodi concordano o divergono, cosa che gli indici sintetici non dicono.

## Matrici ARI e AMI

Ogni partizione k-means da K = 2 a 65 è confrontata con ogni partizione
gerarchica da K = 2 a 65 (matrice 64 × 64). La diagonale riporta il confronto a
parità di K; fuori diagonale si vede se una partizione di un metodo somiglia di
più a una partizione dell'altro con un K diverso, frequente perché il linkage
completo tende a isolare prima piccoli gruppi estremi.

## Lettura convenzionale

Per comodità di lettura (non è una regola statistica) Excel e grafico usano:

| Valore di ARI o AMI | Lettura |
|---|---|
| ≥ 0,8 | forte |
| 0,5 – 0,8 | buono |
| 0,2 – 0,5 | moderato |
| < 0,2 | scarso |

Le soglie sono in `SOGLIE_INTERPRETAZIONE` di `calcolo.py`.

---

[Indice del confronto](README.md)
