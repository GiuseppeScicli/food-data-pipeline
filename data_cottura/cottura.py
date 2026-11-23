"""Individua gli alimenti cotti dell'anagrafica e l'alimento crudo a cui si riferiscono.

Un alimento è cotto (``stato_cottura = True``) quando è la versione cotta di un
alimento presente anche crudo nell'anagrafica; in quel caso
``codice_alimento_crudo`` indica il crudo. Gli alimenti con "cotto" nel nome ma
senza una controparte cruda (es. "Prosciutto cotto") restano ``False``.

Ordine di applicazione:
1. confronto automatico dei nomi senza le indicazioni di cottura o crudo/fresco;
2. ``VARIANTI_COTTE``: collegamenti espliciti, prevalgono sul confronto automatico;
3. ``NON_VARIANTI_COTTE``: abbinamenti automatici errati da scartare.

Le correzioni si fanno in questo file, non nell'Excel generato.
"""

from dataclasses import dataclass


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

# Versioni cotte la cui controparte cruda ha un nome che il confronto
# automatico non riconosce: {codice cotto: codice crudo}.
VARIANTI_COTTE = {
    "004325": "004310",  # Fagiolini, surgelati, cotti -> Fagiolini, freschi
    "006505": "006500",  # Patate, con buccia, cotte, bollite -> Patate, crude
    "006515": "006500",  # Patate, senza buccia, cotte, bollite -> Patate, crude
}

# Codici cotti che il confronto automatico abbina per errore a un crudo:
# {codice cotto: motivo}. Restano con stato_cottura = False.
NON_VARIANTI_COTTE: dict[str, str] = {}


@dataclass(frozen=True)
class Alimento:
    codice_alimento: str
    nome_alimento: str
    categoria: str


@dataclass(frozen=True)
class CotturaAlimento:
    alimento: Alimento
    stato_cottura: bool
    codice_alimento_crudo: str | None = None
    nome_alimento_crudo: str | None = None

    @property
    def nota(self):
        if not self.stato_cottura:
            return None
        return f"Versione cotta di {self.codice_alimento_crudo} ({self.nome_alimento_crudo})."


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


def verifica_correzioni(varianti=None, non_varianti=None):
    """Blocca correzioni manuali contraddittorie."""
    varianti = VARIANTI_COTTE if varianti is None else varianti
    non_varianti = NON_VARIANTI_COTTE if non_varianti is None else non_varianti

    in_entrambi = sorted(set(varianti) & set(non_varianti))
    if in_entrambi:
        raise ValueError(
            f"Codici sia in VARIANTI_COTTE sia in NON_VARIANTI_COTTE: {in_entrambi}"
        )
    auto_riferiti = sorted(cotto for cotto, crudo in varianti.items() if cotto == crudo)
    if auto_riferiti:
        raise ValueError(f"Alimenti collegati a sé stessi in VARIANTI_COTTE: {auto_riferiti}")


def trova_varianti_cotte(alimenti, varianti=None, non_varianti=None):
    """Restituisce {codice cotto: codice crudo} per le versioni cotte con controparte cruda."""
    varianti = VARIANTI_COTTE if varianti is None else varianti
    non_varianti = NON_VARIANTI_COTTE if non_varianti is None else non_varianti
    verifica_correzioni(varianti, non_varianti)

    crudi = {}
    for alimento in alimenti:
        if not ha_cottura(alimento.nome_alimento):
            crudi.setdefault(chiave_base(alimento.nome_alimento), alimento.codice_alimento)

    risultato = {}
    for alimento in alimenti:
        if ha_cottura(alimento.nome_alimento):
            crudo = crudi.get(chiave_base(alimento.nome_alimento))
            if crudo is not None:
                risultato[alimento.codice_alimento] = crudo

    codici = {alimento.codice_alimento for alimento in alimenti}
    for cotto, crudo in varianti.items():
        if cotto in codici and crudo in codici:
            risultato[cotto] = crudo
    for cotto in non_varianti:
        risultato.pop(cotto, None)

    crudi_cotti = sorted(crudo for crudo in risultato.values() if crudo in risultato)
    if crudi_cotti:
        raise ValueError(f"Alimenti crudi di riferimento a loro volta cotti: {crudi_cotti}")
    return risultato


def classifica_cottura(alimenti, varianti=None, non_varianti=None):
    """Restituisce un CotturaAlimento per ogni alimento, nello stesso ordine."""
    alimenti = list(alimenti)
    nomi = {alimento.codice_alimento: alimento.nome_alimento for alimento in alimenti}
    cotti = trova_varianti_cotte(alimenti, varianti, non_varianti)

    risultato = []
    for alimento in alimenti:
        crudo = cotti.get(alimento.codice_alimento)
        if crudo is None:
            risultato.append(CotturaAlimento(alimento, stato_cottura=False))
        else:
            risultato.append(CotturaAlimento(alimento, True, crudo, nomi[crudo]))
    return risultato
