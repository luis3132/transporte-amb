"""Carga de datos y utilidades geométricas compartidas."""
import json
from pathlib import Path

from pyproj import Transformer
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import polygonize, unary_union
from shapely.prepared import prep

RAIZ = Path(__file__).parent
DATOS = RAIZ / "datos"
AMB = ("Bucaramanga", "Floridablanca", "Girón", "Piedecuesta")
_T = Transformer.from_crs(4326, 32618, always_xy=True)  # UTM 18N, metros


def xy(lat, lon):
    return _T.transform(lon, lat)


def cargar(nombre):
    d = json.loads((DATOS / f"{nombre}.json").read_text())
    return d["elements"] if isinstance(d, dict) else d


def municipios():
    """Polígonos (en metros) de los municipios presentes en osm_limites."""
    res = {}
    for r in cargar("osm_limites"):
        t = r.get("tags", {})
        if t.get("admin_level") != "6":
            continue
        lineas = [LineString([xy(p["lat"], p["lon"]) for p in m["geometry"]])
                  for m in r.get("members", []) if m.get("role") == "outer" and m.get("geometry")]
        polis = list(polygonize(unary_union(lineas)))
        if polis:
            res[t["name"]] = unary_union(polis)
    return res


def localizador():
    preps = {n: prep(p) for n, p in municipios().items()}

    def municipio(x, y):
        pt = Point(x, y)
        return next((n for n, p in preps.items() if p.contains(pt)), "?")

    return municipio


def vias():
    loc = localizador()
    salida = []
    for w in cargar("osm_vias"):
        coords = [xy(p["lat"], p["lon"]) for p in w["geometry"]]
        g = LineString(coords)
        m = g.interpolate(0.5, normalized=True)
        t = w.get("tags", {})
        if t.get("name") == "Diagonal 6" and loc(m.x, m.y) == "Piedecuesta" and t.get("oneway") not in ("yes", "-1"):
            # OSM la marca de doble sentido en una parte; el usuario confirmó que baja de norte a sur
            t = {**t, "oneway": "yes" if w["geometry"][0]["lat"] > w["geometry"][-1]["lat"] else "-1"}
        salida.append({"id": w["id"], "tags": t, "geom": g,
                       "ll": [(p["lat"], p["lon"]) for p in w["geometry"]], "mun": loc(m.x, m.y)})
    return salida
