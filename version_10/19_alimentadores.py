"""Alimentadores (AB, AF, AP) y padrón P1 trazados con bus.py: ida y vuelta forman un circuito continuo y legal.
Regla del usuario: ningún alimentador comparte más de 2 km por sentido con monorriel o tranvía."""
import contextlib, io, itertools, json, math
import multiprocessing as mp
from collections import Counter
from pyproj import Transformer
from shapely.geometry import LineString, Point
from shapely.ops import unary_union
from shapely.prepared import prep
import bus
from comun import *

al = {"__name__": "x"}
with contextlib.redirect_stdout(io.StringIO()):
    exec(open("18_alimentadoras.py").read(), al)
buscar, MZ, LIBRE = al["buscar"], al["MZ"], al["LIBRE"]
troncal = unary_union([LineString([xy(la, lo) for lo, la in f["geometry"]["coordinates"]])
                       for c in ("M1", "TVF1", "TVB1", "TVB2", "TVG1", "TVB3")
                       for f in json.load(open(f"salida/{c}.geojson"))["features"]
                       if f["geometry"]["type"] == "LineString"]).buffer(60)
_t = prep(troncal)
EN_TRONCAL = {e for e, m in bus.MEDIO.items() if _t.contains(Point(m))}
PESO = {e: 2.5 for e in EN_TRONCAL}
E = json.load(open("datos/estaciones.json"))["estaciones"]
RIEL = [e for e in E if e["linea"] in ("L1", "L2", "L3", "L4", "L5", "L8")]
pos = lambda e: e["xy"] if "xy" in e else xy(e["lat"], e["lon"])
# Puntos que OSM no tiene como barrio. Hacienda San Juan: Calle 102 con Cra 41 (dirección publicada del barrio).
EXTRA = {"Lagos del Cacique (Bosques)": xy(7.1040, -73.1036), "Lagos del Cacique": xy(7.1030, -73.0975),
         "Hacienda San Juan": xy(7.0962, -73.0978)}
