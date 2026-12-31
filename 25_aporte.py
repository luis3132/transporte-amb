"""Gente que solo tiene servicio gracias a cada ruta (se quedaría sin nada a 500 m si se elimina)."""
import contextlib, io, json, math
from collections import defaultdict
from shapely.geometry import LineString
al={"__name__":"x"}
with contextlib.redirect_stdout(io.StringIO()): exec(open("18_alimentadoras.py").read(),al)
from comun import *
MZ,LIBRE=al["MZ"],al["LIBRE"]; u=defaultdict(set); km=defaultdict(float)
for f in json.load(open("salida/alimentadores.geojson"))["features"]:
    if f["geometry"]["type"]!="LineString": continue
    c=f["properties"]["name"].split(" ·")[0]; g=LineString([xy(a,o) for o,a in f["geometry"]["coordinates"]]); km[c]+=g.length/1000
    k=max(1,round(g.length/350)); ps=[g.interpolate(i*g.length/k) for i in range(k+1)]
    u[c]|={i for i in LIBRE if any(math.dist(MZ[i][0],(p.x,p.y))<=500 for p in ps)}
P=lambda s:sum(MZ[i][1] for i in s)
for c in sorted(u,key=lambda c:P(u[c]-set().union(*(u[d] for d in u if d!=c)))):
    x=P(u[c]-set().union(*(u[d] for d in u if d!=c))); print(f"{c:5} solo ella {x:6.0f} | total {P(u[c]):6.0f} | {km[c]:4.1f} km circuito | {x/km[c]:5.0f} por km")
