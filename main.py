import requests, time
from datetime import datetime, timezone

A = 80797193927529
W = "https://discord.com/api/webhooks/1579343984432521277/l_RI-sMMoqkJgFnRvO84VzPs3W2GOakk7Uis8jsW3t-HqnWm8ZODatzNyLAGjZXTRmKB"

ultimo_precio = None
quedan_antes = None

while True:
    try:
        r = requests.get(
            f"https://economy.roblox.com/v2/assets/{A}/details",
            headers={"User-Agent": "Mozilla/5.0"},
            timeout=15
        )
        d = r.json()
        nombre = d.get("Name", "Scary Bat Face")
        # ESTE ES EL CAMPO BUENO PARA UGC LIMITED
        bajo = d.get("CollectibleLowestResalePrice")
        if bajo is None:
            bajo = d.get("LowestPrice")
        if bajo is None:
            bajo = d.get("PriceInRobux")
        quedan = d.get("Remaining")
        if quedan is None:
            quedan = d.get("TotalQuantity")
        ventas = d.get("Sales", 0)

        hora = datetime.now(timezone.utc).strftime("%H:%M:%S")
        print(f"{hora} {nombre} | Precio: {bajo} | Quedan: {quedan} | Ventas: {ventas}")

        if ultimo_precio is None:
            ultimo_precio = bajo
            quedan_antes = quedan
            print(f"Inicio: {nombre} | Precio: {bajo} | Quedan: {quedan}")
            # Avisamos que ya arrancó para probar Discord
            requests.post(W, json={
                "content": f"✅ Bot prendido - **{nombre}** | Precio actual: `{bajo}` | Quedan: `{quedan}`"
            }, timeout=15)

        # 1. SE VENDIO = bajaron los que quedan
        if quedan is not None and quedan_antes is not None and quedan < quedan_antes:
            vendidos = quedan_antes - quedan
            print(f"{hora} ¡SE VENDIO! {quedan_antes} -> {quedan}")
            requests.post(W, json={
                "embeds": [{
                    "title": "📦 ¡SE VENDIÓ UNO!",
                    "description": f"**{nombre}**\n\n📦 Se vendieron: `{vendidos}`\n📦 Quedan: `{quedan}`\n💰 Precio: `{bajo}` Robux\n🕒 {hora} UTC",
                    "color": 5763719
                }]
            }, timeout=15)
            quedan_antes = quedan

        # 2. CAMBIO EL PRECIO
        if bajo is not None and bajo != ultimo_precio:
            print(f"{hora} ¡CAMBIO PRECIO! {ultimo_precio} -> {bajo}")
            requests.post(W, json={
                "embeds": [{
                    "title": "💰 ¡CAMBIÓ EL PRECIO!",
                    "description": f"**{nombre}**\n\n💰 Precio: `{ultimo_precio}` → `{bajo}` Robux\n📦 Quedan: `{quedan}`\n🕒 {hora} UTC\n🔗 https://www.roblox.com/catalog/{A}/",
                    "color": 16776960
                }]
            }, timeout=15)
            ultimo_precio = bajo

        time.sleep(15)

    except Exception as e:
        print(f"Error: {e}")
        time.sleep(15)
