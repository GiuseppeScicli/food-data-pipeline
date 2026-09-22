# Architettura e configurazione

## Responsabilità dei componenti

La soluzione separa chiaramente quattro responsabilità:

1. `data_extraction` acquisisce e valida i dati CREA;
2. `app/models` definisce lo schema relazionale con SQLAlchemy;
3. `database/migrations` versiona le modifiche strutturali con Alembic;
4. `database/seeds` trasforma e carica i dati nel database.

Questa separazione evita che il parsing HTML, la definizione delle tabelle e il
popolamento siano accoppiati nello stesso script.

## Connessione al database

La connessione è configurata tramite la variabile d'ambiente `DATABASE_URL`.
Il valore locale viene letto dal file `.env`, escluso da Git. Il file
`.env.example` documenta il formato senza contenere credenziali reali.

Esempio:

```env
DATABASE_URL=postgresql+psycopg://UTENTE:PASSWORD@localhost:5432/nutrizione_db
```

`app/core/config.py` carica e valida la variabile. `app/core/database.py` crea:

- il motore SQLAlchemy;
- `SessionLocal`, factory delle sessioni;
- `Base`, classe base dei modelli;
- `get_db()`, che garantisce la chiusura della sessione.

## Dipendenze

Le dipendenze specifiche del database sono:

- `SQLAlchemy` per ORM e metadata;
- `psycopg[binary]` come driver PostgreSQL;
- `Alembic` per le migrazioni;
- `python-dotenv` per la configurazione locale.

Con un ambiente Conda attivo, l'installazione avviene con:

```powershell
python -m pip install -r requirements.txt
```

## Gestione delle sessioni

Gli importatori aprono una sessione mediante `SessionLocal`, eseguono tutte le
scritture in una transazione e chiamano:

```python
sessione.commit()
```

solo al termine. In presenza di un'eccezione eseguono:

```python
sessione.rollback()
```

La sessione viene sempre chiusa nel blocco `finally`.

## Scelta architetturale

I dati di utenti e alimenti possono convivere nello stesso database. Questo
consente future chiavi esterne per diari, ricette o piani alimentari. Le tabelle
rimangono separate per dominio e vengono gestite tramite migrazioni versionate.