_buscar = buscar
def buscar(n, m): return EXTRA.get(n) or _buscar(n, m)
# Portal Provenza Este: ramal de la Cra 29 que se separa de la Av. Cra 27 (dato del usuario)
PE = {"linea": "L1", "nombre": "Portal Provenza Este (Av. 27 × Cra 29)", "lat": 7.0911, "lon": -73.1090}
B, F, P = "Bucaramanga", "Floridablanca", "Piedecuesta"
MONO = ("L1",)
# código fijo: municipio, nombre, puntos por servir, líneas a las que puede llegar (None = cualquiera), ¿las dos puntas en estación?
ALIM = {
 "AB1": (B, "Cristal Bajo – Cristal Alto – Diamante II", ["Diamante II oriente", "Diamante II norte", "Diamante II occidente", "Cristal Alto", "Cristal Bajo"], None, False),
 "AB2": (B, "Bavaria 2 – Betania", ["María Paz", "Bavaria 2", "Betania"], None, False),
 "AB3": (B, "Porvenir – Calle 109 – Dangond", ["Dangond", "Calle 109", "Porvenir"], None, False),
 "AB4": (B, "La Independencia – La Juventud", ["La Juventud", "La Independencia"], None, False),
 "AB5": (B, "Villa Alegría I – Claveriano", ["Villa Alegría I", "Claveriano"], None, False),
 "AB6": (B, "La Joya – Alfonso López – Centro", ["La Joya"], MONO, False),
 "AB7": (B, "Lagos del Cacique – El Tejar", ["Lagos del Cacique"], "PE", False),
 "AB8": (B, "Villa Luz Norte – El Nogal", ["Colorados Norte", "El Nogal", "Villa Luz Norte"], None, False),
 "AB9": (B, "El Pablón", ["El Pablón"], None, False),
 "AB11": (B, "Antonia Santos – La Aurora – Las Américas – Cabecera – Sotomayor", ["Antonia Santos", "La Aurora", "Las Américas", "Cabecera del Llano", "Sotomayor"], MONO, True),
 "AB12": (B, "Estoraques – Mutis", ["Estoraques", "Brisas del Mutis", "Mutis"], None, False),
 "AB13": (B, "San Miguel – La Victoria", ["La Victoria", "San Miguel"], MONO, False),
 "AF1": (F, "Caldas – San Bernardo – Hacienda San Juan – Campanazo – El Reposo – Zapamanga", ["Caldas", "Hacienda San Juan", "El Reposo"], "PE", False),
 "AF3": (F, "Santa Colonia – Florida – Casco Antiguo – La Ronda – Altamira – Limoncito – Bucarica", ["Santa Colonia", "Florida", "Casco Antiguo", "La Ronda", "Altamira", "Altos de Limoncito", "Limoncito", "Ciudadela Bucarica"], MONO, False),
 "AF4": (F, "Cañaveral – Versalles – La Paz", ["La Paz", "Versalles", "Cañaveral", "Cañaveral Occidental"], MONO, False),
 "AF5": (F, "Parque El Santísimo (Hacienda La Esperanza)", ["El Santísimo"], None, False),
 "AF6": (F, "C.C. Caracolí – Lagos I – Carrera 8 – Lagos II", ["C.C. Caracolí", "Lagos I", "Carrera 8 (Lagos III)", "Lagos II", "Carrera 8 (Lagos II)"], MONO, True),
 "AP1": (P, "Campo Verde – La Feria", ["Chacarita", "Campo Verde", "La Feria"], None, False),
 "AP2": (P, "Tejaditos – Portal del Valle", ["Hoyo Grande", "Portal del Valle", "Tejaditos"], None, False),
 "AP3": (P, "Refugio – La Argentina", ["La Argentina", "Refugio"], None, False),
 "AP4": (P, "Nueva Colombia – Sede Guatiguará", ["Sede Guatiguará", "Nueva Colombia"], None, False),
}
ORDEN_FIJO = {"AB1", "AB11", "AF3", "AF6"}      # el orden de la lista es el del recorrido
import os
CIRCULAR = {"AF1"} if os.environ.get("AF1_CIRCULAR", "1") == "1" else set()                # no vuelve por los mismos barrios: cierra el círculo hasta el portal
EXTRA["Diamante II oriente"] = xy(7.0918, -73.1112); EXTRA["Diamante II norte"] = xy(7.0928, -73.1138); EXTRA["Diamante II occidente"] = xy(7.0912, -73.1160)
EXTRA["UNAB"] = xy(7.1148788, -73.1052542); EXTRA["Campanazo"] = xy(7.0941, -73.0958); EXTRA["Zapamanga Cuatro"] = xy(7.0908, -73.0975)
for _e in RIEL: EXTRA["EST:" + _e["nombre"]] = pos(_e)
EXTRA["Calle 109"] = xy(7.0778, -73.1231); EXTRA["El Santísimo"] = xy(7.0702620, -73.0715245)
EXTRA["Carrera 8 (Lagos III)"] = xy(7.0728, -73.0995); EXTRA["Carrera 8 (Lagos II)"] = xy(7.0666, -73.0988)
EXTRA["C.C. Caracolí"] = xy(7.07174, -73.1051)
ZFIJA = {EXTRA["C.C. Caracolí"]: {e: 0 for e in bus.NUCLEO if bus.INFO[e][3] in ("Paralela Oriental", "Calle 29", "Carrera 12", "Circunvalar 29") and math.dist(bus.MEDIO[e], EXTRA["C.C. Caracolí"]) < 110},
         EXTRA["Calle 109"]: {e: 0 for e in bus.NUCLEO if bus.INFO[e][3] == "Calle 109" and math.dist(bus.MEDIO[e], EXTRA["Calle 109"]) < 200},
         **{EXTRA[k]: {e: 0 for e in bus.NUCLEO if bus.INFO[e][3] == "Carrera 8" and math.dist(bus.MEDIO[e], EXTRA[k]) < 180}
            for k in ("Carrera 8 (Lagos III)", "Carrera 8 (Lagos II)")},
         EXTRA["El Santísimo"]: {e: 0 for e in bus.NUCLEO if e[1] in bus.RETORNO}}
PREFIJO = {B: "AB", F: "AF", P: "AP"}
COLORES = ["#00695C", "#5D4037", "#283593", "#EF6C00", "#558B2F", "#6A1B9A", "#0277BD", "#AD1457", "#827717", "#37474F", "#D84315", "#00838F", "#9E9D24", "#4E342E", "#1565C0", "#2E7D32", "#7B1FA2", "#BF360C", "#006064", "#C51162", "#33691E", "#4527A0", "#E65100", "#01579B", "#880E4F"]
_Z = {}
def zona(p, r, w=.6):
    k = (round(p[0], 1), round(p[1], 1), r, w)
    if k not in _Z: _Z[k] = bus.zona(p, r, w)
    return _Z[k]
L = lambda c: sum(bus.INFO[e][0] for e in c)

