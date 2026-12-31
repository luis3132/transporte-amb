"""Qué vías hay alrededor de los empalmes problemáticos (extremos, sentido, a qué se conectan)."""
import collections
from shapely.geometry import Point
from comun import *
V = vias()
EX={"footway","path","steps","cycleway","pedestrian"}
U = collections.defaultdict(set)
for v in V:
    for p in v["ll"]:
        if v["tags"]["highway"] not in EX: U[p].add(v["id"])
N = {v["id"]: v["tags"].get("name", "("+v["tags"]["highway"]+")") for v in V}
def zona(t, la, lo, r, filtro):
    print("==", t); c=Point(*xy(la,lo))
    for v in V:
        n=v["tags"].get("name","")
        if v["tags"]["highway"] in EX or n not in filtro or v["geom"].distance(c)>r: continue
        a,b=v["ll"][0],v["ll"][-1]
        con={N[i] for p in v["ll"] for i in U[p] if i!=v["id"]} - {n}
        print(f"  {n} [{v['tags']['highway']} ow={v['tags'].get('oneway')}] {a[0]:.4f},{a[1]:.4f} -> {b[0]:.4f},{b[1]:.4f} toca: {', '.join(sorted(con))}")
zona("Kennedy: fin de Av. Café Madrid", 7.1532,-73.1339, 120, ["Avenida Café Madrid","Carrera 15","Avenida Carrera 15","Autopista La Virgen - La Cemento"])
zona("Samanes", 7.1050,-73.1222, 300, ["Avenida Samanes","Calle de Los Estudiantes","Diagonal 14","Avenida Calle 57"])
