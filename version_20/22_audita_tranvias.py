"""Tranvías: tramos que van sobre una calle de un solo sentido en contra (según el sentido en que está dibujado)
y, en los trazos bidireccionales, calles de un solo sentido sin calzada contraria a ≤35 m."""
import json, math
from collections import defaultdict
from shapely.geometry import LineString, Point
from shapely.strtree import STRtree
from comun import *
OK={"trunk","trunk_link","primary","primary_link","secondary","secondary_link","tertiary","tertiary_link","residential","unclassified","living_street","busway","service"}
S=[]
for v in vias():
    t=v["tags"]
    if t["highway"] not in OK: continue
    ow=t.get("oneway") or ("yes" if t.get("junction") in("roundabout","circular") else "no")
    ps=[xy(*p) for p in v["ll"]]
    if ow=="-1": ps=ps[::-1]
    for a,b in zip(ps,ps[1:]):
        if a!=b: S.append((LineString([a,b]),ow in("yes","1","true","-1"),t.get("name","s/n")))
T=STRtree([s[0] for s in S])
def rumbo(a,b): return math.atan2(b[1]-a[1],b[0]-a[0])
UN={"L2":["Sentido","Calle 10 hacia","Calle 11 hacia","Salida","Regreso"],"L3":["Entrada","Salida"],"L4":["Sentido"],"L5":["Retorno","Entrada"],"L8":["Hacia"],"L9":["Hacia"]}
for l,ts in json.load(open("datos/trazado.json")).items():
    if l in("L1","L7","L6"): continue
    for t in ts:
        g=LineString([xy(la,lo) for lo,la in t["coords"]]); uni=any(t["titulo"].startswith(p) for p in UN.get(l,[]))
        r=defaultdict(float); s=0
        while s+10<g.length:
            a,b=g.interpolate(s),g.interpolate(s+10); m=g.interpolate(s+5); th=rumbo((a.x,a.y),(b.x,b.y)); s+=10
            fav=con=False; n=None; best=99
            for i in T.query(m.buffer(35)):
                q,one,nom=S[i]; d=q.distance(m)
                c=q.coords; al=math.cos(rumbo(c[0],c[1])-th)
                if d>35 or abs(al)<.8: continue
                if d<best: best,n=d,nom
                lim=12 if uni else 35
                if d<=lim:
                    if not one: fav=con=True
                    elif al>0: fav=True
                    else: con=True
            if n is None: r["sin vía"]+=10
            elif not fav: r["CONTRA "+n]+=10
            elif not uni and not con: r["solo ida: "+n]+=10
        print(l,t["titulo"][:55],"(1 sentido)" if uni else "(doble)",{k:round(v) for k,v in r.items() if v>=40})
