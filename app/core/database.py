from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

from app.core.config import settings


engine = create_engine(settings.database_url)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

Base = declarative_base() #Tutte le classi che ereditano da Base rappresentano tabelle del database


def get_db():
    db = SessionLocal()
    try:
        yield db              #con return la funzione si conclude
    finally:
        db.close()

#prova ad aprire connessione in ogni caso esegui chiusura
