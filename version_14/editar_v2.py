"""Cambios pedidos el 31-dic a TVF1 (L2), TVB1 (L3) y TVG1 (L5)."""
def editar(ruta, pares):
    s = open(ruta).read()
    for a, b in pares:
        assert a in s, (ruta, a)
        s = s.replace(a, b, 1)
    open(ruta, "w").write(s)

def bloque(ruta, ini, fin, nuevo):
    s = open(ruta).read(); a = s.index(ini); b = s.index(fin, a)
    open(ruta, "w").write(s[:a] + nuevo + s[b:])

t = "10_trazado.py"
editar(t, [
    ('    if t["highway"] in EXCLUIR:\n        continue\n    nodos',
     '    if t["highway"] in EXCLUIR and not (t["highway"] == "pedestrian" and t.get("name") in PEATONALES and v["mun"] == "Girón"):\n        continue\n    nodos'),
    ('G = nx.Graph()      #', 'PEATONALES = {"Carrera 26", "Calle 30"}  # el tranvía a Girón entra por tramos peatonales\nG = nx.Graph()      #'),
])
bloque(t, '    flora = ["Viaducto La Flora"]', '    n3 = [', '''    flora = ["Viaducto La Flora"]
    to = ["Transversal Oriental"]
    v33a = ["Avenida Carrera 33A"]
    c14, c30, c33, qs = ALIAS["c14"], ALIAS["cra30"], ALIAS["cra33"], ALIAS["qs"]
    c10, c15 = ALIAS["c10"], ALIAS["cra15"]
    buc = ["Carrera 8", "Carrera 7", "Salida a Avenida Bucarica", "Avenida Bucarica"]
    s = cruce(v33a, c33, (7.1256, -73.1126))           # separación de sentidos (sur)
    n = cruce(c30 + ["Rotonda Estadio"], c14, (7.1345, -73.1179))  # reunión (norte)
    j6 = cruce(["Carrera 8"], ["Calle 6"], (7.0628, -73.0857))     # empalme del parque
    portal = cercano(7.0616, -73.0915, ["Calle 5"], D)
    j10 = cruce(c30, c10, (7.1376, -73.1178))
    o10 = cruce(c10, c15, (7.1372, -73.1315))
    o11 = cruce(["Calle 11"], c15, (7.1362, -73.1310))
    e11 = cruce(["Calle 11"], c30, (7.1366, -73.1178))
    L["L2"] = [
        ("Parque Floridablanca – Cra 33", buc + to + flora, [j6, (7.0760, -73.0915), (7.1046, -73.1093)], True),
        ("Parque lineal Cra 33", flora + c33, [(7.1046, -73.1093), (7.1150, -73.1105), s], True),
        ("Sentido norte (Cra 33A y Calle 14)", v33a + c14 + c30 + ["Rotonda Estadio"], [s, n], False),
        ("Sentido sur (Cra 30, Quebradaseca, Cra 33)", c30 + qs + c33 + ["Rotonda Estadio"],
         [n, cruce(c30, qs, (7.1284, -73.1168)), cruce(qs, c33, (7.1300, -73.1144)), s], False),
        ("Cra 30 (Estadio – Calle 10)", c30 + ["Rotonda Estadio"], [n, j10], True),
        ("Calle 10 hacia el occidente", c10 + ["Rotonda Caballo de Bolívar"], [j10, o10], "dirigido"),
        ("Calle 11 hacia el oriente", ["Calle 11"] + c15 + c30, [o10, o11, e11, j10], "dirigido"),
        ("Salida del portal (sube por Calle 6)", ["Calle 5", "Calle 5A", "Carrera 4", "Calle 6", "Carrera 8"],
         [portal, (7.0618, -73.0875), j6], "dirigido"),
        ("Regreso al portal (baja por Calle 5)", ["Carrera 8", "Calle 5", "Calle 200"], [j6, portal], "dirigido"),
    ]

''')
bloque(t, '    n3 = [', '    n4n = [', '''    n3 = [*ALIAS["c105"], "Transversal Central", "Carrera 8", "Avenida Calle 61", "Avenida Samanes",
          "Avenida Calle 57", "Avenida Calle 56", "Diagonal 15"]
    par = cruce(["Avenida Calle 105"], ["Carrera 25"], (7.0857, -73.1112))
    pp = cercano(7.0903, -73.1096, ["Calle 89"])
    c56 = ["Avenida Calle 56"]
    x33 = cruce(c56, ALIAS["cra33"], (7.1097, -73.1098))
    L["L3"] = [
        ("Provenza – La Isla", n3, [par, (7.0854, -73.1186), (7.0880, -73.1330), (7.1030, -73.1245),
                                    (7.1065, -73.1209), (7.1078, -73.1161)], True),
        ("Entrada al Portal Provenza (Cra 25, Calle 104, Calle 89)",
         ["Avenida Calle 105", "Carrera 25", "Calle 104", "Calle 89"], [par, pp], False),
        ("Salida del Portal Provenza (Cra 27 y Calle 105)",
         ["Calle 89", "Metrolínea", "Avenida Carrera 27", "Avenida Calle 105"], [pp, (7.0872, -73.1080), par], False),
        ("La Isla – Cra 33 (Calle 56)", c56 + ["Diagonal 15"] + ALIAS["cra33"],
         [(7.1078, -73.1161), x33, (7.1103, -73.1098)], True),
    ]

''')
bloque(t, '    n5 = [', '    n6 = [', '''    n5 = ["Diagonal 15", "Salida a Diagonal 15", "Avenida Carrera 27", "Autopista Girón", "Calle 43"]
    g = cruce(["Calle 43"], ["Carrera 27"], (7.0740, -73.1703))   # aquí se parte en Girón
    parque = cruce(["Carrera 26"], ["Calle 30"], (7.0672, -73.1698))
    vuelta = ["Calle 30", "Rotonda Centro Histórico", "Avenida Carrera 19", "Avenida Los Caneyes",
              "Rotonda Gallineral", "Rotonda El Carmen", "Avenida Carrera 26", "Rotonda Arenales", "Calle 14",
              "Avenida Calle 14", "Rotonda Villamil", "Carrera 23", "Calle 44", "Carrera 27"]
    L["L5"] = [
        ("Puerta del Sol – Cra 27 con Calle 43", n5, [(7.1061, -73.1137), (7.0887, -73.1334), (7.0852, -73.1605), g], True),
        ("Entrada al parque (Cra 26)", ["Calle 43", "Rotonda El Poblado", "Carrera 26", "Calle 30"], [g, parque], False),
        ("Retorno (Los Caneyes, Calle 14, Cra 23)", vuelta,
         [parque, (7.0668, -73.1672), (7.0583, -73.1702), (7.0592, -73.1658), (7.0668, -73.1672), (7.0715, -73.1678), g], "dirigido"),
    ]

''')

