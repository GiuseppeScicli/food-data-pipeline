"""Standardizzazione dei macronutrienti e lettura delle categorie (SQLite in memoria per la lettura)."""

import numpy as np
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from app.core.database import Base
from app.models.alimenti import (
    Angrafica_alimenti,
    Corponutriente,
    CotturaAlimento,
    Macronutriente,
    Tecnica,
    Valore_macronutriente,
)
from analisi.macro.clustering.gerarchico.caricamento import MACRONUTRIENTI, DatiNonCoerentiError
from analisi.macro.standardizzato.caricamento import (
    carica_macro_standardizzati,
    etichetta_z,
    standardizza_dati,
)


@pytest.mark.unit
def test_valori_standardizzati_con_n_meno_1(dati):
    z = dati.standardizzati
    assert z.shape == (30, 3)
    assert np.allclose(z.mean(axis=0), 0.0)
    assert np.allclose(z.std(axis=0, ddof=1), 1.0)
    grammi = dati.valori_originali
    assert np.allclose(dati.medie, grammi.mean(axis=0))
    assert np.allclose(dati.deviazioni_standard, grammi.std(axis=0, ddof=1))


@pytest.mark.unit
def test_come_dati_z_ha_solo_le_colonne_standardizzate(dati):
    dati_z = dati.come_dati_z()
    assert list(dati_z.valori.columns) == [
        "codice_alimento", "nome_alimento", "Proteine (z)", "Lipidi (z)", "Carboidrati disponibili (z)",
    ]
    assert np.allclose(dati_z.valori[dati.variabili_z].to_numpy(), dati.standardizzati)
    assert dati_z.esclusi_per_categoria == {"Bevande alcoliche": 1}
    assert dati_z.codici_esclusi == ["999999"]


@pytest.mark.unit
def test_tabella_valori_con_categoria_grammi_e_z(dati):
    tabella = dati.tabella_valori()
    assert list(tabella.columns) == [
        "codice_alimento", "nome_alimento", "categoria", *MACRONUTRIENTI,
        *[f"z {n}" for n in MACRONUTRIENTI],
    ]
    assert set(tabella["categoria"]) == {"Legumi", "Cereali e derivati"}


@pytest.mark.unit
def test_etichetta_z():
    assert etichetta_z("Proteine (g)") == "Proteine (z)"
    assert etichetta_z("Altro") == "Altro (z)"


@pytest.mark.unit
def test_alimento_senza_categoria_blocca(dati):
    categorie = dict(zip(dati.codici, dati.categorie))
    del categorie[dati.codici[0]]
    with pytest.raises(DatiNonCoerentiError, match="senza categoria"):
        standardizza_dati(dati.originali, categorie)


def _alimento(sessione, codice, nome, valori, *, categoria, cotto=False, crudo=None):
    sessione.add(Angrafica_alimenti(codice_alimento=codice, nome_alimento=nome, categoria=categoria))
    corpo = Corponutriente(codice_alimento=codice)
    sessione.add(corpo)
    sessione.flush()
    sessione.add(CotturaAlimento(codice_alimento=codice, stato_cottura=cotto, codice_alimento_crudo=crudo))
    for id_nutriente, valore in enumerate(valori, start=1):
        sessione.add(Valore_macronutriente(
            id_corponutriente=corpo.id, id_macronutriente=id_nutriente, id_tecnica=1,
            valore=valore, valore_testuale=None,
        ))


@pytest.fixture
def motore():
    motore = create_engine("sqlite+pysqlite:///:memory:")
    Base.metadata.create_all(motore)
    with Session(motore) as sessione:
        sessione.add(Tecnica(id=1, tipo_tecnica="Analitica"))
        sessione.add_all(
            Macronutriente(id=i, nome_macronutriente=n, unita_di_misura="g")
            for i, n in enumerate(MACRONUTRIENTI, start=1)
        )
        sessione.flush()
        _alimento(sessione, "000001", "Riso", [7.0, 0.5, 80.0], categoria="Cereali e derivati")
        _alimento(sessione, "000002", "Lenticchie", [23.0, 1.0, 50.0], categoria="Legumi")
        _alimento(sessione, "000003", "Olio", [0.0, 99.9, 0.0], categoria="Oli e grassi")
        _alimento(sessione, "000004", "Riso cotto", [2.0, 0.2, 25.0], categoria="Cereali e derivati",
                 cotto=True, crudo="000001")
        _alimento(sessione, "000005", "Vino", [0.2, 0.0, 1.0], categoria="Bevande alcoliche")
        sessione.commit()
    yield motore
    motore.dispose()


@pytest.mark.integration
def test_carica_alimenti_del_clustering_con_categoria(motore):
    dati = carica_macro_standardizzati(motore)
    assert dati.codici == ["000001", "000002", "000003"]
    assert dati.categorie == ["Cereali e derivati", "Legumi", "Oli e grassi"]
    assert dati.originali.esclusi_per_categoria == {"Bevande alcoliche": 1}
    assert dati.originali.numero_alimenti_cotti == 1
    assert np.allclose(dati.standardizzati.std(axis=0, ddof=1), 1.0)
