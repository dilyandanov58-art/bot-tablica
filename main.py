
import os
import csv
import requests
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from datetime import datetime

TELEGRAM_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN", "")
TELEGRAM_CHAT_ID = os.environ.get("TELEGRAM_CHAT_ID", "")
CSV_FILE = "tablica.csv"
START_EURO = 30.0

COINS = {
    "bitcoin": "Bitcoin",
    "ethereum": "Ethereum",
    "solana": "Solana",
    "ripple": "XRP",
    "dogecoin": "DOGE",
    "shiba-inu": "SHIB",
    "pepe": "PEPE",
    "cardano": "ADA",
}

def send_telegram(text, photo=None):
    if not TELEGRAM_TOKEN or not TELEGRAM_CHAT_ID:
        print("No Telegram config")
        return
    url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
    try:
        requests.post(url, json={"chat_id": TELEGRAM_CHAT_ID, "text": text}, timeout=15)
    except Exception as e:
        print("Telegram greshka:", e)
    if photo:
        try:
            url2 = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendPhoto"
            with open(photo, "rb") as f:
                requests.post(url2, data={"chat_id": TELEGRAM_CHAT_ID, "caption": "Dnevna grafika"}, files={"photo": f}, timeout=20)
        except Exception as e:
            print("Photo greshka:", e)

def get_prices():
    ids = ",".join(COINS.keys())
    url = f"https://api.coingecko.com/api/v3/simple/price?ids={ids}&vs_currencies=eur&include_24hr_change=true"
    r = requests.get(url, timeout=20)
    return r.json()

def save_row(name, price, change):
    exists = os.path.exists(CSV_FILE)
    with open(CSV_FILE, "a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if not exists:
            w.writerow(["data", "valuta", "cena_eur", "promqna_24h"])
        w.writerow([datetime.now().strftime("%Y-%m-%d %H:%M"), name, price, round(change, 2)])

def make_chart(data):
    names = list(data.keys())
    changes = [data[k]["change"] for k in names]
    plt.figure(figsize=(10, 5))
    colors = ["green" if x >= 0 else "red" for x in changes]
    plt.bar(names, changes, color=colors)
    plt.axhline(0, color="black", linewidth=1)
    plt.title("Promqna 24h % - vs vcherashen den")
    plt.ylabel("%")
    plt.xticks(rotation=30)
    plt.tight_layout()
    plt.savefig("grafika.png")
    plt.close()
    return "grafika.png"

def main():
    try:
        data_raw = get_prices()
    except Exception as e:
        print("CoinGecko greshka:", e)
        return

    data = {}
    for coin_id, label in COINS.items():
        if coin_id not in data_raw:
            continue
        price = data_raw[coin_id].get("eur", 0)
        change = data_raw[coin_id].get("eur_24h_change", 0) or 0
        data[label] = {"price": price, "change": change}
        save_row(label, price, change)

    if "Bitcoin" not in data:
        print("Nyama Bitcoin danni")
        return

    btc_change = data["Bitcoin"]["change"]
    print(f"BTC 24h: {btc_change:.2f}%")

    signals = []
    best = None
    best_score = -999

    for label, v in data.items():
        score = v["change"] - btc_change
        if score > best_score:
            best_score = score
            best = label
        if abs(score) >= 0.3:
            signals.append((label, v["change"], score))

    now = datetime.now().strftime("%H:%M")

    for label, change, score in signals:
        if score <= -2:
            send_telegram(f"🔴 {now} {label}: -2% vs BTC (BTC {btc_change:.2f}%, {label} {change:.2f}%). Prodavame i otivame v druga.")
        elif score >= 2:
            profit = START_EURO * score / 100
            send_telegram(f"🟢 {now} {label}: +{score:.2f}% vs BTC! Ako bqhme vlezli s 30 EUR -> +{profit:.2f} EUR. Prodavame i otivame v druga.")

    extreme = any(abs(v["change"]) >= 5 for v in data.values())
    if extreme:
        chart = make_chart(data)
        msg = f"⚡ EKSTREMNO {now}!\nBTC 24h: {btc_change:.2f}%\nNai-dobre vs BTC: {best} ({best_score:+.2f}%)\n"
        for label, v in data.items():
            msg += f"{label}: {v['price']} EUR ({v['change']:+.2f}%)\n"
        send_telegram(msg, photo=chart)

    if now.startswith("20:00") or now.startswith("20:01") or now.startswith("20:02"):
        chart = make_chart(data)
        msg = f"📊 DNEVNA GRAFIKA {datetime.now().strftime('%d.%m.%Y')}\nBTC: {btc_change:+.2f}%\nNai-dobre: {best} ({best_score:+.2f}%)\nStart 30 EUR na hartiq."
        send_telegram(msg, photo=chart)

    print("GOTOVO", now, "Best:", best, best_score)

if __name__ == "__main__":
    main()