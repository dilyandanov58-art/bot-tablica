import os, requests, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from datetime import datetime, timezone

BOT_TOKEN = os.getenv("BOT_TOKEN")
CHAT_ID = os.getenv("CHAT_ID")

SYMBOLS = {
    "AUDI": "audi-6",
    "BTC": "bitcoin",
    "ETH": "ethereum",
    "SOL": "solana",
    "XRP": "xrp",
    "DOGE": "dogecoin",
    "ADA": "cardano",
    "LINK": "chainlink",
}

def send_telegram(text, chat_id=None):
    if chat_id is None:
        chat_id = CHAT_ID
    if not BOT_TOKEN:
        print("NYAMA BOT_TOKEN")
        return
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    try:
        r = requests.post(url, data={"chat_id": chat_id, "text": text}, timeout=20)
        print("IZPRATENO:", r.status_code)
    except Exception as e:
        print("GRESKA USTA:", e)

def send_photo(path, caption, chat_id=None):
    if chat_id is None:
        chat_id = CHAT_ID
    try:
        url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendPhoto"
        with open(path, "rb") as f:
            requests.post(url, data={"chat_id": chat_id, "caption": caption}, files={"photo": f}, timeout=30)
        print("SNIMKA IZPRATENA")
    except Exception as e:
        print("GRESKA SNIMKA:", e)

def get_prices():
    try:
        ids = ",".join(SYMBOLS.values())
        url = f"https://api.coingecko.com/api/v3/simple/price?ids={ids}&vs_currencies=usd&include_24hr_change=true"
        r = requests.get(url, timeout=20).json()
        prices = {}
        change = {}
        for sym, cid in SYMBOLS.items():
            if cid in r:
                prices[sym] = r[cid]["usd"]
                change[sym] = r[cid].get("usd_24h_change", 0)
        return prices, change
    except Exception as e:
        print("GRESKA OCHI:", e)
        return {}, {}

def save_row(prices):
    try:
        now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M")
        row = {"time": now}
        row.update(prices)
        df = pd.DataFrame([row])
        if os.path.exists("tablica.csv"):
            df.to_csv("tablica.csv", mode="a", header=False, index=False)
        else:
            df.to_csv("tablica.csv", index=False)
        print("ZAPISANO V TABLICA")
    except Exception as e:
        print("GRESKA TABLICA:", e)

def make_chart(prices, change, title="GRAFIKA"):
    try:
        names = list(prices.keys())
        vals = [change.get(k, 0) for k in names]
        plt.figure(figsize=(10, 5))
        colors = ["green" if v >= 0 else "red" for v in vals]
        plt.bar(names, vals, color=colors)
        plt.title(title)
        plt.ylabel("24h %")
        plt.grid(axis="y", alpha=0.3)
        plt.tight_layout()
        plt.savefig("chart.png")
        plt.close()
        return "chart.png"
    except Exception as e:
        print("GRESKA CHART:", e)
        return None

def check_commands():
    if not BOT_TOKEN:
        return
    try:
        url = f"https://api.telegram.org/bot{BOT_TOKEN}/getUpdates"
        r = requests.get(url, timeout=20).json()
        updates = r.get("result", [])[-5:]
        for u in updates:
            msg = u.get("message", {})
            text = msg.get("text", "").strip().lower()
            cid = msg.get("chat", {}).get("id")
            if text in ["/balance", "/start", "balance"]:
                print(f"CHUH: {text} OT {cid}")
                prices, change = get_prices()
                if prices:
                    lines = ["💰 BALANCE - SEGA:"]
                    for s in SYMBOLS:
                        if s in prices:
                            lines.append(f"{s}: ${prices[s]:,.4f} ({change.get(s,0):+.2f}%)")
                    send_telegram("\n".join(lines), chat_id=cid)
    except Exception as e:
        print("GRESKA USHI:", e)

def main():
    print("START BOT - S USHI I USTA")
    check_commands()
    prices, change = get_prices()
    if not prices:
        print("NYAMA CENI - STOP")
        return
    save_row(prices)
    btc_ch = change.get("BTC", 0)
    now = datetime.now(timezone.utc)
    for s, ch in change.items():
        if abs(ch) >= 5:
            txt = f"⚡ EKSTREMNO! {s} mradna {ch:.2f}% za 24h! BTC e {btc_ch:.2f}%"
            send_telegram(txt)
            p = make_chart(prices, change, f"EKSTREMNO {s}")
            if p:
                send_photo(p, txt)
    best = None
    best_diff = 2
    for s, ch in change.items():
        if s == "BTC":
            continue
        diff = ch - btc_ch
        if diff > best_diff:
            best_diff = diff
            best = s
    if best:
        send_telegram(f"🟢 NAI-DOBRA vs BTC: {best} +{best_diff:.2f}% nad BTC! BTC: {btc_ch:.2f}% | {best}: {change[best]:.2f}%")
    if now.hour == 18:
        p = make_chart(prices, change, "DNEVNA GRAFIKA")
        if p:
            send_photo(p, "📊 DNEVNA GRAFIKA - 24h promqna")
    print("GOTOVO")

if __name__ == "__main__":
    main()