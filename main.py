import os
import requests
import csv
from datetime import datetime
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

BOT_TOKEN = os.getenv("BOT_TOKEN", "")
CHAT_ID = os.getenv("CHAT_ID", "")
START_EURO = 30

COINS = {
    "bitcoin": "BTC",
    "ethereum": "ETH",
    "solana": "SOL",
    "ripple": "XRP",
    "dogecoin": "DOGE",
    "shiba-inu": "SHIB",
    "pepe": "PEPE",
    "cardano": "ADA",
}

def send_telegram(msg, photo=None):
    try:
        if photo:
            url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendPhoto"
            with open(photo, 'rb') as f:
                requests.post(url, data={"chat_id": CHAT_ID, "caption": msg}, files={"photo": f}, timeout=20)
        else:
            url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
            requests.post(url, data={"chat_id": CHAT_ID, "text": msg}, timeout=20)
    except Exception as e:
        print("send error", e)

def get_prices():
    url = "https://api.coingecko.com/api/v3/simple/price"
    params = {"ids": ",".join(COINS.keys()), "vs_currencies": "eur", "include_24hr_change": "true"}
    r = requests.get(url, params=params, timeout=20).json()
    data = {}
    for coin_id, label in COINS.items():
        data[label] = {"price": r[coin_id]["eur"], "change": r[coin_id].get("eur_24h_change", 0) or 0}
    return data

def save_row(data):
    try:
        now = datetime.now().strftime("%Y-%m-%d %H:%M")
        row = [now] + [data[l]["price"] for l in ["BTC","ETH","SOL","XRP","DOGE","SHIB","PEPE","ADA"]]
        with open("tablica.csv", "a", newline="") as f:
            w = csv.writer(f)
            w.writerow(row)
    except Exception as e:
        print("save error", e)

def make_chart(data):
    try:
        labels = list(data.keys())
        vals = [data[l]["change"] for l in labels]
        plt.figure(figsize=(8, 4))
        plt.bar(labels, vals)
        plt.ylabel("24h % vs EUR")
        plt.title("24h Change")
        plt.tight_layout()
        plt.savefig("chart.png")
        plt.close()
        return "chart.png"
    except Exception as e:
        print("chart error", e)
        return None

def check_commands():
    try:
        url = f"https://api.telegram.org/bot{BOT_TOKEN}/getUpdates"
        r = requests.get(url, timeout=10).json()
        for u in r.get("result", [])[-5:]:
            msg = u.get("message", {})
            text = (msg.get("text") or "").strip()
            if text in ["/balance", "/start", "/Balance", "/BALANCE"]:
                data = get_prices()
                m = "💰 BALANCE\n"
                for label, v in data.items():
                    m += f"{label}: {v['price']} EUR ({v['change']:+.2f}%)\n"
                m += "\nStart 30 EUR na hartiq."
                send_telegram(m)
    except Exception as e:
        print("ears error", e)

def main():
    check_commands()
    now = datetime.now().strftime("%H:%M")
    data = get_prices()
    save_row(data)
    btc_change = data["BTC"]["change"]
    best = "BTC"
    best_score = 0
    for label, v in data.items():
        score = v["change"] - btc_change
        if score > best_score:
            best_score = score
            best = label
    if best_score >= 2:
        profit = START_EURO * best_score / 100
        send_telegram(f"🟢 {now} {best}: +{best_score:.2f}% vs BTC! Ako bqhme vlezli s 30 EUR -> +{profit:.2f} EUR.")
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