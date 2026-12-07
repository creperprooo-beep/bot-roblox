import requests, time
from datetime import datetime, timezone

A = 80797193927529
W = "https://discord.com/api/webhooks/1579343984432521277/l_RI-sMMoqkJgFnRvO84VzPs3W2GOakk7Uis8jsW3t-HqnWm8ZODatzNyLAGjZXTRmKB"

ultimo_precio = None
ultimo_product_id = None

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

        # Precio del revendedor más barato, en tiempo real
        precio = det.get("CollectibleLowestResalePrice")
        product_id = det.get("CollectibleLowestAvailableResaleProductId")

        hora = datetime.now(timezone.utc).strftime("%H:%M:%S")
        print(f"{hora} {nombre} | Precio: {precio}")

        if ultimo_precio is None:
            ultimo_precio = precio
            ultimo_product_id = product_id
            print(f"Inicio: {precio}")
            requests.post(W, json={
                "content": f"✅ Bot prendido - **{nombre}** | Precio actual más barato: `{precio}` Robux"
            }, timeout=15)

        # 1. SE VENDIÓ EL MÁS BARATO
        # Si cambió el ProductId, significa que el de 994 ya se vendió
        if product_id is not None and ultimo_product_id is not None and product_id != ultimo_product_id:
            print(f"¡SE VENDIO POR {ultimo_precio}!")
            requests.post(W, json={
                "embeds": [{
                    "title": "📦 ¡SE VENDIÓ!",
                    "description": f"**{nombre}**\n\n📦 Se vendió por: `{ultimo_precio}` Robux\n💰 Nuevo precio más barato: `{precio}` Robux\n🕒 {hora} UTC\n🔗 https://www.roblox.com/catalog/{A}/",
                    "color": 5763719
                }]
            }, timeout=15)
            ultimo_product_id = product_id

        # 2. BAJÓ DE PRECIO - ej: 995 -> 994
        if precio is not None and ultimo_precio is not None and precio < ultimo_precio:
            print(f"¡BAJO! {ultimo_precio} -> {precio}")
            requests.post(W, json={
                "embeds": [{
                    "title": "📉 ¡BAJÓ EL PRECIO!",
                    "description": f"**{nombre}**\n\n📉 Precio: `{ultimo_precio}` → `{precio}` Robux\n🕒 {hora} UTC\n🔗 https://www.roblox.com/catalog/{A}/",
                    "color": 15548997
                }]
            }, timeout=15)
            ultimo_precio = precio

        # 3. SUBIÓ DE PRECIO - ej: 994 -> 995
        if precio is not None and ultimo_precio is not None and precio > ultimo_precio:
            print(f"¡SUBIO! {ultimo_precio} -> {precio}")
            requests.post(W, json={
                "embeds": [{
                    "title": "📈 ¡SUBIÓ EL PRECIO!",
                    "description": f"**{nombre}**\n\n📈 Precio: `{ultimo_precio}` → `{precio}` Robux\n🕒 {hora} UTC\n🔗 https://www.roblox.com/catalog/{A}/",
                    "color": 5763719
                }]
            }, timeout=15)
            ultimo_precio = precio

        time.sleep(10)

    except Exception as e:
        print(f"Error: {e}")
        time.sleep(10)
