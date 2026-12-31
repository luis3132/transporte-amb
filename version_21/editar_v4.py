"""Nueva línea TVB3 (internamente L8): Calle 45 – Cra 9 – Quebradaseca – centro de salud de Morrorico."""
def editar(ruta, pares):
    s = open(ruta).read()
    for a, b in pares:
        assert a in s, (ruta, a)
        s = s.replace(a, b, 1)
    open(ruta, "w").write(s)

editar("10_trazado.py", [('"Avenida Quebrada Seca", "Autopista Morrorico"]', '"Avenida Quebrada Seca", "Rotonda Mesón de Los Búcaros", "Autopista Morrorico"]')])
editar("codigos.py", [('"L7": "L7"}', '"L7": "L7", "L8": "TVB3"}'), (r"\bL([1-7])\b", r"\bL([1-8])\b")])
e = "13_estaciones.py"
editar(e, [
    # cruces de TVB3 con las demás líneas
    ('PARAM = {', '''C45 = ["Calle 45", "Avenida Calle 45"]
for _n, _a, _b in [("Cra 15 × Calle 45", C45, ["Avenida Carrera 15"]), ("Cra 21 × Calle 45", ["Carrera 21"], C45),
                   ("Cra 33 × Calle 45", C45, ["Carrera 33", "Avenida Carrera 33"]),
                   ("Cra 9 × Calle 45", ["Avenida Calle 45"], ["Avenida Carrera 9", "Carrera 9"]),
                   ("Cra 21 × Quebradaseca", ["Carrera 21"], ["Avenida Quebrada Seca"])]:
    SIN_COORD[_n] = cruce_nombres(_a, _b, None)
CR = {n: (n, *SIN_COORD[n]) for n in SIN_COORD}
PARAM = {'''),
    ('        procesar(linea, T[linea][0]["coords"], ANCLAS[linea])\n',
     '        procesar(linea, T[linea][0]["coords"], ANCLAS[linea] + ([CR["Cra 15 × Calle 45"]] if linea == "L1" else []))\n'),
    ('("Cra 33 × Calle 56", 7.1097, -73.1098),', '("Cra 33 × Calle 56", 7.1097, -73.1098), CR["Cra 33 × Calle 45"],'),
    ('    procesar("L4", T["L4"][0]["coords"], l4, "norte")',
     '    procesar("L4", T["L4"][0]["coords"], l4 + [CR["Cra 21 × Calle 45"], CR["Cra 21 × Quebradaseca"]], "norte")'),
    ('    return E\n\n\nE = construir()', '''    # TVB3
    c8 = T["L8"][0]["coords"]
    t8 = Traza(c8)
    a, b = t8.punto(0), t8.punto(t8.g.length)
    inicio = _T.transform(*a, direction="INVERSE")[::-1]
    procesar("L8", c8, [(f"{barrio(*a)} (Calle 45)", *inicio), CR["Cra 33 × Calle 45"], CR["Cra 21 × Calle 45"],
                        CR["Cra 15 × Calle 45"], CR["Cra 9 × Calle 45"], ("Quebradaseca", 7.1221, -73.1281),
                        CR["Cra 21 × Quebradaseca"], ("Megamall – HUS", 7.1295, -73.1132),
                        ("Centro de Salud Morrorico", 7.129615, -73.101037)])
    return E


E = construir()'''),
    ('for (la1, n1), (la2, n2) in ENLACES_EXTRA:', '''# TVB3 conecta con cualquier estación de otra línea a 150 m o menos
for e in [x for x in E if x["linea"] == "L8"]:
    for otra in ("L1", "L2", "L4"):
        cerca = [f for f in E if f["linea"] == otra and math.dist((e["x"], e["y"]), (f["x"], f["y"])) <= 150]
        if cerca:
            d = min(cerca, key=lambda f: math.dist((e["x"], e["y"]), (f["x"], f["y"])))
            CONEXIONES[("L8", e["nombre"])].add(otra)
            CONEXIONES[(otra, d["nombre"])].add("L8")
            ENLACES.append({"de": f"L8 {e['nombre']}", "a": f"{otra} {d['nombre']}",
                            "m": round(math.dist((e["x"], e["y"]), (d["x"], d["y"]))),
                            "coords": [[e["lon"], e["lat"]], [d["lon"], d["lat"]]]})
for (la1, n1), (la2, n2) in ENLACES_EXTRA:'''),
    ('    e["tipo"] = ("terminal" if clave in TERMINALES',
     '    if e["linea"] == "L8" and (e["nombre"] == "Centro de Salud Morrorico" or e["nombre"].endswith("(Calle 45)")):\n        TERMINALES.add(clave)\n    e["tipo"] = ("terminal" if clave in TERMINALES'),
])
editar("14_entregas.py", [('}\nESTILO = {l: (cod(n)', '}\nESTILO["L8"] = ("L8 · Tranvía Calle 45 – Quebradaseca ↔ Morrorico", "#8D5524", 5)\nESTILO = {l: (cod(n)')])
