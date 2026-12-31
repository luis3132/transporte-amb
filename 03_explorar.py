"""Lista nombres de vías por municipio y las vías cercanas a cada estación ancla."""
import re, collections
from shapely.geometry import Point
from comun import *
from anclas import ANCLAS

V = vias()
print("municipios:", list(municipios()))
largo = collections.defaultdict(float)
for v in V:
    n = v["tags"].get("name")
    if n:
        largo[(v["mun"], n)] += v["geom"].length
PAT = r"(^(avenida )?carrera (9|15|17|21|22|26|30|33)$|^(avenida )?calle (9|10|14|43|105)$|autopista|transversal|diagonal 15|samanes|rionegro|al mar|palenque|caf[eé] madrid|viaducto|libertador|garc[ií]a cadena|g[ií]r[oó]n|piedecuesta|paseo|quebradaseca|anillo)"
print("\n== Vías candidatas (municipio | nombre | km de tramos)")
for (m, n), l in sorted(largo.items()):
    if re.search(PAT, n, re.I):
        print(f"{m} | {n} | {l/1000:.2f}")
print("\n== Vías con nombre a menos de 120 m de cada ancla")
for linea, xs in ANCLAS.items():
    for nom, la, lo in xs:
        if la is None: continue
        p = Point(*xy(la, lo))
        cerca = {}
        for v in V:
            if v["tags"].get("highway") in ("footway","path","steps","cycleway"): continue
            d = v["geom"].distance(p)
            n = v["tags"].get("name")
            if n and d < 120 and d < cerca.get(n, 999): cerca[n] = d
        print(linea, nom, "->", "; ".join(f"{n} {d:.0f}m" for n, d in sorted(cerca.items(), key=lambda x: x[1])[:5]) or "NADA")
