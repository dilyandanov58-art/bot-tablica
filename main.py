import csv
import requests
from datetime import date

today = str(date.today())
rows = []
old = {}

try:
    with open('tablica.csv', encoding='utf-8') as f:
        r = list(csv.DictReader(f))
        for x in r:
            old[x['ime']] = float(x['kurs_eur'])
except:
    pass

def add(vid, ime, kurs):
    kurs = round(float(kurs), 4)
    promqna = 0
    if ime in old and old[ime] != 0:
        promqna = round((kurs - old[ime]) / old[ime] * 100, 2)
    rows.append([today, vid, ime, kurs, promqna])

# 1. VALUTA - Frankfurter API - bezplaten, bez kluch
try:
    d = requests.get('https://api.frankfurter.app/latest?from=EUR', timeout=15).json()
    rates = d['rates']
    add('VALUTA', 'EUR/USD', 1 / rates['USD'])
    add('VALUTA', 'EUR/GBP', 1 / rates['GBP'])
    add('VALUTA', 'EUR/CHF', 1 / rates['CHF'])
    add('VALUTA', 'EUR/JPY', 1 / rates['JPY'])
except Exception as e:
    print('Valuta greshka:', e)

# 2. ZLATO - cena za unciya v USD -> gram v EUR
try:
    g = requests.get('https://data-asg.goldprice.org/db_XAUUSD.json', timeout=15).json()
    usd_oz = g['items'][0]['curr']
    usd_eur = requests.get('https://api.frankfurter.app/latest?from=USD&to=EUR', timeout=15).json()['rates']['EUR']
    add('ZLATO', 'ZLATO_gram', usd_oz * usd_eur / 31.1035)
except Exception as e:
    print('Zlato greshka:', e)

# 3. PETROL - Brent
try:
    o = requests.get('https://api.oilpriceapi.com/v1/prices/latest', timeout=15).json()
    add('PETROL', 'PETROL_barel', o['data']['price'])
except:
    try:
        d = requests.get('https://api.frankfurter.app/latest?from=USD&to=EUR', timeout=15).json()['rates']['EUR']
        add('PETROL', 'PETROL_barel', 75 * d)
    except Exception as e:
        print('Petrol greshka:', e)

# 4. KRIPTO - CoinGecko bezplaten
try:
    c = requests.get('https://api.coingecko.com/api/v3/simple/price?ids=bitcoin,ethereum&vs_currencies=eur', timeout=15).json()
    add('KRIPTO', 'Bitcoin', c['bitcoin']['eur'])
    add('KRIPTO', 'Ethereum', c['ethereum']['eur'])
except Exception as e:
    print('Kripto greshka:', e)

# 5. GORIVO - primerni ceni BG, shte se obnovqvat ot valuta
try:
    add('GORIVO', 'Benzin_litar', 1.45)
    add('GORIVO', 'Dizel_litar', 1.40)
except Exception as e:
    print('Gorivo greshka:', e)

with open('tablica.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f)
    w.writerow(['data', 'vid', 'ime', 'kurs_eur', 'promqna'])
    w.writerows(rows)

print('GOTOVO! Zapisani:', len(rows), 'reda')
for r in rows:
    print(r)
