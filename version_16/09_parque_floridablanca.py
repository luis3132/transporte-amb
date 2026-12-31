"""Caminos cortos desde el Parque de Floridablanca hasta cualquier punto de la Transversal Oriental."""
exec(open("05_huecos.py").read().split('AF = [')[0])
a = nodo(7.0626,-73.0859)
destinos = [n for n in G if any(d["n"]=="Transversal Oriental" for d in G[n].values())]
H = G.copy(); H.remove_edges_from([(u,v) for u,v,d in G.edges(data=True) if d["h"] in ("residential","living_street","service")])
for titulo, g in [("más corta por cualquier calle", G), ("solo vías principales (sin calles residenciales)", H)]:
    if a not in g or not list(g[a]):
        a2 = min((n for n in g if list(g[n])), key=lambda n:(n[0]-a[0])**2+(n[1]-a[1])**2)
    else: a2 = a
    dist, paths = nx.single_source_dijkstra(g, a2, weight="l")
    d = min((n for n in destinos if n in dist), key=dist.get)
    seq = []
    for u, v in zip(paths[d], paths[d][1:]):
        e = g[u][v]
        if seq and seq[-1][0]==e["n"]: seq[-1][1]+=e["l"]
        else: seq.append([e["n"], e["l"]])
    print(f"{titulo}: {dist[d]/1000:.2f} km (arranca a {((a2[0]-a[0])**2+(a2[1]-a[1])**2)**.5:.0f} m del parque):", " > ".join(f"{n} [{l:.0f} m]" for n,l in seq if l>25))