def medir(cam):
    """km, km compartidos y metros en que el mismo sentido repite calle o se devuelve por ella."""
    s = Counter(cam)
    rep = sum(bus.INFO[e][0] * (n - 1) for e, n in s.items()) + sum(bus.INFO[e][0] for e in s if (e[1], e[0]) in s) / 2
    return dict(km=L(cam) / 1000, comp=sum(bus.INFO[e][0] for e in cam if e in EN_TRONCAL) / 1000, rep=rep)

_D = {}
def zona_est(e):
    if e is PE:
        return {k: 0 for k in bus.NUCLEO if bus.INFO[k][3] == "Carrera 29" and 7.0908 < k[0][0] < 7.09195 and 7.0908 < k[1][0] < 7.09195 and k[1][1] < -73.1088}
    return zona(pos(e), radio(pos(e), 170) if "xy" in e else 170, 1.5)
def circuito(ini, puntos, fin, radio, cerrar=True, circular=False):
    """ini/fin: estaciones; puntos: barrios. Devuelve (nota, ida, vuelta) con ida y vuelta empalmadas."""
    todos = [pos(ini)] + puntos + [pos(fin)] if fin else [pos(ini)] + puntos
    x0, x1 = min(p[0] for p in todos) - 1500, max(p[0] for p in todos) + 1500
    y0, y1 = min(p[1] for p in todos) - 1500, max(p[1] for p in todos) + 1500
    kd = tuple(round(v / 50) for v in (x0, x1, y0, y1))
    if kd not in _D: _D[kd] = {e for e, m in bus.MEDIO.items() if x0 < m[0] < x1 and y0 < m[1] < y1}
    dentro = _D[kd]
    zi = zona_est(ini)
    if not zi: return None
    zs = [ZFIJA.get(p) or zona(p, r) for p, r in zip(puntos, radio)]
    if fin:
        zf = zona_est(fin)
        if not zf: return None
        ida, corte = zs + [zf], len(zs) + 1
        vta = zs[::-1]
    else:
        ida, corte, vta = zs, len(zs), [] if circular else zs[:-1][::-1]
    capas = [zi] + ida + vta + [zi]
    r = bus.recorrer(capas, PESO, dentro)
    if not r: return None
    if cerrar:                                    # termina en la misma calle donde empezó
        e0 = r[1][0]; r = bus.recorrer([{e0: 0}] + ida + vta + [{e0: 0}], PESO, dentro)
    if not r: return None
    _, cam, cortes = r
    a, v = cam[:cortes[corte] + 1], cam[cortes[corte] + 1:]
    ma, mv = medir(a), medir(v)
    nota = r[0] + 3 * (ma["rep"] + mv["rep"])
    return nota, a, v, ma, mv

def paradas(cam):
    g = LineString([bus.XY[cam[0][0]]] + [bus.XY[e[1]] for e in cam])
    k = max(1, round(g.length / 350))
    return [g.interpolate(i * g.length / k) for i in range(k + 1)]
def gente(*cs):
    ps = [(p.x, p.y) for c in cs for p in paradas(c)]
    return {i for i in LIBRE if any(math.dist(MZ[i][0], p) <= 500 for p in ps)}
def cuantos(u): return sum(MZ[i][1] for i in u)

def radio(p, base=150):
    """150 m, o algo más si el punto del barrio queda lejos de una calle por donde quepa el circuito."""
    return max(base, min(math.dist(p, m) for m in bus.MEDIO.values()) + 90)

# Rutas cuyo recorrido lo decide la población: centro del sector, radio (m) y máximo de puntos por servir
SECTOR = {"AB7": (xy(7.1020, -73.0985), 750, 3), "AF1": (xy(7.0915, -73.0960), 1000, 5),
          "AB6": (xy(7.1140, -73.1360), 1100, 5), "AB13": (xy(7.1045, -73.1200), 1000, 5)}
def poblar():
    """Agrega a cada ruta de SECTOR los sitios con más gente a ≤350 m; quien hoy no tiene estación pesa 4 veces más."""
    usado = {i for i in range(len(MZ)) if min(math.dist(MZ[i][0], p) for p in [vil, san, *pts]) <= 450}   # ya las sirve el padrón
    sale = {}
    for cod, (c, r, tope) in SECTOR.items():
        mun, _, barrios, *_ = ALIM[cod]
        ps = [buscar(b, mun) for b in barrios]
        zonas = {i for i in range(len(MZ)) if math.dist(MZ[i][0], c) <= r}
        peso = lambda i: MZ[i][1] * (1 if i in LIBRE else .25)
        libres = {i for i in zonas - usado if min(math.dist(MZ[i][0], p) for p in ps) > 350}
        sitios = sorted((e for e, m in bus.MEDIO.items() if math.dist(m, c) <= r), key=str)[::25]
        while len(ps) < tope:
            g = lambda e: sum(peso(i) for i in libres if math.dist(MZ[i][0], bus.MEDIO[e]) <= 350)
            e = max(sitios, key=g)
            if g(e) < 1000: break
            ps.append(bus.MEDIO[e]); libres -= {i for i in libres if math.dist(MZ[i][0], ps[-1]) <= 350}
        usado |= {i for i in zonas if min(math.dist(MZ[i][0], p) for p in ps) <= 350}
        sale[cod] = ps
    return sale

