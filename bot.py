import os, requests, csv
from datetime import datetime

WORKER = os.getenv("WORKER", "Bot")
START_EUR = 30.0
PROCENT_OT_VARHA = 98.0
MONETI = ["audi-6", "bitcoin", "ethereum", "solana", "xrp", "dogecoin", "cardano", "chainlink"]
IMENA = {"audi-6": "AUDI", "bitcoin": "BTC", "ethereum": "ETH", "solana": "SOL", "xrp": "XRP", "dogecoin": "DOGE", "cardano": "ADA", "chainlink": "LINK"}
TABLICA = "tablica.csv"
SMETKA = "smetka.csv"
BOT_TOKEN = os.getenv("BOT_TOKEN")
CHAT_ID = os.getenv("CHAT_ID")

def send_telegram(text, cid=None):
    if not BOT_TOKEN: return
    if cid is None: cid = CHAT_ID
    try:
        url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
        requests.post(url, data={"chat_id": cid, "text": text}, timeout=20)
    except: pass

def send_photo(path, caption, cid=None):
    if not BOT_TOKEN: return
    if cid is None: cid = CHAT_ID
    try:
        url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendPhoto"
        with open(path, "rb") as f:
            requests.post(url, data={"chat_id": cid, "caption": caption}, files={"photo": f}, timeout=30)
    except: pass

def make_chart():
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        dati, ceni_list = [], []
        if os.path.exists(TABLICA):
            with open(TABLICA, encoding='utf-8') as f:
                for row in list(csv.DictReader(f))[-30:]:
                    dati.append(row.get("data",""))
                    try: ceni_list.append(float(row.get("cena",0) or 0))
                    except: ceni_list.append(0)
        if not ceni_list:
            return None
        plt.figure(figsize=(10,5))
        plt.plot(dati, ceni_list, color="blue", marker="o", markersize=4)
        plt.title(f"GRAFIKA - {WORKER}")
        plt.xticks(rotation=45, fontsize=7)
        plt.grid(alpha=0.3)
        plt.tight_layout()
        plt.savefig("chart.png")
        plt.close()
        return "chart.png"
    except:
        return None

def cheti_posleden_update():
    try:
        if os.path.exists("last_update.txt"):
            with open("last_update.txt") as f: return int(f.read().strip() or 0)
    except: pass
    return 0

def zapishi_posleden_update(uid):
    try:
        with open("last_update.txt","w") as f: f.write(str(uid))
    except: pass

def check_commands():
    if not BOT_TOKEN: return
    try:
        last = cheti_posleden_update()
        url = f"https://api.telegram.org/bot{BOT_TOKEN}/getUpdates?offset={last+1}&timeout=5"
        r = requests.get(url, timeout=20).json()
        for u in r.get("result", []):
            uid = u.get("update_id",0)
            zapishi_posleden_update(uid)
            msg = u.get("message", {})
            text = msg.get("text","").strip().lower()
            cid = msg.get("chat",{}).get("id")
            if not cid: continue
            if text in ["/balance","/otchet","/start","balance"]:
                s = cheti_smetka()
                ceni = vzemi_ceni()
                lines = [f"BALANS - {WORKER} - SEGA:", f"Cash: {s['cash']:.2f} EUR"]
                if s["moneta"]:
                    m=s["moneta"]; cena=ceni.get(m,0); stoinost=s["kolichestvo"]*cena if cena else 0
                    lines.append(f"Moneta: {IMENA.get(m,m)}")
                    lines.append(f"Kupena na: {s['kupena_na']:.4f} | Sega: {cena:.4f}")
                    lines.append(f"Stoinost: {stoinost:.2f} EUR | Varh: {s['varh']:.4f}")
                else:
                    lines.append("Nyama moneta - chakame za KUPI")
                lines.append("")
                lines.append("Grafika link: https://htmlpreview.github.io/?https://github.com/dilyandanov58-art/bot-tablica/blob/main/dashboard.html")
                send_telegram("\n".join(lines), cid=cid)
            if text in ["/grafika","grafika"]:
                p = make_chart()
                if p:
                    send_photo(p, f"GRAFIKA - {WORKER} - posledni 30 zapisa", cid=cid)
                else:
                    send_telegram("Nyama danni za grafika oshte - chakai purvite KUPI/PRODADO!", cid=cid)
    except: pass

