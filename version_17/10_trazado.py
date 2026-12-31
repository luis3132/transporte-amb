"""Enruta cada línea sobre OSM, aplica el separador en dobles calzadas y valida la desviación.

Salida: datos/trazado.json
"""
import json
import math

import networkx as nx
from shapely.geometry import LineString, Point
from shapely.strtree import STRtree

from comun import DATOS, vias, xy, _T
from anclas import ANCLAS

V = vias()
EXCLUIR = {"footway", "path", "steps", "cycleway", "pedestrian", "track", "proposed",
           "construction", "corridor", "platform", "bus_stop"}

PEATONALES = {"Carrera 26", "Calle 30"}  # el tranvía a Girón entra por tramos peatonales
G = nx.Graph()      # sin sentido (tranvías, monorriel)
D = nx.DiGraph()    # con sentido (L4)
XY = {}
for v in V:
    t = v["tags"]
    if t["highway"] in EXCLUIR and not (t["highway"] == "pedestrian" and t.get("name") in PEATONALES and v["mun"] == "Girón"):
        continue
    nodos = [(round(a, 7), round(b, 7)) for a, b in v["ll"]]
    for k in nodos:
        XY[k] = xy(*k)
    for a, b in zip(nodos, nodos[1:]):
        d = dict(l=math.dist(XY[a], XY[b]), n=t.get("name") or f"(sin nombre, {t['highway']})",
                 capa=t.get("layer", "0"), h=t["highway"])
        G.add_edge(a, b, **d)
        sentido = t.get("oneway") or ("yes" if t.get("junction") == "roundabout" else "no")
        if sentido != "-1":
            D.add_edge(a, b, **d)
        if sentido not in ("yes", "1", "true"):
            D.add_edge(b, a, **d)

# Vías con distinto nombre en cada tramo o calzada pero que son el mismo corredor.
ALIAS = {
    "cra15": ["Avenida Carrera 15", "Carrera 15"], "cra33": ["Avenida Carrera 33", "Carrera 33"],
    "cra30": ["Carrera 30", "Avenida Carrera 30"], "cra26": ["Carrera 26", "Avenida Carrera 26"],
    "cra17": ["Carrera 17", "Avenida Carrera 17"], "c14": ["Calle 14", "Avenida Calle 14"],
    "c10": ["Calle 10", "Avenida Calle 10"], "c105": ["Calle 105", "Avenida Calle 105"],
    "qs": ["Avenida Quebrada Seca", "Túnel Avenida Quebrada Seca"],
}
CORREDOR = {n: k for k, ns in ALIAS.items() for n in ns}


def cercano(lat, lon, nombres, grafo=G):
    p = xy(lat, lon)
    cand = [n for n in grafo if any(d["n"] in nombres for d in grafo[n].values())] if nombres else list(grafo)
    return min(cand, key=lambda n: math.dist(XY[n], p))


def cruce(a, b, cerca):
    """Nodo donde se tocan dos grupos de vías, el más próximo a `cerca`."""
    p = xy(*cerca)
    na = {n for u, v, d in G.edges(data=True) if d["n"] in a for n in (u, v)}
    nb = {n for u, v, d in G.edges(data=True) if d["n"] in b for n in (u, v)}
    comunes = na & nb
    if not comunes:
        raise ValueError(f"no se tocan {a} y {b}")
    return min(comunes, key=lambda n: math.dist(XY[n], p))


def enrutar(puntos, permitidas, grafo=G, castigo=8):
    """puntos: nodos o (lat, lon). Devuelve lista de nodos."""
    nodos = [p if p in grafo else cercano(p[0], p[1], permitidas, grafo) for p in puntos]
    camino = [nodos[0]]
    for a, b in zip(nodos, nodos[1:]):
        camino += nx.shortest_path(grafo, a, b, weight=lambda u, v, d:
                                   d["l"] * (1 if d["n"] in permitidas else castigo))[1:]
    # quita idas y vueltas (A B A) que aparecen al forzar un punto de paso
    limpio = []
    for n in camino:
        if len(limpio) > 1 and limpio[-2] == n:
            limpio.pop()
        elif not limpio or limpio[-1] != n:
            limpio.append(n)
    return limpio


