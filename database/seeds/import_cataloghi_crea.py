"""Popola i cataloghi nutrizionali e delle tecniche dai dati CREA."""

import argparse
import csv
from dataclasses import dataclass

from sqlalchemy import select

from app.core.database import SessionLocal
from app.models.alimenti import (
    Altro,
    Aminoacido,
    Grasso,
    Macronutriente,
    Minerale,
    Tecnica,
    Vitamina,
    Zucchero,
)
from data_extraction.Crea_data.extraction_phases.import_composizione_alimenti import (
    estrazione_dati_alimento,
)
from data_extraction.Crea_data.utils.utils import normalizza_spazi, salva_json
from data_extraction.project_path import FOODS_FILE, RAW_DATA_DIR


REPORT_FILE = RAW_DATA_DIR / "summary" / "database_cataloghi_import.json"
TECNICA_NON_SPECIFICATA = "Non specificata"
UNITA_NON_SPECIFICATA = "Non specificata"


@dataclass(frozen=True)
class Catalogo:
    modello: type
    attributo_nome: str


CATALOGHI = {
    "corponutriente": Catalogo(Macronutriente, "nome_macronutriente"),
    "corpominerali": Catalogo(Minerale, "nome_minerale"),
    "corpovitamine": Catalogo(Vitamina, "nome_vitamina"),
    "corpoaminoacidi": Catalogo(Aminoacido, "nome_aminoacido"),
    "corpograssi": Catalogo(Grasso, "nome_grasso"),
    "corpozuccheri": Catalogo(Zucchero, "nome_zucchero"),
    "corpoaltri": Catalogo(Altro, "nome_altro"),
}


def _leggi_codici(limite=None):
    codici = []
    with FOODS_FILE.open("r", encoding="utf-8-sig", newline="") as file:
        for riga in csv.DictReader(file):
            codice = normalizza_spazi(riga.get("Codice Alimento", ""))
            if not codice:
                raise ValueError("Codice Alimento assente in foods.csv.")
            codici.append(codice)
            if limite is not None and len(codici) >= limite:
                break
    return codici


def estrai_cataloghi(limite=None):
    """Estrae elementi e tecniche senza modificare il database."""
    elementi = {tipo: {} for tipo in CATALOGHI}
    tecniche = set()
    metodiche_vuote = 0
    unita_vuote = 0
    codici = _leggi_codici(limite)

    for codice in codici:
        composizione = estrazione_dati_alimento(codice)
        for riga in composizione.to_dict(orient="records"):
            tipo = normalizza_spazi(riga["tipo_nutriente"])
            if tipo not in CATALOGHI:
                raise ValueError(
                    f"Classe nutrizionale non supportata per {codice}: {tipo!r}."
                )

            descrizione = normalizza_spazi(riga["descrizione"])
            unita = normalizza_spazi(riga["unita_misura"])
            if not descrizione:
                raise ValueError(
                    f"Descrizione assente per l'alimento {codice}."
                )
            if not unita:
                unita = UNITA_NON_SPECIFICATA
                unita_vuote += 1

            unita_precedente = elementi[tipo].get(descrizione)
            if unita_precedente is not None and unita_precedente != unita:
                raise ValueError(
                    f"Unità discordanti per {descrizione!r}: "
                    f"{unita_precedente!r} e {unita!r}."
                )
            elementi[tipo][descrizione] = unita

            metodica = normalizza_spazi(riga["metodiche"])
            if metodica:
                tecniche.add(metodica)
            else:
                metodiche_vuote += 1

    if metodiche_vuote:
        tecniche.add(TECNICA_NON_SPECIFICATA)

    return {
        "codici": codici,
        "elementi": elementi,
        "tecniche": tecniche,
        "metodiche_vuote": metodiche_vuote,
        "unita_vuote": unita_vuote,
    }


def importa_cataloghi(limite=None, dry_run=False):
    estrazione = estrai_cataloghi(limite)
    riepilogo = {
        "stato": "validato" if dry_run else "importato",
        "dry_run": dry_run,
        "alimenti_analizzati": len(estrazione["codici"]),
        "elementi_univoci": {
            tipo: len(valori)
            for tipo, valori in estrazione["elementi"].items()
        },
        "tecniche_univoche": len(estrazione["tecniche"]),
        "righe_con_metodica_vuota": estrazione["metodiche_vuote"],
        "righe_con_unita_vuota": estrazione["unita_vuote"],
        "record_creati": {tipo: 0 for tipo in CATALOGHI},
        "record_esistenti": {tipo: 0 for tipo in CATALOGHI},
        "tecniche_create": 0,
        "tecniche_esistenti": 0,
    }

    if dry_run:
        salva_json(riepilogo, REPORT_FILE)
        return riepilogo

    sessione = SessionLocal()
    try:
        for tipo, specifica in CATALOGHI.items():
            record_esistenti = {
                getattr(record, specifica.attributo_nome): record
                for record in sessione.scalars(select(specifica.modello))
            }
            for nome, unita in sorted(estrazione["elementi"][tipo].items()):
                record = record_esistenti.get(nome)
                if record is None:
                    sessione.add(
                        specifica.modello(
                            **{
                                specifica.attributo_nome: nome,
                                "unita_di_misura": unita,
                            }
                        )
                    )
                    riepilogo["record_creati"][tipo] += 1
                elif record.unita_di_misura != unita:
                    raise ValueError(
                        f"Unità nel database non coerente per {nome!r}: "
                        f"{record.unita_di_misura!r} invece di {unita!r}."
                    )
                else:
                    riepilogo["record_esistenti"][tipo] += 1

        tecniche_esistenti = {
            tecnica.tipo_tecnica
            for tecnica in sessione.scalars(select(Tecnica))
        }
        for nome_tecnica in sorted(estrazione["tecniche"]):
            if nome_tecnica in tecniche_esistenti:
                riepilogo["tecniche_esistenti"] += 1
            else:
                sessione.add(Tecnica(tipo_tecnica=nome_tecnica))
                riepilogo["tecniche_create"] += 1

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
        description="Importa i cataloghi nutrizionali CREA nel database."
    )
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--limite", type=int)
    argomenti = parser.parse_args()
    if argomenti.limite is not None and argomenti.limite <= 0:
        parser.error("--limite deve essere maggiore di zero")

    riepilogo = importa_cataloghi(
        limite=argomenti.limite,
        dry_run=argomenti.dry_run,
    )
    print(
        f"{riepilogo['stato']}: {riepilogo['alimenti_analizzati']} alimenti, "
        f"{sum(riepilogo['elementi_univoci'].values())} elementi, "
        f"{riepilogo['tecniche_univoche']} tecniche."
    )


if __name__ == "__main__":
    main()
