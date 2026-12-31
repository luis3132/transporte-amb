"""Lista las calles por las que pasa cada ruta: python 26_calles.py P1 AF4"""
import json, sys
import bus
for f in json.load(open("salida/alimentadores.geojson"))["features"]:
    n = f["properties"]["name"]
    if n.split(" ·")[0] in sys.argv[1:] and f["geometry"]["type"] == "LineString":
        k = [(round(a, 7), round(o, 7)) for o, a in f["geometry"]["coordinates"]]; q = []
        for e in zip(k, k[1:]):
            c = bus.INFO[e][3]
            if not q or q[-1][0] != c: q.append([c, 0])
            q[-1][1] += bus.INFO[e][0]
        print("##", n, "\n  ", " > ".join(f"{c} {l:.0f}" for c, l in q))
