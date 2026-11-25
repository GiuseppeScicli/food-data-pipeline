# Il CREA e la fonte dei dati

## Messaggio chiave

Tutto il progetto parte da **una sola fonte pubblica e autorevole**: le Tabelle
di composizione degli alimenti del CREA. Non ci sono dati inventati, stimati da
altre fonti o raccolti a mano. L'unica eccezione dichiarata sono le chiavi di
sapore usate nell'analisi semantica. La qualità delle analisi dipende quindi da
due cose: la fedeltà con cui i dati sono stati estratti e conservati, e le
scelte fatte per selezionare gli alimenti confrontabili.

## Che cos'è il CREA

Il **CREA** (Consiglio per la ricerca in agricoltura e l'analisi dell'economia
agraria) è il principale ente pubblico italiano di ricerca su agricoltura,
alimentazione e nutrizione. Il suo **Centro di ricerca Alimenti e Nutrizione**
cura le *Tabelle di composizione degli alimenti*: una banca dati che riporta,
per centinaia di alimenti consumati in Italia, i valori di macronutrienti,
minerali, vitamine, aminoacidi, acidi grassi e zuccheri. I valori sono espressi
per 100 g di parte edibile e, quando disponibile, per porzione standard.

Le tabelle sono consultabili online, una pagina HTML per alimento, sul sito
`alimentinutrizione.it`. È da quelle pagine che la pipeline del progetto
estrae i dati (vedi [Estrazione dei dati](02_estrazione_dati.md)).

> **Da verificare prima della presentazione.** Le informazioni storiche sull'ente
> (per esempio l'eredità dell'ex INRAN e l'anno dell'ultimo aggiornamento
> pubblicato delle tabelle) non sono registrate nel repository: sono
> conoscenze generali e vanno controllate sul sito ufficiale prima di citarle in
> una slide. I numeri riportati qui sotto, invece, vengono dal progetto.

## Cosa contiene la fonte, nei numeri del progetto

| Voce | Valore | Fonte nel repository |
|---|---:|---|
| Alimenti pubblicati ed estratti | 900 | `data/raw/crea/links/food_links.json`, 900 HTML in cache |
| Classi di nutrienti ("corpi") | 7: macronutrienti, minerali, vitamine, aminoacidi, grassi, zuccheri, altri | [Modello relazionale](../../database/02_modello_relazionale.md) |
| Elementi misurabili distinti nei cataloghi | 123 | [Database, stato attuale](../../database/README.md) |
| Metodiche analitiche distinte | 38 | idem |
| Misurazioni nutrizionali uniche | 28 807 | [Verifica finale](../../database/13_verifica_finale.md) |
| Avvisi della fonte tracciati (non errori) | 87 (66 anagrafici, 21 nutrizionali) | [Database, stato attuale](../../database/README.md) |

## Perché questa fonte è adatta a un'analisi statistica (e quali limiti porta)

**Punti di forza**

- **Omogeneità**: stesso schema, stesse unità (per 100 g di parte edibile),
  stessa convenzione per i valori in tracce (`tr`) per tutti gli alimenti.
- **Tracciabilità**: per ogni valore la fonte indica metodica, origine e
  referenze, che il database conserva.
- **Copertura ampia dei macronutrienti**: proteine, lipidi e carboidrati
  disponibili sono presenti per tutti gli alimenti non cotti analizzati.

**Limiti che si riflettono su tutte le analisi**

- **Copertura disuguale dei micronutrienti.** Aminoacidi, molte vitamine e
  diversi minerali mancano per buona parte degli alimenti. Per questo ogni
  analisi lavora su un sottoinsieme diverso: 142 alimenti per gli aminoacidi,
  433 per le vitamine, 484 per i minerali, 766 per i macronutrienti.
- **Valori medi.** La fonte pubblica un valore puntuale per alimento, a volte
  con minimo e massimo. Le analisi usano il valore medio e non modellano la
  variabilità tra campioni.
- **Tracce e zeri.** `tr` (presente ma non quantificabile) è diverso da 0 e da
  "mancante". Il progetto lo conserva così com'è nel database e, nelle analisi,
  lo converte nel valore convenzionale 0,0001.

## Materiale per la presentazione

| Slide proposta | Contenuto | Materiale | Note per la slide |
|---|---|---|---|
| "La fonte: CREA" | Chi è il CREA, cosa sono le tabelle di composizione | Logo o screenshot di una pagina alimento di `alimentinutrizione.it`, da catturare a mano | Usare un alimento noto (es. `000020` Farro perlato) per mostrare la struttura anagrafica + tabella nutrizionale |
| "La fonte in numeri" | 900 alimenti, 7 classi, 123 elementi, 28 807 misurazioni | Tabella "Cosa contiene la fonte" qui sopra | Quattro numeri grandi in stile KPI funzionano meglio di una tabella |
| "Perché non tutte le analisi usano gli stessi alimenti" | Copertura disuguale dei micronutrienti | Tabella del perimetro in [Dalla base dati alle analisi](04_dalla_base_dati_alle_analisi.md) | Anticipa il tema dei sottoinsiemi, che torna in ogni sezione |

---

[Indice dell'interpretazione](../README.md) · Successivo: [Estrazione dei dati](02_estrazione_dati.md)
