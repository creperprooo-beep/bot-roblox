import requests, time
from datetime import datetime, timezone

A = 80797193927529
W = "https://discord.com/api/webhooks/1579343984432521277/l_RI-sMMoqkJgFnRvO84VzPs3W2GOakk7Uis8jsW3t-HqnWm8ZODatzNyLAGjZXTRmKB"

ultimo_precio = 0
ventas_antes = 0

while True:
    try:
        nombre = "Scary Bat Face"
        bajo = None
        ventas = None
        quedan = None

        # 1. LINK QUE SI JALA PARA TU ID - economy
        r1 = requests.get(
            f"https://economy.roblox.com/v2/assets/{A}/details",
            headers={"User-Agent": "Mozilla/5.0"},
            timeout=15
        )
        print(f"Economy Status: {r1.status_code}")
        if r1.status_code == 200:
            d1 = r1.json()
            nombre = d1.get("Name", nombre)
            ventas = d1.get("Sales", 0)
            # Para UGC limited el precio viene en PriceInRobux o LowestPrice
            bajo = d1.get("LowestPrice")
            if bajo is None:
                bajo = d1.get("PriceInRobux")
            quedan = d1.get("Remaining")
            print(f"Economy: {d1}")

        # 2. INTENTAMOS CATALOG PARA EL PRECIO MAS BAJO REAL
        try:
            r2 = requests.post(
                "https://catalog.roblox.com/v1/catalog/items/details",
                json={"items": [{"itemType": "Asset", "id": A}]},
                headers={"Content-Type": "application/json", "User-Agent": "Mozilla/5.0"},
                timeout=15
            )
            print(f"Catalog Status: {r2.status_code} - {r2.text[:500]}")
            j2 = r2.json()
            if "data" in j2 and len(j2["data"]) > 0:
                d2 = j2["data"][0]
                if d2.get("lowestPrice") is not None:
                    bajo = d2.get("lowestPrice")
                if d2.get("unitsAvailableForConsumption") is not None:
                    quedan = d2.get("unitsAvailableForConsumption")
        except Exception as e2:
            print(f"Catalog fallo, seguimos con economy: {e2}")

        hora = datetime.now(timezone.utc).strftime("%H:%M:%S")
        print(f"{hora} {nombre} | Precio: {bajo} | Ventas: {ventas} | Quedan: {quedan}")

        if ultimo_precio == 0:
            ultimo_precio = bajo
            ventas_antes = ventas if ventas is not None else 0
            print(f"Inicio: {nombre} | Precio: {bajo} | Ventas: {ventas}")

        # SE VENDIO
        if ventas is not None and ventas > ventas_antes:
            requests.post(W, json={
                "embeds": [{
                    "title": "📦 ¡SE VENDIÓ UNO!",
                    "description": f"**{nombre}**\n\n📦 Ventas: `{ventas_antes}` → `{ventas}`\n💰 Precio: `{bajo}` Robux\n📦 Quedan: `{quedan}`\n🕒 {hora} UTC",
                    "color": 5763719
                }]
            }, timeout=15)
            ventas_antes = ventas

        # CAMBIO PRECIO
        if bajo is not None and bajo != ultimo_precio:
            requests.post(W, json={
                "embeds": [{
                    "title": "💰 ¡CAMBIÓ EL PRECIO!",
                    "description": f"**{nombre}**\n\n💰 Precio: `{ultimo_precio}` → `{bajo}` Robux\n📦 Ventas: `{ventas}`\n🕒 {hora} UTC\n🔗 https://www.roblox.com/catalog/{A}/",
                    "color": 16776960
                }]
            }, timeout=15)
            ultimo_precio = bajo

        time.sleep(15)

    except Exception as e:
        print(f"Error: {e}")
        time.sleep(15)
