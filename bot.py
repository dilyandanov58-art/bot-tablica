# KLYUCHALKA - SAMO PO 1 BOT!
# BOT 1 - ti veche si vatre, stoi si tam i raboti!
# BOT 2 - ti veche si vatre, stoi si tam i raboti!

if WORKER == "1":
    LOCK = "bot1.lock"
else:
    LOCK = "bot2.lock"

if os.path.exists(LOCK):
    print(f"[{JOB}] Veche sam vatre! Novia si tragva! Ne se biem!")
    exit()

with open(LOCK, "w") as f:
    f.write("rabota")