def alimentador(cod):
    for base in (150, 220, 300):                 # si se pasa de 2 km compartidos, se acerca un poco menos al barrio
        r = intento(cod, base)
        if r and not r[0]: break
    return r

def intento(cod, base):
    mun, nombre, barrios, lineas, dos = ALIM[cod]
    q = PUNTOS.get(cod) or [buscar(b, mun) for b in barrios]; rs = [radio(p, base) for p in q]
    elig = [e for e in RIEL if not lineas or e["linea"] in lineas]; circ = cod in CIRCULAR
    def cerca(ps, n): return sorted(elig, key=lambda e: min(math.dist(pos(e), p) for p in ps))[:n]
    if lineas == "PE": pares = [(PE, None)]
    elif dos and lineas is not MONO and lineas != MONO:      # las dos puntas son barrios
        pares = [tuple({"linea": "-", "nombre": n, "lat": None, "xy": buscar(n, mun)} for n in lineas)]
    elif dos: pares = [(a, b) for a in cerca(q[:1], 3) for b in cerca(q[-1:], 3) if a is not b]
    else:
        cand = cerca(q, 5)
        if mun != P and not lineas:              # el portal de Provenza siempre se prueba, como en Metrolínea
            cand += [PE] + [e for e in RIEL if e["nombre"] == "Provenza" and e not in cand]
        pares = [(e, None) for e in cand]
    ordenes = [tuple(range(len(q)))] if cod in ORDEN_FIJO else list(itertools.permutations(range(len(q))))
    ops = []
    for ini, fin in pares:
        for orden in ordenes:
            a = ([q[i] for i in orden], fin, [rs[i] for i in orden])
            c = circuito(ini, *a, False, circ)
            if c: ops.append((max(c[3]["comp"], c[4]["comp"]) > 2, c[0], ini, a))
    ops.sort(key=lambda o: o[:2])
    o = None
    for x in ops[:6]:
        c = circuito(x[2], *x[3], True, circ)
        if c and (o is None or (max(c[3]["comp"], c[4]["comp"]) > 2, c[0]) < o[:2]):
            o = (max(c[3]["comp"], c[4]["comp"]) > 2, c[0], x[2], c, x[3][1])
    if o is None: return None
    est = o[2]["nombre"] + (f" y {o[4]['nombre']}" if o[4] else "")
    return o[0], (mun, nombre if "xy" in o[2] else f"{nombre} ↔ {est}", o[3])

def prueba_p1(arg):
    m, t, perm = arg
    a = ([vil, san, *perm], t, [180, 200] + [150] * len(perm))
    c = circuito(m, *a, False)
    return c and (c[0], m, t, a)

# ---------- padrón P1: monorriel – Villabel – Santa Ana – La Cumbre – tranvía de la Transversal Oriental ----------
centro, vil, san = (buscar(n, F) for n in ("La Cumbre", "Villabel", "Santa Ana"))
objetivo = {i for i in LIBRE if math.dist(MZ[i][0], centro) <= 1300 or math.dist(MZ[i][0], vil) <= 450}
cerca = sorted((e for e in bus.MEDIO if math.dist(bus.MEDIO[e], centro) <= 1200), key=str)[::12]
resto, pts = {i for i in objetivo if min(math.dist(MZ[i][0], vil), math.dist(MZ[i][0], san)) > 450}, []
while len(pts) < 5:
    g = lambda e: cuantos(i for i in resto if math.dist(MZ[i][0], bus.MEDIO[e]) <= 420)
    e = max(cerca, key=g)
    if g(e) < 1500: break
    pts.append(bus.MEDIO[e]); resto -= {i for i in resto if math.dist(MZ[i][0], bus.MEDIO[e]) <= 420}
