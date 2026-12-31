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
pos = lambda e: xy(e["lat"], e["lon"])
# Puntos que OSM no tiene como barrio. Hacienda San Juan: Calle 102 con Cra 41 (dirección publicada del barrio).
EXTRA = {"Lagos del Cacique (Bosques)": xy(7.1040, -73.1036), "Lagos del Cacique": xy(7.1030, -73.0975),
         "Hacienda San Juan": xy(7.0962, -73.0978)}
_buscar = buscar
def buscar(n, m): return EXTRA.get(n) or _buscar(n, m)
# Portal Provenza Este: ramal de la Cra 29 que se separa de la Av. Cra 27 (dato del usuario)
PE = {"linea": "L1", "nombre": "Portal Provenza Este (Av. 27 × Cra 29)", "lat": 7.0911, "lon": -73.1090}
FIJA = {"Lagos del Cacique", "Hacienda San Juan"}
B, F, P = "Bucaramanga", "Floridablanca", "Piedecuesta"
ALIM = [(B, ["Dangond", "Porvenir"]), (B, ["Cristal Alto", "Cristal Bajo"]),
        (B, ["La Joya"]), (B, ["Terrazas"]), (F, ["Lagos", "Limoncito", "Altamira"]),
        (F, ["Versalles", "La Paz"]), (F, ["Caldas", "El Reposo"]),
        (P, ["Hoyo Grande", "Portal del Valle", "Tejaditos"]), (P, ["Chacarita", "Campo Verde", "La Feria"]),
        (P, ["La Argentina", "Refugio"]), (P, ["Sede Guatiguará", "Nueva Colombia"]),
        (B, ["Lagos del Cacique (Bosques)", "Lagos del Cacique"]), (F, ["Hacienda San Juan"]),
        # norte de Bucaramanga: bajan al monorriel
        (B, ["María Paz", "Bavaria 2", "Betania"]), (B, ["La Juventud", "La Independencia"]),
        (B, ["Villa Alegría I", "Claveriano"]), (B, ["El Pablón"]),
        (B, ["Colorados Norte", "El Nogal", "Villa Luz Norte"])]
PREFIJO = {B: "AB", F: "AF", P: "AP"}
COLORES = ["#00695C", "#5D4037", "#283593", "#EF6C00", "#558B2F", "#6A1B9A", "#0277BD", "#AD1457", "#827717", "#37474F", "#D84315", "#00838F", "#9E9D24", "#4E342E", "#1565C0", "#2E7D32", "#7B1FA2", "#BF360C", "#006064"]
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
    return zona(pos(e), 170, 1.5)
def circuito(ini, puntos, fin, radio, cerrar=True):
    """ini/fin: estaciones; puntos: barrios. Devuelve (nota, ida, vuelta) con ida y vuelta empalmadas."""
    todos = [pos(ini)] + puntos + [pos(fin)] if fin else [pos(ini)] + puntos
    x0, x1 = min(p[0] for p in todos) - 1500, max(p[0] for p in todos) + 1500
    y0, y1 = min(p[1] for p in todos) - 1500, max(p[1] for p in todos) + 1500
    kd = tuple(round(v / 50) for v in (x0, x1, y0, y1))
    if kd not in _D: _D[kd] = {e for e, m in bus.MEDIO.items() if x0 < m[0] < x1 and y0 < m[1] < y1}
    dentro = _D[kd]
    zi = zona_est(ini)
    if not zi: return None
    zs = [zona(p, r) for p, r in zip(puntos, radio)]
    if fin:
        zf = zona(pos(fin), 170, 1.5)
        if not zf: return None
        ida, corte = zs + [zf], len(zs) + 1
        vta = zs[::-1]
    else:
        ida, corte, vta = zs, len(zs), zs[:-1][::-1]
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

def alimentador(arg):
    for base in (150, 220, 300):                 # si se pasa de 2 km compartidos, se acerca un poco menos al barrio
        r = intento(arg, base)
        if not r[0]: break
    return r

def intento(arg, base):
    mun, barrios = arg
    q = [buscar(b, mun) for b in barrios]; rs = [radio(p, base) for p in q]
    cand = [PE] if barrios[-1] in FIJA else sorted(RIEL, key=lambda e: min(math.dist(pos(e), p) for p in q))[:5]
    if mun != P and barrios[-1] not in FIJA:      # el portal de Provenza siempre se prueba, como en Metrolínea
        cand = cand + [PE] + [e for e in RIEL if e["nombre"] == "Provenza" and e not in cand]
    ops = []
    for e in cand:
        for orden in itertools.permutations(range(len(q))):
            a = ([q[i] for i in orden], None, [rs[i] for i in orden])
            c = circuito(e, *a, False)
            if c: ops.append((max(c[3]["comp"], c[4]["comp"]) > 2, c[0], e, a))
    ops.sort(key=lambda o: o[:2])
    o = None
    for x in ops[:6]:
        c = circuito(x[2], *x[3])
        if c and (o is None or (max(c[3]["comp"], c[4]["comp"]) > 2, c[0]) < o[:2]):
            o = (max(c[3]["comp"], c[4]["comp"]) > 2, c[0], x[2], c)
    lejos = max(range(len(q)), key=lambda i: math.dist(q[i], pos(o[2])))
    otros = [b for i, b in enumerate(barrios) if i != lejos and "(" not in b]
    return o[0], (mun, f"{' – '.join([barrios[lejos]] + otros[-1:])} ↔ {o[2]['nombre']}", o[3])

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
with mp.get_context("fork").Pool(min(6, mp.cpu_count() - 1)) as pool:
    fa = pool.map_async(alimentador, ALIM, chunksize=1)
    ops = [x for x in pool.map(prueba_p1, [(m, t, perm) for m, t in itertools.product(mono, tran)
                                           for perm in itertools.permutations(pts)], chunksize=8) if x]
    fa = fa.get()
rutas, fuera = [r for f, r in fa if not f], [r for f, r in fa if f]
o = min(ops, key=lambda o: o[0]); o = (*o[:3], circuito(o[1], *o[3]))
p1 = (F, f"Padrón La Cumbre – Villabel: {o[1]['nombre']} (monorriel) ↔ {o[2]['nombre']} (TVF1)", o[3])

lista = [("P1", "#C2185B", "padrón", p1)]; cuenta = Counter()
for k, r in enumerate(sorted(rutas, key=lambda r: (PREFIJO[r[0]], -cuantos(gente(r[2][1], r[2][2]))))):
    cuenta[PREFIJO[r[0]]] += 1
    lista.append((f"{PREFIJO[r[0]]}{cuenta[PREFIJO[r[0]]]}", COLORES[k], "alimentador", r))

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
print("fuera por la regla de 2 km:", [(f[1], round(max(f[2][3]['comp'], f[2][4]['comp']), 1)) for f in fuera])
print("La Cumbre y Villabel:", round(cuantos(objetivo)), "cubiertos", round(cuantos(objetivo & gente(p1[2][1], p1[2][2]))))
gan = round(cuantos(total)); base = json.load(open("datos/estaciones.json"))["cobertura"]["2026"]
print("cobertura", base, "→", base + gan, f"{100 * (base + gan) / 1304153:.1f}%")
json.dump({"rutas": res, "ganan": gan, "cobertura": base + gan}, open("datos/alimentadores.json", "w"), ensure_ascii=False)
json.dump({"type": "FeatureCollection", "features": feats}, open("salida/alimentadores.geojson", "w"), ensure_ascii=False)
