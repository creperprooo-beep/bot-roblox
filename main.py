import requests, time
from datetime import datetime, timezone

A = 80797193927529
W = "https://discord.com/api/webhooks/1579343984432521277/l_RI-sMMoqkJgFnRvO84VzPs3W2GOakk7Uis8jsW3t-HqnWm8ZODatzNyLAGjZXTRmKB"

ultimo_precio = 0
quedan_antes = 0

while True:
    try:
        # Link bueno para UGC Limited
        r = requests.get(
            f"https://apis.roblox.com/marketplace-items/v1/items/details?itemIds={A}&itemType=Asset",
            headers={"User-Agent": "Mozilla/5.0"},
            timeout=15
        )
        print(f"Status: {r.status_code}")
        j = r.json()
        print(j)

        d = j[0]
        nombre = d.get("name")
        bajo = d.get("lowestPrice")
        # En este link las ventas / quedan vienen así:
        quedan = d.get("unitsAvailableForConsumption")
        if quedan is None:
            quedan = d.get("collectibleItemDetail", {}).get("unitsAvailableForConsumption") if d.get("collectibleItemDetail") else None

        hora = datetime.now(timezone.utc).strftime("%H:%M:%S")
        print(f"{hora} {nombre} | Precio: {bajo} | Quedan: {quedan}")

        if ultimo_precio == 0:
            ultimo_precio = bajo
            quedan_antes = quedan
            print(f"Inicio: {nombre} | Precio: {bajo} | Quedan: {quedan}")

        # 1. SE VENDIO UNO
        if quedan is not None and quedan_antes is not None and quedan < quedan_antes:
            vendidos = quedan_antes - quedan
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
