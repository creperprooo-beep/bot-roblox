import requests, time
from datetime import datetime, timezone

A = 80797193927529
W = "https://discord.com/api/webhooks/1579343984432521277/l_RI-sMMoqkJgFnRvO84VzPs3W2GOakk7Uis8jsW3t-HqnWm8ZODatzNyLAGjZXTRmKB"

ultimo_precio = None
ultimos_ids = None

def get_resellers():
    r = requests.get(
        f"https://economy.roblox.com/v1/assets/{A}/resellers?assetId={A}&limit=100",
        headers={"User-Agent": "Mozilla/5.0"},
        timeout=15
    )
    if r.status_code != 200:
        print(f"Resellers Status: {r.status_code} - {r.text[:200]}")
        return None
    return r.json().get("data", [])

while True:
    try:
        lista = get_resellers()
        if not lista:
            print("No pude traer revendedores, reintento...")
            time.sleep(10)
            continue

        precio = min(x.get("price", 999999) for x in lista)
        ids_ahora = set(x.get("userAssetId") for x in lista)
        hora = datetime.now(timezone.utc).strftime("%H:%M:%S")
        print(f"{hora} Precio: {precio} | Revendedores: {len(ids_ahora)}")

        if ultimo_precio is None:
            ultimo_precio = precio
            ultimos_ids = ids_ahora
            print(f"Inicio: {precio}")
            requests.post(W, json={
                "content": f"✅ Bot prendido - **Scary Bat Face** | Precio actual: `{precio}` Robux | Revendedores: `{len(ids_ahora)}`"
            }, timeout=15)

        # 1. VENTA DE VERDAD = un userAssetId DESAPARECIÓ de la lista
        elif ultimos_ids is not None and len(ids_ahora) < len(ultimos_ids):
            desaparecidos = ultimos_ids - ids_ahora
            if desaparecidos:
                print(f"VENTA REAL: desapareció {desaparecidos} | {ultimo_precio} -> {precio}")
                requests.post(W, json={
                    "embeds": [{
                        "title": "📦 ¡SE VENDIÓ DE VERDAD!",
                        "description": f"**Scary Bat Face**\n\n📦 Se vendió por: `{ultimo_precio}` Robux\n💰 Nuevo precio más barato: `{precio}` Robux\n👥 Revendedores: `{len(ultimos_ids)}` → `{len(ids_ahora)}`\n🕒 {hora} UTC\n🔗 https://www.roblox.com/catalog/{A}/",
                        "color": 5763719
                    }]
                }, timeout=15)
                ultimo_precio = precio
                ultimos_ids = ids_ahora

        # 2. SOLO CAMBIÓ EL PRECIO = nadie desapareció, solo bajaron o subieron el precio
        elif precio != ultimo_precio:
            if precio < ultimo_precio:
                titulo, color = "📉 ¡BAJÓ EL PRECIO!", 15548997
            else:
                titulo, color = "📈 ¡SUBIÓ EL PRECIO!", 5763719
            print(f"Solo cambio precio: {ultimo_precio} -> {precio} | Revendedores: {len(ids_ahora)}")
            requests.post(W, json={
                "embeds": [{
                    "title": titulo,
                    "description": f"**Scary Bat Face**\n\n💰 Precio: `{ultimo_precio}` → `{precio}` Robux\n⚠️ No es venta, solo le cambiaron el precio\n👥 Revendedores: `{len(ids_ahora)}`\n🕒 {hora} UTC\n🔗 https://www.roblox.com/catalog/{A}/",
                    "color": color
                }]
            }, timeout=15)
            ultimo_precio = precio
            ultimos_ids = ids_ahora

        # 3. Si entró alguien nuevo pero el precio no cambió, solo actualizamos la lista
        else:
            ultimos_ids = ids_ahora

        time.sleep(10)

    except Exception as e:
        print(f"Error: {e}")
        time.sleep(10)
