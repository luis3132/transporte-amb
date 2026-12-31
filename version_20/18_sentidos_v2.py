"""Sentidos de las calles pedidas y puentes entre la Calle 30 y la Av. Los Caneyes (Girón)."""
import collections, math, re
from shapely.geometry import Point
from comun import *
V = vias()
def sentido(n, mun, box):
    r = collections.Counter()
    for v in V:
        if v["tags"].get("name") != n or v["mun"] != mun: continue
        a, z = v["ll"][0], v["ll"][-1]
        if not (box[0] < a[0] < box[1] and box[2] < a[1] < box[3]): continue
        o = v["tags"].get("oneway")
        if o not in ("yes", "-1"): r["doble/sin etiqueta"] += v["geom"].length; continue
        dla, dlo = z[0]-a[0], z[1]-a[1]
        d = ("N" if dla > 0 else "S") if abs(dla) > abs(dlo) else ("E" if dlo > 0 else "O")
        if o == "-1": d = dict(N="S", S="N", E="O", O="E")[d]
        r[d] += v["geom"].length
    print(f"  {n} ({mun}):", {k: round(x) for k, x in r.items()})
F=(7.055,7.070,-73.095,-73.078); P=(7.080,7.095,-73.120,-73.104); C=(7.104,7.114,-73.122,-73.104); B=(7.130,7.142,-73.132,-73.115)
for n in ("Calle 5","Calle 6"): sentido(n,"Floridablanca",F)
for n in ("Avenida Calle 105","Calle 104","Calle 89","Carrera 25","Carrera 23"): sentido(n,"Bucaramanga",P)
for n in ("Avenida Calle 56","Calle 55","Calle 54"): sentido(n,"Bucaramanga",C)
for n in ("Calle 10","Calle 11"): sentido(n,"Bucaramanga",B)
print("== puentes en el centro de Girón")
c = Point(*xy(7.0668,-73.1665))
for v in V:
    t = v["tags"]
    if t.get("bridge") and t["highway"] not in ("footway","path","steps") and v["geom"].distance(c) < 900:
        print("  ", t.get("name","(sin nombre)"), t.get("bridge:name",""), t["highway"], t.get("oneway"), [round(x,4) for x in v["ll"][0]], [round(x,4) for x in v["ll"][-1]], f"{v['geom'].length:.0f} m")
print("== Calle 56 cerca de la Cra 33: nodos comunes")
def nodos(n): return {p for v in V if v["tags"].get("name")==n and v["mun"]=="Bucaramanga" for p in v["ll"]}
for a in ("Avenida Calle 56","Salida a Avenida Calle 56","Calle 56"):
    print("  ", a, [(round(p[0],4), round(p[1],4)) for p in nodos(a)&nodos("Avenida Carrera 33")])
