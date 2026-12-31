"""Verifica que las vías de cada línea conecten en el orden del documento; sentidos de Cra 21/22."""
import collections, math
from shapely.geometry import Point
from shapely.ops import unary_union, nearest_points, transform
from comun import *
from pyproj import Transformer
inv = Transformer.from_crs(32618, 4326, always_xy=True)
V = vias()
def ll(p):
    lo, la = inv.transform(p.x, p.y); return f"{la:.4f},{lo:.4f}"
def sel(nombres, muns=None):
    return [v for v in V if v["tags"].get("name") in nombres and (muns is None or v["mun"] in muns)]
def une(a, b):
    ga, gb = unary_union([v["geom"] for v in a]), unary_union([v["geom"] for v in b])
    p, q = nearest_points(ga, gb); return p.distance(q), p
B, F, G = ["Bucaramanga"], ["Floridablanca"], ["Girón"]
RUTAS = {
 "L1": [("Autopista Chimitá",["Autopista Chimitá"],B),("Av. Café Madrid",["Avenida Café Madrid"],B),("Av. Cra 15/Cra 15",["Avenida Carrera 15","Carrera 15"],B),("Diagonal 15",["Diagonal 15"],B),("Viaducto García Cadena",["Viaducto García Cadena"],None),("Aut. Floridablanca",["Autopista Floridablanca"],None),("Aut. Piedecuesta",["Autopista Piedecuesta"],None)],
 "L2": [("Transv. Oriental",["Transversal Oriental"],None),("Viaducto La Flora",["Viaducto La Flora"],None),("Cra 33",["Avenida Carrera 33","Carrera 33"],B),("Calle 14",["Calle 14","Avenida Calle 14"],B),("Cra 30",["Carrera 30","Avenida Carrera 30"],B),("Calle 10",["Calle 10","Avenida Calle 10"],B),("Cra 17",["Carrera 17","Avenida Carrera 17"],B),("Calle 9",["Calle 9"],B),("Cra 15",["Carrera 15","Avenida Carrera 15"],B)],
 "L3": [("Calle 105",["Calle 105","Avenida Calle 105"],B),("Transv. Central",["Transversal Central"],B),("Av. Samanes",["Avenida Samanes"],B),("Diagonal 15",["Diagonal 15"],B)],
 "L5": [("Diagonal 15",["Diagonal 15"],B),("Aut. Girón",["Autopista Girón"],None),("Calle 43",["Calle 43"],G),("Cra 26",["Carrera 26","Avenida Carrera 26"],G)],
}
for l, r in RUTAS.items():
    print("==", l)
    for (na, a, ma), (nb, b, mb) in zip(r, r[1:]):
        d, p = une(sel(a, ma), sel(b, mb)); print(f"  {na} -> {nb}: {'CONECTA' if d < 1 else f'HUECO {d:.0f} m'} en {ll(p)}")
print("== Extensión (lat/lon mín-máx) y clases")
for n, a, m in [("Transversal Central",["Transversal Central"],B),("Av. Samanes",["Avenida Samanes"],B),("Calle 105",["Calle 105","Avenida Calle 105"],B),("Transv. Oriental",["Transversal Oriental"],None),("Av Café Madrid",["Avenida Café Madrid"],B),("Aut. Chimitá",["Autopista Chimitá"],None)]:
    xs = sel(a, m); pts = [c for v in xs for c in v["ll"]]
    print(f"  {n}: lat {min(p[0] for p in pts):.4f}..{max(p[0] for p in pts):.4f} lon {min(p[1] for p in pts):.4f}..{max(p[1] for p in pts):.4f}", dict(collections.Counter(v['tags']['highway'] for v in xs)), {v['tags'].get('ref') for v in xs})
print("== Sentido de Cra 21 y Cra 22 (Bucaramanga, lat 7.105-7.140)")
for c in ("21","22"):
    r = collections.Counter()
    for v in sel([f"Carrera {c}", f"Avenida Carrera {c}"], B):
        a, z = v["ll"][0], v["ll"][-1]
        if not 7.105 < a[0] < 7.140: continue
        o = v["tags"].get("oneway"); d = "norte" if z[0] > a[0] else "sur"
        if o == "-1": d = "sur" if d == "norte" else "norte"
        r[d if o in ("yes","-1") else "doble/sin etiqueta"] += v["geom"].length
    print(" ", c, {k: f"{x/1000:.2f} km" for k, x in r.items()})
print("== Vías (no peatonales) cerca de puntos sin resolver")
for n, la, lo, rad in [("Colorados",7.1762,-73.1363,700),("Café Madrid",7.1631,-73.1403,500),("Centroabastos",7.1028,-73.1672,500),("Chimitá",7.0951,-73.1697,400),("Avisin",7.1234,-73.1582,300)]:
    p = Point(*xy(la, lo)); c = {}
    for v in V:
        t = v["tags"]
        if t["highway"] in ("footway","path","steps","service","track","cycleway","pedestrian","residential","living_street","unclassified"): continue
        d = v["geom"].distance(p); k = (t.get("name") or "(sin nombre)", t["highway"], t.get("ref",""), v["mun"])
        if d < rad and d < c.get(k, 1e9): c[k] = d
    print(" ", n, [f"{k[0]} [{k[1]} {k[2]}] {k[3]} {d:.0f}m" for k, d in sorted(c.items(), key=lambda x: x[1])[:7]])
