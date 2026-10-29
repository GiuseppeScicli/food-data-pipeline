# Playbackground: prototipi del motore logico

La cartella `playbackground/` è l'area di prototipazione del progetto. Qui si
scrivono e si provano gli algoritmi del **motore logico dell'app**, con tutto
ciò che serve per farli girare (dati di prova, contratti degli input, funzioni
di calcolo), **prima** di portarli nel backend in `app/`.

## Scopo

- Isolare la logica di dominio dal resto dell'applicazione (database, modelli,
  endpoint), così da ragionare solo sul problema da risolvere.
- Definire i contratti degli input in pseudocodice prima di tradurli in schemi
  di validazione veri e propri.
- Verificare i risultati su casi di prova noti prima dell'integrazione.

## Cosa non è

- Non è codice di produzione: nessun modulo di `app/` deve importare da qui.
- Non contiene test pytest: `pytest.ini` raccoglie solo `tests/`. I test
  automatici si scrivono quando la logica viene portata nel backend.
- Non accede al database né ai dati CREA.

## Percorso verso il backend

1. Prototipo in `playbackground/` con caso di prova e contratti in pseudocodice.
2. Consolidamento: validazione degli input, gestione degli errori, costanti
   nominate.
3. Porting: contratti in `app/schemas/`, calcoli in `app/services/`.
4. Test `unit` in `tests/app/`, con i casi di prova del prototipo come
   risultati attesi.

## Prototipi presenti

### `fabbisogno_daily.py` — metabolismo basale e fabbisogno calorico

Calcola il **metabolismo basale** (BMR) con l'equazione di Harris-Benedict
nella forma originale e il **fabbisogno calorico giornaliero** (TDEE)
moltiplicando il BMR per un fattore di attività fisica settimanale.

**Formule (kcal/giorno)**

| Sesso | Metabolismo basale |
| --- | --- |
| maschio | `66.5 + 13.75·peso_kg + 5·altezza_cm − 6.75·eta` |
| femmina | `655 + 9.56·peso_kg + 1.85·altezza_cm − 4.68·eta` |

`fabbisogno = metabolismo_basale × moltiplicatore_attività`

| Livello di attività | Moltiplicatore |
| --- | --- |
| Sedentario | 1.2 |
| Leggermente attivo | 1.375 |
| Moderatamente attivo | 1.55 |
| Molto attivo | 1.725 |
| Estremamente attivo | 1.9 |

**Contratti degli input (pseudocodice nel file)**

- `sesso`: `maschio` oppure `femmina`; altri valori sono errore.
- `eta`: intero tra 18 e 80.
- `peso_kg`: intero.
- `altezza_cm`: intero.
- livello di attività: uno dei cinque valori della tabella.

**Funzioni**

- `calcolo_metabolismo_basale(sesso, eta, peso_kg, altezza_cm)`
- `calcolo_fabbisogno_kcal_daily(sesso, eta, peso_kg, altezza_cm, utente_forzo_fisico_weekly)`

**Caso di prova**

Maschio, 26 anni, 84 kg, 183 cm, *Moderatamente attivo*:

- metabolismo basale: **1961.0 kcal**
- fabbisogno giornaliero: **3039.55 kcal**

Esecuzione:

```bash
python playbackground/fabbisogno_daily.py
```

**Punti aperti prima del porting**

- I contratti sono solo descritti: nessun controllo su età, sesso o livello di
  attività. Un `sesso` non valido produce un `UnboundLocalError` invece di un
  errore esplicito; un livello di attività sconosciuto un `KeyError`.
- Il contratto scrive `sedentario` in minuscolo, il dizionario usa
  `Sedentario`: va scelta una forma unica (o normalizzato l'input).
- Peso e altezza come interi escludono valori decimali comuni (es. 72.5 kg).
- Valutare se affiancare o sostituire Harris-Benedict con Mifflin-St Jeor,
  oggi più usata in ambito clinico.
