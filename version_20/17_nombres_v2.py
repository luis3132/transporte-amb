"""Localiza en OSM las calles y lugares de los cambios pedidos el 31-dic."""
import collections, json, re
from comun import *
V = vias()
def rep(titulo, pat, la, lo, r=1500, mun=None):
    from shapely.geometry import Point
    c = Point(*xy(la, lo)); G = collections.defaultdict(list)
    for v in V:
        n = v["tags"].get("name", "")
        if re.search(pat, n, re.I) and v["geom"].distance(c) < r: G[(n, v["mun"])].append(v)
    print(f"== {titulo}")
    for (n, m), xs in sorted(G.items()):
        pts = [p for v in xs for p in v["ll"]]
        print(f"   {n} [{m}] lat {min(p[0] for p in pts):.4f}..{max(p[0] for p in pts):.4f} lon {min(p[1] for p in pts):.4f}..{max(p[1] for p in pts):.4f} "
              f"ow={dict(collections.Counter(v['tags'].get('oneway') for v in xs))} {dict(collections.Counter(v['tags']['highway'] for v in xs))}")
rep("Floridablanca calles 5 y 6", r"^(avenida )?calle [56]$", 7.0622, -73.0885, 700)
rep("Provenza", r"^(avenida )?(calle (89|104|105)|carrera (23|24|25|26|27))$", 7.0870, -73.1120, 700)
rep("Calle 56 hasta la 33", r"^(avenida |salida a avenida )?(calle 5[4-8]|carrera 33)$", 7.1100, -73.1120, 700)
rep("Girón puente, avenidas y rotondas", r"hoyo|caliente|cane?yes|cayenes|arenales|villa ?mil|centro hist|carrera (19|23|26|27)$|calle (14|30|43|44)$", 7.0700, -73.1690, 1600)
rep("Girón rotondas (todas)", r"rotonda|puente|glorieta", 7.0700, -73.1690, 1600)
for e in cargar("osm_equipamientos"):
    t = e.get("tags", {}); n = t.get("name", "")
    if re.search(r"portal de la uis|estaci[oó]n uis|cristo rey|portal provenza|provenza|papi quiero|villa ?mil|arenales", n, re.I):
        c = e.get("center", e); print("  eq:", n, t.get("amenity") or t.get("leisure") or t.get("public_transport"), round(c["lat"], 5), round(c["lon"], 5))
for v in V:
    n = v["tags"].get("name", "")
    if re.search(r"portal provenza|papi quiero|portal de la uis", n, re.I):
        print("  via:", n, v["tags"]["highway"], v["ll"][0], v["ll"][-1])
