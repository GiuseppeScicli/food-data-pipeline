import pytest

from data_classification.regole import (
    Alimento,
    calcola_selezionabile,
    chiave_base,
    classifica,
    trova_varianti_cotte,
)


pytestmark = pytest.mark.unit


def alimento(codice, nome, categoria="Cereali e derivati"):
    return Alimento(codice, nome, categoria)


def per_codice(alimenti):
    return {voce.alimento.codice_alimento: voce for voce in classifica(alimenti)}


@pytest.mark.parametrize(
    ("flag", "atteso"),
    [
        ((False, False, False, False), True),
        ((True, None, None, None), False),
        ((False, None, False, False), None),
        ((False, False, True, False), False),
    ],
)
def test_selezionabile_segue_la_logica_null_di_sql(flag, atteso):
    assert calcola_selezionabile(flag) is atteso


@pytest.mark.parametrize(
    ("cotto", "crudo"),
    [
        ("Riso, brillato, cotto, bollito", "Riso, brillato"),
        ("Zucchine chiare, cotte, al vapore", "Zucchine, chiare"),
        ("Farro perlato, cotto, bollito", "Farro perlato, crudo"),
        ("Salsiccia di suino, fresca, cotta, in padella", "Salsiccia di suino, fresca"),
        pytest.param(
            "Merluzzo o nasello, surgelato, cotto, in forno",
            "Merluzzo o nasello, surgelato",
            marks=pytest.mark.regression,
            id="in-forno",
        ),
    ],
)
def test_chiave_base_ignora_cottura_e_stato_crudo(cotto, crudo):
    assert chiave_base(cotto) == chiave_base(crudo)


def test_variante_cotta_solo_con_controparte_cruda():
    alimenti = [
        alimento("000100", "Riso, brillato"),
        alimento("000105", "Riso, brillato, cotto, bollito"),
        alimento("110195", "Cotechino Modena IGP, cotto"),
        alimento("110400", "Prosciutto cotto"),
    ]

    assert trova_varianti_cotte(alimenti) == {"000105": "000100"}


def test_variante_cotta_esplicita_quando_i_nomi_non_coincidono():
    alimenti = [
        alimento("006500", "Patate, crude", "Verdure e ortaggi"),
        alimento("006505", "Patate, con buccia, cotte, bollite", "Verdure e ortaggi"),
    ]

    voce = per_codice(alimenti)["006505"]

    assert voce.variante_cotta is True
    assert voce.selezionabile is False


def test_variante_cotta_esplicita_ignorata_se_manca_il_crudo():
    voce = per_codice([alimento("006505", "Patate, con buccia, cotte, bollite")])["006505"]

    assert voce.variante_cotta is False


def test_esempi_concordati():
    voci = per_codice([
        alimento("000045", "Couscous, crudo"),
        alimento("000060", "Mais"),
        alimento("000700", "Pizza bianca"),
        alimento("000220", "Farina di frumento, tipo 00"),
        alimento("PC0048", "Lasagna", "Ricette Italiane"),
        alimento("005000", "Aglio", "Verdure e ortaggi"),
        alimento("009210", "Olio di oliva extra vergine", "Oli e grassi"),
        alimento("001020", "Crackers, salati"),
    ])

    assert voci["000045"].selezionabile is True
    assert voci["000060"].selezionabile is True
    assert voci["001020"].selezionabile is True
    assert voci["000700"].piatto_composto is True
    assert voci["PC0048"].piatto_composto is True
    assert voci["000220"].semilavorato is True
    assert voci["005000"].condimento_aromatico is True
    for codice in ("000700", "000220", "PC0048", "005000"):
        assert voci[codice].selezionabile is False


def test_condimento_grasso_non_esclude():
    voce = per_codice([alimento("009210", "Olio di oliva extra vergine", "Oli e grassi")])["009210"]

    assert voce.condimento_grasso is True
    assert voce.selezionabile is True


def test_decisione_aperta_rende_non_selezionabile():
    voce = per_codice([alimento("194000", "Olio di fegato di merluzzo", "Oli e grassi")])["194000"]

    assert voce.semilavorato is None
    assert voce.condimento_grasso is False
    assert voce.selezionabile is None
    assert voce.note
