
import json,time
import urllib.request as u

A=80797193927529
W="https://discord.com/api/webhooks/1579322619897847913/mw6R-PPBy-uKeaGUEvCA37RKFXidEFaGPqpQ_o8pPu4tuUrj5o9GPNefzicFK-YKyTqZ"
B="https://economy.roproxy.com"

def pedir(l):
 r=u.Request(l)
 r.add_header("User-Agent","Mozilla/5.0")
 return json.loads(u.urlopen(r).read())

def avisar(m):
 try:
  d=json.dumps({"content":m}).encode()
  r=u.Request(W,data=d)
  r.add_header("Content-Type","application/json")
  u.urlopen(r)
 except Exception as e:
  print("Err Discord:",e)

avisar("Bot conectado!")
p1=-1
v1=-1
while True:
 try:
  d=pedir(f"{B}/v2/assets/{A}/details")
  n=d.get("Name")
  t=d.get("CollectiblesItemDetails") or {}
  pr=t.get("CollectibleLowestResalePrice")
  v=pedir(f"{B}/v1/assets/{A}/resale-data")
  to=v.get("sales")
  pts=v.get("priceDataPoints") or []
  pv=pts[-1].get("value") if pts else 0
  if p1==-1:
   print(n,pr,to)
   p1=pr
   v1=to
  elif to>v1:
   print("SE VENDIO",pv)
   avisar(f"SE VENDIO A {pv} robux!")
   v1=to
  else:
   print(n,pr,to)
  p1=pr
 except Exception as e:
  print("Error:",e)
 time.sleep(10)
