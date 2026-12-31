"""Ruta alternativa Portal del Norte → Calle 9 y nombres reales de las calles 36 y 56 junto a las Cra 21/22."""
import re
exec(open("05_huecos.py").read().split('AF = [')[0])
for t, pen in [("sin preferencia de nombres", [])]:
    a, b = nodo(7.1464,-73.1307), nodo(7.1367,-73.1316)
    r = nx.shortest_path(G, a, b, weight="l"); seq=[]
    for u,v in zip(r,r[1:]):
        d=G[u][v]
        if seq and seq[-1][0]==d["n"]: seq[-1][1]+=d["l"]
        else: seq.append([d["n"],d["l"]])
    print(t, f"{sum(x[1] for x in seq)/1000:.2f} km", " > ".join(f"{n} {l:.0f}" for n,l in seq if l>20))
cra=[v for v in V if v["tags"].get("name") in ("Carrera 21","Carrera 22") and v["mun"]=="Bucaramanga"]
from shapely.ops import unary_union, nearest_points
from pyproj import Transformer
inv=Transformer.from_crs(32618,4326,always_xy=True)
for num in ("36","56"):
    for c in ("Carrera 21","Carrera 22"):
        cg=unary_union([v["geom"] for v in cra if v["tags"]["name"]==c])
        res={}
        for v in V:
            n=v["tags"].get("name","")
            if v["mun"]=="Bucaramanga" and re.search(rf"calle {num}(\b|$)", n, re.I):
                p,q=nearest_points(cg,v["geom"]); d=p.distance(q)
                if d<res.get(n,(1e9,))[0]: res[n]=(d,inv.transform(p.x,p.y)[::-1])
        print(num, c, {n:(round(d), [round(x,4) for x in ll]) for n,(d,ll) in res.items()})
