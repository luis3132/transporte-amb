"""TVB3 pasa a ser el bus alimentador ALB1: Autopista Chimitá – Calle 45 – Cra 9 – Quebradaseca – Morrorico."""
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
bloque(t, '    n8 = [', '    n6 = [', '''    n8 = ["Autopista Chimitá", "Calle 45", "Avenida Calle 45", "Carrera 9", "Avenida Carrera 9",
          "Avenida Quebrada Seca", "Rotonda Mesón de Los Búcaros", "Autopista Morrorico"]
    k9 = cruce(["Avenida Calle 45"], ["Carrera 9", "Avenida Carrera 9"], (7.1123, -73.1296))
    inicio = min((n for u, v, d in G.edges(data=True) if d["n"] == "Avenida Calle 45" for n in (u, v)),
                 key=lambda n: n[1])                              # extremo occidental, junto a la Autopista Chimitá
    L["L8"] = [("Autopista Chimitá – Morrorico", n8,
                [inicio, k9, (7.1209, -73.1313), (7.129615, -73.101037)], True)]

''')

e = "13_estaciones.py"
editar(e, [
    (' + ([CR["Cra 15 × Calle 45"]] if linea == "L1" else []))', ')'),
    (' CR["Cra 33 × Calle 45"],', ''),
    ('l4 + [CR["Cra 21 × Calle 45"], CR["Cra 21 × Quebradaseca"]]', 'l4 + [CR["Cra 21 × Quebradaseca"]]'),
    ('    for otra in ("L1", "L2", "L4"):', '    for otra in ("L1", "L2", "L4", "L6"):'),
    ('PARAM = {"L1": (800, 1500, 1100),', 'PARAM = {"L8": (250, 500, 400), "L1": (800, 1500, 1100),'),
])
bloque(e, '    # TVB3\n', '    return E\n\n\nE = construir()', '''    # ALB1 (bus alimentador)
    c8 = T["L8"][0]["coords"]
    ini = (c8[0][1], c8[0][0])
    procesar("L8", c8, [("Autopista Chimitá (Calle 45)", *ini), CR["Cra 9 × Calle 45"], ("Quebradaseca", 7.1221, -73.1281),
                        CR["Cra 21 × Quebradaseca"], ("Megamall – HUS", 7.1295, -73.1132),
                        ("Centro de Salud Morrorico", 7.129615, -73.101037)])
''')

editar("codigos.py", [('"L8": "TVB3"', '"L8": "ALB1"')])
editar("14_entregas.py", [('("L8 · Tranvía Calle 45 – Quebradaseca ↔ Morrorico", "#8D5524", 5)',
                           '("L8 · Alimentador Autopista Chimitá ↔ Morrorico", "#8D5524", 3)')])
