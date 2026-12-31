"""Cruza las rutas AB/AF/AP/APD de Metrolínea con la red nueva: barrios sin estación a 500 m.
Aproximación: cada ruta se representa por los barrios que nombra su recorrido (no por su trazado exacto);
se cuenta la población (DANE, escalada a 2026) a 400 m de esos puntos y sin estación nueva a 500 m."""
import json, math, re, unicodedata
from comun import *

F = {"68001": 1.183, "68276": 1.146, "68307": 1.194, "68547": 1.244}
EST = [xy(e["lat"], e["lon"]) for e in json.load(open("datos/estaciones.json"))["estaciones"]]
MZ = []
for f in cargar("dane_manzanas"):
    a = f["attributes"]
    p = xy(a["LATITUD"], a["LONGITUD"])
    MZ.append((p, (a["TP27_PERSO"] or 0) * F.get(a["MPIO_CDPMP"], 1)))
def cubierta(p): return any(math.dist(p, e) <= 500 for e in EST)
LIBRE = {i for i, (p, _) in enumerate(MZ) if not cubierta(p)}

def norm(s): return unicodedata.normalize("NFD", s).encode("ascii", "ignore").decode().lower()
LUGARES = [(norm(x["tags"].get("name", "")), x.get("lat", x.get("center", {}).get("lat")),
            x.get("lon", x.get("center", {}).get("lon")), x["tags"].get("divipola", ""))
           for n in ("osm_barrios", "osm_equipamientos") for x in cargar(n)]
_loc = localizador()
def donde(x, y): return _loc(x, y)
def buscar(nombre, mun):
    n = norm(nombre)
    for exacto in (True, False):
        for t, la, lo, _ in LUGARES:
            if la and (t == n if exacto else n in t) and donde(*xy(la, lo)) == mun:
                return xy(la, lo)

B, F_, P = "Bucaramanga", "Floridablanca", "Piedecuesta"
RUTAS = {
 "P1 / P2": (F_, ["La Cumbre", "Santa Ana", "La Castellana", "Villabel"]),
 "P3 / P6": (F_, ["Caracolí", "Bucarica", "Ciudad Valencia"]),
 "P10": (F_, ["Santa Ana", "La Cumbre", "El Campanazo", "La Castellana"]),
 "P8 / RD15": (P, ["Tejaditos", "Portal del Valle", "San Francisco"]),
 "AB1": (B, ["La Joya", "Sotomayor", "Cabecera del Llano", "Terrazas"]),
 "AB2": (B, ["Porvenir", "La Aurora", "Álvarez", "Diamante II", "San Alonso"]),
 "AB3": (B, ["La Victoria", "Ciudadela Real de Minas", "La Concordia", "San Miguel"]),
 "AF1": (F_, ["Lagos", "Limoncito", "Altamira", "Caracolí"]),
 "AF2": (F_, ["La Paz", "Valmonti", "Versalles"]),
 "AP1": (F_, ["San Bernardo", "Santa Helena", "El Reposo", "Alares", "Los Robles", "Caldas", "Zapamanga"]),
 "AP2": (F_, ["Villaluz", "José A. Morales", "El Carmen", "Zapamanga"]),
 "AP3": (B, ["Toledo Plata", "Dangond", "Porvenir"]),
 "AP5 / AP9": (B, ["San Luis", "Fontana", "Ciudad Venecia", "Manuela Beltrán"]),
 "AP7 / AP11": (B, ["Coomultrasan", "Cristal Alto", "Cristal Bajo"]),
 "AP12": (F_, ["Santa Bárbara", "Lagos del Cacique", "Hacienda San Juan", "Zapamanga"]),
 "AP13": (F_, ["Santa Ana", "Villabel", "Bellavista"]),
 "AP14": (B, ["Toledo Plata", "Dangond", "Ladrillera"]),
 "APD1": (P, ["Refugio", "La Argentina"]),
 "APD2": (P, ["Sede Guatiguará", "Puerto Nuevo", "La Rioja"]),
 "APD3 / APD9": (P, ["Nueva Colombia", "Villa Adela", "Callejuelas", "La Argentina"]),
 "APD4": (P, ["Campo Verde", "La Feria", "Chacarita"]),
 "APD5": (P, ["La Rioja", "Campo Verde", "Villa Navarra", "Paseo Cataluña"]),
 "APD6": (P, ["Tejaditos", "Paseo del Puente", "Portal del Valle", "Villas de Navarra"]),
 "APD7": (P, ["Paseo del Puente", "Portal del Valle", "Villa Marcela", "Hoyo Grande", "Campo Verde"]),
 "APD8": (P, ["Puerto Madero", "La Península", "Los Cisnes", "Portal del Puente"]),
}
out = {}
for r, (mun, nombres) in RUTAS.items():
    todas, libres, falta, det = set(), set(), [], []
    for n in nombres:
        q = buscar(n, mun)
        if q is None: falta.append(n); continue
        cerca = {i for i, (p, _) in enumerate(MZ) if math.dist(p, q) <= 400}
        todas |= cerca; libres |= cerca & LIBRE
        det.append((n, round(min(math.dist(q, e) for e in EST))))
    t, l = sum(MZ[i][1] for i in todas), sum(MZ[i][1] for i in libres)
    out[r] = {"mun": mun, "total": round(t), "sin": round(l), "pct": round(100 * l / t) if t else None, "lugares": det, "no_hallados": falta}
    print(f"{r:12} sin estación {l:7.0f} de {t:7.0f}  {out[r]['pct']}%  {det}  NO: {falta}")
