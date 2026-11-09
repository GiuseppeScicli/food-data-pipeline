"""Regole che classificano gli alimenti dell'anagrafica per il piano alimentare.

Flag di esclusione (True = l'alimento non è selezionabile):
    piatto_composto, semilavorato, variante_cotta, condimento_aromatico
Flag di ruolo (non esclude, dice come il piano usa l'alimento):
    condimento_grasso

Ogni flag vale True, False oppure None ("da decidere"). ``selezionabile``
segue la logica a tre valori di PostgreSQL: False se almeno un flag di
esclusione è True, None se nessuno è True ma almeno uno è None, altrimenti True.

Ordine di applicazione: regole per categoria e prefisso del nome, elenchi
espliciti per codice, infine ``DECISIONI`` (che prevale su tutto).
"""

from dataclasses import dataclass, field


FLAG_ESCLUSIONE = (
    "piatto_composto",
    "semilavorato",
    "variante_cotta",
    "condimento_aromatico",
)
FLAG_RUOLO = ("condimento_grasso",)
FLAG = FLAG_ESCLUSIONE + FLAG_RUOLO

CATEGORIE_PIATTI_COMPOSTI = {
    "Ricette Italiane",
    "Alimenti Etnici",
    "Fast-food a base di carne",
}
PREFISSI_SEMILAVORATI = ("Farina ",)
PREFISSI_CONDIMENTI_GRASSI = ("Olio di ", "Oli vegetali", "Margarina")

# Parti del nome (separate da virgola) che indicano una cottura.
MARCATORI_COTTURA = (
    "cott", "bollit", "arrost", "fritt", "grigliat", "al forno", "in forno", "in padella",
    "al microonde", "al vapore", "allo spiedo", "in camicia", "alla coque",
    "a frittata",
)
# Parti del nome ignorate quando si cerca la controparte cruda.
MARCATORI_CRUDO = {
    "crudo", "cruda", "crudi", "crude", "fresco", "fresca", "freschi", "fresche",
}

PIATTI_COMPOSTI = {
    "000700",  # Pizza bianca
    "000710",  # Pizza con pomodoro
    "000720",  # Pizza con pomodoro e mozzarella
    "000875",  # Ravioli, crudi, freschi
    "000876",  # Ravioli, cotti
    "000880",  # Tortellini, freschi
    "000885",  # Tortellini, freschi, cotti
    "000890",  # Tortellini, secchi
    "007053",  # Fichi, seccati al forno e mandorlati
    "114010",  # Patè di coniglio
    "114020",  # Patè di fegato
    "114030",  # Patè di pollo
    "114040",  # Patè di prosciutto
    "121490",  # Merluzzo o nasello, bastoncini di pesce, surgelati
    "202030",  # Lenti colorate ripiene di cioccolato
    "206050",  # Gelato, fior di latte, ricoperto di sorbetto alla fragola
    "206080",  # Gelato, panna ricoperta di cioccolato fondente
    "206260",  # Gelato, biscotto con crema, zabaione e cioccolato
    "206270",  # Gelato, cono con panna e cioccolato
    "206280",  # Gelato, cono con panna, scaglie di cioccolato e noccioline
    "207020",  # Cannoli alla crema, industriale
    "208500",  # Crostata, con crema al cacao, industriale
    "208510",  # Crostata, con marmellata, industriale
    "208520",  # Crostata, con marmellata di albicocche, industriale
    "210030",  # Merendine, con marmellata, industriale
    "210040",  # Merendine, farcite con cacao, industriale
    "214000",  # Barretta al cocco ricoperta di cioccolato, industriale
    "214500",  # Wafer ricoperto di cioccolato
    "502260",  # Ketchup, salsa
    "502760",  # Maionese, industriale
    "900010",  # Minestre in scatola, crema di asparagi
    "900110",  # Minestre in scatola, crema di cipolle
    "900210",  # Minestre in scatola, crema di funghi
    "900310",  # Minestre in scatola, crema di pollo
    "900410",  # Minestre in scatola, crema di pomodori
    "905010",  # Minestrone, cotto
    "905100",  # Minestrone liofilizzato
}

