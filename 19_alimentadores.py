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
RIEL = [e for e in E if e["linea"] in ("L1", "L2", "L3", "L4", "L5", "L8", "L9")]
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
 "AB3": (B, "Porvenir – Calle 109 – Dangond – Carrera 13", ["Dangond", "Calle 109", "Porvenir"], None, False),
 "AB4": (B, "La Independencia – La Juventud – Av. Calle 15 Norte", ["La Juventud", "La Independencia"], None, False),
 "AB5": (B, "Claveriano – Villa Alegría I – Av. 15 Norte – Carrera 28", ["Villa Alegría I", "Claveriano"], None, False),
 "AB6": (B, "La Joya – Alfonso López", ["La Joya"], MONO, False),
 "AB7": (B, "El Tejar – Lagos del Cacique – Hacienda San Juan – San Bernardo (circular)", ["Lagos del Cacique"], "PE", False),
 "AB8": (B, "El Nogal – Villa Luz Norte – El Pablón", ["El Nogal", "Villa Luz Norte", "El Pablón"], None, False),
 "AB10": (B, "23 de Junio – Santander – La Feria – Girardot (circular)", ["Santander"], MONO, False),
 "AB11": (B, "Antonia Santos – La Aurora – Las Américas – Cabecera – Sotomayor", ["Antonia Santos", "La Aurora", "Las Américas", "Cabecera del Llano", "Sotomayor"], MONO, True),
 "AB12": (B, "Estoraques – Brisas del Mutis – Mutis – Balconcitos (circular)", ["Estoraques", "Brisas del Mutis", "Mutis"], None, False),
 "AB13": (B, "La Victoria – San Miguel – Candiles (circular)", ["La Victoria", "San Miguel"], MONO, False),
 "AF1": (F, "Caldas – San Bernardo – Campanazo – El Reposo – Zapamanga", ["Caldas", "Campanazo", "El Reposo"], "PE", False),
 "AF3": (F, "La Ronda – Casco Antiguo – Florida – Santa Colonia (circular)", ["Santa Colonia", "Florida", "La Ronda"], MONO, True),
 "AF4": (F, "Cañaveral – El Bosque (Cra 23 hasta Cl 147) – El Country – Versalles (circular)", ["La Paz", "Versalles", "Cañaveral", "Cañaveral Occidental"], MONO, False),
 "AF5": (F, "Casco Antiguo – Altamira – Limoncito – Los Andes – Parque El Santísimo", ["Altamira", "Limoncito", "Altos de Limoncito", "El Santísimo", "Los Andes"], None, False),
 "AF6": (F, "C.C. Caracolí – Lagos I – Carrera 8 – Bellavista – Lagos II (circular)", ["C.C. Caracolí", "Lagos I", "Carrera 8 (Lagos III)", "Bellavista (Calle 152)", "Lagos II", "Carrera 8 (Lagos II)"], MONO, True),
 "AP1": (P, "Campo Verde – La Feria", ["Chacarita", "Campo Verde", "La Feria"], MONO, False),
 "AP2": (P, "Calle 12 – Hoyo Grande – Tejaditos – Portal del Valle (circular)", ["Hoyo Grande", "Portal del Valle", "Tejaditos"], MONO, False),
 "AP3": (P, "La Argentina – Transversal 2 – El Refugio – Av. Guatiguará (circular)", ["La Argentina", "Refugio"], MONO, False),
 "AP4": (P, "Sede Guatiguará – Nueva Colombia (circuito completo)", ["Sede Guatiguará", "Nueva Colombia"], None, False),
}
ORDEN_FIJO = {"AB1", "AB11", "AF3", "AF6"}      # el orden de la lista es el del recorrido
import os
CIRCULAR = {"AF1"} if os.environ.get("AF1_CIRCULAR", "1") == "1" else set()                # no vuelve por los mismos barrios: cierra el círculo hasta el portal
EXTRA["Diamante II oriente"] = xy(7.0918, -73.1112); EXTRA["Diamante II norte"] = xy(7.0928, -73.1138); EXTRA["Diamante II occidente"] = xy(7.0912, -73.1160)
EXTRA["UNAB"] = xy(7.1148788, -73.1052542); EXTRA["Campanazo"] = xy(7.0941, -73.0958); EXTRA["Zapamanga Cuatro"] = xy(7.0908, -73.0975)
for _e in RIEL: EXTRA["EST:" + _e["nombre"]] = pos(_e)
EXTRA["Calle 109"] = xy(7.0778, -73.1231); EXTRA["El Santísimo"] = xy(7.0702620, -73.0715245)
EXTRA["Carrera 8 (Lagos III)"] = xy(7.0728, -73.0995); EXTRA["Carrera 8 (Lagos II)"] = xy(7.0666, -73.0988)
EXTRA["C.C. Caracolí"] = xy(7.07174, -73.1051); EXTRA["Bellavista (Calle 152)"] = xy(7.0743, -73.0971)
ZFIJA = {EXTRA["Bellavista (Calle 152)"]: {e: 0 for e in bus.NUCLEO if bus.INFO[e][3] == "Carrera 39A" and math.dist(bus.MEDIO[e], EXTRA["Bellavista (Calle 152)"]) < 250},
         EXTRA["C.C. Caracolí"]: {e: 0 for e in bus.NUCLEO if bus.INFO[e][3] in ("Paralela Oriental", "Calle 29", "Carrera 12", "Circunvalar 29") and math.dist(bus.MEDIO[e], EXTRA["C.C. Caracolí"]) < 110},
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
HSJ = {e for e, m in bus.MEDIO.items() if all(7.0951 < k[0] < 7.0976 and -73.0992 < k[1] < -73.0961 for k in e)}   # Hacienda San Juan: solo AB7
VETO = {"AF1": HSJ}
_EX = set()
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
    dentro = _D[kd] - _EX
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
SECTOR = {"AB7": (xy(7.1020, -73.0985), 750, 3), "AF1": (xy(7.0915, -73.0960), 1000, 5)}
def poblar():
    """Agrega a cada ruta de SECTOR los sitios con más gente a ≤350 m; quien hoy no tiene estación pesa 4 veces más."""
    usado = {i for i in range(len(MZ)) if min(math.dist(MZ[i][0], p) for p in [vil, san, *pts]) <= 450}   # ya las sirve el padrón
    usado |= {i for i in range(len(MZ)) if math.dist(MZ[i][0], EXTRA["Hacienda San Juan"]) <= 300}               # y a la Hacienda, AB7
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
    global _EX
    _EX = VETO.get(cod, set())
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

# ---------- rutas a medida: el usuario fijó las calles y el sentido ----------
def tramo(calle, la0, la1, lo0=-74, lo1=-73, rumbo=None):
    """Calles con ese nombre dentro del recuadro; rumbo N/S/E/O limita el sentido."""
    ok = {None: lambda a, b: True, "N": lambda a, b: b[0] > a[0], "S": lambda a, b: b[0] < a[0],
          "E": lambda a, b: b[1] > a[1], "O": lambda a, b: b[1] < a[1]}[rumbo]
    z = {e: 0 for e in bus.NUCLEO if bus.INFO[e][3] == calle and ok(*e) and all(la0 < k[0] < la1 and lo0 < k[1] < lo1 for k in e)}
    assert z, calle
    return z
def a_medida(ini, ida, vta, prohibidas=(), caja=(7.055, 7.082, -73.125, -73.068)):
    zi = zona_est(ini)
    dentro = {e for e in bus.NUCLEO if bus.INFO[e][3] not in prohibidas and caja[0] < e[0][0] < caja[1] and caja[2] < e[0][1] < caja[3]}
    r = bus.recorrer([zi] + ida + vta + [zi], PESO, dentro)
    if r: e0 = r[1][0]; r = bus.recorrer([{e0: 0}] + ida + vta + [{e0: 0}], PESO, dentro)
    if not r: return None
    _, cam, cortes = r; k = cortes[len(ida)] + 1
    a, v = cam[:k], cam[k:]; ma, mv = medir(a), medir(v)
    return r[0] + 3 * (ma["rep"] + mv["rep"]), a, v, ma, mv

def prueba_p1(arg):
    """Sube: Cra 12 – Cl 12 – Cra 7. En La Cumbre da la vuelta: entra por el sur (Cl 27 – Diag. 26) y regresa por el norte.
    Baja: Cra 7 – Cl 4 – Cra 12 – Cl 11 – Cra 29 – C.C. Caracolí. Nunca por Bellavista (Cl 152)."""
    m, t, (sur, regreso) = arg
    c7 = lambda r: tramo("Carrera 7", 7.0800, 7.0814, -73.0989, -73.0982, r)
    cu = lambda calle, r: tramo(calle, 7.0720, 7.0815, -73.0925, -73.0850, r)
    ida = [tramo("Carrera 12", 7.0745, 7.0785, rumbo="N"), tramo("Calle 12", 7.0790, 7.0795, -73.1031, -73.1009, "E"), c7("S")]
    ida += [cu(*x) for x in sur] + [zona_est(t)]
    vta = [cu(regreso, "O"), c7("N"), tramo("Calle 4", 7.0827, 7.0834, -73.1011, -73.0996, "O"), tramo("Carrera 12", 7.0800, 7.0825, rumbo="S"),
           tramo("Calle 11", 7.0794, 7.0802, -73.1050, -73.1034, "O"), tramo("Carrera 29", 7.0744, 7.0795, -73.107, -73.104, "S"),
           ZFIJA[EXTRA["C.C. Caracolí"]]]
    dentro = {e for e in bus.NUCLEO if bus.INFO[e][3] not in ("Calle 152", "Avenida Antigua a Floridablanca") and 7.069 < e[0][0] < 7.088 and -73.109 < e[0][1] < -73.082}
    r = bus.recorrer([zona_est(m)] + ida, PESO, dentro)
    if not r: return None
    a = r[1]; peso = dict(PESO)
    for e in a:                                   # el regreso evita las calles de la entrada, en cualquier sentido
        for x in (e, e[::-1]): peso[x] = peso.get(x, 1) * 4
    q = bus.recorrer([{a[-1]: 0}] + vta + [{a[0]: 0}], peso, dentro)
    if not q: return None
    v = q[1][1:]; ma, mv = medir(a), medir(v); u = set(a) | {e[::-1] for e in a}
    doble = sum(bus.INFO[e][0] for e in v if e in u and e[0][1] > -73.0925)      # calles repetidas dentro de La Cumbre
    nota = 4 * (ma["rep"] + mv["rep"] + doble) + L(a) + L(v) - cuantos(gente(a, v) & objetivo)
    return nota, m, t, (nota, a, v, ma, mv), (sur, regreso, round(doble))

def prueba_af4(arg):
    """Sube por la Cra 23 (Cañaveral y El Bosque) hasta la Cl 147, da la vuelta por Cra 24 – Circunvalar 25 y baja por la Cra 21."""
    ramal, orden = arg
    ini = next(e for e in RIEL if e["nombre"] == "Papi Quiero Piña")
    z = lambda n: zona(buscar(n, F), radio(buscar(n, F), 150))
    t = lambda c, a, b, r, o=-73.1125, e=-73.1050: tramo(c, a, b, o, e, r)
    ida = [t("Carrera 23", 7.0640, 7.0668, "N"), t("Carrera 23", 7.0668, 7.0676, "N"), t("Carrera 23", 7.0690, 7.0706, "N"),
           t("Carrera 23", 7.0706, 7.0736, "N"), t("Carrera 23", 7.0755, 7.0782, "N"), t("Calle 147", 7.0780, 7.0787, "E")]
    vta = [t("Carrera 24", 7.0753, 7.0779, "S"), t("Circunvalar 25", 7.0750, 7.0765, "E"), t("Carrera 21", 7.0727, 7.0758, "S", -73.1135)]
    c = a_medida(ini, ida, vta + [z(n) for n in ramal + orden], (), (7.055, 7.082, -73.125, -73.085))
    return c and (max(c[3]["comp"], c[4]["comp"]) > 2, c[0], ini, c, arg)

def prueba_ab3(arg):
    """Va y vuelve por toda la Carrera 13 (entre las calles 103 y 104D)."""
    est, perm = arg
    ini = next(e for e in RIEL if e["nombre"] == est)
    z = [ZFIJA.get(buscar(n, B)) or zona(buscar(n, B), radio(buscar(n, B), 150)) for n in perm]
    n_, s_ = (lambda r: tramo("Carrera 13", 7.0848, 7.0857, -73.1253, -73.1230, r)), (lambda r: tramo("Carrera 13", 7.0830, 7.0842, -73.1253, -73.1230, r))
    c = a_medida(ini, [n_("S"), s_("S")] + z, z[::-1][1:] + [s_("N"), n_("N")], (), (7.070, 7.095, -73.140, -73.110))
    return c and (max(c[3]["comp"], c[4]["comp"]) > 2, c[0], ini, c)

def prueba_ab7(_=None):
    """Circuito: Lagos del Cacique, entra a la Hacienda San Juan por el norte (Cra 56), baja derecho por la Cra 41 (luego 42 y 42A) y sale por el sur (Cl 107)."""
    h = lambda calle, r, la0=7.0945, la1=7.0977: tramo(calle, la0, la1, -73.0992, -73.0960, r)
    ida = [tramo("Carrera 49", 7.0980, 7.1036, rumbo="N"), tramo("Calle 71", 7.1035, 7.1055, -73.1030, -73.0985, "E"),
           tramo("Carrera 54", 7.1009, 7.1052, rumbo="S"), tramo("Carrera 56", 7.0974, 7.0992, -73.0976, -73.0968, "S"),
           h("Carrera 41", "S"), h("Carrera 42", "S"), h("Carrera 42A", "S")]
    c = a_medida(PE, ida, [tramo("Calle 107", 7.0931, 7.0936, -73.0990, -73.0963, "O")], (), (7.085, 7.110, -73.113, -73.088))
    return c and (max(c[3]["comp"], c[4]["comp"]) > 2, (B, f"{ALIM['AB7'][1]} ↔ {PE['nombre']}", c))

def prueba_ab(cod):
    """Rutas con las calles fijas: AB4, AB5, AB6, AB8, AB10, AB11, AB12, AB13, AP2, AP3 y AF3."""
    T, est = tramo, lambda n, l="L1": next(e for e in RIEL if e["nombre"] == n and e["linea"] == l)
    b = lambda n: zona(buscar(n, B), radio(buscar(n, B)))
    P_ = lambda a, o, r=150: zona(xy(a, o), r)
    c = lambda n, r, a, z, o, e: tramo(n, a, z, o, e, r)
    if cod == "AB4":      # sube por la Calle 1 hasta la Av. Calle 15 Norte y baja por la Av. Calle 3
        ini, caja = est("Portal del Norte"), (7.138, 7.162, -73.140, -73.118)
        ida = [T("Calle 1", 7.143, 7.146, -73.133, -73.124, "E"), T("Avenida Calle 15 Norte", 7.148, 7.150, rumbo="N")]
        vta = [T("Avenida Calle 15 Norte", 7.148, 7.150, rumbo="S"), T("Avenida Calle 3", 7.139, 7.147, -73.134, -73.122, "O")]
    elif cod == "AB5":    # Villa Alegría I, Av. 15 Norte y Calle 18 Norte hasta la Carrera 28 (la Carrera 27 no está en OSM en ese sector)
        ini, caja = est("Claveriano"), (7.138, 7.163, -73.142, -73.118)
        ida = [T("Carrera 12", 7.1535, 7.157), T("Avenida 15 Norte", 7.150, 7.153), T("Carrera 28", 7.150, 7.154)]
        vta = [T("Calle 22 Norte", 7.155, 7.1575)]
    elif cod == "AB6":
        ini, caja = est("San Mateo (Centro)"), (7.105, 7.131, -73.145, -73.124)
        ida, vta = [T("Calle 34", 7.110, 7.130, -73.145, -73.124, "O"), b("La Joya")], [T("Calle 37", 7.110, 7.130, -73.145, -73.124, "E")]
    elif cod == "AB8":
        ini, caja = est("Colorados"), (7.165, 7.195, -73.145, -73.120)
        ida, vta = [b("El Nogal"), b("Villa Luz Norte"), b("El Pablón")], []
    elif cod == "AB10":   # circuito: entra por la Cl 31 a Santander, sube por la Cra 5 a La Feria y sale por el norte (Cra 4, Cl 25, Cl 22, Cra 13)
        ini, caja = est("Quebradaseca"), (7.105, 7.131, -73.146, -73.124)
        ida = [P_(7.1157, -73.1400), P_(7.1220, -73.1405, 200)]
        vta = [T("Carrera 4", 7.1222, 7.1245, rumbo="N"), T("Calle 22", 7.1245, 7.1265, -73.1325, -73.1280, "E"), T("Carrera 13", 7.1225, 7.1262, rumbo="S")]
    elif cod == "AB11":   # va por Cl 33, Cl 32, Cra 35 y Cl 45; vuelve por Cl 48, Cra 36, Cl 34 y Cl 36
        ini, caja = est("San Mateo (Centro)"), (7.108, 7.131, -73.130, -73.104)
        ida = [c("Calle 32", "E", 7.123, 7.130, -73.1145, -73.1090), c("Carrera 35", "S", 7.1215, 7.1275, -73.112, -73.108),
               c("Carrera 35", "S", 7.1185, 7.122, -73.112, -73.108), c("Calle 45", "O", 7.109, 7.1195, -73.1175, -73.109), zona_est(est("La Concordia"))]
        vta = [c("Calle 48", "E", 7.114, 7.1175, -73.118, -73.109), c("Carrera 36", "N", 7.119, 7.124, -73.112, -73.108), c("Calle 34", "O", 7.121, 7.127, -73.119, -73.111)]
    elif cod == "AB13":   # circuito: sube por Cra 17E y Av. Cra 17, da la vuelta en San Miguel y Candiles, baja por la Cra 17C
        ini, caja = est("La Salle", "L5"), (7.090, 7.117, -73.150, -73.112)
        ida, vta = [b("La Victoria"), b("San Miguel"), P_(7.1088, -73.1268)], [c("Carrera 17C", "S", 7.1075, 7.110, -73.120, -73.115)]
    elif cod == "AB12":   # va derecho a Estoraques y regresa por Mutis, Balconcitos (Cl 55) y la Calle Real
        ini, caja = est("Ciudad Bolívar", "L3"), (7.090, 7.117, -73.150, -73.112)
        ida, vta = [b("Estoraques")], [b("Mutis"), P_(7.1045, -73.1306, 200)]
    elif cod == "AF3":    # circuito al sur de Lagos: sube por Cra 11, Cl 3 y Cl 197 a Santa Colonia y regresa por Cra 3, Cra 7, Cl 4 y Cra 10
        ini, caja = est("Buenos Aires"), (7.054, 7.080, -73.110, -73.080)
        ida = [T("Carrera 11", 7.058, 7.065, -73.088, -73.083), T("Calle 3", 7.0630, 7.0650, rumbo="O"),
               T("Calle 195", 7.0635, 7.0660, -73.0952, -73.0915), T("Carrera 28", 7.0645, 7.0680, -73.0945, -73.0915)]
        vta = [T("Carrera 3", 7.064, 7.0705, -73.0940, -73.0895, "S"), T("Calle 4", 7.0620, 7.0650, rumbo="E"), T("Carrera 10", 7.058, 7.0650, -73.088, -73.083)]
    elif cod == "AP2":    # sube a la Calle 12 (Cra 6 y 7), baja por la Cra 6 y da la vuelta por Tejaditos y Portal del Valle
        b = lambda n: zona(buscar(n, P), radio(buscar(n, P)))
        ini, caja = est("Paseo del Puente"), (6.966, 6.990, -73.062, -73.038)
        ida, vta = [T("Calle 12", 6.982, 6.9852, -73.0525, -73.0478)], [b("Hoyo Grande"), b("Tejaditos"), b("Portal del Valle")]
    elif cod == "AP3":    # circuito: La Argentina, Transversal 2 al occidente, sube por la Cra 1W y sale por la Av. Guatiguará
        ini, caja = est("Piedecuesta Norte (Delacuesta)"), (6.986, 7.006, -73.070, -73.050)
        ida = [T("Calle 3A Norte", 6.993, 6.998, rumbo="O"), T("Transversal 2", 6.9905, 6.9925, -73.0632, -73.0590)]
        vta = [T("Carrera 1W", 6.9915, 6.9943, rumbo="N"), T("Carrera 1W", 6.9940, 6.9960, rumbo="N"), T("Avenida Guatiguará", 6.9940, 7.0030, rumbo="N")]
    k = a_medida(ini, ida, vta, (), caja)
    return k and (max(k[3]["comp"], k[4]["comp"]) > 2, (ALIM[cod][0], f"{ALIM[cod][1]} ↔ {ini['nombre']}", k))

def prueba_ap4(_=None):
    """Sede Guatiguará y circuito que rodea todo Nueva Colombia: vía principal al occidente, baja, y regresa por el sur."""
    ini = next(e for e in RIEL if e["nombre"] == "Piedecuesta Norte (Delacuesta)" and e["linea"] == "L1")
    via = lambda i, r: {e: 0 for e in bus.NUCLEO if bus.INFO[e][2] == i and {"N": e[1][0] > e[0][0], "S": e[1][0] < e[0][0], "E": e[1][1] > e[0][1], "O": e[1][1] < e[0][1]}[r]}
    c = a_medida(ini, [zona(buscar("Sede Guatiguará", P), radio(buscar("Sede Guatiguará", P), 150)), via(1018485615, "O"), via(103704307, "S")],
                 [via(1204713653, "E"), via(1133469685, "E")], (), (6.980, 7.012, -73.095, -73.045))
    return c and (max(c[3]["comp"], c[4]["comp"]) > 2, (P, f"{ALIM['AP4'][1]} ↔ {ini['nombre']}", c))

def prueba_af6(_=None):
    """Circuito: C.C. Caracolí – Cra 8 – Bellavista (Cl 152, Cra 39A) – Av. Antigua – Calle 38 completa (Lagos II) – Paralela – C.C. Caracolí."""
    ini = next(e for e in RIEL if e["nombre"] == "Cañaveral" and e["linea"] == "L1")
    z = {n: ZFIJA.get(buscar(n, F)) or zona(buscar(n, F), radio(buscar(n, F), 150)) for n in ALIM["AF6"][2]}
    car, l1, c83, bella, l2, c82 = (z[n] for n in ALIM["AF6"][2])
    c = a_medida(ini, [car, c83, bella, tramo("Avenida Antigua a Floridablanca", 7.0675, 7.0710, -73.0945, -73.0900, "S")],
                 [tramo("Calle 38", 7.0670, 7.0712, -73.0965, -73.0915, "O"), tramo("Calle 38", 7.0675, 7.0695, -73.0999, -73.0980, "S"), tramo("Paralela Oriental", 7.0670, 7.0700, -73.1040, -73.0995), car])
    return c and (max(c[3]["comp"], c[4]["comp"]) > 2, (F, f"{ALIM['AF6'][1]} ↔ {ini['nombre']}", c))

def prueba_af5(_=None):
    """Todo el oriente de Floridablanca: va por Altamira y Limoncito, vuelve por Los Andes."""
    ini = next(e for e in RIEL if e["nombre"] == "Parque Floridablanca")
    z = lambda n: ZFIJA.get(buscar(n, F)) or zona(buscar(n, F), radio(buscar(n, F), 150))
    c = a_medida(ini, [z("Altamira"), z("Limoncito"), z("Altos de Limoncito"), z("El Santísimo")], [z("Los Andes")])
    return c and (max(c[3]["comp"], c[4]["comp"]) > 2, (F, f"{ALIM['AF5'][1]} ↔ {ini['nombre']}", c))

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
PUNTOS["AF4"] = "a medida, v2"; PUNTOS["P1"] = "circuito en La Cumbre, v1"
ENTRADAS = [[("Calle 27", "E"), ("Diagonal 26", "N")], [("Carrera 3 Este", "S"), ("Calle 27", "E"), ("Diagonal 26", "N")],
            [("Carrera 1", "S"), ("Calle 27", "E"), ("Diagonal 26", "N")], [("Calle 28", "E"), ("Diagonal 26", "N")]]
REGRESOS = ["Calle 31", "Calle 33", "Calle 34", "Calle 36", "Calle 38"]; PUNTOS["AF5"] = "a medida, v2"; PUNTOS["AB3"] = "a medida, v1"; PUNTOS_V = {"AF6": "circuito, v3"}; PUNTOS["AB7"] = "a medida, v2"; PUNTOS["AP4"] = "circuito, v1"; PUNTOS_V["AF1"] = "sin Hacienda"
FIJAS = ("AB4", "AB5", "AB6", "AB8", "AB10", "AB11", "AB12", "AB13", "AP2", "AP3", "AF3")
for _c in FIJAS: PUNTOS[_c] = {"AB8": "a medida, v2", "AB10": "a medida, v2", "AB13": "a medida, v3"}[_c] if _c in ("AB8", "AB10", "AB13") else "a medida, v1"
llave = lambda cod: (_h, cod, repr(ALIM.get(cod)), repr(PUNTOS.get(cod) or PUNTOS_V.get(cod)) + ("sin Hacienda" if cod == "AF1" else ""), cod in CIRCULAR)
faltan = [c for c in ALIM if llave(c) not in CACHE and c not in ("AF4", "AF5", "AF6", "AB3", "AB7", "AP4", *FIJAS)]
with mp.get_context("fork").Pool(min(12, mp.cpu_count() - 2)) as pool:
    fa = pool.map_async(alimentador, faltan, chunksize=1)
    if llave("P1") not in CACHE:
        ops = [x for x in pool.map(prueba_p1, [(m, t, perm) for m, t in itertools.product([e for e in mono if e["nombre"] == "Cañaveral"], [e for e in tran if e["nombre"] == "El Carmen"])
                                               for perm in itertools.product(ENTRADAS, REGRESOS)], chunksize=1) if x]
        o = min(ops, key=lambda o: o[0]); CACHE[llave("P1")] = o
        for x in sorted(ops, key=lambda o: o[0]): print("   opción", x[4], [round(x[3][k]["km"], 1) for k in (3, 4)], round(cuantos(gente(x[3][1], x[3][2]) & objetivo)))
    fijas = [c for c in FIJAS if llave(c) not in CACHE]
    CACHE.update({llave(c): x for c, x in zip(fijas, pool.map(prueba_ab, fijas, chunksize=1))})
    if llave("AP4") not in CACHE: CACHE[llave("AP4")] = prueba_ap4()
    if llave("AB7") not in CACHE: CACHE[llave("AB7")] = prueba_ab7()
    if llave("AF6") not in CACHE: CACHE[llave("AF6")] = prueba_af6()
    if llave("AF5") not in CACHE: CACHE[llave("AF5")] = prueba_af5()
    pickle.dump(CACHE, open("datos/cache_buses.pkl", "wb"))
    if llave("AB3") not in CACHE:
        ops = [x for x in pool.map(prueba_ab3, list(itertools.product(("El Rocío", "Ciudad Venecia"), itertools.permutations(ALIM["AB3"][2]))), chunksize=1) if x]
        o = min(ops, key=lambda o: o[:2]); CACHE[llave("AB3")] = (o[0], (B, f"{ALIM['AB3'][1]} ↔ {o[2]['nombre']}", o[3]))
    if llave("AF4") not in CACHE:
        ops = [x for x in pool.map(prueba_af4, [(r, o) for r in (("La Paz",), ("Cañaveral Occidental",), ("La Paz", "Cañaveral Occidental"), ())
                                                for o in (("Cañaveral", "Versalles"), ("Versalles",))], chunksize=1) if x]
        for x in sorted(ops, key=lambda o: o[:2]): print("   opción AF4", x[4], x[0], [round(x[3][k]["km"], 1) for k in (3, 4)], [round(x[3][k]["rep"]) for k in (3, 4)], round(cuantos(gente(x[3][1], x[3][2]))))
        o = min(ops, key=lambda o: o[:2]); CACHE[llave("AF4")] = (o[0], (F, f"{ALIM['AF4'][1]} ↔ {o[2]['nombre']}", o[3]))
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