def vzemi_ceni():
    try:
        ids = ",".join(MONETI)
        url = f"https://api.coingecko.com/api/v3/simple/price?ids={ids}&vs_currencies=eur"
        r = requests.get(url, timeout=20).json()
        out={}
        for m in MONETI:
            if m in r: out[m]=r[m]["eur"]
        return out
    except: return {}

def cheti_smetka():
    try:
        if os.path.exists(SMETKA):
            with open(SMETKA, newline='', encoding='utf-8') as f:
                rows=list(csv.DictReader(f))
                if rows:
                    last=rows[-1]
                    return {"cash": float(last.get("cash",0) or 0), "moneta": last.get("moneta",""), "kolichestvo": float(last.get("kolichestvo",0) or 0), "kupena_na": float(last.get("kupena_na",0) or 0), "varh": float(last.get("varh",0) or 0), "suma": float(last.get("suma",0) or 0)}
    except: pass
    return {"cash": START_EUR, "moneta": "", "kolichestvo": 0, "kupena_na": 0, "varh": 0, "suma": 0}

def zapishi_smetka(s):
    try:
        novo = not os.path.exists(SMETKA)
        with open(SMETKA,"a",newline='',encoding='utf-8') as f:
            w=csv.DictWriter(f, fieldnames=["cash","moneta","kolichestvo","kupena_na","varh","suma"])
            if novo: w.writeheader()
            w.writerow(s)
    except: pass

def zapishi_tablica(deistvie, moneta, cena, balans):
    try:
        novo = not os.path.exists(TABLICA)
        with open(TABLICA,"a",newline='',encoding='utf-8') as f:
            w=csv.DictWriter(f, fieldnames=["data","deistvie","moneta","cena","balans","WORKER"])
            if novo: w.writeheader()
            w.writerow({"data": datetime.now().strftime("%Y-%m-%d %H:%M"), "deistvie": deistvie, "moneta": moneta, "cena": cena, "balans": balans, "WORKER": WORKER})
    except: pass

def main():
    print("START BOT - S GLAVA OCHI USHI USTA + SNIMKA")
    check_commands()
    ceni = vzemi_ceni()
    if not ceni:
        print("Nyama ceni"); return
    s = cheti_smetka()
    print(f"BALANS: {s['cash']:.2f} EUR")
    if s["moneta"] and s["moneta"] in ceni:
        m=s["moneta"]; cena=ceni[m]
        if cena > s["varh"]:
            s["varh"]=cena
            print(f"NOV VARH {m}: {cena} - NE PRODAVAM!")
            zapishi_smetka(s)
        granica_varh = s["varh"] * 0.9999
        granica_zaguba = s["kupena_na"] * 0.9999
        if cena <= granica_varh or cena <= granica_zaguba:
            prodajba=s["kolichestvo"]*cena
            pechalba=prodajba-s["suma"]
            nov_balans=s["suma"]+pechalba
            print(f"PRODADO {IMENA.get(m,m)} @ {cena} - Pechalba: {pechalba:.2f} - Nov balans: {nov_balans:.2f} EUR!")
            zapishi_tablica(f"PRODADO Pechalba {pechalba:.2f}", m, cena, nov_balans)
            zapishi_smetka({"cash": nov_balans, "moneta": "", "kolichestvo": 0, "kupena_na": 0, "varh": 0, "suma": 0})
            send_telegram(f"🔴 PRODADO {IMENA.get(m,m)} @ {cena:.4f}\nPechalba: {pechalba:.2f} EUR\nNov balans: {nov_balans:.2f} EUR\nWorker: {WORKER}")
            return
    if not s["moneta"]:
        nai_dobra=list(ceni.keys())[0]
        cena=ceni[nai_dobra]
        if s["cash"] >= 30:
            suma=s["cash"]; kol=suma/cena
            print(f"KUPI {IMENA.get(nai_dobra,nai_dobra)} za {suma:.2f} EUR - CELIYA BALANS + PECHALBATA!")
            zapishi_smetka({"cash": 0, "moneta": nai_dobra, "kolichestvo": kol, "kupena_na": cena, "varh": cena, "suma": suma})
            zapishi_tablica("KUPI", nai_dobra, cena, 0)
            send_telegram(f"🟢 KUPI {IMENA.get(nai_dobra,nai_dobra)} za {suma:.2f} EUR @ {cena:.4f}\nWorker: {WORKER}")

if __name__ == "__main__":
    main()