# ---------- separador en dobles calzadas ----------
segmentos, info = [], []
for v in V:
    t = v["tags"]
    if t.get("oneway") not in ("yes", "-1") or t["highway"] in EXCLUIR or not t.get("name"):
        continue
    pts = [xy(*p) for p in v["ll"]]
    if t.get("oneway") == "-1":
        pts.reverse()
    for a, b in zip(pts, pts[1:]):
        segmentos.append(LineString([a, b]))
        info.append((CORREDOR.get(t["name"], t["name"]), math.atan2(b[1] - a[1], b[0] - a[0]), t.get("layer", "0")))
ARBOL = STRtree(segmentos)
MAX_SEP = 30.0  # con calzadas a más de 30 m la línea media se saldría de los 15 m de tolerancia


def densificar(nodos, grafo, paso=15):
    """[(x, y, nombre, capa)] conservando todos los vértices OSM."""
    out = []
    for a, b in zip(nodos, nodos[1:]):
        d = grafo[a][b]
        (x1, y1), (x2, y2) = XY[a], XY[b]
        k = max(1, int(d["l"] // paso))
        for i in range(k):
            out.append((x1 + (x2 - x1) * i / k, y1 + (y2 - y1) * i / k, d["n"], d["capa"]))
    last = grafo[nodos[-2]][nodos[-1]]
    out.append((*XY[nodos[-1]], last["n"], last["capa"]))
    return out


def al_separador(pts):
    res, movidos = [], 0
    for i, (x, y, n, capa) in enumerate(pts):
        ax, ay = pts[max(i - 1, 0)][:2]
        bx, by = pts[min(i + 1, len(pts) - 1)][:2]
        rumbo = math.atan2(by - ay, bx - ax)
        p, mejor = Point(x, y), None
        nombre = CORREDOR.get(n, n)
        propio = None
        cand = ARBOL.query(p.buffer(MAX_SEP))
        for j in cand:  # calzada sobre la que está el punto
            if info[j][0] == nombre and info[j][2] == capa and segmentos[j].distance(p) < 0.5:
                propio = info[j][1]
        if propio is not None:
            for j in cand:
                nom, ang, c = info[j]
                giro = abs(math.atan2(math.sin(ang - propio), math.cos(ang - propio)))
                if nom == nombre and c == capa and giro > math.radians(150):
                    d = segmentos[j].distance(p)
                    if 3 < d <= MAX_SEP and (mejor is None or d < mejor[0]):
                        mejor = (d, segmentos[j].interpolate(segmentos[j].project(p)))
        if mejor:
            x, y = (x + mejor[1].x) / 2, (y + mejor[1].y) / 2
            movidos += 1
        res.append((x, y, n, capa))
    return res, movidos / len(res)


# ---------- definición de líneas ----------
def hacia_noroeste(nombre, cerca):
    """Nodo de la calzada de `nombre` que circula hacia el noroeste, el más próximo a `cerca`."""
    nodos = []
    for a, b, d in D.edges(data=True):
        if d["n"] == nombre and b[0] > a[0] and b[1] < a[1] and not D.has_edge(b, a):
            nodos.append(a)
    return min(nodos, key=lambda n: math.dist(XY[n], xy(*cerca)))

def definir():
    L = {}

    n1 = ["Autopista La Cemento - Vijagual", "Rotonda La Cemento", "Autopista Chimitá", "Avenida Café Madrid",
          "Autopista La Virgen - La Cemento", "Avenida Carrera 15", "Diagonal 15", "Autopista Floridablanca", "Autopista Piedecuesta",
          "Autopista Floridablanca - Piedecuesta"]
    L["L1"] = [("Monorriel", n1, [(7.1762, -73.1363), (7.1631, -73.1403),
                (7.1588, -73.1420), (7.1464, -73.1307), (7.1370, -73.1316), (7.1145, -73.1251),
                (7.1061, -73.1137), (7.0953, -73.1105), (7.0564, -73.0833), (7.0023, -73.0554),
                (6.9755, -73.0468)], True)]

    flora = ["Viaducto La Flora"]
    to = ["Transversal Oriental"]
    v33a = ["Avenida Carrera 33A"]
    c14, c30, c33, qs = ALIAS["c14"], ALIAS["cra30"], ALIAS["cra33"], ALIAS["qs"]
    c10, c15 = ALIAS["c10"], ALIAS["cra15"]
    buc = ["Carrera 8", "Carrera 7", "Salida a Avenida Bucarica", "Avenida Bucarica"]
    s = cruce(v33a, c33, (7.1256, -73.1126))           # separación de sentidos (sur)
    n = cruce(c30 + ["Rotonda Estadio"], c14, (7.1345, -73.1179))  # reunión (norte)
    j6 = cruce(["Carrera 8"], ["Calle 6"], (7.0628, -73.0857))     # empalme del parque
    portal = cercano(7.061112, -73.09271, ["Calle 200"], D)
    j10 = cruce(c30, c10, (7.1376, -73.1178))
    o10 = cruce(c10, c15, (7.1372, -73.1315))
    o11 = cruce(["Calle 11"], c15, (7.1362, -73.1310))
    e11 = cruce(["Calle 11"], c30, (7.1366, -73.1178))
    L["L2"] = [
        ("Parque Floridablanca – Cra 33", buc + to + flora, [j6, (7.0760, -73.0915), (7.1046, -73.1093)], True),
        ("Parque lineal Cra 33", flora + c33, [(7.1046, -73.1093), (7.1150, -73.1105), s], True),
        ("Sentido norte (Cra 33A y Calle 14)", v33a + c14 + c30 + ["Rotonda Estadio"], [s, n], False),
        ("Sentido sur (Cra 30, Quebradaseca, Cra 33)", c30 + qs + c33 + ["Rotonda Estadio"],
         [n, cruce(c30, qs, (7.1284, -73.1168)), cruce(qs, c33, (7.1300, -73.1144)), s], False),
        ("Cra 30 (Estadio – Calle 10)", c30 + ["Rotonda Estadio"], [n, j10], True),
        ("Calle 10 hacia el occidente", c10 + ["Rotonda Caballo de Bolívar"], [j10, o10], "dirigido"),
        ("Calle 11 hacia el oriente", ["Calle 11"] + c15 + c30, [o10, o11, e11, j10], "dirigido"),
        ("Salida del portal (sube por Calle 6)", ["Calle 200", "Calle 5", "Calle 5A", "Carrera 4", "Calle 6", "Carrera 8"],
         [portal, (7.0618, -73.0875), j6], False),
        ("Regreso al portal (baja por Calle 5)", ["Carrera 8", "Calle 5", "Calle 200"], [j6, portal], "dirigido"),
    ]

    n3 = [*ALIAS["c105"], "Transversal Central", "Carrera 8", "Avenida Calle 61", "Avenida Samanes",
          "Avenida Calle 57", "Avenida Calle 56", "Diagonal 15"]
    par = cruce(["Avenida Calle 105"], ["Carrera 25"], (7.0857, -73.1112))
    pp = cercano(7.0903, -73.1096, ["Calle 89"])
    c56 = ["Avenida Calle 56"]
    x33 = cruce(c56, ALIAS["cra33"], (7.1097, -73.1098))
    L["L3"] = [
        ("Provenza – La Isla", n3, [par, (7.0854, -73.1186), (7.0880, -73.1330), (7.1030, -73.1245),
                                    (7.1065, -73.1209), (7.1078, -73.1161)], True),
        ("Entrada al Portal Provenza (Cra 25, Calle 104, Calle 89)",
         ["Avenida Calle 105", "Carrera 25", "Calle 104", "Calle 89"], [par, pp], False),
        ("Salida del Portal Provenza (Cra 27 y Calle 105)",
         ["Calle 89", "Metrolínea", "Avenida Carrera 27", "Salida a Avenida Calle 105", "Avenida Calle 105"],
         [pp, cercano(7.0887, -73.1090, ["Salida a Avenida Calle 105"]), par], False),
        ("La Isla – Cra 33 (Calle 56)", c56 + ["Diagonal 15"] + ALIAS["cra33"],
         [(7.1078, -73.1161), x33, (7.1103, -73.1098)], True),
    ]

    n4n = ["Avenida Calle 56", "Carrera 21", "Diagonal 15", "Calle 9", "Calle 10", "Avenida Calle 10", "Carrera 27", "Rotonda Caballo de Bolívar"]
    n4s = ["Carrera 22", "Avenida Carrera 22", "Diagonal 15", "Calle 9"]
    L["L4"] = [
        ("Sentido norte (Cra 21)", n4n, [hacia_noroeste("Diagonal 15", (7.1078, -73.1161)), cruce(["Avenida Calle 56"], ["Diagonal 15"], (7.1088, -73.1190)),
          cruce(["Avenida Calle 56"], ["Carrera 21"], (7.1088, -73.1164)), (7.1220, -73.1240), (7.1389, -73.1215)], "dirigido"),
        ("Sentido sur (Cra 22)", n4s, [(7.1389, -73.1215), (7.1220, -73.1250), (7.1078, -73.1161)], "dirigido"),
    ]

    n5 = ["Diagonal 15", "Salida a Diagonal 15", "Avenida Carrera 27", "Autopista Girón", "Calle 43"]
    g = cruce(["Calle 43"], ["Carrera 27"], (7.0740, -73.1703))   # aquí se parte en Girón
    parque = cruce(["Carrera 26"], ["Calle 30"], (7.0672, -73.1698))
    vuelta = ["Calle 30", "Rotonda Centro Histórico", "Avenida Carrera 19", "Avenida Los Caneyes",
              "Rotonda Gallineral", "Rotonda El Carmen", "Avenida Carrera 26", "Rotonda Arenales", "Calle 14",
              "Avenida Calle 14", "Rotonda Villamil", "Carrera 23", "Calle 44", "Carrera 27"]
    L["L5"] = [
        ("Puerta del Sol – Cra 27 con Calle 43", n5, [(7.1061, -73.1137), (7.0887, -73.1334), (7.0852, -73.1605), g], True),
        ("Entrada al parque (Cra 26)", ["Calle 43", "Rotonda El Poblado", "Carrera 26", "Calle 30"], [g, parque], False),
        ("Retorno (Los Caneyes, Calle 14, Cra 23)", vuelta,
         [parque, (7.0668, -73.1672), (7.0583, -73.1702), (7.0592, -73.1658), (7.0668, -73.1672), (7.0715, -73.1678), g], "dirigido"),
    ]

    n8 = ["Autopista Chimitá", "Calle 45", "Avenida Calle 45", "Carrera 9", "Avenida Carrera 9",
          "Avenida Quebrada Seca", "Rotonda Mesón de Los Búcaros", "Autopista Morrorico"]
    k9 = cruce(["Avenida Calle 45"], ["Carrera 9", "Avenida Carrera 9"], (7.1123, -73.1296))
    inicio = min((n for u, v, d in G.edges(data=True) if d["n"] == "Avenida Calle 45" for n in (u, v)),
                 key=lambda n: n[1])                              # extremo occidental, junto a la Autopista Chimitá
    c9 = ["Carrera 9", "Avenida Carrera 9"]
    k35 = cruce(["Calle 35"], c9, (7.1169, -73.1313))             # aquí vuelve a la Carrera 9
    a45 = cruce(["Carrera 10"], ["Avenida Calle 45"], (7.1127, -73.1289))
    sur37 = cruce(["Carrera 10"], ["Calle 37"], (7.1165, -73.1302))
    se = cruce(["Carrera 11"], ["Calle 37"], (7.1166, -73.1298))
    ne = cruce(["Carrera 11"], ["Calle 35"], (7.1174, -73.1299))
    no = cruce(["Carrera 10"], ["Calle 35"], (7.1172, -73.1305))
    L["L8"] = [
        ("Autopista Chimitá – Cra 9", n8, [inicio, k9], True),
        ("Hacia el occidente (Cra 9)", c9, [k9, k35], True),
        ("Hacia el oriente (Cra 10, Parque García Rovira y Calle 35)",
         ["Avenida Calle 45", "Carrera 10", "Calle 37", "Carrera 11", "Calle 35"], [k9, a45, sur37, se, ne, no, k35], False),
        ("Cra 9 – Morrorico", n8, [k35, (7.1209, -73.1313), (7.129615, -73.101037)], True),
    ]

    # TVP1, circuito sin contravías. Baja: Av. Cra 14 – Diagonal 6 – Cra 8 – Cl 10. Sube: Cl 9 – Cra 7 – La Argentina – San Telmo – Cl 4 Norte
    t9 = cruce(["Calle 9"], ["Carrera 15"], (6.9889, -73.0439))
    t10 = cruce(["Calle 10"], ["Carrera 15"], (6.9882, -73.0434))
    norte9 = cercano(7.0022, -73.0548, ["Avenida Carrera 14"], D)
    c6n = min((n for n in D if any(d["n"] == "Calle 6 Norte" and D.has_edge(v, n) and D.has_edge(n, v) for v, d in D[n].items())),
              key=lambda n: math.dist(XY[n], xy(7.0022, -73.0548)))
    c1d, c1a = ["Calle 1D"], ["Calle 1A"]
    L["L9"] = [
        ("Hacia el sur (Diagonal 6, Cra 8 y Calle 10)", ["Avenida Carrera 14", "Autopista Piedecuesta", "Diagonal 6", "Carrera 8", "Calle 10", "Carrera 15"],
         [norte9, (6.9994, -73.0529), cruce(["Diagonal 6"], ["Carrera 8"], (6.9930, -73.0521)),
          cruce(["Carrera 8"], ["Calle 10"], (6.9858, -73.0492)), t10, t9], "dirigido"),
        ("Hacia el norte (Calle 9, Cra 7, La Argentina y Calle 4 Norte)",
         ["Calle 9", "Carrera 7", "Calle 1D", "Carrera 5", "Calle 1A", "Carrera 4", "(sin nombre, residential)", "Calle 3A Norte", "Calle 4 Norte", "Calle 4N", "Calle 6 Norte"],
         [t9, cruce(["Calle 9"], ["Carrera 7"], (6.9862, -73.0503)), cruce(["Carrera 7"], c1d, (6.9926, -73.0531)), cruce(c1d, ["Carrera 5"], (6.9921, -73.0546)),
          cruce(["Carrera 5"], c1a, (6.9931, -73.0555)), cruce(c1a, ["Carrera 4"], (6.9922, -73.0564)),
          cercano(6.9967, -73.0568, ["Calle 4 Norte"], D), cercano(7.0006, -73.0556, ["Calle 4 Norte"], D), c6n], "dirigido"),
    ]

    n6 = ["Autopista Girón", "Salida a Autopista Chimitá", "Autopista Chimitá"]
    L["L6"] = [("BRT", n6, [(7.0852, -73.1605), (7.0951, -73.1697), (7.1028, -73.1672), (7.1234, -73.1582)], True)]
    return L


def main():
    salida = {}
    for linea, tramos in definir().items():
        salida[linea] = []
        for titulo, permitidas, puntos, modo in tramos:
            grafo = D if modo == "dirigido" else G
            nodos = enrutar(puntos, permitidas, grafo)
            pts = densificar(nodos, grafo)
            frac = 0.0
            if modo is True:
                pts, frac = al_separador(pts)
            g = LineString([(p[0], p[1]) for p in pts])
            calles = []
            for a, b in zip(nodos, nodos[1:]):
                d = grafo[a][b]
                if calles and calles[-1][0] == d["n"]:
                    calles[-1][1] += d["l"]
                else:
                    calles.append([d["n"], d["l"]])
            # desviación de cada vértice respecto a vías con nombre esperado
            esperadas = [LineString([xy(*p) for p in v["ll"]]) for v in V if v["tags"].get("name") in permitidas]
            arbol = STRtree(esperadas)
            desv = [esperadas[arbol.nearest(Point(p[0], p[1]))].distance(Point(p[0], p[1])) for p in pts]
            fuera = sum(l for n, l in calles if n not in permitidas)
            ll = [_T.transform(p[0], p[1], direction="INVERSE") for p in pts]
            salida[linea].append({
                "titulo": titulo, "coords": [[round(a, 6), round(b, 6)] for a, b in ll],
                "calles": [[n, round(l)] for n, l in calles], "km": round(g.length / 1000, 2),
                "desv_max": round(max(desv), 1), "vertices_fuera": sum(d > 15 for d in desv),
                "m_otras_vias": round(fuera), "separador": round(frac, 2),
            })
            print(f"{linea} | {titulo} | {g.length/1000:.2f} km | desv máx {max(desv):.0f} m | "
                  f"otras vías {fuera:.0f} m | separador {frac:.0%}")
            print("      " + " > ".join(f"{n} {l:.0f}" for n, l in calles if l > 20))
    (DATOS / "trazado.json").write_text(json.dumps(salida, ensure_ascii=False))


if __name__ == "__main__":
    main()
