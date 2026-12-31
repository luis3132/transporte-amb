import json, re
from shapely.geometry import LineString, Point
from pyproj import Transformer
from comun import xy, vias
inv = Transformer.from_crs(32618, 4326, always_xy=True)
def ll(p):
    o, a = inv.transform(p.x, p.y); return round(a, 6), round(o, 6)
m1 = LineString([xy(a, o) for o, a in json.load(open("datos/trazado.json"))["L1"][0]["coords"]])
# Punto de la Calle 200 del lado del portal (occidente del monorriel), a unos 60 m de él
cand = []
for v in vias():
    if v["tags"].get("name") != "Calle 200": continue
    g = LineString([xy(*p) for p in v["ll"]])
    for s in range(0, int(g.length), 5):
        p = g.interpolate(s); la, lo = ll(p)
        if -73.0945 < lo < -73.0920 and 55 <= m1.distance(p) <= 65: cand.append((lo, la, p))
lo, la, p = min(cand, key=lambda c: c[0])
M = ll(m1.interpolate(m1.project(p)))
print("Calle 200", la, lo, "| M1", M, "|", round(m1.distance(p)), "m")
def sub(ruta, patron, nuevo, n):
    s = open(ruta).read(); s, k = re.subn(patron, nuevo, s); assert k == n, (ruta, patron, k); open(ruta, "w").write(s)
sub("10_trazado.py", r'portal = cercano\([\d.]+, -[\d.]+, \["Calle 200"\], D\)', f'portal = cercano({la}, {lo}, ["Calle 200"], D)', 1)
sub("anclas.py", r'\("Papi Quiero Piña", [\d.]+, -[\d.]+\)', f'("Papi Quiero Piña", {M[0]}, {M[1]})', 1)
sub("13_estaciones.py", r'True, \(7\.0608\d*, -73\.094\d*\)\)', f'True, ({la}, {lo}))', 1)
sub("10_trazado.py", r'\[cercano\(7\.1078, -73\.1161, \["Diagonal 15"\]\)', '[cercano(7.1078, -73.1161, ["Diagonal 15"], D)', 1)
sub("10_trazado.py", r'\(7\.1220, -73\.1240\), \(7\.1389, -73\.1215\)\], False\),', '(7.1220, -73.1240), (7.1389, -73.1215)], "dirigido"),', 1)
