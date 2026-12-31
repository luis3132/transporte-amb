"""Audita todas las líneas: contravía, calles privadas/ciegas, devoluciones y tramos repetidos en un mismo sentido."""
import json, math, sys
from collections import Counter
from comun import *
OK = {"trunk","trunk_link","primary","primary_link","secondary","secondary_link","tertiary","tertiary_link","residential","unclassified","living_street","busway","service"}
AR = {}
for v in vias():
    t = v["tags"]
    if t["highway"] not in OK: continue
    ow = t.get("oneway") or ("yes" if t.get("junction") in ("roundabout","circular") else "no")
    ks = [(round(a,7),round(b,7)) for a,b in v["ll"]]
    for a, b in zip(ks, ks[1:]):
        AR[a,b] = (ow != "-1", t, v["id"]); AR[b,a] = (ow not in ("yes","1","true"), t, v["id"])
def auditar(nombre, coords):
    ks = [(round(la,7),round(lo,7)) for lo,la in coords]
    contra, priv, serv, fuera = Counter(), 0, 0, 0
    for a, b in zip(ks, ks[1:]):
        L = math.dist(xy(*a), xy(*b)); e = AR.get((a,b))
        if e is None: fuera += L; continue
        if not e[0]: contra[e[1].get("name","s/n")] += L
        if e[1].get("access") in ("private","no") : priv += L
        if e[1]["highway"] == "service": serv += L
    pares = Counter(zip(ks, ks[1:])); rep = 0; dev = 0
    for (a,b),n in pares.items():
        L = math.dist(xy(*a), xy(*b))
        if n > 1: rep += L*(n-1)
        if (b,a) in pares: dev += L/2
    tot = sum(math.dist(xy(*a), xy(*b)) for a,b in zip(ks,ks[1:]))
    print(f"{nombre[:62]:62} {tot/1000:5.1f}km contravía {sum(contra.values()):5.0f} privada {priv:4.0f} servicio {serv:4.0f} repite {rep:4.0f} va-y-vuelve {dev:4.0f} cruces {len(ks)-len(set(ks)):2} sin-dato {fuera:5.0f}", dict((k,round(x)) for k,x in contra.items() if x>40))
if __name__ == "__main__":
    for f in json.load(open("salida/alimentadores.geojson"))["features"]:
        if f["geometry"]["type"]=="LineString": auditar(f["properties"]["name"], f["geometry"]["coordinates"])
    for l, ts in json.load(open("datos/trazado.json")).items():
        if l not in ("L1","L7"):
            for t in ts: auditar(l+" "+t["titulo"], t["coords"])
