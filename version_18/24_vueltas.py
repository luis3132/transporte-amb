"""Busca vueltas de ~180° hechas en pocos metros (aunque sean en dos giros): compara el rumbo 25 m antes y después."""
import json, math
from shapely.geometry import LineString
from comun import *
import bus
for f in json.load(open("salida/alimentadores.geojson"))["features"]:
    if f["geometry"]["type"]!="LineString": continue
    k=[(round(a,7),round(o,7)) for o,a in f["geometry"]["coordinates"]]; g=LineString([xy(*p) for p in k]); s=30; ult=-99
    while s<g.length-30:
        a,b,c,d=[g.interpolate(x) for x in (s-28,s-10,s+10,s+28)]
        t=abs((math.degrees(math.atan2(d.y-c.y,d.x-c.x)-math.atan2(b.y-a.y,b.x-a.x))+180)%360-180)
        if t>150 and s-ult>60:
            m=g.interpolate(s); e=min(bus.MEDIO,key=lambda e:math.dist(bus.MEDIO[e],(m.x,m.y))); ult=s
            lo,la=json.loads(json.dumps(__import__("pyproj").Transformer.from_crs(32618,4326,always_xy=True).transform(m.x,m.y)))
            print(f["properties"]["name"].split(" ·")[0],f["properties"]["name"][-8:],round(s),"m",round(t),"°",bus.INFO[e][3],"principal" if bus.INFO[e][4] else "local",round(la,5),round(lo,5))
        s+=5
