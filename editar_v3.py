"""Cambios: salida de Provenza, TVF1 hasta la Calle 200, TVB2 por la Calle 56 e intercambiador La Gran Ladera."""
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import nearest_points
from pyproj import Transformer
from comun import xy, vias
import json

def editar(ruta, pares):
    s = open(ruta).read()
    for a, b in pares:
        assert a in s, (ruta, a)
        s = s.replace(a, b, 1)
    open(ruta, "w").write(s)

inv = Transformer.from_crs(32618, 4326, always_xy=True)
def ll(p):
    o, a = inv.transform(p.x, p.y)
    return round(a, 6), round(o, 6)

# Predio del portal (OSM "Metrolinea - Portal Papi Quiero Piña"): centro de su caja envolvente
portal = Point(*xy((7.0608366 + 7.0630851) / 2, (-73.0948334 + -73.0928972) / 2))
c200 = [LineString([xy(*p) for p in v["ll"]]) for v in vias() if v["tags"].get("name") == "Calle 200"]
est = min((nearest_points(g, portal)[0] for g in c200), key=portal.distance)
m1 = LineString([xy(a, o) for o, a in json.load(open("datos/trazado.json"))["L1"][0]["coords"]])
est_m1 = m1.interpolate(m1.project(est))
E_LAT, E_LON = ll(est)
M_LAT, M_LON = ll(est_m1)
print("estación Calle 200", E_LAT, E_LON, "| M1", M_LAT, M_LON, "| separación", round(est.distance(est_m1)), "m | patio", ll(portal))

t = "10_trazado.py"
editar(t, [
    ('portal = cercano(7.0616, -73.0915, ["Calle 5"], D)', f'portal = cercano({E_LAT}, {E_LON}, ["Calle 200"], D)'),
    ('["Calle 5", "Calle 5A", "Carrera 4", "Calle 6", "Carrera 8"],', '["Calle 200", "Calle 5", "Calle 5A", "Carrera 4", "Calle 6", "Carrera 8"],'),
    # salida de Provenza por la rampa "Salida a Avenida Calle 105"
    ('["Calle 89", "Metrolínea", "Avenida Carrera 27", "Avenida Calle 105"], [pp, (7.0872, -73.1080), par], False),',
     '["Calle 89", "Metrolínea", "Avenida Carrera 27", "Salida a Avenida Calle 105", "Avenida Calle 105"],\n         [pp, cercano(7.0887, -73.1090, ["Salida a Avenida Calle 105"]), par], False),'),
    ('n4n = ["Carrera 21", "Diagonal 15", "Calle 9",', 'n4n = ["Avenida Calle 56", "Carrera 21", "Diagonal 15", "Calle 9",'),
    ('[cercano(7.1078, -73.1161, ["Carrera 21"], D), (7.1220, -73.1240), (7.1389, -73.1215)], "dirigido"),',
     '[cercano(7.1078, -73.1161, ["Diagonal 15"]), cruce(["Avenida Calle 56"], ["Diagonal 15"], (7.1088, -73.1190)),\n'
     '          cruce(["Avenida Calle 56"], ["Carrera 21"], (7.1088, -73.1164)), (7.1220, -73.1240), (7.1389, -73.1215)], False),'),
])
editar("anclas.py", [('("Papi Quiero Piña", 7.0616, -73.0910)', f'("Papi Quiero Piña", {M_LAT}, {M_LON})')])

LAD = (7.089241, -73.133223)  # estación La Gran Ladera de TVB1
e = "13_estaciones.py"
editar(e, [
    ('True, (7.0616, -73.0910))', f'True, ({E_LAT}, {E_LON}))'),
    ('procesar("L3", l3["Provenza – La Isla"], [a for a in ANCLAS["L3"] if a[0] != "Provenza"])',
     f'procesar("L3", l3["Provenza – La Isla"], [a for a in ANCLAS["L3"] if a[0] != "Provenza"] + [("La Gran Ladera", {LAD[0]}, {LAD[1]})])'),
    ('[a for a in ANCLAS["L5"] if a[0] != "Parque principal de Girón"])',
     f'[("La Gran Ladera", {LAD[0]}, {LAD[1]}) if a[0] == "Puente El Bueno" else a\n                                                          for a in ANCLAS["L5"] if a[0] != "Parque principal de Girón"])'),
    ('("L3", "Terminal de Transportes", "L5"),', '("L3", "La Gran Ladera", "L5"),'),
])
editar("14_entregas.py", [
    ('SAL.mkdir(exist_ok=True)\n',
     'for e in S["estaciones"]:\n    if e["nombre"] == "Papi Quiero Piña" and "Estación principal" not in e["justificacion"]:\n'
     '        e["tipo"] = "intercambiador"\n        e["justificacion"] = "Estación principal propuesta (monorriel y tranvía) con cuarto de máquinas. " + e["justificacion"]\n'
     'SAL.mkdir(exist_ok=True)\n'),
    ('    (SAL / f"{CODIGO[l]}.geojson").write_text',
     '    if l == "L1":\n        fs.append({"type": "Feature", "geometry": {"type": "Point", "coordinates": [-73.093865, 7.061961]},\n'
     '                   "properties": {"name": "Cuarto de máquinas y patio-taller (propuesto)",\n'
     '                                  "description": "Predio del Portal Papi Quiero Piña, junto a la Calle 200.",\n'
     '                                  "_umap_options": {"color": "#222222", "iconClass": "Circle", "iconSize": 22}}})\n'
     '    (SAL / f"{CODIGO[l]}.geojson").write_text'),
])