u = set()
for r, (mun, ns) in RUTAS.items():
    for n in ns:
        q = buscar(n, mun)
        if q: u |= {i for i, (p, _) in enumerate(MZ) if math.dist(p, q) <= 400} & LIBRE
print("unión sin estación:", round(sum(MZ[i][1] for i in u)))
json.dump(out, open("datos/alimentadoras.json", "w"), ensure_ascii=False)

E2 = json.load(open("datos/estaciones.json"))["estaciones"]
from codigos import cod
print("--- estación nueva más cercana a los barrios sin cobertura")
for r, (mun, ns) in RUTAS.items():
    res = []
    for n in ns:
        q = buscar(n, mun)
        if not q: continue
        e = min(E2, key=lambda e: math.dist(q, xy(e["lat"], e["lon"])))
        d = math.dist(q, xy(e["lat"], e["lon"]))
        if d > 500: res.append(f"{n} → {e['nombre']} ({cod(e['linea'])}, {d:.0f} m)")
    print(r, res)

def union(pares):
    u = set()
    for mun, n in pares:
        q = buscar(n, mun)
        u |= {i for i, (p, _) in enumerate(MZ) if math.dist(p, q) <= 400} & LIBRE
    return u
G = {"A1": [(P,n) for n in ["Tejaditos","Portal del Valle","Hoyo Grande","Villas de Navarra","Los Cisnes"]],
     "A2": [(P,n) for n in ["Campo Verde","La Feria","Chacarita"]],
     "A3": [(P,n) for n in ["Refugio","La Argentina"]],
     "A4": [(P,n) for n in ["Nueva Colombia","Sede Guatiguará"]],
     "A5": [(F_,n) for n in ["La Cumbre","Santa Ana","La Castellana","Villabel","Bellavista","El Campanazo"]],
     "A6": [(B,n) for n in ["Dangond","Porvenir"]],
     "A7": [(B,n) for n in ["Cristal Alto","Cristal Bajo","Coomultrasan"]],
     "A8": [(F_,n) for n in ["Lagos","Limoncito","Altamira"]],
     "A9": [(F_,n) for n in ["La Paz","Versalles"]],
     "A10": [(F_,n) for n in ["El Reposo","Caldas"]],
     "A11": [(B,n) for n in ["La Joya","Terrazas","Sotomayor"]]}
todo = set()
for k, v in G.items():
    u = union(v); todo |= u
    print(k, round(sum(MZ[i][1] for i in u)))
print("todas", round(sum(MZ[i][1] for i in todo)))
por = {}
for i in LIBRE:
    m = donde(*MZ[i][0]); por[m] = por.get(m, 0) + MZ[i][1]
print("sin estación por municipio", {k: round(v) for k, v in por.items()})
