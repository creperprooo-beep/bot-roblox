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

IDS = [
    131120163383126,
    100844666118858,
    135545229200171,
    85196607555187,
    106200686683474,
    95808862869391,
    80797193927529,
    100689576653683,
    110358265095141,
    104465434787234,
    80369029338913,
]

W = "https://discord.com/api/webhooks/1579343984432521277/l_RI-sMMoqkJgFnRvO84VzPs3W2GOakk7Uis8jsW3t-HqnWm8ZODatzNyLAGjZXTRmKB"

ultimos_precios = {}

while True:
    for A in IDS:
        try:
            r = requests.get(
                f"https://economy.roblox.com/v2/assets/{A}/details",
                headers={"User-Agent": "Mozilla/5.0"},
                timeout=15
            )
            d = r.json()
            det = d.get("CollectiblesItemDetails") or {}
            nombre = d.get("Name", f"Item {A}")
            precio = det.get("CollectibleLowestResalePrice")
            hora = datetime.now(timezone.utc).strftime("%H:%M:%S")
            print(f"{hora} {nombre} ({A}) Precio: {precio}", flush=True)

            if A not in ultimos_precios:
                ultimos_precios[A] = precio
                requests.post(W, json={
                    "content": f"✅ Bot prendido - **{nombre}** | Precio actual: `{precio}` Robux"
                }, timeout=15)

            elif precio is not None and precio != ultimos_precios[A]:
                ultimo = ultimos_precios[A]
                if precio < ultimo:
                    titulo, color = "📉 ¡BAJÓ EL PRECIO!", 15548997
                else:
                    titulo, color = "📈 ¡SUBIÓ EL PRECIO!", 5763719

                requests.post(W, json={
                    "embeds": [{
                        "title": titulo,
                        "description": f"**{nombre}**\n\n💰 Precio: `{ultimo}` → `{precio}` Robux\n🕒 {hora} UTC\n🔗 https://www.roblox.com/catalog/{A}/",
                        "color": color
                    }]
                }, timeout=15)
                ultimos_precios[A] = precio

            time.sleep(2)

        except Exception as e:
            print(f"Error {A}: {e}", flush=True)
            time.sleep(2)

    time.sleep(10)
