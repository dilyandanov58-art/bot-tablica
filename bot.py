import time
import os
import csv

PROFIT = 0.9999
LOSS = 0.9999

WORKER = os.getenv("WORKER", "1")

if WORKER == "1":
    JOB = "CRYPTO"
    TABLICA = "tablica_crypto.csv"
    BALANCE = 15.0
else:
    JOB = "METALI"
    TABLICA = "tablica_metali.csv"
    BALANCE = 15.0

def gledai_cena(job):
    return 100.0

def kupi(job, cena):
    print(f"[{job}] KUPIH na {cena} - Bot {WORKER}")
    with open(TABLICA, "a", newline="") as f:
        w = csv.writer(f)
        w.writerow(["KUPI", job, cena, time.time()])

def prodai(job, cena):
    print(f"[{job}] PRODADOH na {cena} - Bot {WORKER}")
    with open(TABLICA, "a", newline="") as f:
        w = csv.writer(f)
        w.writerow(["PRODAI", job, cena, time.time()])

print(f"MOZAK STARTIRA - Bot {WORKER} - Rabota: {JOB} - Tetradka: {TABLICA} - Pari: {BALANCE} EUR")

while True:
    cena = gledai_cena(JOB)
    time.sleep(1)