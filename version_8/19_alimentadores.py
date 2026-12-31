"""Alimentadores (AB Bucaramanga, AF Floridablanca, AP Piedecuesta) y padrón P1 de La Cumbre.
Ida y vuelta respetando el sentido de las vías. Ningún alimentador puede compartir más de 2 km (por sentido)
con monorriel o tranvía: se evitan esos corredores, se termina en la estación que menos los pise y, si aun así
pasa del límite, la ruta se descarta. Salida: salida/alimentadores.geojson y datos/alimentadores.json."""
import contextlib, io, itertools, json, math
import networkx as nx
from pyproj import Transformer
from shapely.geometry import LineString, Point
from shapely.ops import unary_union
from shapely.prepared import prep
from comun import *

ns = {"__name__": "x"}; exec(open("10_trazado.py").read().split("# ---------- separador")[0], ns)
D, XY = ns["D"], ns["XY"]
al = {"__name__": "x"}
with contextlib.redirect_stdout(io.StringIO()):
    exec(open("18_alimentadoras.py").read(), al)
buscar, MZ, LIBRE = al["buscar"], al["MZ"], al["LIBRE"]
_inv = Transformer.from_crs(32618, 4326, always_xy=True)

troncal = unary_union([LineString([xy(la, lo) for lo, la in f["geometry"]["coordinates"]])
                       for c in ("M1", "TVF1", "TVB1", "TVB2", "TVG1", "TVB3")
                       for f in json.load(open(f"salida/{c}.geojson"))["features"]
                       if f["geometry"]["type"] == "LineString"]).buffer(60)
_t = prep(troncal)
for a, b, d in D.edges(data=True):
    d["w"] = d["l"] * (5 if _t.contains(Point((XY[a][0] + XY[b][0]) / 2, (XY[a][1] + XY[b][1]) / 2)) else 1)

E = json.load(open("datos/estaciones.json"))["estaciones"]
NODOS = list(max(nx.strongly_connected_components(D), key=len))
def nodo(p): return min(NODOS, key=lambda n: math.dist(XY[n], p))
def pos(e): return xy(e["lat"], e["lon"])
RIEL = [e for e in E if e["linea"] in ("L1", "L2", "L3", "L4", "L5", "L8")]
NOD_E = {(e["linea"], e["nombre"], e["sentido"]): nodo(pos(e)) for e in RIEL}
_cache = {}
def tramo(a, b):
    if (a, b) not in _cache:
        _cache[a, b] = nx.shortest_path(D, a, b, weight="w")
    return _cache[a, b]
def camino(pts):
    c = [pts[0]]
    for a, b in zip(pts, pts[1:]):
        c += tramo(a, b)[1:]
    return c
def linea(c): return LineString([XY[n] for n in c])

B, F, P = "Bucaramanga", "Floridablanca", "Piedecuesta"
ALIM = [  # zona, barrios que sirve (nombre visible = último)
 (B, ["Dangond", "Porvenir"]),
 (B, ["Coomultrasan", "Cristal Alto", "Cristal Bajo"]),
 (B, ["La Joya", "Sotomayor", "Terrazas"]),
 (F, ["Lagos", "Limoncito", "Altamira"]),
 (F, ["Versalles", "La Paz"]),
 (F, ["Caldas", "El Reposo"]),
 (P, ["Hoyo Grande", "Portal del Valle", "Tejaditos"]),
 (P, ["Chacarita", "Campo Verde", "La Feria"]),
 (P, ["La Argentina", "Refugio"]),
 (P, ["Sede Guatiguará", "Nueva Colombia"]),
]
PREFIJO = {B: "AB", F: "AF", P: "AP"}
COLORES = ["#00695C", "#5D4037", "#283593", "#EF6C00", "#558B2F", "#6A1B9A", "#0277BD", "#AD1457", "#827717", "#37474F"]

def evaluar(seq):
    res = []
    for s in (seq, seq[::-1]):
        g = linea(camino(s))
        res.append((g, g.length / 1000, g.intersection(troncal).length / 1000))
    return res

rutas, descartadas = [], []
for mun, barrios in ALIM:
    q = [buscar(b, mun) for b in barrios]
    nq = [nodo(p) for p in q]
    cand = sorted(RIEL, key=lambda e: min(math.dist(pos(e), p) for p in q))[:8]
    ops = []
    for e in cand:
        n = NOD_E[e["linea"], e["nombre"], e["sentido"]]
        for orden in (nq, nq[::-1]):
            r = evaluar([n] + orden)
            exceso = max(0, max(x[2] for x in r) - 2)
            ops.append((exceso, r[0][1] + r[1][1] + 2 * (r[0][2] + r[1][2]), e, [n] + orden, r))
    exceso, _, e, seq, r = min(ops, key=lambda o: (o[0], o[1]))
    (rutas if exceso == 0 else descartadas).append((mun, barrios, e, seq, r))

# ---------- padrón de La Cumbre: monorriel ↔ barrios ↔ tranvía de la Transversal Oriental ----------
centro = buscar("La Cumbre", F)
objetivo = {i for i in LIBRE if math.dist(MZ[i][0], centro) <= 1300}
cands = [n for n in NODOS[::4] if math.dist(XY[n], centro) <= 1300]
puntos, resto = [], set(objetivo)
while len(puntos) < 7 and resto:
    gana = lambda n: sum(MZ[i][1] for i in resto if math.dist(MZ[i][0], XY[n]) <= 350)
    mejor = max(cands, key=gana)
    if gana(mejor) < 1500: break
    puntos.append(mejor)
    resto -= {i for i in resto if math.dist(MZ[i][0], XY[mejor]) <= 350}
