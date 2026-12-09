import requests
import csv
import time
from datetime import datetime

START_EUR = 30.0
CHAKANE = -1.0
SPIRANE_ZAGUBA = -2.0
PECHALBA = 2.5
MONETI = ["bitcoin", "ethereum", "solana", "ripple", "dogecoin"]
IMENA = {"bitcoin": "BTC", "ethereum": "ETH", "solana": "SOL", "ripple": "XRP", "dogecoin": "DOGE"}

def vzemi_ceni():
    ids = ",".join(MONETI)
    url = f"https://api.coingecko.com/api/v3/simple/price?ids={ids}&vs_currencies=eur"
    r = requests.get(url, timeout=20)
    d = r.json()
    return {k: float(d[k]["eur"]) for k in MONETI if k in d}

def zapishi(red):
    try:
        ima = False
        try:
            with open("targovia.csv", encoding="utf-8") as f:
                ima = True
        except:
            pass
        with open("targovia.csv", "a", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            if not ima:
                w.writerow(["chas", "deystvie", "moneta", "cena_eur", "sravnenie_s_BTC_procent", "balans_eur", "pechalba_procent"])
            w.writerow(red)
    except Exception as e:
        print("Greshka zapis:", e)

def main():
    print("=== BOT START - DEMO 30 EUR ===")
    balans = START_EUR
    tekushta = None
    cena_vlizane = 0
    btc_start = None
    try:
        ceni = vzemi_ceni()
        btc_start = ceni["bitcoin"]
        print("BTC start:", btc_start)
    except Exception as e:
        print("Greshka pri start:", e)
        return

    tekushta = "ethereum"
    cena_vlizane = ceni[tekushta]
    print(f"VLIZAME v {IMENA[tekushta]} na {cena_vlizane} EUR, balans {balans} EUR")
    zapishi([datetime.now().strftime("%Y-%m-%d %H:%M"), "KUPUVA", IMENA[tekushta], cena_vlizane, 0, balans, 0])

    while True:
        try:
            time.sleep(60)
            ceni = vzemi_ceni()
            sega = ceni[tekushta]
            btc_sega = ceni["bitcoin"]
            promqna_moneta = (sega - cena_vlizane) / cena_vlizane * 100
            promqna_btc = (btc_sega - btc_start) / btc_start * 100
            sravnenie = promqna_moneta - promqna_btc
            print(f"{IMENA[tekushta]}: {promqna_moneta:.2f}% | BTC: {promqna_btc:.2f}% | Razlika: {sravnenie:.2f}%")

            deystvie = None
            if promqna_moneta >= PECHALBA:
                deystvie = f"PECHALBA +{promqna_moneta:.2f}% - PRODAVA i otiva v druga"
            elif promqna_moneta <= SPIRANE_ZAGUBA:
                deystvie = f"ZAGUBA {promqna_moneta:.2f}% - SPIRA, PRODAVA i otiva v druga"
            elif promqna_moneta <= CHAKANE and sravnenie < -1:
                deystvie = f"CHAKA -1% i po-slaba ot BTC - PRODAVA i otiva v druga"

            if deystvie:
                balans = balans * (1 + promqna_moneta / 100)
                print(deystvie, f"Nov balans: {balans:.2f} EUR")
                zapishi([datetime.now().strftime("%Y-%m-%d %H:%M"), "PRODAVA", IMENA[tekushta], sega, round(sravnenie, 2), round(balans, 2), round(promqna_moneta, 2)])
                red = ["bitcoin", "ethereum", "solana", "ripple", "dogecoin"]
                idx = red.index(tekushta)
                tekushta = red[(idx + 1) % len(red)]
                cena_vlizane = ceni[tekushta]
                btc_start = btc_sega
                print(f"NOVA MONETA: {IMENA[tekushta]} na {cena_vlizane} EUR")
                zapishi([datetime.now().strftime("%Y-%m-%d %H:%M"), "KUPUVA", IMENA[tekushta], cena_vlizane, 0, round(balans, 2), 0])
                if balans <= 5:
                    print("Balans premalko - SPIRAME za sigurnost")
                    break
            else:
                print("Darzhi... chaka")
        except Exception as e:
            print("Greshka v cikul:", e)
            time.sleep(60)

if __name__ == "__main__":
    main()
