import requests, time
from datetime import datetime, timezone

A = 80797193927529
W = "https://discord.com/api/webhooks/1579343984432521277/l_RI-sMMoqkJgFnRvO84VzPs3W2GOakk7Uis8jsW3t-HqnWm8ZODatzNyLAGjZXTRmKB"

ultimo_precio = None
quedan_antes = None

def precio_valido(*vals):
    for v in vals:
        if isinstance(v, (int, float)) and v and v > 0:
            return v
    return None

while True:
    try:
        # 1. ECONOMY - el que sí jala
        r = requests.get(
            f"https://economy.roblox.com/v2/assets/{A}/details",
            headers={"User-Agent": "Mozilla/5.0"},
            timeout=15
        )
        d = r.json()
        print("TODO LO QUE DA ROBLOX:", d)

        nombre = d.get("Name", "Scary Bat Face")

        # Buscamos precio en TODOS los campos posibles, ignorando 0
        bajo = precio_valido(
            d.get("CollectibleLowestResalePrice"),
            d.get("LowestPrice"),
            d.get("PriceInRobux"),
            d.get("CollectibleItemDetail", {}).get("lowestPrice") if isinstance(d.get("CollectibleItemDetail"), dict) else None,
        )

        quedan = d.get("Remaining")
        if not quedan:
            quedan = d.get("TotalQuantity")
        ventas = d.get("Sales", 0)

        # 2. RESALE-DATA - este es el de reventa de verdad
        try:
            r2 = requests.get(
                f"https://economy.roblox.com/v1/assets/{A}/resale-data?assetId={A}",
                headers={"User-Agent": "Mozilla/5.0"},
                timeout=15
            )
            print(f"Resale-data Status: {r2.status_code} - {r2.text[:1000]}")
            if r2.status_code == 200:
                j2 = r2.json()
                # En resale-data el precio más bajo a veces viene aquí
                if isinstance(j2, dict):
                    p2 = precio_valido(
                        j2.get("lowestPrice"),
                        j2.get("recentAveragePrice"),
                        j2.get("priceDataPoints", [{}])[0].get("value") if j2.get("priceDataPoints") else None,
                    )
                    if p2:
                        bajo = p2
                    if j2.get("assetStock"):
                        quedan = j2.get("assetStock")
                    if j2.get("sales"):
                        ventas = j2.get("sales")
        except Exception as e2:
            print(f"Resale-data fallo: {e2}")

        hora = datetime.now(timezone.utc).strftime("%H:%M:%S")
        print(f"{hora} {nombre} | Precio: {bajo} | Quedan: {quedan} | Ventas: {ventas}")

        if ultimo_precio is None:
            ultimo_precio = bajo
            quedan_antes = quedan
            print(f"Inicio: {nombre} | Precio: {bajo} | Quedan: {quedan}")
            requests.post(W, json={
                "content": f"✅ Bot prendido - **{nombre}** | Precio reventa: `{bajo}` | Quedan: `{quedan}` | Ventas: `{ventas}`"
            }, timeout=15)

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
