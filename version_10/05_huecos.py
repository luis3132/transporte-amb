"""Ruta de prueba por los huecos, penalizando vías fuera de la lista, para saber qué calles los rellenan."""
import networkx as nx
from shapely.geometry import Point
from comun import *
V = vias()
EXCL = {"footway","path","steps","cycleway","pedestrian","track","proposed","construction","corridor","platform"}
G = nx.Graph()
for v in V:
    t = v["tags"]
    if t["highway"] in EXCL: continue
    pts = [xy(*p) for p in v["ll"]]
    for a, b in zip(pts, pts[1:]):
        k = (round(a[0],1), round(a[1],1)); j = (round(b[0],1), round(b[1],1))
        G.add_edge(k, j, l=Point(a).distance(Point(b)), n=t.get("name") or f"(sin nombre, {t['highway']})", br=t.get("bridge"), h=t["highway"])
G = G.subgraph(max(nx.connected_components(G), key=len))
def nodo(la, lo, nombres=None):
    p = xy(la, lo)
    cand = [n for n in G if not nombres or any(d["n"] in nombres for d in G[n].values())]
    return min(cand, key=lambda n: (n[0]-p[0])**2 + (n[1]-p[1])**2)
def ruta(titulo, a, b, lista):
    pa, pb = nodo(a[0], a[1], lista), nodo(b[0], b[1], lista)
    r = nx.shortest_path(G, pa, pb, weight=lambda u,v,d: d["l"]*(1 if d["n"] in lista else 4))
    seq = []
    for u, v in zip(r, r[1:]):
        d = G[u][v]
        if seq and seq[-1][0] == d["n"]: seq[-1][1] += d["l"]
        else: seq.append([d["n"], d["l"]])
    print(f"== {titulo} ({sum(s[1] for s in seq)/1000:.2f} km):", " > ".join(f"{n} [{l:.0f} m]" for n, l in seq if l > 15))
AF = ["Autopista Floridablanca"]
ruta("L1 Colorados→Café Madrid", (7.1762,-73.1363), (7.1588,-73.1420), ["Vía Bucaramanga - Rionegro","Autopista Chimitá","Autopista La Cemento - Vijagual","Avenida Café Madrid"])
ruta("L1 Puerta del Sol (Diag.15→Viaducto)", (7.1090,-73.1180), (7.0960,-73.1106), ["Diagonal 15","Viaducto García Cadena","Autopista Floridablanca"])
ruta("L2 Cra 33→Calle 14→Cra 30", (7.1250,-73.1130), (7.1367,-73.1175), ["Avenida Carrera 33","Carrera 33","Calle 14","Avenida Calle 14","Carrera 30","Avenida Carrera 30"])
ruta("L3 Central→Samanes→La Isla", (7.0990,-73.1210), (7.1078,-73.1161), ["Transversal Central","Avenida Samanes","Diagonal 15"])
ruta("L5 Puerta del Sol→Aut. Girón", (7.1061,-73.1137), (7.0887,-73.1334), ["Diagonal 15","Autopista Girón"])
ruta("L5 Calle 43→Cra 26→Parque Girón", (7.0763,-73.1680), (7.0675,-73.1694), ["Calle 43","Carrera 26","Avenida Carrera 26"])
ruta("L6 Hotel San Juan→Avisin", (7.0852,-73.1605), (7.1234,-73.1582), ["Autopista Chimitá","Autopista Girón"])
ruta("L1 Piedecuesta→Paseo del Puente", (7.0023,-73.0554), (6.9755,-73.0468), ["Autopista Piedecuesta"])
