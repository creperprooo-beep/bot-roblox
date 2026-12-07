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
        precio = det.get("CollectibleLowestResalePrice")
        product_id = det.get("CollectibleLowestAvailableResaleProductId")

        hora = datetime.now(timezone.utc).strftime("%H:%M:%S")
        print(f"{hora} Precio: {precio} | ProductId: {product_id}")

        if ultimo_precio is None:
            ultimo_precio = precio
            ultimo_product_id = product_id
            requests.post(W, json={
                "content": f"✅ Bot prendido - **{nombre}** | Precio actual: `{precio}` Robux"
            }, timeout=15)

        # 1. VENTA DE VERDAD = cambió el ProductId Y el precio SUBIÓ
        # Eso significa que el barato desapareció porque se compró
        elif product_id != ultimo_product_id and precio is not None and ultimo_precio is not None and precio > ultimo_precio:
            print(f"VENTA REAL: {ultimo_precio} -> {precio}")
            requests.post(W, json={
                "embeds": [{
                    "title": "📦 ¡SE VENDIÓ DE VERDAD!",
                    "description": f"**{nombre}**\n\n📦 Se vendió por: `{ultimo_precio}` Robux\n💰 Nuevo precio más barato: `{precio}` Robux\n🕒 {hora} UTC\n🔗 https://www.roblox.com/catalog/{A}/",
                    "color": 5763719
                }]
            }, timeout=15)
            ultimo_precio = precio
            ultimo_product_id = product_id

        # 2. SOLO CAMBIÓ EL PRECIO, NO SE VENDIÓ
        elif precio is not None and precio != ultimo_precio:
            if precio < ultimo_precio:
                titulo = "📉 ¡BAJÓ EL PRECIO!"
                color = 15548997
            else:
                titulo = "📈 ¡SUBIÓ EL PRECIO!"
                color = 5763719
            print(f"Solo cambio precio: {ultimo_precio} -> {precio}")
            requests.post(W, json={
                "embeds": [{
                    "title": titulo,
                    "description": f"**{nombre}**\n\n💰 Precio: `{ultimo_precio}` → `{precio}` Robux\n⚠️ No es venta, solo le cambiaron el precio\n🕒 {hora} UTC\n🔗 https://www.roblox.com/catalog/{A}/",
                    "color": color
                }]
            }, timeout=15)
            ultimo_precio = precio
            ultimo_product_id = product_id

        time.sleep(10)

    except Exception as e:
        print(f"Error: {e}")
        time.sleep(10)