SEMILAVORATI = {
    "000030",  # Frumento duro
    "000040",  # Frumento tenero
    "000150",  # Crusca di frumento
    "000300",  # Mais, amido
    "000310",  # Semola
    "000330",  # Germe di frumento
    "000570",  # Pangrattato
    "006660",  # Pomodori, conserva
    "006670",  # Pomodori, passata
    "006680",  # Pomodori, pelati in scatola
    "007060",  # Fichi, canditi
    "007270",  # Pere, candite
    "007530",  # Cocco, essiccato
    "007720",  # Ciliege, candite
    "120030",  # Acciuga o alice, sotto sale
    "120330",  # Aringa, sotto sale
    "121320",  # Melù o pesce molo, stoccafisso, secco
    "121440",  # Merluzzo o nasello, baccalà, secco
    "135510",  # Latte di vacca, condensato, zuccherato
    "135520",  # Latte di vacca, evaporato, non zuccherato
    "135610",  # Latte di vacca, in polvere, intero
    "135620",  # Latte di vacca, in polvere, parzialmente scremato
    "135630",  # Latte di vacca, in polvere, scremato
    "140300",  # Panna da montare, 35% di lipidi
    "181600",  # Uova di gallina, intero, in polvere
    "183010",  # Uova di gallina, tuorlo
    "183800",  # Uova di gallina, tuorlo, congelato
    "183900",  # Uova di gallina, tuorlo, in polvere
    "201500",  # Zucchero, saccarosio
    "204010",  # Canditi
    "217000",  # Pasta di mandorle
    "503010",  # Dadi da brodo
    "503100",  # Lievito di birra, compresso
    "504100",  # Fecola di patate
    "508010",  # Cacao amaro, in polvere
    "508100",  # Tè, foglie
    "508200",  # Caffe' tostato
}

CONDIMENTI_AROMATICI = {
    "005000",  # Aglio
    "005001",  # Aglio Rosso di Castelliri
    "005002",  # Aglio Rosso di Procerno
    "005003",  # Aglio Rosso di Sulmona
    "005004",  # Aglio Bianco Piacentino
    "006200",  # Tartufo, nero
    "006800",  # Basilico, fresco
    "006810",  # Menta, fresca
    "006820",  # Pepe nero
    "006830",  # Peperoncini piccanti, freschi
    "006840",  # Prezzemolo, fresco
    "006850",  # Rosmarino, fresco
    "006860",  # Salvia, fresco
    "008030",  # Limoni, freschi
    "008040",  # Limoni, succo
    "509020",  # Soia, salsa
}

CONDIMENTI_GRASSI = {
    "140100",  # Crema di latte, 12% di lipidi
    "140400",  # Panna da cucina, sterilizzata, 23% di lipidi
    "190010",  # Burro
    "191010",  # Lardo
    "192010",  # Sego di bue
    "193010",  # Strutto o sugna
}

# Versioni cotte la cui controparte cruda ha un nome che il confronto
# automatico non riconosce.
VARIANTI_COTTE = {
    "004325": "004310",  # Fagiolini, surgelati, cotti -> Fagiolini, freschi
    "006505": "006500",  # Patate, con buccia, cotte, bollite -> Patate, crude
    "006515": "006500",  # Patate, senza buccia, cotte, bollite -> Patate, crude
}

# Decisioni puntuali: valori dei flag (None = da decidere) e nota.
DECISIONI = {
    "000030": ({}, "Chicchi di grano: usati soprattutto per farine. Mettere 0 se consumati come cereale in chicchi."),
    "000040": ({}, "Chicchi di grano: usati soprattutto per farine. Mettere 0 se consumati come cereale in chicchi."),
    "000060": ({}, "Mais in granella: selezionabile come concordato."),
    "004910": ({"semilavorato": None}, "Proteine in polvere: integratore o alimento?"),
    "006990": ({"piatto_composto": None}, "Miscela di verdure crude: composto o verdura?"),
    "008510": ({"semilavorato": None}, "Le carrube si consumano raramente tal quali, soprattutto come farina."),
    "009010": ({"condimento_grasso": None}, "Spalmabile: alimento o condimento grasso?"),
    "120590": ({"condimento_aromatico": None}, "Usata in piccole quantità per insaporire."),
    "123390": ({"condimento_aromatico": None}, "Usato in piccole quantità per insaporire."),
    "194000": ({"semilavorato": None, "condimento_grasso": False}, "Integratore, non un condimento."),
    "204500": ({}, "Selezionabile: valutare un ruolo da condimento (es. su fette biscottate)."),
    "210010": ({}, "Selezionabile: valutare un ruolo da condimento (es. su fette biscottate)."),
    "507100": ({"semilavorato": None}, "Integratore, non un alimento."),
}
NOTE_CATEGORIA = {
    "Bevande alcoliche": "Selezionabile con i flag attuali: manca un flag 'non_raccomandato'.",
}
SEPARATORE_NOTE = " | "


