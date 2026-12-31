"""Rutas de prueba de los tramos nuevos: con y sin respetar el sentido vial."""
src = open("10_trazado.py").read().split("# ---------- separador")[0]
exec(src)
def prueba(t, puntos, lista, grafo):
    nodos = [cercano(p[0], p[1], p[2] if len(p) > 2 else lista, grafo) for p in puntos]
    camino = [nodos[0]]
    for a, b in zip(nodos, nodos[1:]):
        camino += nx.shortest_path(grafo, a, b, weight=lambda u,v,d: d["l"]*(1 if d["n"] in lista else 6))[1:]
    seq, contra = [], {}
    for a, b in zip(camino, camino[1:]):
        d = grafo[a][b]
        if seq and seq[-1][0]==d["n"]: seq[-1][1]+=d["l"]
        else: seq.append([d["n"],d["l"]])
        if not D.has_edge(a,b): contra[d["n"]] = contra.get(d["n"],0)+d["l"]
    print(f"== {t} ({sum(x[1] for x in seq)/1000:.2f} km):", " > ".join(f"{n} {l:.0f}" for n,l in seq if l>15))
    if contra: print("     en contravía:", {k: round(v) for k,v in contra.items()})
portal=(7.0612,-73.0917,["Calle 5"])
c10=["Calle 10","Avenida Calle 10"]
prueba("TVF1 norte: portal → Calle 6 → Cra 8", [portal,(7.0625,-73.0862,["Calle 6"])], ["Calle 6"], D)
prueba("TVF1 sur: Cra 8 → Calle 5 → portal", [(7.0645,-73.0855,["Carrera 8"]),portal], ["Calle 5","Carrera 8"], D)
prueba("TVF1 Calle 10 al occidente", [(7.1376,-73.1178,["Carrera 30","Avenida Carrera 30"]),(7.1372,-73.1315,["Calle 10"])], c10+["Rotonda Caballo de Bolívar","Carrera 30","Avenida Carrera 30"], D)
prueba("TVF1 Calle 11 al oriente", [(7.1372,-73.1315,["Calle 10"]),(7.1362,-73.1295,["Calle 11"]),(7.1376,-73.1178,["Carrera 30","Avenida Carrera 30"])], ["Calle 11","Carrera 30","Avenida Carrera 30","Avenida Carrera 15","Carrera 15"], D)
prueba("TVB1 Provenza ida", [(7.0857,-73.1112,["Avenida Calle 105"]),(7.0903,-73.1096,["Calle 89"])], ["Avenida Calle 105","Carrera 25","Calle 104","Calle 89"], G)
prueba("TVB1 Provenza vuelta", [(7.0903,-73.1096,["Calle 89"]),(7.0880,-73.1079,["Avenida Carrera 27"]),(7.0857,-73.1125,["Avenida Calle 105"])], ["Avenida Carrera 27","Avenida Calle 105","Calle 89"], D)
prueba("TVB1 La Isla → Cra 33 (subida)", [(7.1078,-73.1161,["Diagonal 15"]),(7.1097,-73.1098,["Avenida Calle 56"])], ["Avenida Calle 56","Diagonal 15"], D)
prueba("TVB1 Cra 33 → La Isla (bajada)", [(7.1097,-73.1098,["Avenida Calle 56"]),(7.1078,-73.1161,["Diagonal 15"])], ["Avenida Calle 56","Diagonal 15"], D)
loop=["Calle 30","Avenida Carrera 19","Rotonda Centro Histórico","Avenida Los Caneyes","Avenida Carrera 26","Rotonda Gallineral","Rotonda El Carmen","Rotonda Arenales","Avenida Calle 14","Calle 14","Rotonda Villamil","Carrera 23","Calle 44","Calle 43","Carrera 27","Carrera 26","Rotonda El Poblado"]
prueba("TVG1 entrada: Calle 43/Cra 27 → Cra 26 → Calle 30 → parque", [(7.0740,-73.1703,["Calle 43"]),(7.0675,-73.1694,["Calle 30"])], ["Calle 43","Carrera 26","Rotonda El Poblado","Calle 30"], G)
prueba("TVG1 retorno", [(7.0675,-73.1694,["Calle 30"]),(7.0668,-73.1672,["Rotonda Centro Histórico"]),(7.0645,-73.1665,["Avenida Los Caneyes"]),(7.0583,-73.1702,["Rotonda Arenales"]),(7.0592,-73.1658,["Rotonda Villamil"]),(7.0668,-73.1672,["Rotonda Centro Histórico"]),(7.0738,-73.1678,["Carrera 23"]),(7.0740,-73.1703,["Calle 43"])], loop, D)
prueba("TVF1 norte corto: portal → Calle 6", [portal,(7.0618,-73.0880,["Calle 6"])], ["Calle 6","Calle 5"], D)
for v in V:
    n=v["tags"].get("name")
    if n in ("Calle 200","Calle 5A") or (n=="Carrera 26" and v["mun"]=="Girón" and 7.0665<v["ll"][0][0]<7.069) or (n=="Calle 30" and v["mun"]=="Girón" and -73.171<v["ll"][0][1]<-73.167):
        print("  ",n,v["tags"]["highway"],v["tags"].get("oneway"),[round(x,5) for x in v["ll"][0]],[round(x,5) for x in v["ll"][-1]])
