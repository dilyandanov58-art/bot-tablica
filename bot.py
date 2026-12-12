import time
import os
import csv
import requests
from datetime import datetime

START_EUR = 30.0
PROCENT_OT_VARHA = 99.99
PROFIT = 0.9999
LOSS = 0.9999
SPIRANE_ZAGUBA = -2.0
PECHALBA = 999999
SUMA_SDELKA = 30.0

MONETI_CRYPTO = ["Bitcoin", "Ethereum", "Solana", "Ripple", "Dogecoin"]
MONETI_METALI = ["Gold", "Silver", "Platinum", "Copper"]
MONETI = MONETI_CRYPTO + MONETI_METALI

WORKER = os.getenv("WORKER", "1")

if WORKER == "1":
    JOB = "CRYPTO"
    TABLICA = "tablica_crypto.csv"
    BALANCE = 15.0
    LOCK = "bot1.lock"
    MONETI_MOI = MONETI_CRYPTO
else:
    JOB = "METALI"
    TABLICA = "tablica_metali.csv"
    BALANCE = 15.0
    LOCK = "bot2.lock"
    MONETI_MOI = MONETI_METALI

if os.path.exists(LOCK):
    print(f"[{JOB}] Veche sam vatre! Novia si tragva! Ne se biem!")
    exit()
with open(LOCK, "w") as f:
    f.write("rabota")

BOT_TOKEN = os.getenv("BOT_TOKEN", "")
CHAT_ID = os.getenv("CHAT_ID", "")

def send_telegram(text):
    if not BOT_TOKEN:
        return
    try:
        url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
        requests.post(url, data={"chat_id": CHAT_ID, "text": text}, timeout=20)
    except:
        pass

def check_commands():
    if not BOT_TOKEN:
        return
    try:
        url = f"https://api.telegram.org/bot{BOT_TOKEN}/getUpdates"
        r = requests.get(url, timeout=20).json()
        for u in r.get("result", [])[-3:]:
            msg = u.get("message", {})
            text = msg.get("text", "").strip().lower()
            if text in ["/balance", "/otchet", "/start", "/grafika"]:
                send_telegram(f"CHUH TE, SHEFE! Bot {WORKER} - {JOB} - Balance {BALANCE} EUR")
    except:
        pass

def gledai_cena(job):
    return 100.0

def gledai_vsichki():
    for m in MONETI_MOI:
        c = gledai_cena(m)
        print(f"[OKO] {m} = {c}")

def zapishi(action, cena):
    file_exists = os.path.exists(TABLICA)
    with open(TABLICA, "a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if not file_exists:
            w.writerow(["time", "worker", "job", "action", "cena", "balance"])
        w.writerow([datetime.now().strftime("%Y-%m-%d %H:%M:%S"), WORKER, JOB, action, cena, BALANCE])

def kupi(job, cena):
    print(f"[{job}] KUPIH na {cena} - Bot {WORKER}")
    zapishi("KUPI", cena)

def prodai(job, cena):
    print(f"[{job}] PRODADOH na {cena} - Bot {WORKER}")
    zapishi("PRODAI", cena)

print(f"MOZAK STARTIRA - Bot {WORKER} - Rabota: {JOB} - Tetradka: {TABLICA} - Pari: {BALANCE} EUR")

try:
    varha = 0
    while True:
        cena = gledai_cena(JOB)
        if cena > varha:
            varha = cena
        check_commands()
        gledai_vsichki()
        kupi(JOB, cena)
        if BALANCE <= 5:
            print("Balans premalko - SPIRANE za sigurnost")
            send_telegram("SPIRAM - balans premalko!")
            break
        time.sleep(60)
finally:
    if os.path.exists(LOCK):
        os.remove(LOCK)