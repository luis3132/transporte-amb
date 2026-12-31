"""Ubica anclas, propone estaciones intermedias y calcula población y equipamientos a 500 m.

Salida: datos/estaciones.json
"""
import collections
import json
import math

from shapely.geometry import LineString, Point
from shapely.strtree import STRtree

from anclas import ANCLAS
from comun import AMB, DATOS, _T, cargar, localizador, vias, xy

T = json.loads((DATOS / "trazado.json").read_text())
V = vias()
MUN = localizador()

# ---------- población (manzanas 2018 escaladas a la cabecera 2026) ----------
CAB_2026 = {"68001": 607951, "68276": 302462, "68307": 157308, "68547": 158430}
TOTAL_2026 = 1304153
M = []
for f in cargar("dane_manzanas"):
    a = f["attributes"]
    anillo = f["geometry"]["rings"][0]
    lon = sum(p[0] for p in anillo) / len(anillo)
    lat = sum(p[1] for p in anillo) / len(anillo)
    M.append((xy(lat, lon), a["TP27_PERSO"] or 0, a["MPIO_CDPMP"], str(a["CLAS_CCDGO"])))
base = collections.Counter()
for _, p, m, c in M:
    if c == "1":
        base[m] += p
FACTOR = {m: CAB_2026[m] / base[m] for m in CAB_2026}
PT = [Point(m[0]) for m in M]
AM = STRtree(PT)


def manzanas_a(x, y, r=500):
    return [i for i in AM.query(Point(x, y).buffer(r)) if PT[i].distance(Point(x, y)) <= r]


def poblacion(ids):
    censo = sum(M[i][1] for i in ids)
    hoy = sum(M[i][1] * (FACTOR[M[i][2]] if M[i][3] == "1" else 1) for i in ids)
    return round(censo), round(hoy)


# ---------- equipamientos y barrios ----------
EQ = []
for e in cargar("osm_equipamientos"):
    t = e.get("tags", {})
    c = e.get("center", e)
    tipo = ("centro comercial" if t.get("shop") == "mall" else
            {"university": "universidad", "college": "instituto", "school": "colegio", "hospital": "hospital",
             "clinic": "clínica", "marketplace": "plaza de mercado", "bus_station": "terminal de buses",
             "townhall": "gobierno", "courthouse": "gobierno"}.get(t.get("amenity"))
            or {"stadium": "estadio", "park": "parque"}.get(t.get("leisure")))
    if tipo and t.get("name") and t["name"] not in ("Oxxo", "Fery Stylos"):  # mal etiquetados en OSM
        EQ.append((xy(c["lat"], c["lon"]), tipo, t["name"], c["lat"], c["lon"]))
BARRIOS = []
for e in cargar("osm_barrios"):
    c = e.get("center", e)
    if e.get("tags", {}).get("name"):
        BARRIOS.append((xy(c["lat"], c["lon"]), e["tags"]["name"]))
PESO = {"universidad": 2500, "instituto": 900, "colegio": 350, "hospital": 2000, "clínica": 800,
        "centro comercial": 1000, "plaza de mercado": 1000, "terminal de buses": 500, "estadio": 400,
        "parque": 200, "gobierno": 200}
CALLES = collections.defaultdict(set)
for v in V:
    n = v["tags"].get("name")
    if n and v["tags"]["highway"] in ("trunk", "primary", "secondary", "tertiary", "residential", "unclassified"):
        for p in v["ll"]:
            CALLES[(round(p[1], 5), round(p[0], 5))].add((n, v["tags"]["highway"]))


def barrio(x, y):
    return min(BARRIOS, key=lambda b: math.dist(b[0], (x, y)))[1]


def equipos(x, y, r=500):
    return [(tipo, n, math.dist(p, (x, y))) for p, tipo, n, _, _ in EQ if math.dist(p, (x, y)) <= r]


