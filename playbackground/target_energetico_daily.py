"""
contratti in pseudocodice
sesso = maschio oppure femmina, altri valori errore
eta = int con minimo possibile 18 e massimo 80
peso = int 
altezza in cm = int
sforzo_fisico_weekly_prova = sedentario oppure Leggermente attivo oppure Moderatamente attivo oppure Molto attivo oppure Estremamente attivo
obiettivo = dimagrimento oppure mantenimento oppure massa
"""


#algoritmi di calcolo
def calcolo_metabolismo_basale(sesso, eta, peso_kg, altezza_cm) -> int:
    if sesso == "maschio":
        metabolismo_basale = 66.5 + (13.75*peso_kg) + (5*altezza_cm) - (6.75*eta)
    elif sesso == "femmina":
        metabolismo_basale = 655 + (9.56*peso_kg) + (1.85*altezza_cm) - (4.68*eta)

    return int(metabolismo_basale)


moltiplicatori_attivita_fisica = {"Sedentario" : 1.2,
                                    "Leggermente attivo" : 1.375,
                                    "Moderatamente attivo" : 1.55,
                                    "Molto attivo" : 1.725,
                                    "Estremamente attivo" : 1.9
                                }


def calcolo_fabbisogno_kcal_daily(sesso, eta, peso_kg, altezza_cm, sforzo_fisico_weekly) -> int:

    metabolismo_basale = calcolo_metabolismo_basale(sesso, eta, peso_kg, altezza_cm)
    moltiplicatore_att_fis = moltiplicatori_attivita_fisica[sforzo_fisico_weekly]
    fabbisogno_kcal_daily =  int(moltiplicatore_att_fis*metabolismo_basale)

    return fabbisogno_kcal_daily



obiettivo_delta = {"dimagrimento" : -300,
                   "mantenimento" : + 0,
                   "massa" : +300}



def calcolo_target_energetico_daily(sesso, eta, peso_kg, altezza_cm, sforzo_fisico_weekly, obiettivo) -> int:
    fabbisogno_kcal_daily = calcolo_fabbisogno_kcal_daily(sesso, eta, peso_kg, altezza_cm, sforzo_fisico_weekly)
    target_energetico_daily = fabbisogno_kcal_daily + obiettivo_delta[obiettivo]

    return target_energetico_daily


####################


#prova: eseguita solo lanciando il file direttamente, non quando viene importato
if __name__ == "__main__":
    #utente di prova
    utente_metabolimoBasale_prova = {"sesso": "maschio",
                                "eta": 26,
                                "peso_kg": 84,
                                "altezza_cm": 183
                             }

    utente_metabolimoBasale_prova_lista = list(utente_metabolimoBasale_prova.values())
    sesso_prova = utente_metabolimoBasale_prova_lista[0]
    eta_prova = utente_metabolimoBasale_prova_lista[1]
    peso_kg_prova = utente_metabolimoBasale_prova_lista[2]
    altezza_cm_prova = utente_metabolimoBasale_prova_lista[3]


    sforzo_fisico_weekly_prova = "Moderatamente attivo"
    obiettivo_prova = "massa"

    metabolismo_basale_calcolato = calcolo_metabolismo_basale(sesso_prova, eta_prova, peso_kg_prova, altezza_cm_prova)
    fabbisogno_kcal_daily_calcolato = calcolo_fabbisogno_kcal_daily(sesso_prova, eta_prova, peso_kg_prova, altezza_cm_prova, sforzo_fisico_weekly_prova)
    target_energetico_daily_calcolato = calcolo_target_energetico_daily(sesso_prova, eta_prova, peso_kg_prova, altezza_cm_prova, sforzo_fisico_weekly_prova, obiettivo_prova)
    print(metabolismo_basale_calcolato)
    print("##########################################################################################################")
    print(fabbisogno_kcal_daily_calcolato)
    print("##########################################################################################################")
    print(target_energetico_daily_calcolato)

