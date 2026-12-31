"""Metros que cada alimentador comparte (a ≤60 m) con monorriel o tranvía, por sentido."""
import json
from shapely.geometry import LineString
from shapely.ops import unary_union
from comun import *
def cargar_geo(c): return json.load(open(f"salida/{c}.geojson"))["features"]
troncal = unary_union([LineString([xy(la, lo) for lo, la in f["geometry"]["coordinates"]])
                       for c in ("M1", "TVF1", "TVB1", "TVB2", "TVG1", "TVB3")
                       for f in cargar_geo(c) if f["geometry"]["type"] == "LineString"]).buffer(60)
for f in cargar_geo("alimentadores"):
    if f["geometry"]["type"] == "LineString":
        g = LineString([xy(la, lo) for lo, la in f["geometry"]["coordinates"]])
        print(f"{f['properties']['name']:55} total {g.length/1000:5.1f} km  compartido {g.intersection(troncal).length/1000:5.2f} km")
