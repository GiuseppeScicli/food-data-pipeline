"""Report atomici e controlli comuni agli importatori di corpi e valori."""

import json
import os
import tempfile
import uuid
import warnings
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path


class ErroreScritturaReport(RuntimeError):
    """Distingue un report non salvato dall'esito della transazione."""

    def __init__(self, messaggio, riepilogo):
        super().__init__(messaggio)
        self.riepilogo = riepilogo


def metadati_report(importatore, limite, dry_run):
    return {
        "versione_report": 1,
        "id_esecuzione": str(uuid.uuid4()),
        "importatore": importatore,
        "modalita": "simulazione" if dry_run else "importazione",
        "esecuzione_limitata": limite is not None,
        "inizio_utc": datetime.now(timezone.utc).isoformat(),
        "fine_utc": None,
        "durata_secondi": None,
        "fase": "validazione_sorgente",
        "controlli": {},
    }


def verifica_ripartizione(riepilogo, prefisso):
    """Riconcilia ogni piano prima di qualunque scrittura o commit."""
    differenze = {}
    for tabella, previsti in riepilogo[f"{prefisso}_previsti"].items():
        ripartiti = sum(riepilogo[f"{prefisso}_{voce}"][tabella]
                        for voce in ("da_creare", "da_aggiornare", "invariati"))
        if previsti != ripartiti:
            differenze[tabella] = {"previsti": previsti, "ripartiti": ripartiti}
    riepilogo["controlli"]["ripartizione_piano"] = {
        "esito": "fallito" if differenze else "superato",
        "differenze": differenze,
    }
    if differenze:
        raise ValueError(f"Conteggi del piano {prefisso} non riconciliati: {differenze}.")


def salva_report(riepilogo, percorso, errore_originale=None):
    """Pubblica un JSON completo; un errore del report non cambia l'esito DB."""
    fine = datetime.now(timezone.utc)
    riepilogo["fine_utc"] = fine.isoformat()
    riepilogo["durata_secondi"] = max(0, (fine - datetime.fromisoformat(
        riepilogo["inizio_utc"],
    )).total_seconds())
    riepilogo["numero_avvisi"] = len(riepilogo["avvisi"])
    riepilogo["numero_errori"] = len(riepilogo["errori"])
    riepilogo["avvisi_per_tipo"] = dict(Counter(
        avviso.get("tipo", "non_classificato") for avviso in riepilogo["avvisi"]
    ))
    if riepilogo["commit_eseguito"]:
        riepilogo["esito_transazione"] = "commit"
    elif riepilogo["rollback_eseguito"]:
        riepilogo["esito_transazione"] = (
            "sola_lettura" if riepilogo["dry_run"] and riepilogo["stato"] == "validato"
            else "rollback"
        )
    else:
        riepilogo["esito_transazione"] = "non_avviata"
    percorso = Path(percorso)
    temporaneo = None
    try:
        percorso.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile(
            mode="w", encoding="utf-8", dir=percorso.parent,
            prefix=f".{percorso.name}.", suffix=".tmp", delete=False,
        ) as file:
            temporaneo = Path(file.name)
            json.dump(riepilogo, file, ensure_ascii=False, indent=2, allow_nan=False)
        os.replace(temporaneo, percorso)
    except Exception as errore_report:
        esito = riepilogo["esito_transazione"]
        messaggio = (
            f"Report non salvato in {percorso}. Esito transazione: {esito}. "
            f"Il precedente report, se presente, non è stato sostituito. {errore_report}"
        )
        if errore_originale is None:
            raise ErroreScritturaReport(messaggio, riepilogo) from errore_report
        if hasattr(errore_originale, "add_note"):
            errore_originale.add_note(messaggio)
        else:
            warnings.warn(messaggio, stacklevel=2)
    finally:
        if temporaneo is not None:
            try:
                temporaneo.unlink(missing_ok=True)
            except OSError:
                pass