villabel, santa = nodo(buscar("Villabel", F)), nodo(buscar("Santa Ana", F))     # entrada fija desde el monorriel
def largo(a, b): return linea(tramo(a, b)).length if a != b else 0
mono = sorted([e for e in RIEL if e["linea"] == "L1"], key=lambda e: math.dist(pos(e), XY[villabel]))[:4]
tran = sorted([e for e in RIEL if e["linea"] == "L2"], key=lambda e: math.dist(pos(e), centro))[:4]
N = lambda e: NOD_E[e["linea"], e["nombre"], e["sentido"]]
M = {(a, b): 0 if a == b else largo(a, b) for a in puntos + [santa] for b in puntos + [N(e) for e in tran]}
em = min(mono, key=lambda e: largo(N(e), villabel))
def coste(s): return sum(M[a, b] for a, b in zip(s, s[1:]))
mejor = None
for perm in itertools.permutations(puntos):
    t = min(tran, key=lambda e: M[perm[-1], N(e)])
    c = M[santa, perm[0]] + coste(perm) + M[perm[-1], N(t)]
    if mejor is None or c < mejor[0]: mejor = (c, t, list(perm))
_, et, orden = mejor
pseq = [N(em), villabel, santa] + orden + [N(et)]
padron = (F, None, (em, et), pseq, evaluar(pseq))

def paradas(g):
    k = max(1, round(g.length / 350))
    return [g.interpolate(i * g.length / k) for i in range(k + 1)]
def gente(rs):
    ps = [(p.x, p.y) for g, _, _ in rs for p in paradas(g)]
    return {i for i in LIBRE if any(math.dist(MZ[i][0], p) <= 500 for p in ps)}

lista = [("P1", "#C2185B", f"Padrón La Cumbre: {padron[2][0]['nombre']} (monorriel) ↔ {padron[2][1]['nombre']} (TVF1)", "padrón", padron)]
cuenta = {}
for k, r in enumerate(sorted(rutas, key=lambda r: (PREFIJO[r[0]], -sum(MZ[i][1] for i in gente(r[4]))))):
    pre = PREFIJO[r[0]]; cuenta[pre] = cuenta.get(pre, 0) + 1
    lista.append((f"{pre}{cuenta[pre]}", COLORES[k % len(COLORES)], f"{r[1][-1]} ↔ {r[2]['nombre']}", "alimentador", r))

feats, res, total = [], {}, set()
for cod, color, nombre, tipo, (mun, barrios, fin, seq, rs) in lista:
    for sentido, (g, km, comp) in zip(("ida", "vuelta"), rs):
        feats.append({"type": "Feature", "properties": {"name": f"{cod} · {nombre} ({sentido})",
            "description": f"{tipo.capitalize()} propuesto. Trazado preliminar.",
            "_umap_options": {"color": color, "weight": 4.5 if tipo == "padrón" else 3, "opacity": 0.9}},
            "geometry": {"type": "LineString", "coordinates": [list(_inv.transform(*c)) for c in g.coords]}})
    for i, q in enumerate(paradas(rs[0][0])):
        feats.append({"type": "Feature", "properties": {"name": f"{cod} · paradero {i + 1}", "description": nombre,
            "_umap_options": {"color": color, "iconSize": 8}},
            "geometry": {"type": "Point", "coordinates": list(_inv.transform(q.x, q.y))}})
    u = gente(rs); total |= u
    res[cod] = {"nombre": nombre, "tipo": tipo, "color": color, "km_ida": round(rs[0][1], 1), "km_vuelta": round(rs[1][1], 1),
                "compartido_km": round(max(x[2] for x in rs), 1), "ganan": round(sum(MZ[i][1] for i in u))}
    print(cod, res[cod])
for mun, barrios, e, seq, rs in descartadas:
    print("DESCARTADA", mun, barrios, "mejor opción comparte", round(max(x[2] for x in rs), 1), "km;",
          "gente", round(sum(MZ[i][1] for i in gente(rs))))
v = buscar("Villabel", F)
objetivo |= {i for i in LIBRE if math.dist(MZ[i][0], v) <= 400}
cum = lambda u: round(sum(MZ[i][1] for i in u & objetivo))
print("La Cumbre sin estación:", cum(objetivo), "| a 500 m del padrón:", cum(gente(padron[4])))
gan = round(sum(MZ[i][1] for i in total))
base = json.load(open("datos/estaciones.json"))["cobertura"]["2026"]
print("cobertura", base, "→", base + gan, f"{100 * (base + gan) / 1304153:.1f}%")
json.dump({"rutas": res, "ganan": gan, "cobertura": base + gan,
           "descartadas": [[m, b] for m, b, *_ in descartadas]}, open("datos/alimentadores.json", "w"), ensure_ascii=False)
json.dump({"type": "FeatureCollection", "features": feats}, open("salida/alimentadores.geojson", "w"), ensure_ascii=False)
