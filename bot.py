import requests
import csv
import os
WORKER = os.getenv("WORKER", "1")
from datetime import datetime

START_EUR = 30.0
PROCENT_OT_VARHA = 98.0

MONETI = ["bitcoin", "ethereum", "solana", "ripple", "dogecoin", "cardano", "polkadot", "avalanche", "chainlink", "polygon", "litecoin", "tron", "near", "aptos", "arbitrum"]
METALI = ["gold", "silver", "copper", "platinum", "palladium"]

IMENA = {"bitcoin": "BTC", "ethereum": "ETH", "solana": "SOL", "ripple": "XRP", "dogecoin": "DOGE", "cardano": "ADA", "polkadot": "DOT", "avalanche": "AVAX", "chainlink": "LINK", "polygon": "MATIC", "litecoin": "LTC", "tron": "TRX", "near": "NEAR", "aptos": "APT", "arbitrum": "ARB", "gold": "GOLD", "silver": "SILVER", "copper": "COPPER", "platinum": "PLATINUM", "palladium": "PALLADIUM"}

TABLICA = "tablica.csv"
SMETKA = "smetka.csv"

def vzemi_ceni():
    ids = ",".join(MONETI)
    url = f"https://api.coingecko.com/api/v3/simple/price?ids={ids}&vs_currencies=eur"
    try:
        r = requests.get(url, timeout=20)
        d = r.json()
        ceni = {}
        for m in MONETI:
            if m in d:
                ceni[m] = float(d[m]["eur"])
        return ceni
    except:
        return {}

def cheti_smetka():
    if os.path.exists(SMETKA):
        try:
            with open(SMETKA, newline='', encoding='utf-8') as f:
                red = list(csv.DictReader(f))
                if red:
                    p = red[-1]
                    return {"cash": float(p.get("cash", START_EUR)), "moneta": p.get("moneta", ""), "kolichestvo": float(p.get("kolichestvo", 0)), "kupena_na": float(p.get("kupena_na", 0)), "varh": float(p.get("varh", 0)) if p.get("varh") else 0, "suma": float(p.get("suma", 0)) if p.get("suma") else 0}
        except:
            pass
    return {"cash": START_EUR, "moneta": "", "kolichestvo": 0, "kupena_na": 0, "varh": 0, "suma": 0}

def zapishi_smetka(s):
    nov = not os.path.exists(SMETKA)
    with open(SMETKA, "a", newline='', encoding='utf-8') as f:
        w = csv.writer(f)
        if nov:
            w.writerow(["cash", "moneta", "kolichestvo", "kupena_na", "varh", "suma"])
        w.writerow([round(s["cash"], 2), s["moneta"], s["kolichestvo"], s["kupena_na"], s["varh"], s["suma"]])

def zapishi_tablica(deistvie, moneta, cena, balans):
    nov = not os.path.exists(TABLICA)
    with open(TABLICA, "a", newline='', encoding='utf-8') as f:
        w = csv.writer(f)
        if nov:
            w.writerow(["data", "deistvie", "moneta", "cena", "balans", "WORKER"])
        w.writerow([datetime.now().isoformat(), deistvie, moneta, cena, round(balans, 2), WORKER])

def main():
    ceni = vzemi_ceni()
    if not ceni:
        print("Nyama ceni")
        return
    s = cheti_smetka()
    print(f"BALANS: {s['cash']:.2f} EUR")

    if s["moneta"] and s["moneta"] in ceni:
        m = s["moneta"]
        cena = ceni[m]
        if cena > s["varh"]:
            s["varh"] = cena
            print(f"NOV VARH {m}: {cena} - NE PRODAVAM!")
            zapishi_smetka(s)
        granica_varh = s["varh"] * 0.9999
        granica_zaguba = s["kupena_na"] * 0.9999
        if cena <= granica_varh or cena <= granica_zaguba:
            prodajba = s["kolichestvo"] * cena
            pechalba = prodajba - s["suma"]
            nov_balans = s["suma"] + pechalba
            print(f"PRODADO {IMENA.get(m,m)} @ {cena} - Pechalba: {pechalba:.2f} - Nov balans: {nov_balans:.2f} EUR!")
            zapishi_tablica(f"PRODADO Pechalba {pechalba:.2f}", m, cena, nov_balans)
            zapishi_smetka({"cash": nov_balans, "moneta": "", "kolichestvo": 0, "kupena_na": 0, "varh": 0, "suma": 0})
            return

    if not s["moneta"]:
        nai_dobra = list(ceni.keys())[0]
        cena = ceni[nai_dobra]
        if s["cash"] >= 30:
            suma = s["cash"]
            kol = suma / cena
            print(f"KUPI {IMENA.get(nai_dobra,nai_dobra)} za {suma:.2f} EUR - CELIYA BALANS + PECHALBATA!")
            zapishi_smetka({"cash": 0, "moneta": nai_dobra, "kolichestvo": kol, "kupena_na": cena, "varh": cena, "suma": suma})
            zapishi_tablica("KUPI", nai_dobra, cena, 0)

if __name__ == "__main__":
    main()