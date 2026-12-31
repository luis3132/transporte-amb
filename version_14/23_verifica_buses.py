"""Comprobación independiente de bus.py: lee el GeoJSON final y lo contrasta con los datos crudos de OSM."""
import json, math
from collections import defaultdict
from comun import *
OK={"trunk","trunk_link","primary","primary_link","secondary","secondary_link","tertiary","tertiary_link","residential","unclassified","living_street"}
S=defaultdict(list)
for w in cargar("osm_vias"):
    t=w["tags"]; ks=[(round(p["lat"],7),round(p["lon"],7)) for p in w["geometry"]]
    ow=t.get("oneway") or ("yes" if t.get("junction") in("roundabout","circular") else "no")
    for a,b in zip(ks,ks[1:]):
        S[a,b].append((w["id"],t,ow!="-1")); S[b,a].append((w["id"],t,ow not in("yes","1","true")))
V=defaultdict(set)
for a,b in S: V[a].add(b)
prohib=set()
for r in json.load(open("datos/osm_giros.json"))["elements"]:
    if r["type"]=="relation" and r["tags"].get("restriction","").startswith("no_"):
        g=lambda k:[x for x in r["members"] if x["role"]==k]
        for v in g("via"):
            if v["type"]=="node":
                for f in g("from"):
                    for t in g("to"): prohib.add((f["ref"],(round(v["lat"],7),round(v["lon"],7)),t["ref"]))
tot=defaultdict(int); ent={}
for f in json.load(open("salida/alimentadores.geojson"))["features"]:
    if f["geometry"]["type"]!="LineString": continue
    n=f["properties"]["name"]; k=[(round(a,7),round(o,7)) for o,a in f["geometry"]["coordinates"]]
    e=defaultdict(int); cod=n.split(" ·")[0]
    for a,b in zip(k,k[1:]):
        c=S.get((a,b),[])
        if not c: e["fuera de vía"]+=1
        elif not any(x[2] for x in c): e["contravía"]+=1
        elif not any(x[1]["highway"] in OK and x[1].get("access") not in("private","no") for x in c): e["no apta"]+=1
    for a,b,c in zip(k,k[1:],k[2:]):
        if a==c: e["devolución en U" if b!=(7.070262,-73.0715245) else "vuelta en terminal El Santísimo (prevista)"]+=1
        p,q,r=xy(*a),xy(*b),xy(*c); g=abs((math.degrees(math.atan2(r[1]-q[1],r[0]-q[0])-math.atan2(q[1]-p[1],q[0]-p[0]))+180)%360-180)
        mayor=lambda x:any(z[1]["highway"].split("_")[0] in("trunk","primary","secondary") for z in x)
        if g>100 and mayor(S[a,b]) and mayor(S[b,c]): e["vuelta en separador"]+=1
        if any((x[0],b,y[0]) in prohib for x in S[a,b] for y in S[b,c]) : e["giro prohibido"]+=1
    ent[n]=k
    if n.endswith("(vuelta)"):
        i=ent[n.replace("(vuelta)","(ida)")]
        if i[-1]!=k[0]: e["ida y vuelta no empalman"]+=1
        if i[-2]==k[1]: e["devolución en U al final" if k[0]!=(7.070262,-73.0715245) else "vuelta en terminal El Santísimo (prevista)"]+=1
    for x,y in e.items(): tot[x]+=y
    if e: print(n,dict(e))
print("trazos revisados:",len(ent),"| fallas:",dict(tot) or "ninguna")