class Traza:
    def __init__(self, coords):
        self.pts = [xy(la, lo) for lo, la in coords]
        self.g = LineString(self.pts)
        self.cruces = []  # (abscisa, nombre de calle, es arteria)
        vistos = []
        for v in V:
            n = v["tags"].get("name")
            h = v["tags"]["highway"]
            if not n or h not in ("trunk", "primary", "secondary", "tertiary", "residential", "unclassified"):
                continue
            if v["geom"].distance(self.g) > 8 or v["tags"].get("bridge"):
                continue
            inter = v["geom"].intersection(self.g.buffer(8))
            if 0 < inter.length < 45:  # la cruza, no corre por ella
                s = self.g.project(inter.centroid)
                vistos.append((s, n, h in ("trunk", "primary", "secondary")))
        self.cruces = sorted(vistos)

    def punto(self, s):
        p = self.g.interpolate(s)
        return p.x, p.y


def puntaje(t, s):
    x, y = t.punto(s)
    hoy = poblacion(manzanas_a(x, y))[1]
    mejor = collections.Counter()
    for tipo, _, _ in equipos(x, y):
        mejor[tipo] += 1
    extra = sum(PESO[k] * min(n, 2) for k, n in mejor.items())
    cruce = 600 if any(a and abs(c - s) < 60 for c, _, a in t.cruces) else 0
    return hoy + extra + cruce


