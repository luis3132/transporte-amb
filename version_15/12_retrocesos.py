"""Detecta tramos donde una línea vuelve sobre sí misma."""
import json, math
from shapely.geometry import LineString
from comun import DATOS, xy
for l, ts in json.loads((DATOS/"trazado.json").read_text()).items():
    for t in ts:
        g = LineString([xy(la, lo) for lo, la in t["coords"]])
        P = [g.interpolate(s) for s in range(0, int(g.length), 20)]
        rep = [i*20 for i,p in enumerate(P) if any(abs(i-j) > 12 and p.distance(q) < 18 for j,q in enumerate(P))]
        if rep:
            zonas=[[rep[0],rep[0]]]
            for s in rep[1:]:
                if s-zonas[-1][1] <= 60: zonas[-1][1]=s
                else: zonas.append([s,s])
            for a,b in zonas:
                p=g.interpolate((a+b)/2); i=min(range(len(t["coords"])), key=lambda k: math.dist(xy(t["coords"][k][1],t["coords"][k][0]),(p.x,p.y)))
                print(l, t["titulo"], f"km {a/1000:.2f}-{b/1000:.2f}", t["coords"][i][::-1])
