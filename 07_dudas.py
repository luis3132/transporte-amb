"""Salidas reales desde los puntos que no tocan su vía (sin forzar el extremo a una vía de la lista)."""
exec(open("05_huecos.py").read().split('AF = [')[0])
def libre(t, a, b, lista):
    global nodo
    pa, pb = nodo(*a), nodo(*b)
    r = nx.shortest_path(G, pa, pb, weight=lambda u,v,d: d["l"]*(1 if d["n"] in lista else 3))
    seq = []
    for u, v in zip(r, r[1:]):
        d = G[u][v]
        if seq and seq[-1][0] == d["n"]: seq[-1][1] += d["l"]
        else: seq.append([d["n"], d["l"]])
    from shapely.geometry import LineString
    print(f"== {t} ({sum(s[1] for s in seq)/1000:.2f} km):", " > ".join(f"{n} [{l:.0f} m]" for n,l in seq if l>25))
    return LineString(r)
libre("Parque Floridablanca→Transv. Oriental", (7.0626,-73.0859), (7.0760,-73.0900), ["Transversal Oriental"])
l3 = libre("Transv. Central→Plaza Mayor", (7.0854,-73.1186), (7.1030,-73.1245), ["Avenida Calle 105","Transversal Central"])
libre("Plaza Mayor→UTS", (7.1030,-73.1245), (7.1050,-73.1238), [])
for n, la, lo in [("Terminal de Transportes",7.0880,-73.1291),("Puente El Bueno",7.0887,-73.1334)]:
    print(f"  ruta L3 de prueba pasa a {l3.distance(Point(*xy(la,lo))):.0f} m de {n}")
for v in V:
    if v["tags"].get("name")=="Viaducto García Cadena": print("  García Cadena:", {k:v["tags"].get(k) for k in ("highway","oneway","bridge","layer","lanes")}, f"{v['geom'].length:.0f} m")
