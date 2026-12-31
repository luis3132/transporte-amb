"""Traza los alimentadores y el padrón de La Cumbre: ida y vuelta respetando el sentido de las vías (grafo D),
paraderos cada ~400 m y cobertura real a 500 m. Salida: salida/alimentadores.geojson y datos/alimentadores.json."""
import json, math
import networkx as nx
ns = {"__name__": "x"}; exec(open("10_trazado.py").read().split("# ---------- separador")[0], ns)
D, XY = ns["D"], ns["XY"]
al = {"__name__": "x"}
import contextlib, io
with contextlib.redirect_stdout(io.StringIO()):
    exec(open("18_alimentadoras.py").read(), al)
buscar, MZ, LIBRE = al["buscar"], al["MZ"], al["LIBRE"]
from comun import *
_inv = __import__("pyproj").Transformer.from_crs(32618, 4326, always_xy=True)

E = json.load(open("datos/estaciones.json"))["estaciones"]
def est(linea, nombre):
    e = next(e for e in E if e["linea"] == linea and e["nombre"] == nombre)
    return xy(e["lat"], e["lon"])

fuerte = max(nx.strongly_connected_components(D), key=len)
NODOS = list(fuerte)
def nodo(p): return min(NODOS, key=lambda n: math.dist(XY[n], p))

B, F, P = "Bucaramanga", "Floridablanca", "Piedecuesta"
# código, nombre, tipo, municipio, [puntos en orden: ("E", línea, estación) o nombre de barrio]
R = [
 ("P1", "Padrón La Cumbre: Lagos ↔ Zapamanga", "padrón", F, [("E","L1","Lagos"), "Bellavista", "Villabel", "La Cumbre", "Santa Ana", "La Castellana", ("E","L2","Zapamanga VII")]),
 ("A1", "Tejaditos ↔ Paseo del Puente", "alimentador", P, [("E","L1","Paseo del Puente"), "Hoyo Grande", "Portal del Valle", "Tejaditos"]),
 ("A2", "La Feria ↔ Puerto Madero", "alimentador", P, [("E","L1","Puerto Madero"), "Chacarita", "Campo Verde", "La Feria"]),
 ("A3", "El Refugio ↔ Piedecuesta Norte", "alimentador", P, [("E","L1","Piedecuesta Norte (Delacuesta)"), "La Argentina", "Refugio"]),
 ("A4", "Nueva Colombia ↔ Piedecuesta Norte", "alimentador", P, [("E","L1","Piedecuesta Norte (Delacuesta)"), "Sede Guatiguará", "Nueva Colombia"]),
 ("A6", "Porvenir ↔ TVB1", "alimentador", B, [("E","L3","El Rocío"), "Dangond", "Porvenir", ("E","L3","Quebrada La Iglesia II")]),
 ("A7", "Cristal Bajo ↔ INEM", "alimentador", B, [("E","L3","INEM"), "Coomultrasan", "Cristal Alto", "Cristal Bajo"]),
 ("A8", "Altamira ↔ Lagos", "alimentador", F, [("E","L1","Lagos"), "Lagos", "Limoncito", "Altamira"]),
 ("A9", "La Paz ↔ Lagos", "alimentador", F, [("E","L1","Lagos"), "Versalles", "La Paz"]),
 ("A10", "El Reposo ↔ Villaluz", "alimentador", F, [("E","L2","Villaluz"), "Caldas", "El Reposo"]),
 ("A11", "La Joya ↔ Terrazas", "alimentador", B, [("E","L8","Campo Hermoso"), "La Joya", "Sotomayor", "Terrazas", ("E","L2","Cra 33 × Calle 56")]),
]

def camino(pts):
    c = [pts[0]]
    for a, b in zip(pts, pts[1:]):
        c += nx.shortest_path(D, a, b, weight="l")[1:]
    return c

def cerca(puntos, r=500):
    return {i for i in LIBRE if any(math.dist(MZ[i][0], q) <= r for q in puntos)}

feats, res, total = [], {}, set()
for cod, nombre, tipo, mun, pts in R:
    color = "#C2185B" if tipo == "padrón" else "#455A64"
    nod = [nodo(est(p[1], p[2])) if isinstance(p, tuple) else nodo(buscar(p, mun)) for p in pts]
    paradas, km = [], {}
    for sentido, seq in (("ida", nod), ("vuelta", nod[::-1])):
        c = camino(seq)
        g = LineString([XY[n] for n in c])
        km[sentido] = g.length / 1000
        k = max(1, round(g.length / 400))
        ps = [g.interpolate(i * g.length / k) for i in range(k + 1)]
        paradas += [(q.x, q.y) for q in ps]
        if sentido == "ida": idap = ps
        feats.append({"type": "Feature", "properties": {"name": f"{cod} · {nombre} ({sentido})",
                      "description": f"{tipo.capitalize()} propuesto. Trazado preliminar.",
                      "_umap_options": {"color": color, "weight": 4 if tipo == "padrón" else 2.5, "opacity": 0.9}},
                      "geometry": {"type": "LineString", "coordinates": [list(_inv.transform(*XY[n])) for n in c]}})
    for i, q in enumerate(idap):
        feats.append({"type": "Feature", "properties": {"name": f"{cod} · paradero {i + 1}", "description": nombre,
                      "_umap_options": {"color": color, "iconSize": 8}},
                      "geometry": {"type": "Point", "coordinates": list(_inv.transform(q.x, q.y))}})
    u = cerca(paradas); total |= u
    res[cod] = {"nombre": nombre, "tipo": tipo, "km_ida": round(km["ida"], 1), "km_vuelta": round(km["vuelta"], 1),
                "paraderos": len(idap), "ganan": round(sum(MZ[i][1] for i in u))}
    print(cod, res[cod], "| barrio→vía máx", round(max(math.dist(XY[n], buscar(p, mun)) for p, n in zip(pts, nod) if isinstance(p, str))), "m")
gan = round(sum(MZ[i][1] for i in total))
base = json.load(open("datos/estaciones.json"))["cobertura"]["2026"]
print("suman sin repetir", gan, "| cobertura", base, "→", base + gan, f"{100 * (base + gan) / 1304153:.1f}%")
json.dump({"rutas": res, "ganan": gan, "cobertura": base + gan}, open("datos/alimentadores.json", "w"), ensure_ascii=False)
json.dump({"type": "FeatureCollection", "features": feats}, open("salida/alimentadores.geojson", "w"), ensure_ascii=False)