def intermedias(t, fijas, smin, smax, objetivo):
    """Programación dinámica: entre dos anclas elige cruces que maximicen puntaje con separación válida."""
    nuevas = []
    for a, b in zip(fijas, fijas[1:]):
        if b - a <= smax:
            continue
        cand = sorted({round(s) for s, _, _ in t.cruces if a + smin <= s <= b - smin}
                      | {round(a + i * 100) for i in range(1, int((b - a) // 100)) if smin <= i * 100 <= b - a - smin})
        en_cruce = {round(s) for s, _, _ in t.cruces}
        pts = {s: puntaje(t, s) * (1.0 if s in en_cruce else 0.9) for s in cand}
        k0 = max(1, math.ceil((b - a) / smax) - 1)
        hallado = None
        for k in range(k0, k0 + 4):
            mejor = {a: (0, [])}
            for _ in range(k):
                sig = {}
                for u, (val, camino) in mejor.items():
                    for s in cand:
                        if smin <= s - u <= smax:
                            v = val + pts[s] - 4 * abs((s - u) - objetivo)
                            if s not in sig or v > sig[s][0]:
                                sig[s] = (v, camino + [s])
                mejor = sig
            fin = [(v - 4 * abs((b - u) - objetivo), c) for u, (v, c) in mejor.items() if smin <= b - u <= smax]
            if fin:
                hallado = max(fin)[1]
                break
        if hallado is None:  # sin solución estricta: reparto uniforme
            n = max(1, math.ceil((b - a) / smax) - 1)
            hallado = [a + (b - a) * i / (n + 1) for i in range(1, n + 1)]
        nuevas += hallado
    return nuevas


def esquina(t, s, radio=60):
    """Mueve un ancla a la intersección más cercana si la hay."""
    c = [c for c, _, _ in t.cruces if abs(c - s) <= radio]
    return min(c, key=lambda c: abs(c - s)) if c else s


def nombre_intermedia(t, s, usados):
    x, y = t.punto(s)
    fuertes = ["universidad", "hospital", "centro comercial", "plaza de mercado", "estadio"]
    cerca = sorted((fuertes.index(tp), d, n) for tp, n, d in equipos(x, y, 200) if tp in fuertes)
    secundarios = sorted((d, n) for tp, n, d in equipos(x, y, 150) if tp in ("parque", "colegio"))
    calles = [n for c, n, _ in sorted(t.cruces, key=lambda c: (not c[2], abs(c[0] - s))) if abs(c - s) < 120]
    b = barrio(x, y)
    b = "Autopista Girón" if b == "Bucaramanga" else b
    candidatos = ([n for _, _, n in cerca] + [b] + [n for _, n in secundarios]
                  + [f"{b} – {c}".strip(" –") for c in calles])
    nombre = next((n for n in candidatos if n and n not in usados and len(n) < 45), f"{b} ({s/1000:.1f} km)")
    return nombre, (calles[0] if calles else "")


def cruce_nombres(a, b, cerca):
    """Punto donde dos calles se cruzan (para anclas sin coordenada)."""
    def nodos(n):
        return [p for v in V if v["tags"].get("name") in n and v["mun"] == "Bucaramanga" for p in v["ll"]]
    na, nb = nodos(a), nodos(b)
    mejor = min(((math.dist(xy(*p), xy(*q)), p) for p in na for q in nb
                 if abs(p[0] - q[0]) < .001 and abs(p[1] - q[1]) < .001), default=None)
    if not mejor:
        raise ValueError(f"no se cruzan {a} y {b}")
    return mejor[1]


SIN_COORD = {
    "Cra 15 × Calle 10": cruce_nombres(["Calle 10"], ["Carrera 15", "Avenida Carrera 15"], None),
    "Calle 36": cruce_nombres(["Carrera 21"], ["Avenida Calle 36"], None),
}
C45 = ["Calle 45", "Avenida Calle 45"]
for _n, _a, _b in [("Cra 15 × Calle 45", C45, ["Avenida Carrera 15"]), ("Cra 21 × Calle 45", ["Carrera 21"], C45),
                   ("Cra 33 × Calle 45", C45, ["Carrera 33", "Avenida Carrera 33"]),
                   ("Cra 9 × Calle 45", ["Avenida Calle 45"], ["Avenida Carrera 9", "Carrera 9"]),
                   ("Cra 21 × Quebradaseca", ["Carrera 21"], ["Avenida Quebrada Seca"])]:
    SIN_COORD[_n] = cruce_nombres(_a, _b, None)
CR = {n: (n, *SIN_COORD[n]) for n in SIN_COORD}
PARAM = {"L1": (800, 1500, 1100), "L6": (500, 800, 650)}  # mín, máx, objetivo (m); tranvía por densidad


def parametros(linea, t):
    if linea in PARAM:
        return PARAM[linea]
    muestra = [poblacion(manzanas_a(*t.punto(s)))[1] for s in range(0, int(t.g.length), 400)]
    densa = sorted(muestra)[len(muestra) // 2] >= 8000  # ≈ 100 hab/ha
    return (400, 600, 500) if densa else (400, 800, 650)


def construir():
    E = []

    def poner(linea, traza, s, nombre, ancla, original=None, sentido=""):
        x, y = traza.punto(s)
        lon, lat = _T.transform(x, y, direction="INVERSE")
        ids = manzanas_a(x, y)
        censo, hoy = poblacion(ids)
        E.append({"linea": linea, "nombre": nombre, "ancla": ancla, "sentido": sentido, "s": round(s),
                  "lat": round(lat, 6), "lon": round(lon, 6), "x": x, "y": y, "municipio": MUN(x, y),
                  "barrio": barrio(x, y), "pob500_censo2018": censo, "pob500_2026": hoy,
                  "equip": sorted(equipos(x, y), key=lambda e: e[2]),
                  "cruce": next((n for c, n, _ in traza.cruces if abs(c - s) < 30), ""),
                  "desvio_ancla_m": round(math.dist((x, y), xy(*original))) if original else None})

    def procesar(linea, coords, nombres, sentido="", tope=None, ramal=False):
        t = Traza(coords)
        fijas = []
        for nombre, la, lo in nombres:
            if la is None:
                if nombre == "Piedecuesta Centro":
                    la, lo = 6.9857, -73.0507
                else:
                    la, lo = SIN_COORD[nombre]
            if tope and Point(*xy(la, lo)).distance(t.g) > tope:
                continue
            s = t.g.project(Point(*xy(la, lo)))
            if nombre == "Piedecuesta Centro":
                s = min(range(0, int(t.g.length), 10), key=lambda d: abs(_T.transform(*t.punto(d), direction="INVERSE")[1] - la))
                la, lo = None, None
            else:
                s = esquina(t, s)
            fijas.append((s, nombre, (la, lo) if la else None))
        fijas.sort()
        smin, smax, obj = parametros(linea, t)
        limites = [f[0] for f in fijas]
        if ramal:  # los extremos del ramal cuentan para la separación
            limites = sorted({0, t.g.length, *limites})
        extra = []
        for s in intermedias(t, limites, smin, smax, obj):
            x, y = t.punto(s)
            pob = poblacion(manzanas_a(x, y))[1]
            if pob >= 800 or any(tp in ("universidad", "hospital", "centro comercial") for tp, _, _ in equipos(x, y)):
                extra.append(s)
        for s, nombre, orig in fijas:
            poner(linea, t, s, nombre, True, orig, sentido)
        usados = {n for _, n, _ in fijas} | {e["nombre"] for e in E if e["linea"] == linea}
        for s in extra:
            nombre, _ = nombre_intermedia(t, s, usados)
            usados.add(nombre)
            poner(linea, t, s, nombre, False, None, sentido)

    for linea in ("L1", "L6"):
        procesar(linea, T[linea][0]["coords"], ANCLAS[linea])
    seg = {l: {t["titulo"]: t["coords"] for t in T[l]} for l in ("L2", "L3", "L5")}

    # TVF1
    l2 = seg["L2"]
    tronco = l2["Parque Floridablanca – Cra 33"] + l2["Parque lineal Cra 33"][1:]
    procesar("L2", tronco, [("Parque Floridablanca", 7.0626, -73.0859), ("Cacique – Neomundo", 7.0994, -73.1074),
                            ("Cra 33 × Calle 56", 7.1097, -73.1098), ("Cabecera", 7.1150, -73.1088), ("San Pío", 7.1186, -73.1104)])
    procesar("L2", l2["Sentido norte (Cra 33A y Calle 14)"], [("Megamall – HUS", 7.1295, -73.1132)], "norte", ramal=True)
    procesar("L2", l2["Sentido sur (Cra 30, Quebradaseca, Cra 33)"], [("Megamall – HUS (sur)", 7.1295, -73.1132)], "sur", ramal=True)
    procesar("L2", l2["Cra 30 (Estadio – Calle 10)"], [("Estadio", 7.1367, -73.1166)])
    # Calle 10: solo las paradas pedidas, sin intermedias de relleno
    t10 = Traza(l2["Calle 10 hacia el occidente"])
    for nombre, la, lo in [("UIS", 7.1389, -73.1203), ("Portal de la UIS", 7.13717, -73.12224),
                           ("Parque Cristo Rey", 7.13666, -73.12914), ("Cra 15 × Calle 10", *SIN_COORD["Cra 15 × Calle 10"])]:
        poner("L2", t10, t10.g.project(Point(*xy(la, lo))), nombre, True, (la, lo), "occidente")
    t11 = Traza(l2["Calle 11 hacia el oriente"])
    fin = t11.g.project(Point(*xy(7.1389, -73.1203)))
    usados = {x["nombre"] for x in E if x["linea"] == "L2"}
    for s in intermedias(t11, [0, fin], 350, 600, 500):
        nombre, _ = nombre_intermedia(t11, s, usados)
        usados.add(nombre)
        poner("L2", t11, s, nombre, False, None, "oriente")
    poner("L2", t11, fin, "UIS", True, None, "oriente")
    s5 = Traza(l2["Regreso al portal (baja por Calle 5)"])
    poner("L2", s5, s5.g.length, "Papi Quiero Piña", True, (7.061112, -73.09271))
    procesar("L2", l2["Regreso al portal (baja por Calle 5)"], [], "sur", ramal=True)
    procesar("L2", l2["Salida del portal (sube por Calle 6)"], [], "norte", ramal=True)

    # TVB1
    l3 = seg["L3"]
    procesar("L3", l3["Provenza – La Isla"], [a for a in ANCLAS["L3"] if a[0] != "Provenza"] + [("La Gran Ladera", 7.089241, -73.133223)])
    ent = Traza(l3["Entrada al Portal Provenza (Cra 25, Calle 104, Calle 89)"])
    poner("L3", ent, ent.g.length, "Provenza", True, (7.0903, -73.1096))
    procesar("L3", l3["Entrada al Portal Provenza (Cra 25, Calle 104, Calle 89)"], [], "entrada", ramal=True)
    sub = Traza(l3["La Isla – Cra 33 (Calle 56)"])
    poner("L3", sub, sub.g.length, "Cra 33 × Calle 56", True)
    procesar("L3", l3["La Isla – Cra 33 (Calle 56)"], [], "", ramal=True)

    # TVG1
    l5 = seg["L5"]
    procesar("L5", l5["Puerta del Sol – Cra 27 con Calle 43"], [("La Gran Ladera", 7.089241, -73.133223) if a[0] == "Puente El Bueno" else a
                                                          for a in ANCLAS["L5"] if a[0] != "Parque principal de Girón"])
    pq = Traza(l5["Entrada al parque (Cra 26)"])
    poner("L5", pq, pq.g.length, "Parque principal de Girón", True, (7.0675, -73.1694))
    procesar("L5", l5["Entrada al parque (Cra 26)"], [], "entrada", ramal=True)
    procesar("L5", l5["Retorno (Los Caneyes, Calle 14, Cra 23)"], [], "retorno", ramal=True)

    # L4: se ubican en la carrera 21 y se reflejan a la misma altura en la carrera 22
    # La Av. Calle 56 cruza la Cra 21 a ~100 m de La Isla: la estación se deja junto a Plaza Guarín (por confirmar).
    l4 = [("Plaza Guarín (provisional)", 7.1154, -73.1163) if n == "Calle 56" else (n, a, b) for n, a, b in ANCLAS["L4"]]
    procesar("L4", T["L4"][0]["coords"], l4 + [CR["Cra 21 × Quebradaseca"]], "norte")
    sur4 = Traza(T["L4"][1]["coords"])
    for e in [e for e in E if e["linea"] == "L4"][::-1]:
        s = esquina(sur4, sur4.g.project(Point(e["x"], e["y"])), 50)
        poner("L4", sur4, s, e["nombre"], e["ancla"], None, "sur")
    # TVB3: tronco, par de sentidos alrededor del Parque García Rovira y tronco a Morrorico
    l8 = {t["titulo"]: t["coords"] for t in T["L8"]}
    c = l8["Autopista Chimitá – Cra 9"]
    procesar("L8", c, [("Autopista Chimitá (Calle 45)", c[0][1], c[0][0]), CR["Cra 9 × Calle 45"]])
    parque = ("Parque García Rovira", 7.1169186, -73.1300794)
    procesar("L8", l8["Hacia el occidente (Cra 9)"], [parque], "occidente", ramal=True)
    procesar("L8", l8["Hacia el oriente (Cra 10, Parque García Rovira y Calle 35)"], [parque], "oriente", ramal=True)
    procesar("L8", l8["Cra 9 – Morrorico"], [("Quebradaseca", 7.1221, -73.1281), CR["Cra 21 × Quebradaseca"],
                                             ("Megamall – HUS", 7.1295, -73.1132),
                                             ("Centro de Salud Morrorico", 7.129615, -73.101037)])
    # TVP1: tranvía del centro de Piedecuesta
    l9 = {t["titulo"]: t["coords"] for t in T["L9"]}
    procesar("L9", l9["Delacuesta – Diagonal 6"], [("Piedecuesta Norte (Delacuesta)", 7.0026, -73.0548), ("C.C. Delacuesta", 7.0003, -73.0538)], ramal=True)
    procesar("L9", l9["Hacia el norte (Calle 9 y Cra 7)"], [("San Antonio – San Rafael", 6.9889, -73.0439), ("Hoyo Chiquito", 6.9874, -73.0475),
                                                            ("Parque Principal de Piedecuesta", 6.9862, -73.0503)], "norte", ramal=True)
    procesar("L9", l9["Hacia el sur (Cra 6 y Calle 10)"], [("Parque Principal de Piedecuesta", 6.9853, -73.0512), ("Hoyo Chiquito", 6.9866, -73.0470)], "sur", ramal=True)
    return E


E = construir()
for _e in E:
    if _e["nombre"] == "La Gran Ladera – Autopista Girón":
        _e["nombre"] = "Autopista Girón (occidente)"


def anadir(linea, nombre, coords, lat, lon):
    t = Traza(coords)
    s = t.g.project(Point(*xy(lat, lon)))
    x, y = t.punto(s)
    lo, la = _T.transform(x, y, direction="INVERSE")
    censo, hoy = poblacion(manzanas_a(x, y))
    E.append({"linea": linea, "nombre": nombre, "ancla": True, "sentido": "", "s": round(s), "lat": round(la, 6),
              "lon": round(lo, 6), "x": x, "y": y, "municipio": MUN(x, y), "barrio": barrio(x, y),
              "pob500_censo2018": censo, "pob500_2026": hoy, "equip": sorted(equipos(x, y), key=lambda e: e[2]),
              "cruce": "", "desvio_ancla_m": None})


# Intercambiador L3–L5 pedido el 30-dic: estación de L3 frente al Terminal de Transportes.
if not any(e["linea"] == "L3" and e["nombre"].startswith("Terminal") for e in E):
    term = next(e for e in E if e["linea"] == "L5" and e["nombre"] == "Terminal de Transportes")
    nueva_s = Traza(T["L3"][0]["coords"]).g.project(Point(term["x"], term["y"]))
    E[:] = [e for e in E if not (e["linea"] == "L3" and not e["ancla"] and abs(e["s"] - nueva_s) < 400)]
    anadir("L3", "Terminal de Transportes", T["L3"][0]["coords"], term["lat"], term["lon"])

# ---------- tipo, conexiones y justificación ----------
TERMINALES = {("L9", "Piedecuesta Norte (Delacuesta)"), ("L9", "San Antonio – San Rafael"), ("L1", "Colorados"), ("L1", "Paseo del Puente"), ("L2", "Papi Quiero Piña"),
              ("L3", "Provenza"), ("L3", "Cra 33 × Calle 56"), ("L4", "La Isla"), ("L4", "UIS"),
              ("L5", "Puerta del Sol"), ("L5", "Parque principal de Girón"), ("L6", "Hotel San Juan"), ("L6", "Avisin")}
ENLACES_EXTRA = [(("L1", "Piedecuesta Centro"), ("L9", "San Antonio – San Rafael")), (("L1", "Puerta del Sol"), ("L3", "La Isla")), (("L1", "Puerta del Sol"), ("L4", "La Isla"))]
CONEX = [("L1", "Piedecuesta Norte (Delacuesta)", "L9"), ("L1", "Cra 15 × Calle 10", "L2"), ("L1", "Papi Quiero Piña", "L2"), ("L3", "Cra 33 × Calle 56", "L2"), ("L1", "Provenza", "L3"), ("L1", "Puerta del Sol", "L5"),
         ("L2", "UIS", "L4"), ("L3", "La Isla", "L4"), ("L3", "La Gran Ladera", "L5"),
         ("L5", "Hotel San Juan", "L6"), ("L6", "Avisin", "L7")]
CONEXIONES = collections.defaultdict(set)
ENLACES = []


def buscar(linea, nombre):
    return [e for e in E if e["linea"] == linea and e["nombre"] == nombre]


for linea, nombre, otra in CONEX:
    for e in buscar(linea, nombre):
        destino = buscar(otra, nombre)
        if otra == "L7":
            CONEXIONES[(linea, nombre)].add("L7 (teleférico)")
            continue
        if destino:
            d = min(destino, key=lambda f: math.dist((e["x"], e["y"]), (f["x"], f["y"])))
            dist = math.dist((e["x"], e["y"]), (d["x"], d["y"]))
            CONEXIONES[(linea, nombre)].add(otra)
            CONEXIONES[(otra, nombre)].add(linea)
            ENLACES.append({"de": f"{linea} {nombre}", "a": f"{otra} {nombre}", "m": round(dist),
                            "coords": [[e["lon"], e["lat"]], [d["lon"], d["lat"]]]})
# TVB3 conecta con cualquier estación de otra línea a 150 m o menos
for e in [x for x in E if x["linea"] == "L8"]:
    for otra in ("L1", "L2", "L4", "L6"):
        cerca = [f for f in E if f["linea"] == otra and math.dist((e["x"], e["y"]), (f["x"], f["y"])) <= 150]
        if cerca:
            d = min(cerca, key=lambda f: math.dist((e["x"], e["y"]), (f["x"], f["y"])))
            CONEXIONES[("L8", e["nombre"])].add(otra)
            CONEXIONES[(otra, d["nombre"])].add("L8")
            ENLACES.append({"de": f"L8 {e['nombre']}", "a": f"{otra} {d['nombre']}",
                            "m": round(math.dist((e["x"], e["y"]), (d["x"], d["y"]))),
                            "coords": [[e["lon"], e["lat"]], [d["lon"], d["lat"]]]})
for (la1, n1), (la2, n2) in ENLACES_EXTRA:
    e, d = buscar(la1, n1)[0], buscar(la2, n2)[0]
    dist = math.dist((e["x"], e["y"]), (d["x"], d["y"]))
    CONEXIONES[(la1, n1)].add(f"{la2} (enlace peatonal)")
    CONEXIONES[(la2, n2)].add(f"{la1} (enlace peatonal)")
    ENLACES.append({"de": f"{la1} {n1}", "a": f"{la2} {n2}", "m": round(dist),
                    "coords": [[e["lon"], e["lat"]], [d["lon"], d["lat"]]]})


def justificar(e):
    c = collections.Counter(t for t, _, _ in e["equip"])
    claves = ["universidad", "instituto", "colegio", "hospital", "clínica", "centro comercial", "plaza de mercado"]
    plural = {"universidad": "universidades", "instituto": "institutos", "colegio": "colegios",
              "hospital": "hospitales", "clínica": "clínicas", "centro comercial": "centros comerciales",
              "plaza de mercado": "plazas de mercado"}
    partes = [f"{c[k]} {k if c[k] == 1 else plural[k]}" for k in claves if c[k]]
    nombres = [n for t, n, _ in e["equip"] if t in ("universidad", "hospital", "centro comercial", "plaza de mercado")]
    nombres = list(dict.fromkeys(nombres))[:3]
    txt = f"{e['pob500_2026']:,} habitantes a 500 m (estimado 2026)".replace(",", ".")
    if partes:
        txt += "; " + ", ".join(partes)
    if nombres:
        txt += ": " + ", ".join(nombres)
    cx = CONEXIONES.get((e["linea"], e["nombre"]))
    if cx:
        txt += f"; conecta con {', '.join(sorted(cx))}"
    return txt + "."


for e in E:
    clave = (e["linea"], e["nombre"])
    if e["linea"] == "L8" and (e["nombre"] == "Centro de Salud Morrorico" or e["nombre"].endswith("(Calle 45)")):
        TERMINALES.add(clave)
    e["tipo"] = ("terminal" if clave in TERMINALES else "intercambiador" if CONEXIONES.get(clave) else "intermedia")
    e["conexiones"] = sorted(CONEXIONES.get(clave, []))
    e["justificacion"] = justificar(e)

# cobertura
ids = set()
for e in E:
    ids |= set(manzanas_a(e["x"], e["y"]))
por_linea = {}
for l in sorted({e["linea"] for e in E}):
    s = set()
    for e in E:
        if e["linea"] == l:
            s |= set(manzanas_a(e["x"], e["y"]))
    por_linea[l] = poblacion(s)
censo, hoy = poblacion(ids)
E.sort(key=lambda e: (e["linea"], e["sentido"]))
(DATOS / "estaciones.json").write_text(json.dumps({
    "estaciones": E, "enlaces": ENLACES, "factor": FACTOR, "cobertura": {"censo": censo, "2026": hoy,
    "pct_2026": round(100 * hoy / TOTAL_2026, 1), "por_linea": por_linea}}, ensure_ascii=False))

for e in E:
    print(f"{e['linea']} {e['sentido']:5} {e['s']/1000:6.2f} {'A' if e['ancla'] else ' '} {e['nombre'][:42]:42} "
          f"{e['municipio'][:6]:6} {e['pob500_2026']:6} {e['desvio_ancla_m'] or ''}")
print("enlaces:", [(x["de"], x["a"], x["m"]) for x in ENLACES])
print("cobertura", censo, hoy, f"{100*hoy/TOTAL_2026:.1f}%", por_linea, {k: round(v, 3) for k, v in FACTOR.items()})
