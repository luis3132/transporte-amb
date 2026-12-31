"""Conteo de equipamientos por tipo y municipio, y población."""
import collections
from comun import *
loc = localizador()
C = collections.defaultdict(collections.Counter)
for e in cargar("osm_equipamientos"):
    t = e.get("tags", {}); c = e.get("center", e)
    tipo = (t.get("shop")=="mall" and "centro comercial") or {"university":"universidad","college":"instituto/técnica","school":"colegio","hospital":"hospital","clinic":"clínica","marketplace":"plaza de mercado","bus_station":"terminal/estación de bus","townhall":"gobierno","courthouse":"gobierno"}.get(t.get("amenity")) or {"stadium":"estadio","park":"parque (con nombre)"}.get(t.get("leisure")) or (t.get("office")=="government" and "gobierno") or (t.get("public_transport")=="station" and "terminal/estación de bus") or ("aeropuerto" if t.get("aeroway") else None)
    if tipo: C[tipo][loc(*xy(c["lat"], c["lon"]))] += 1
print("tipo | total AMB | " + " | ".join(AMB) + " | fuera")
for k, v in sorted(C.items()):
    tot = sum(v[m] for m in AMB); print(f"{k} | {tot} | " + " | ".join(str(v[m]) for m in AMB) + f" | {sum(v.values())-tot}")
P = collections.defaultdict(collections.Counter)
for f in cargar("dane_manzanas"):
    a = f["attributes"]; P[a["MPIO_CDPMP"]][a["CLAS_CCDGO"]] += a["TP27_PERSO"] or 0
    P[a["MPIO_CDPMP"]]["sin"] += 0 if a["TP27_PERSO"] else 1
print({k: dict(v) for k, v in P.items()})
