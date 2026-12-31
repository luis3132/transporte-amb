"""Comprobaciones puntuales de las dudas detectadas."""
exec(open("05_huecos.py").read().split('AF = [')[0])
def ext(n, mun="Bucaramanga"):
    pts = [c for v in V if v["tags"].get("name")==n and v["mun"]==mun for c in v["ll"]]
    if pts: print(f"  {n}: lat {min(p[0] for p in pts):.4f}..{max(p[0] for p in pts):.4f} lon {min(p[1] for p in pts):.4f}..{max(p[1] for p in pts):.4f}")
    else: print("  ", n, "no existe en", mun)
for n in ["Carrera 33","Avenida Carrera 33","Avenida Carrera 33A","Carrera 33A","Carrera 33 Bis","Calle 14","Avenida Calle 14","Carrera 30","Viaducto García Cadena","Viaducto La Flora","Avenida Samanes","Avenida Calle 61","Diagonal 15","Calle 9"]: ext(n)
ruta("L2 Megamall→Estadio", (7.1295,-73.1132), (7.1367,-73.1166), ["Avenida Carrera 33","Carrera 33","Avenida Carrera 33A","Carrera 33A","Calle 14","Avenida Calle 14","Carrera 30","Avenida Carrera 30"])
ruta("L2 Parque Floridablanca→Cacique", (7.0626,-73.0859), (7.0994,-73.1074), ["Transversal Oriental"])
ruta("L3 INEM→Plaza Mayor", (7.0854,-73.1186), (7.1030,-73.1245), ["Avenida Calle 105","Calle 105","Transversal Central"])
ruta("L3 Plaza Mayor→UTS→", (7.1030,-73.1245), (7.1050,-73.1238), ["Avenida Samanes"])
ruta("L3 UTS→La Isla", (7.1050,-73.1238), (7.1078,-73.1161), ["Avenida Samanes","Diagonal 15"])
# distancia de anclas a las vías de su línea
for n, la, lo, ns in [("Cabecera",7.1150,-73.1088,["Avenida Carrera 33","Carrera 33"]),("San Pío",7.1186,-73.1104,["Avenida Carrera 33","Carrera 33"]),("Parque Floridablanca",7.0626,-73.0859,["Transversal Oriental"])]:
    p = Point(*xy(la,lo)); print(n, "a su vía:", round(min(v["geom"].distance(p) for v in V if v["tags"].get("name") in ns)), "m")
