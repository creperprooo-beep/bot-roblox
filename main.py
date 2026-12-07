import requests, time, os, threading
from datetime import datetime, timezone
from flask import Flask

app = Flask(__name__)

@app.route('/')
def home():
    return "Bot prendido we"

def run_web():
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)

threading.Thread(target=run_web, daemon=True).start()

A = 80797193927529
W = "https://discord.com/api/webhooks/1579343984432521277/l_RI-sMMoqkJgFnRvO84VzPs3W2GOakk7Uis8jsW3t-HqnWm8ZODatzNyLAGjZXTRmKB"

ultimo_precio = None

while True:
    try:
        r = requests.get(
            f"https://economy.roblox.com/v2/assets/{A}/details",
            headers={"User-Agent": "Mozilla/5.0"},
            timeout=15
        )
        d = r.json()
        det = d.get("CollectiblesItemDetails") or {}
        nombre = d.get("Name", "Scary Bat Face")
        precio = det.get("CollectibleLowestResalePrice")
        hora = datetime.now(timezone.utc).strftime("%H:%M:%S")
        print(f"{hora} Precio: {precio}", flush=True)

        if ultimo_precio is None:
            ultimo_precio = precio
            requests.post(W, json={
                "content": f"✅ Bot prendido - **{nombre}** | Precio actual: `{precio}` Robux"
            }, timeout=15)

        elif precio is not None and precio != ultimo_precio:
            if precio < ultimo_precio:
                titulo, color = "📉 ¡BAJÓ EL PRECIO!", 15548997
            else:
                titulo, color = "📈 ¡SUBIÓ EL PRECIO!", 5763719

            requests.post(W, json={
                "embeds": [{
                    "title": titulo,
                    "description": f"**{nombre}**\n\n💰 Precio: `{ultimo_precio}` → `{precio}` Robux\n🕒 {hora} UTC\n🔗 https://www.roblox.com/catalog/{A}/",
                    "color": color
                }]
            }, timeout=15)
            ultimo_precio = precio

        time.sleep(10)

    except Exception as e:
        print(f"Error: {e}", flush=True)
        time.sleep(10)
