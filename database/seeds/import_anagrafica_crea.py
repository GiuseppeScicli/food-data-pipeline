"""Importa nel database l'anagrafica CREA già validata dalla pipeline."""

import argparse
import csv
import re
from dataclasses import dataclass
from pathlib import Path

from app.core.database import SessionLocal
from app.models.alimenti import Angrafica_alimenti, Corponutriente
from data_extraction.Crea_data.utils.utils import salva_json
from data_extraction.project_path import FOODS_FILE, RAW_DATA_DIR


REPORT_FILE = RAW_DATA_DIR / "summary" / "database_anagrafica_import.json"
COLONNE_OBBLIGATORIE = {
    "nome_alimento",
    "Categoria",
    "Codice Alimento",
    "Nome Scientifico",
    "English Name",
    "Parte Edibile",
    "Porzione",
    "Informazioni",
    "Numero Campioni",
}
PATTERN_PERCENTUALE = re.compile(r"^(\d+(?:[.,]\d+)?)\s*%$")
PATTERN_PORZIONE = re.compile(r"^(\d+(?:[.,]\d+)?)\s*([^\d\s]+)$")


@dataclass(frozen=True)
class AlimentoImport:
    codice_alimento: str
    nome_alimento: str
    categoria: str
    nome_scientifico: str | None
    nome_inglese: str | None
    informazioni: str | None
    parte_edibile: float | None
    numero_campioni: int | None
    quantita_porzione: float | None
    unita_porzione: str | None


def _testo_o_none(valore):
    testo = " ".join(str(valore or "").split())
    return testo or None


def _percentuale_o_none(valore, numero_riga):
    testo = _testo_o_none(valore)
    if testo is None:
        return None

    corrispondenza = PATTERN_PERCENTUALE.fullmatch(testo)
    if corrispondenza is None:
        raise ValueError(
            f"Riga {numero_riga}: Parte Edibile non valida: {testo!r}."
        )
    return float(corrispondenza.group(1).replace(",", "."))


def _porzione_o_none(valore, numero_riga):
    testo = _testo_o_none(valore)
    if testo is None:
        return None, None

    corrispondenza = PATTERN_PORZIONE.fullmatch(testo)
    if corrispondenza is None:
        raise ValueError(f"Riga {numero_riga}: Porzione non valida: {testo!r}.")

    quantita, unita = corrispondenza.groups()
    return float(quantita.replace(",", ".")), unita


def _numero_campioni_o_none(valore, codice_alimento, avvisi):
    testo = _testo_o_none(valore)
    if testo is None:
        return None
    if testo.isdigit():
        return int(testo)

    avvisi.append(
        {
            "codice_alimento": codice_alimento,
            "campo": "Numero Campioni",
            "valore_sorgente": testo,
            "messaggio": (
                "Valore descrittivo non convertibile con certezza in un singolo "
                "intero; salvato come NULL."
            ),
        }
    )
    return None