mono = sorted((e for e in RIEL if e["linea"] == "L1"), key=lambda e: math.dist(pos(e), vil))[:3]
tran = sorted((e for e in RIEL if e["linea"] == "L2"), key=lambda e: math.dist(pos(e), centro))[:3]
# Caché: una ruta solo se recalcula si cambian su definición, el trazador o las estaciones
import hashlib, pickle
_h = hashlib.sha1(b"".join(open(f, "rb").read() for f in ("bus.py", "datos/estaciones.json", "datos/trazado.json", "datos/osm_giros.json"))).hexdigest()
try: CACHE = pickle.load(open("datos/cache_buses.pkl", "rb"))
except FileNotFoundError: CACHE = {}
PUNTOS = poblar()
llave = lambda cod: (_h, cod, repr(ALIM.get(cod)), repr(PUNTOS.get(cod)), cod in CIRCULAR)
faltan = [c for c in ALIM if llave(c) not in CACHE]
with mp.get_context("fork").Pool(min(12, mp.cpu_count() - 2)) as pool:
    fa = pool.map_async(alimentador, faltan, chunksize=1)
    if llave("P1") not in CACHE:
        ops = [x for x in pool.map(prueba_p1, [(m, t, perm) for m, t in itertools.product(mono, tran)
                                               for perm in itertools.permutations(pts)], chunksize=8) if x]
        o = min(ops, key=lambda o: o[0]); CACHE[llave("P1")] = (*o[:3], circuito(o[1], *o[3]))
    CACHE.update({llave(c): r for c, r in zip(faltan, fa.get())})
pickle.dump(CACHE, open("datos/cache_buses.pkl", "wb"))
o = CACHE[llave("P1")]
p1 = (F, f"Padrón La Cumbre – Villabel: {o[1]['nombre']} (monorriel) ↔ {o[2]['nombre']} (TVF1)", o[3])

lista, fuera = [("P1", "#C2185B", "padrón", p1)], []
for k, cod in enumerate(ALIM):
    r = CACHE[llave(cod)]
    if r is None or r[0]: fuera.append((cod, r and round(max(r[1][2][3]["comp"], r[1][2][4]["comp"]), 1)))
    else: lista.append((cod, COLORES[k % len(COLORES)], "alimentador", r[1]))

inv = Transformer.from_crs(32618, 4326, always_xy=True)
feats, res, total = [], {}, set()
for cod, color, tipo, (mun, nombre, (_, a, v, ma, mv)) in lista:
    for sentido, cam in (("ida", a), ("vuelta", v)):
        feats.append({"type": "Feature", "properties": {"name": f"{cod} · {nombre} ({sentido})",
            "description": f"{tipo.capitalize()} propuesto. Trazado preliminar.",
            "_umap_options": {"color": color, "weight": 4.5 if tipo == "padrón" else 3, "opacity": .9}},
            "geometry": {"type": "LineString", "coordinates": [[k[1], k[0]] for k in [cam[0][0]] + [e[1] for e in cam]]}})
    for i, q in enumerate(paradas(a)):
        feats.append({"type": "Feature", "properties": {"name": f"{cod} · paradero {i + 1}", "description": nombre,
            "_umap_options": {"color": color, "iconSize": 8}},
            "geometry": {"type": "Point", "coordinates": list(inv.transform(q.x, q.y))}})
    u = gente(a, v); total |= u
    res[cod] = dict(nombre=nombre, tipo=tipo, color=color, km_ida=round(ma["km"], 1), km_vuelta=round(mv["km"], 1),
                    compartido_km=round(max(ma["comp"], mv["comp"]), 1), ganan=round(cuantos(u)))
    print(cod, nombre, f"| {ma['km']:.1f}/{mv['km']:.1f} km | comparte {ma['comp']:.1f}/{mv['comp']:.1f} | repite {ma['rep']:.0f}/{mv['rep']:.0f} m | {cuantos(u):.0f}")
print("sin trazar (código, km compartidos):", fuera)
print("La Cumbre y Villabel:", round(cuantos(objetivo)), "cubiertos", round(cuantos(objetivo & gente(p1[2][1], p1[2][2]))))
gan = round(cuantos(total)); base = json.load(open("datos/estaciones.json"))["cobertura"]["2026"]
print("cobertura", base, "→", base + gan, f"{100 * (base + gan) / 1304153:.1f}%")
json.dump({"rutas": res, "ganan": gan, "cobertura": base + gan}, open("datos/alimentadores.json", "w"), ensure_ascii=False)
json.dump({"type": "FeatureCollection", "features": feats}, open("salida/alimentadores.geojson", "w"), ensure_ascii=False)