editar("anclas.py", [
    ('("Portal del Norte", 7.1464, -73.1307), ("Cra 15 × Calle 9", None, None)', '("Portal del Norte", 7.1464, -73.1307), ("Cra 15 × Calle 10", None, None)'),
])

e = "13_estaciones.py"
editar(e, [('"Cra 15 × Calle 9": cruce_nombres(["Calle 9"]', '"Cra 15 × Calle 10": cruce_nombres(["Calle 10"]')])
bloque(e, '    for linea in ("L1", "L3", "L5", "L6"):', '    # L4: se ubican', '''    for linea in ("L1", "L6"):
        procesar(linea, T[linea][0]["coords"], ANCLAS[linea])
    seg = {l: {t["titulo"]: t["coords"] for t in T[l]} for l in ("L2", "L3", "L5")}

    # TVF1
    l2 = seg["L2"]
    tronco = l2["Parque Floridablanca – Cra 33"] + l2["Parque lineal Cra 33"][1:]
    procesar("L2", tronco, [("Parque Floridablanca", 7.0626, -73.0859), ("Cacique – Neomundo", 7.0994, -73.1074),
                            ("Cra 33 × Calle 56", 7.1097, -73.1098), ("Cabecera", 7.1150, -73.1088), ("San Pío", 7.1186, -73.1104)])
    procesar("L2", l2["Sentido norte (Cra 33A y Calle 14)"], [("Megamall – HUS", 7.1295, -73.1132)], "norte", ramal=True)
    procesar("L2", l2["Sentido sur (Cra 30, Quebradaseca, Cra 33)"], [("Megamall – HUS (sur)", 7.1295, -73.1132)], "sur", ramal=True)
    procesar("L2", l2["Cra 30 (Estadio – Calle 10)"], [("Estadio", 7.1367, -73.1166)])
    # Calle 10: solo las paradas pedidas, sin intermedias de relleno
    t10 = Traza(l2["Calle 10 hacia el occidente"])
    for nombre, la, lo in [("UIS", 7.1389, -73.1203), ("Portal de la UIS", 7.13717, -73.12224),
                           ("Parque Cristo Rey", 7.13666, -73.12914), ("Cra 15 × Calle 10", *SIN_COORD["Cra 15 × Calle 10"])]:
        poner("L2", t10, t10.g.project(Point(*xy(la, lo))), nombre, True, (la, lo), "occidente")
    t11 = Traza(l2["Calle 11 hacia el oriente"])
    fin = t11.g.project(Point(*xy(7.1389, -73.1203)))
    usados = {x["nombre"] for x in E if x["linea"] == "L2"}
    for s in intermedias(t11, [0, fin], 350, 600, 500):
        nombre, _ = nombre_intermedia(t11, s, usados)
        usados.add(nombre)
        poner("L2", t11, s, nombre, False, None, "oriente")
    poner("L2", t11, fin, "UIS", True, None, "oriente")
    s5 = Traza(l2["Regreso al portal (baja por Calle 5)"])
    poner("L2", s5, s5.g.length, "Papi Quiero Piña", True, (7.0616, -73.0910))
    procesar("L2", l2["Regreso al portal (baja por Calle 5)"], [], "sur", ramal=True)
    procesar("L2", l2["Salida del portal (sube por Calle 6)"], [], "norte", ramal=True)

    # TVB1
    l3 = seg["L3"]
    procesar("L3", l3["Provenza – La Isla"], [a for a in ANCLAS["L3"] if a[0] != "Provenza"])
    ent = Traza(l3["Entrada al Portal Provenza (Cra 25, Calle 104, Calle 89)"])
    poner("L3", ent, ent.g.length, "Provenza", True, (7.0903, -73.1096))
    procesar("L3", l3["Entrada al Portal Provenza (Cra 25, Calle 104, Calle 89)"], [], "entrada", ramal=True)
    sub = Traza(l3["La Isla – Cra 33 (Calle 56)"])
    poner("L3", sub, sub.g.length, "Cra 33 × Calle 56", True)
    procesar("L3", l3["La Isla – Cra 33 (Calle 56)"], [], "", ramal=True)

    # TVG1
    l5 = seg["L5"]
    procesar("L5", l5["Puerta del Sol – Cra 27 con Calle 43"], [a for a in ANCLAS["L5"] if a[0] != "Parque principal de Girón"])
    pq = Traza(l5["Entrada al parque (Cra 26)"])
    poner("L5", pq, pq.g.length, "Parque principal de Girón", True, (7.0675, -73.1694))
    procesar("L5", l5["Entrada al parque (Cra 26)"], [], "entrada", ramal=True)
    procesar("L5", l5["Retorno (Los Caneyes, Calle 14, Cra 23)"], [], "retorno", ramal=True)

''')
editar(e, [
    ('("L2", "Parque Floridablanca"),\n              ("L2", "Cra 15 × Calle 9"), ("L3", "Provenza"), ("L3", "La Isla"),',
     '("L2", "Papi Quiero Piña"),\n              ("L3", "Provenza"), ("L3", "Cra 33 × Calle 56"),'),
    ('CONEX = [("L1", "Cra 15 × Calle 9", "L2"),', 'CONEX = [("L1", "Cra 15 × Calle 10", "L2"), ("L1", "Papi Quiero Piña", "L2"), ("L3", "Cra 33 × Calle 56", "L2"),'),
])

editar("14_entregas.py", [
    ("Tranvía Floridablanca ↔ Cra 15", "Tranvía Papi Quiero Piña ↔ Cra 15"),
    ("Tranvía Provenza ↔ La Isla", "Tranvía Portal Provenza ↔ Cra 33"),
])
