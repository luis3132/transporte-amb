"""Población por manzana (DANE, CNPV 2018) y elevación SRTM de las anclas (OpenTopoData)."""
import json
import time
from pathlib import Path

import requests

from anclas import ANCLAS

DATOS = Path(__file__).parent / "datos"
UA = {"User-Agent": "mapa-transporte-research/1.0"}
CAPA = ("https://geoportal.dane.gov.co/mparcgis/rest/services/MGN2018/"
        "Serv_CapaManzanaInt_2018/MapServer/0/query")
MUNICIPIOS = {"68001": "Bucaramanga", "68276": "Floridablanca", "68307": "Girón", "68547": "Piedecuesta"}


def manzanas():
    todo = []
    for codigo, nombre in MUNICIPIOS.items():
        desde = 0
        while True:
            r = requests.get(CAPA, headers=UA, timeout=120, params={
                "where": f"MPIO_CDPMP='{codigo}'",
                "outFields": "OBJECTID,COD_DANE_A,MPIO_CDPMP,CLAS_CCDGO,TP27_PERSO,TVIVIENDA,LATITUD,LONGITUD",
                "returnGeometry": "true", "outSR": 4326, "geometryPrecision": 6,
                "orderByFields": "OBJECTID", "resultOffset": desde, "resultRecordCount": 1000, "f": "json",
            })
            r.raise_for_status()
            d = r.json()
            if "error" in d:
                raise RuntimeError(d["error"])
            lote = d["features"]
            todo += lote
            desde += len(lote)
            if not lote or not d.get("exceededTransferLimit"):
                break
            time.sleep(0.5)
        props = [f["attributes"] for f in todo if f["attributes"]["MPIO_CDPMP"] == codigo]
        print(f"{nombre}: {len(props)} manzanas, {sum(p['TP27_PERSO'] or 0 for p in props):,.0f} personas")
    (DATOS / "dane_manzanas.json").write_text(json.dumps(todo))


def elevacion_anclas():
    puntos = [(l, n, la, lo) for l, xs in ANCLAS.items() for n, la, lo in xs if la is not None]
    r = requests.get("https://api.opentopodata.org/v1/srtm30m", headers=UA, timeout=60,
                     params={"locations": "|".join(f"{p[2]},{p[3]}" for p in puntos[:100])})
    r.raise_for_status()
    salida = [{"linea": p[0], "nombre": p[1], "lat": p[2], "lon": p[3], "msnm": x["elevation"]}
              for p, x in zip(puntos, r.json()["results"])]
    (DATOS / "elevacion_anclas.json").write_text(json.dumps(salida, ensure_ascii=False, indent=1))
    for s in salida:
        if s["linea"] in ("L5", "L7"):
            print(s["linea"], s["nombre"], s["msnm"])


if __name__ == "__main__":
    if not (DATOS / "dane_manzanas.json").exists():
        manzanas()
    elevacion_anclas()