def leggi_anagrafica(percorso=FOODS_FILE, limite=None):
    """Legge e valida il CSV, senza aprire connessioni al database."""
    percorso = Path(percorso)
    alimenti = []
    avvisi = []
    codici_visti = set()

    with percorso.open("r", encoding="utf-8-sig", newline="") as file:
        lettore = csv.DictReader(file)
        colonne_mancanti = COLONNE_OBBLIGATORIE - set(lettore.fieldnames or [])
        if colonne_mancanti:
            raise ValueError(
                "Colonne obbligatorie mancanti: "
                + ", ".join(sorted(colonne_mancanti))
            )

        for numero_riga, riga in enumerate(lettore, start=2):
            if limite is not None and len(alimenti) >= limite:
                break

            codice = _testo_o_none(riga["Codice Alimento"])
            nome = _testo_o_none(riga["nome_alimento"])
            categoria = _testo_o_none(riga["Categoria"])

            if codice is None or len(codice) != 6:
                raise ValueError(
                    f"Riga {numero_riga}: Codice Alimento deve avere 6 caratteri."
                )
            if codice in codici_visti:
                raise ValueError(
                    f"Riga {numero_riga}: Codice Alimento duplicato: {codice}."
                )
            if nome is None:
                raise ValueError(f"Riga {numero_riga}: nome_alimento obbligatorio.")
            if categoria is None:
                raise ValueError(f"Riga {numero_riga}: Categoria obbligatoria.")

            quantita_porzione, unita_porzione = _porzione_o_none(
                riga["Porzione"], numero_riga
            )
            numero_campioni = _numero_campioni_o_none(
                riga["Numero Campioni"], codice, avvisi
            )

            alimenti.append(
                AlimentoImport(
                    codice_alimento=codice,
                    nome_alimento=nome,
                    categoria=categoria,
                    nome_scientifico=_testo_o_none(riga["Nome Scientifico"]),
                    nome_inglese=_testo_o_none(riga["English Name"]),
                    informazioni=_testo_o_none(riga["Informazioni"]),
                    parte_edibile=_percentuale_o_none(
                        riga["Parte Edibile"], numero_riga
                    ),
                    numero_campioni=numero_campioni,
                    quantita_porzione=quantita_porzione,
                    unita_porzione=unita_porzione,
                )
            )
            codici_visti.add(codice)

    if not alimenti:
        raise ValueError(f"Nessun alimento disponibile in {percorso}.")

    return alimenti, avvisi


def importa_anagrafica(percorso=FOODS_FILE, limite=None, dry_run=False):
    """Inserisce o aggiorna alimenti e Corponutriente in una transazione."""
    alimenti, avvisi = leggi_anagrafica(percorso, limite)
    riepilogo = {
        "stato": "validato" if dry_run else "importato",
        "dry_run": dry_run,
        "percorso_sorgente": str(Path(percorso).resolve()),
        "alimenti_validati": len(alimenti),
        "alimenti_creati": 0,
        "alimenti_aggiornati": 0,
        "corpi_nutriente_creati": 0,
        "avvisi": avvisi,
    }

    if dry_run:
        salva_json(riepilogo, REPORT_FILE)
        return riepilogo

    sessione = SessionLocal()
    try:
        for dati in alimenti:
            alimento = sessione.get(Angrafica_alimenti, dati.codice_alimento)
            if alimento is None:
                alimento = Angrafica_alimenti(codice_alimento=dati.codice_alimento)
                sessione.add(alimento)
                riepilogo["alimenti_creati"] += 1
            else:
                riepilogo["alimenti_aggiornati"] += 1

            alimento.nome_alimento = dati.nome_alimento
            alimento.nome_scientifico = dati.nome_scientifico
            alimento.nome_inglese = dati.nome_inglese
            alimento.Informazioni = dati.informazioni
            alimento.categoria = dati.categoria
            alimento.parte_edibile = dati.parte_edibile
            alimento.numero_campioni = dati.numero_campioni

            if alimento.corponutriente is None:
                alimento.corponutriente = Corponutriente()
                riepilogo["corpi_nutriente_creati"] += 1

            alimento.corponutriente.quantita_riferimento = 100.0
            alimento.corponutriente.unita_riferimento = "g"
            alimento.corponutriente.quantita_porzione_standard = (
                dati.quantita_porzione
            )
            alimento.corponutriente.unita_porzione_standard = dati.unita_porzione

        sessione.commit()
    except Exception:
        sessione.rollback()
        raise
    finally:
        sessione.close()

    salva_json(riepilogo, REPORT_FILE)
    return riepilogo


def main():
    parser = argparse.ArgumentParser(
        description="Importa l'anagrafica CREA nel database."
    )
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--limite", type=int)
    parser.add_argument("--file", type=Path, default=FOODS_FILE)
    argomenti = parser.parse_args()

    if argomenti.limite is not None and argomenti.limite <= 0:
        parser.error("--limite deve essere maggiore di zero")

    riepilogo = importa_anagrafica(
        percorso=argomenti.file,
        limite=argomenti.limite,
        dry_run=argomenti.dry_run,
    )
    print(
        f"{riepilogo['stato']}: {riepilogo['alimenti_validati']} alimenti, "
        f"{len(riepilogo['avvisi'])} avvisi."
    )


if __name__ == "__main__":
    main()
