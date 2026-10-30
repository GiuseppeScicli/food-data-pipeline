"""
contratti in pseudocodice
peso = int 
obiettivo = dimagrimento oppure mantenimento oppure massa
target_energetico = int
"""


#algoritmi di calcolo


protein_gr_kg = {"mantenimento" : 1,  
                 "dimagrimento": 1.6,  
                 "massa" : 2.2                      
                }                     


kcal_macro_gr = {"proteine" : 4,
                 "lipidi" : 9,
                 "carbo" : 4
                }





def calcolo_fabbisogno_proteico_gr_daily(obiettivo, peso_kg) -> int:
    fabbisogno_proteico_gr = int(peso_kg*protein_gr_kg[obiettivo])
    fabbisogno_proteico_kcal = fabbisogno_proteico_gr*kcal_macro_gr["proteine"]
    return fabbisogno_proteico_gr, fabbisogno_proteico_kcal

 

def composizione_fabbisogno_kcal_daily(obiettivo, peso_kg, target_energetico) -> dict[str,list[int,int]]:

    calcolo_fabbisogno_proteico_gr, calcolo_fabbisogno_proteico_kcal = calcolo_fabbisogno_proteico_gr_daily(obiettivo, peso_kg)

    calcolo_fabbisogno_lipidico_kcal = int(target_energetico*0.25)
    calcolo_fabbisogno_lipidico_gr = int(calcolo_fabbisogno_lipidico_kcal/kcal_macro_gr["lipidi"])
    
    calcolo_fabbisogno_carbo_kcal = int(target_energetico - calcolo_fabbisogno_proteico_kcal - calcolo_fabbisogno_lipidico_kcal)
    calcolo_fabbisogno_carbo_gr = int(calcolo_fabbisogno_lipidico_gr/kcal_macro_gr["carbo"])

    target_energetico_somma = calcolo_fabbisogno_proteico_kcal + calcolo_fabbisogno_lipidico_kcal + calcolo_fabbisogno_carbo_kcal

    return {"apporto proteico": [calcolo_fabbisogno_proteico_kcal, calcolo_fabbisogno_proteico_gr],
            "apporto lipidico": [calcolo_fabbisogno_lipidico_kcal, calcolo_fabbisogno_lipidico_gr],
            "apporto glucidico": [calcolo_fabbisogno_carbo_kcal, calcolo_fabbisogno_carbo_gr],
            "target energetico": [target_energetico, target_energetico_somma]
            }



frazione_kcal_pasti = {"colazione": 0.25,
                    "pranzo" : 0.40,
                    "cena" : 0.35
                    }


def calcolo_quote_kcal_pasti(target_energetico):

    colazione = target_energetico*frazione_kcal_pasti["colazione"]
    pranzo = target_energetico*frazione_kcal_pasti["pranzo"]
    cena = target_energetico*frazione_kcal_pasti["cena"]

    totale = int(colazione + pranzo + cena )
    
    quote_kcal_pasti = {"colazione" : int(colazione),
                        "pranzo" : int(pranzo),
                        "cena" : int(cena)
                        }

    if totale == target_energetico:
        return quote_kcal_pasti
    else:
        raise ValueError(f"target energetico {target_energetico} deve coincidere con {totale}")

####################


#prova: eseguita solo lanciando il file direttamente, non quando viene importato
if __name__ == "__main__":
    from target_energetico_daily import calcolo_target_energetico_daily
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

    target_energetico_daily_calcolato = calcolo_target_energetico_daily(sesso_prova, eta_prova, peso_kg_prova, altezza_cm_prova, sforzo_fisico_weekly_prova, obiettivo_prova)
    composizione_fabbisogno_kcal_daily_calcolato = composizione_fabbisogno_kcal_daily(obiettivo_prova, peso_kg_prova, target_energetico_daily_calcolato)
    quote_kcal_pasti_calcolato = calcolo_quote_kcal_pasti(target_energetico_daily_calcolato)
    print(target_energetico_daily_calcolato)
    print("##########################################################################################################")
    print(calcolo_fabbisogno_proteico_gr_daily(obiettivo_prova, peso_kg_prova ))
    print("##########################################################################################################")
    print(composizione_fabbisogno_kcal_daily_calcolato)
    print("##########################################################################################################")
    print(quote_kcal_pasti_calcolato)