@dataclass(frozen=True)
class Alimento:
    codice_alimento: str
    nome_alimento: str
    categoria: str


@dataclass
class Classificazione:
    alimento: Alimento
    piatto_composto: bool | None = False
    semilavorato: bool | None = False
    variante_cotta: bool | None = False
    condimento_aromatico: bool | None = False
    condimento_grasso: bool | None = False
    note: list[str] = field(default_factory=list)

    @property
    def selezionabile(self):
        return calcola_selezionabile(getattr(self, flag) for flag in FLAG_ESCLUSIONE)


def calcola_selezionabile(flag_esclusione):
    """Stessa logica di ``NOT (a OR b OR ...)`` in SQL con valori NULL."""
    valori = list(flag_esclusione)
    if any(valore is True for valore in valori):
        return False
    if any(valore is None for valore in valori):
        return None
    return True


def parti_nome(nome):
    return [parte.strip().lower() for parte in nome.split(",") if parte.strip()]


def e_parte_cottura(parte):
    return parte.startswith(MARCATORI_COTTURA)


def ha_cottura(nome):
    return any(e_parte_cottura(parte) for parte in parti_nome(nome))


def chiave_base(nome):
    """Nome senza indicazioni di cottura o di stato crudo/fresco.

    Le parti sono unite da spazi, così "Zucchine chiare, cotte" e
    "Zucchine, chiare" producono la stessa chiave.
    """
    parti = [
        parte for parte in parti_nome(nome)
        if not e_parte_cottura(parte) and parte not in MARCATORI_CRUDO
    ]
    return " ".join(parti)


def trova_varianti_cotte(alimenti):
    """Restituisce {codice cotto: codice crudo} per le versioni cotte con controparte cruda."""
    crudi = {}
    for alimento in alimenti:
        if not ha_cottura(alimento.nome_alimento):
            crudi.setdefault(chiave_base(alimento.nome_alimento), alimento.codice_alimento)

    varianti = {}
    for alimento in alimenti:
        if ha_cottura(alimento.nome_alimento):
            crudo = crudi.get(chiave_base(alimento.nome_alimento))
            if crudo is not None:
                varianti[alimento.codice_alimento] = crudo

    codici = {alimento.codice_alimento for alimento in alimenti}
    for cotto, crudo in VARIANTI_COTTE.items():
        if cotto in codici and crudo in codici:
            varianti[cotto] = crudo
    return varianti


def classifica(alimenti):
    """Classifica tutti gli alimenti e restituisce una Classificazione per ciascuno."""
    alimenti = list(alimenti)
    nomi = {alimento.codice_alimento: alimento.nome_alimento for alimento in alimenti}
    varianti_cotte = trova_varianti_cotte(alimenti)
    return [_classifica_alimento(alimento, varianti_cotte, nomi) for alimento in alimenti]


def _classifica_alimento(alimento, varianti_cotte, nomi):
    codice = alimento.codice_alimento
    nome = alimento.nome_alimento
    risultato = Classificazione(alimento)

    if alimento.categoria in CATEGORIE_PIATTI_COMPOSTI or codice in PIATTI_COMPOSTI:
        risultato.piatto_composto = True
    if nome.startswith(PREFISSI_SEMILAVORATI) or codice in SEMILAVORATI:
        risultato.semilavorato = True
    if codice in CONDIMENTI_AROMATICI:
        risultato.condimento_aromatico = True
    if nome.startswith(PREFISSI_CONDIMENTI_GRASSI) or codice in CONDIMENTI_GRASSI:
        risultato.condimento_grasso = True
    if codice in varianti_cotte:
        crudo = varianti_cotte[codice]
        risultato.variante_cotta = True
        risultato.note.append(f"Versione cotta di {crudo} ({nomi[crudo]}).")

    if alimento.categoria in NOTE_CATEGORIA:
        risultato.note.append(NOTE_CATEGORIA[alimento.categoria])
    if codice in DECISIONI:
        valori, nota = DECISIONI[codice]
        for flag, valore in valori.items():
            setattr(risultato, flag, valore)
        risultato.note.append(nota)
    return risultato
