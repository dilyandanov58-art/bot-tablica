
import requests
import csv
import os
from datetime import datetime
START_EUR = 30.0
SUMA_SDELKA = 5.0
CHAKANE = -1.0
SPIRANE_ZAGUBA = -2.0
PECHALBA = 2.5
SMELOST = True
MONETI = ["bitcoin", "ethereum", "solana", "ripple", "dogecoin"]
IMENA = {"bitcoin": "BTC", "ethereum": "ETH", "solana": "SOL", "ripple": "XRP", "dogecoin": "DOGE"}
TABLICA = "tablica.csv"
SMETKA = "smetka.csv"
def vzemi_ceni():
    ids = ",".join(MONETI)
    url = f"https://api.coingecko.com/api/v3/simple/price?ids={ids}&vs_currencies=eur"
    r = requests.get(url, timeout=20)
    d = r.json()
    return {k: float(d[k]["eur"]) for k in MONETI if k in d}
def procheti_posledna_cena():
    if not os.path.exists(TABLICA):
        return {}
    try:
        with open(TABLICA, newline='', encoding='utf-8') as f:
            redove = list(csv.DictReader(f))
            if not redove:
                return {}
            posledna = redove[-1]
            out = {}
            for m in MONETI:
                if m in posledna and posledna[m]:
                    try:
                        out[m] = float(posledna[m])
                    except:
                        pass
            return out
    except:
        return {}
def procheti_smetka():
    if not os.path.exists(SMETKA):
        return {"cash": START_EUR, "moneta": "", "kolichestvo": 0.0, "kupena_na": 0.0}
    try:
        with open(SMETKA, newline='', encoding='utf-8') as f:
            r = list(csv.DictReader(f))
            if not r:
                return {"cash": START_EUR, "moneta": "", "kolichestvo": 0.0, "kupena_na": 0.0}
            s = r[-1]
            return {"cash": float(s["cash"]), "moneta": s["moneta"], "kolichestvo": float(s["kolichestvo"]), "kupena_na": float(s["kupena_na"])}
    except:
        return {"cash": START_EUR, "moneta": "", "kolichestvo": 0.0, "kupena_na": 0.0}
def zapishi_smetka(smetka):
    with open(SMETKA, "w", newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=["cash", "moneta", "kolichestvo", "kupena_na"])
        w.writeheader()
        w.writerow(smetka)
def zapishi_red(ceni, smetka, deistvie):
    obshto = smetka["cash"]
    if smetka["moneta"] and smetka["kolichestvo"] > 0:
        if smetka["moneta"] in ceni:
            obshto += smetka["kolichestvo"] * ceni[smetka["moneta"]]
    red = {"data": datetime.now().strftime("%Y-%m-%d %H:%M")}
    for m in MONETI:
        red[m] = ceni.get(m, "")
    red["cash"] = round(smetka["cash"], 2)
    red["obshto"] = round(obshto, 2)
    red["deistvie"] = deistvie
    fail_li = not os.path.exists(TABLICA)
    with open(TABLICA, "a", newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=list(red.keys()))
        if fail_li:
            w.writeheader()
        w.writerow(red)
    print(f"Obshto: {obshto:.2f} EUR | Cash: {smetka['cash']:.2f} | Deistvie: {deistvie}")
    return obshto
def main():
    ceni = vzemi_ceni()
    if not ceni:
        print("Nqma ceni, spim")
        return
    stari = procheti_posledna_cena()
    smetka = procheti_smetka()
    deistvie = "GLEDA"
    if SMELOST:
        if smetka["moneta"] and smetka["kolichestvo"] > 0:
            m = smetka["moneta"]
            if m in ceni and smetka["kupena_na"] > 0:
                promeni = (ceni[m] - smetka["kupena_na"]) / smetka["kupena_na"] * 100
                if promeni >= PECHALBA:
                    smetka["cash"] += smetka["kolichestvo"] * ceni[m]
                    deistvie = f"PRODADE {IMENA.get(m,m)} +{promeni:.2f}% PECHALBA!"
                    smetka = {"cash": smetka["cash"], "moneta": "", "kolichestvo": 0.0, "kupena_na": 0.0}
                elif promeni <= SPIRANE_ZAGUBA:
                    smetka["cash"] += smetka["kolichestvo"] * ceni[m]
                    deistvie = f"PRODADE {IMENA.get(m,m)} {promeni:.2f}% SPIRANE ZAGUBA"
                    smetka = {"cash": smetka["cash"], "moneta": "", "kolichestvo": 0.0, "kupena_na": 0.0}
                else:
                    deistvie = f"DARJI {IMENA.get(m,m)} {promeni:.2f}%"
        else:
            nai_dobra = None
            nai_pad = 0
            for m, cena in ceni.items():
                if m in stari and stari[m] > 0:
                    pad = (cena - stari[m]) / stari[m] * 100
                    if pad <= CHAKANE and pad < nai_pad:
                        nai_pad = pad
                        nai_dobra = m
            if nai_dobra and smetka["cash"] >= SUMA_SDELKA:
                suma = min(SUMA_SDELKA, smetka["cash"])
                kol = suma / ceni[nai_dobra]
                smetka["cash"] -= suma
                smetka = {"cash": smetka["cash"], "moneta": nai_dobra, "kolichestvo": kol, "kupena_na": ceni[nai_dobra]}
                deistvie = f"KUPI {IMENA.get(nai_dobra,nai_dobra)} za {suma:.2f} EUR ({nai_pad:.2f}%)"
    zapishi_smetka(smetka)
    zapishi_red(ceni, smetka, deistvie)
if __name__ == "__main__":
    main()