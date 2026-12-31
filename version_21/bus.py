"""Trazador para buses. El estado es la calle en la que va (no la esquina), así puede prohibir devoluciones en U,
giros prohibidos de OSM y calles ciegas. Solo usa vías públicas sin reja."""
import heapq, json, math
from collections import defaultdict
import networkx as nx
from comun import *

COSTO = {"secondary": 1, "secondary_link": 1, "tertiary": 1, "tertiary_link": 1, "primary": 1.1, "primary_link": 1.1,
         "unclassified": 1.25, "trunk": 1.2, "trunk_link": 1.2, "residential": 1.4, "living_street": 3}
_g = json.load(open(DATOS / "osm_giros.json"))["elements"]
clave = lambda la, lo: (round(la, 7), round(lo, 7))
REJAS = {clave(e["lat"], e["lon"]) for e in _g if e["type"] == "node"
         and e["tags"]["barrier"] in ("gate", "lift_gate", "sliding_gate", "swing_gate", "bollard", "block", "chain")
         and e["tags"].get("access") not in ("yes", "permissive")}
NO_GIRO, SOLO = set(), {}
for r in _g:
    if r["type"] != "relation": continue
    if "bus" in r["tags"].get("except", "") or "psv" in r["tags"].get("except", ""): continue
    m = defaultdict(list)
    for x in r["members"]: m[x["role"]].append(x)
    for v in m["via"]:
        if v["type"] != "node": continue
        n = clave(v["lat"], v["lon"])
        for f in m["from"]:
            for t in m["to"]:
                k = r["tags"].get("restriction", "")
                if k.startswith("no_"): NO_GIRO.add((f["ref"], n, t["ref"]))
                elif k.startswith("only_"): SOLO.setdefault((f["ref"], n), set()).add(t["ref"])

XY, INFO, SAL = {}, {}, defaultdict(list)     # INFO[(a,b)] = largo, costo, id de vía, nombre
for v in vias():
    t = v["tags"]
    if t["highway"] not in COSTO or t.get("access") in ("private", "no") or t.get("motor_vehicle") in ("private", "no") \
            or t.get("bus") == "no": continue
    ow = t.get("oneway") or ("yes" if t.get("junction") in ("roundabout", "circular") else "no")
    ks = [clave(*p) for p in v["ll"]]
    for k in ks: XY[k] = xy(*k)
    for a, b in zip(ks, ks[1:]):
        if a == b or a in REJAS or b in REJAS: continue
        l = math.dist(XY[a], XY[b]); dato = (l, l * COSTO[t["highway"]], v["id"], t.get("name", "s/n"), t["highway"].split("_")[0] in ("trunk", "primary", "secondary"))
        if ow != "-1": INFO[a, b] = dato
        if ow not in ("yes", "1", "true"): INFO[b, a] = dato
for a, b in INFO: SAL[a].append((a, b))
VEC = defaultdict(set)
for a, b in INFO: VEC[a].add(b); VEC[b].add(a)

# Terminales donde el bus sí puede dar la vuelta (bahía propuesta): estación del teleférico Hacienda La Esperanza
RETORNO = {min(SAL, key=lambda k: math.dist(XY[k], xy(7.0702620, -73.0715245)))}

def giro(e, f):
    """Costo de pasar de la calle e a la f; None si no se puede."""
    a, n = e; c = f[1]
    if c == a: return 50 if n in RETORNO else None
    we, wf = INFO[e][2], INFO[f][2]
    if (we, n, wf) in NO_GIRO: return None
    if (we, n) in SOLO and wf not in SOLO[we, n] and wf != we: return None
    p, q, r = XY[a], XY[n], XY[c]
    d = math.degrees(math.atan2(r[1]-q[1], r[0]-q[0]) - math.atan2(q[1]-p[1], q[0]-p[0]))
    d = (d + 180) % 360 - 180
    if abs(d) > 100 and INFO[e][4] and INFO[f][4]: return None   # devolverse en la punta de un separador
    if len(VEC[n]) <= 2: return 0                      # curva de la misma calle
    if abs(d) > 140: return None                       # giro cerrado: un bus no lo hace
    return 0 if abs(d) < 40 else (60 if d > 0 else 35)

SIG = {e: [(f, g) for f in SAL[e[1]] if (g := giro(e, f)) is not None] for e in INFO}
_c = nx.DiGraph(); _c.add_edges_from((e, f) for e, fs in SIG.items() for f, _ in fs)
NUCLEO = max(nx.strongly_connected_components(_c), key=len)   # de aquí siempre se puede salir: sin calles ciegas
SIG = {e: [(f, g) for f, g in SIG[e] if f in NUCLEO] for e in NUCLEO}
MEDIO = {e: ((XY[e[0]][0]+XY[e[1]][0])/2, (XY[e[0]][1]+XY[e[1]][1])/2) for e in NUCLEO}

def zona(p, radio, peso=.6):
    """Calles a `radio` metros o menos del punto p, prefiriendo las más cercanas."""
    z = {e: peso * d for e, m in MEDIO.items() if (d := math.dist(m, p)) <= radio}
    return z

def recorrer(capas, extra=None, dentro=None):
    """Camino más barato que pasa por una calle de cada capa, en orden. Devuelve (costo, calles, cortes)."""
    ini, traza = dict(capas[0]), []
    for capa in capas[1:]:
        dist, prev, falta = dict(ini), {}, set(capa); cola = [(d, e) for e, d in ini.items()]; heapq.heapify(cola); hecho = set()
        while cola and falta:
            d, e = heapq.heappop(cola)
            if e in hecho: continue
            hecho.add(e); falta.discard(e)
            for f, g in SIG[e]:
                if dentro is not None and f not in dentro: continue
                nd = d + g + INFO[f][1] * (extra.get(f, 1) if extra else 1)
                if nd < dist.get(f, 1e18): dist[f] = nd; prev[f] = e; heapq.heappush(cola, (nd, f))
        traza.append(prev)
        ini = {e: dist[e] + x for e, x in capa.items() if e in hecho}
        if not ini: return None
    fin = min(ini, key=ini.get); costo = ini[fin]
    # reconstrucción: en cada capa se retrocede hasta la calle de origen de esa capa
    cam, cortes, e = [fin], [], fin
    for prev in reversed(traza):
        while e in prev: e = prev[e]; cam.append(e)
        cortes.append(len(cam) - 1)
    cam.reverse(); cortes = [len(cam) - 1 - c for c in cortes][::-1]
    return costo, cam, cortes
