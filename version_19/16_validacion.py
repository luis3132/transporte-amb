"""Cifras de validación para el informe."""
import json, math, collections
from shapely.geometry import LineString, Point
from shapely.ops import polygonize, unary_union
from comun import *
exec(open("10_trazado.py").read().split("# ---------- separador")[0].replace("V = vias()", "V = vias()", 1))
T = json.loads((DATOS/"trazado.json").read_text()); S = json.loads((DATOS/"estaciones.json").read_text())
src = open("10_trazado.py").read()
ns = {"__name__": "x"}; exec(src, ns)
permit = {l: {t[0]: t[1] for t in ts} for l, ts in ns["definir"]().items()}
todas = [(v["tags"].get("name") or "(sin nombre)", v["geom"]) for v in V if v["tags"]["highway"] not in EXCLUIR]
from shapely.strtree import STRtree
A = STRtree([g for _, g in todas])
print("== vértices a más de 15 m de una vía con nombre esperado")
for l, ts in T.items():
    for t in ts:
        esp = [v["geom"] for v in V if v["tags"].get("name") in permit[l][t["titulo"]]]; E = STRtree(esp)
        c = collections.Counter(); tot = 0
        for lo, la in t["coords"]:
            p = Point(*xy(la, lo)); tot += 1
            if esp[E.nearest(p)].distance(p) > 15: c[todas[A.nearest(p)][0]] += 1
        if c: print(l, t["titulo"], f"{sum(c.values())}/{tot}", dict(c.most_common(5)))
        else: print(l, t["titulo"], f"0/{tot}")
print("== separación entre estaciones (m), por trazo")
for l, ts in T.items():
    for t in ts:
        g = LineString([xy(la, lo) for lo, la in t["coords"]])
        st = sorted((g.project(Point(*xy(e["lat"], e["lon"]))), e["nombre"]) for e in S["estaciones"]
                    if e["linea"] == l and g.distance(Point(*xy(e["lat"], e["lon"]))) < 25)
        gaps = [(b[0]-a[0], a[1], b[1]) for a, b in zip(st, st[1:])]
        if gaps:
            mx, mn = max(gaps), min(gaps)
            lim = {"L1": 1500, "L6": 800}.get(l, 800)
            print(l, t["titulo"], f"máx {mx[0]:.0f} ({mx[1]} → {mx[2]}); mín {mn[0]:.0f} ({mn[1]} → {mn[2]}); sobre el máximo: {[(round(d), a, b) for d, a, b in gaps if d > lim+50]}")
P = json.loads((DATOS/"pendientes.json").read_text())
print("== pendientes")
for l, xs in P.items():
    print(l, len(xs), [(x[0][:20], f"km {x[1]/1000:.1f}", f"{x[2]:.0f}%", [round(c, 4) for c in x[3]][::-1]) for x in sorted(xs, key=lambda x: -abs(x[2]))[:4]])
print("== comunas / divisiones en OSM")
L = [r for r in cargar("osm_limites") if r["tags"].get("admin_level") in ("8","9","10")]
print(collections.Counter(r["tags"]["admin_level"] for r in L))
M = [(xy(f["attributes"]["LATITUD"] or 0, f["attributes"]["LONGITUD"] or 0), f) for f in cargar("dane_manzanas")]
pts = []
for f in cargar("dane_manzanas"):
    r = f["geometry"]["rings"][0]; pts.append((Point(*xy(sum(p[1] for p in r)/len(r), sum(p[0] for p in r)/len(r))), f["attributes"]["TP27_PERSO"] or 0))
PT = STRtree([p for p, _ in pts])
for r in L:
    ls = [LineString([xy(p["lat"], p["lon"]) for p in m["geometry"]]) for m in r.get("members", []) if m.get("role") == "outer" and m.get("geometry")]
    pol = list(polygonize(unary_union(ls)))
    if not pol: continue
    u = unary_union(pol); ids = [i for i in PT.query(u) if u.contains(pts[i][0])]
    hab = sum(pts[i][1] for i in ids)
    if hab > 5000: print(f"  {r['tags'].get('name')}: {hab:,.0f} hab, {hab/(u.area/1e4):.0f} hab/ha")
