import requests, time
from datetime import datetime, timezone

A = "80797193927529"
W = "https://discord.com/api/webhooks/1579343984432521277/l_RI-sMMoqkJgFnRvO84VzPs3W2GOakk7Uis8jsW3t-HqnWm8ZODatzNyLAGjZXTRmKB"
B = "https://economy.roproxy.com"
D = "https://economy.roblox.com"

v1 = 0
ultimo_precio = 0

def pedir(u):
    r = requests.get(u, headers={"User-Agent": "Mozilla/5.0"}, timeout=15)
    if r.status_code != 200:
        raise Exception(f"{r.status_code} en {u}")
    return r.json()

def f(n):
    return f"{n:,}".replace(",", ".")

while True:
    try:
        # Detalles = precio y nombre
        d = pedir(f"{D}/v2/assets/{A}/details")
        nombre = d.get("Name")
        bajo = d.get("LowestPrice")
        prom = d.get("RecentAveragePrice")

        # Ventas
        try:
            v = pedir(f"{B}/v1/assets/{A}/resale-data")
            ventas = v.get("sales")
        except:
            ventas = v1

        if v1 == 0 and ultimo_precio == 0:
            v1 = ventas
            ultimo_precio = bajo
            print(f"Inicio: {nombre} | Ventas: {ventas} | Precio: {bajo}")
        
        hora = datetime.now(timezone.utc).strftime("%H:%M:%S")

        # 1. SE VENDIO UNO
        if ventas != v1:
            ca = ventas - v1
            print(f"{hora} ¡SE VENDIO! {v1} -> {ventas} ({ca:+})")
            requests.post(W, json={
                "embeds": [{
                    "title": "📦 ¡SE VENDIÓ UNO!",
                    "description": f"**{nombre}**\n\n📦 Ventas: `{f(v1)}` → `{f(ventas)}` ({ca:+})\n💰 Precio actual: `{f(bajo)}` Robux\n🕒 {hora} UTC",
                    "color": 5763719
                }]
            }, timeout=15)
            v1 = ventas

        # 2. CAMBIO EL PRECIO
        if bajo != ultimo_precio and bajo is not None:
            print(f"{hora} ¡CAMBIO PRECIO! {ultimo_precio} -> {bajo}")
            requests.post(W, json={
                "embeds": [{
                    "title": "💰 ¡CAMBIÓ EL PRECIO!",
                    "description": f"**{nombre}**\n\n💰 Precio: `{f(ultimo_precio)}` → `{f(bajo)}` Robux\n📦 Ventas: `{f(ventas)}`\n🕒 {hora} UTC\n🔗 https://www.roblox.com/catalog/{A}/",
                    "color": 16776960
                }]
            }, timeout=15)
            ultimo_precio = bajo

        time.sleep(15)

    except Exception as e:
        print(f"Error: {e}")
        time.sleep(15)
