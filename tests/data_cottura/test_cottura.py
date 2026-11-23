import pytest

from data_cottura.cottura import (
    Alimento,
    chiave_base,
    classifica_cottura,
    trova_varianti_cotte,
    verifica_correzioni,
)


pytestmark = pytest.mark.unit


def alimento(codice, nome, categoria="Cereali e derivati"):
    return Alimento(codice, nome, categoria)


def per_codice(alimenti, **correzioni):
    return {voce.alimento.codice_alimento: voce for voce in classifica_cottura(alimenti, **correzioni)}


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


def test_classifica_cottura_valorizza_crudo_solo_per_i_cotti():
    voci = per_codice([
        alimento("000020", "Farro perlato, crudo"),
        alimento("000025", "Farro perlato, cotto, bollito"),
        alimento("110400", "Prosciutto cotto"),
    ])

    assert voci["000025"].stato_cottura is True
    assert voci["000025"].codice_alimento_crudo == "000020"
    assert voci["000025"].nota == "Versione cotta di 000020 (Farro perlato, crudo)."
    for codice in ("000020", "110400"):
        assert voci[codice].stato_cottura is False
        assert voci[codice].codice_alimento_crudo is None
        assert voci[codice].nota is None


def test_classifica_cottura_mantiene_ordine_e_un_risultato_per_alimento():
    alimenti = [
        alimento("000025", "Farro perlato, cotto, bollito"),
        alimento("000020", "Farro perlato, crudo"),
    ]

    voci = classifica_cottura(alimenti)

    assert [voce.alimento for voce in voci] == alimenti


def test_piu_cotti_possono_riferirsi_allo_stesso_crudo():
    voci = per_codice([
        alimento("006500", "Patate, crude", "Verdure e ortaggi"),
        alimento("006505", "Patate, con buccia, cotte, bollite", "Verdure e ortaggi"),
        alimento("006515", "Patate, senza buccia, cotte, bollite", "Verdure e ortaggi"),
    ])

    assert voci["006505"].codice_alimento_crudo == "006500"
    assert voci["006515"].codice_alimento_crudo == "006500"


def test_variante_cotta_esplicita_ignorata_se_manca_il_crudo():
    voce = per_codice([alimento("006505", "Patate, con buccia, cotte, bollite")])["006505"]

    assert voce.stato_cottura is False


def test_variante_esplicita_prevale_sul_confronto_automatico():
    alimenti = [
        alimento("000100", "Riso, brillato"),
        alimento("000110", "Riso, parboiled"),
        alimento("000105", "Riso, brillato, cotto, bollito"),
    ]

    risultato = trova_varianti_cotte(alimenti, varianti={"000105": "000110"}, non_varianti={})

    assert risultato == {"000105": "000110"}


def test_non_variante_scarta_abbinamento_automatico():
    alimenti = [
        alimento("000100", "Riso, brillato"),
        alimento("000105", "Riso, brillato, cotto, bollito"),
    ]

    voci = per_codice(alimenti, varianti={}, non_varianti={"000105": "abbinamento errato"})

    assert voci["000105"].stato_cottura is False
    assert voci["000105"].codice_alimento_crudo is None


def test_correzioni_contraddittorie_bloccate():
    with pytest.raises(ValueError, match="sia in VARIANTI_COTTE sia in NON_VARIANTI_COTTE"):
        verifica_correzioni({"000105": "000100"}, {"000105": "motivo"})


def test_collegamento_a_se_stesso_bloccato():
    with pytest.raises(ValueError, match="collegati a sé stessi"):
        verifica_correzioni({"000105": "000105"}, {})


def test_crudo_di_riferimento_non_puo_essere_cotto():
    alimenti = [
        alimento("000100", "Riso, brillato"),
        alimento("000105", "Riso, brillato, cotto, bollito"),
        alimento("000106", "Riso, brillato, cotto, saltato"),
    ]

    with pytest.raises(ValueError, match="a loro volta cotti"):
        trova_varianti_cotte(alimenti, varianti={"000106": "000105"}, non_varianti={})


def test_correzioni_del_modulo_sono_coerenti():
    verifica_correzioni()
