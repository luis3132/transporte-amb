"""Descarga de OpenStreetMap (Overpass) las vías, equipamientos, barrios y límites del AMB."""
import json
import time
from pathlib import Path

import requests

DATOS = Path(__file__).parent / "datos"
BBOX = "6.95,-73.20,7.20,-73.03"
SERVIDORES = [
    "https://overpass-api.de/api/interpreter",
    "https://overpass.private.coffee/api/interpreter",
    "https://maps.mail.ru/osm/tools/overpass/api/interpreter",
]
UA = {"User-Agent": "mapa-transporte-research/1.0"}

CONSULTAS = {
    "vias": f'way["highway"]({BBOX}); out tags geom;',
    "equipamientos": f"""(
        nwr["amenity"~"^(university|college|school|hospital|clinic|marketplace|bus_station|townhall|courthouse)$"]({BBOX});
        nwr["shop"="mall"]({BBOX});
        nwr["leisure"="stadium"]({BBOX});
        nwr["leisure"="park"]["name"]({BBOX});
        nwr["office"="government"]({BBOX});
        nwr["public_transport"="station"]({BBOX});
        nwr["aeroway"~"^(aerodrome|terminal)$"]({BBOX});
    ); out tags center;""",
    "limites": f'relation["boundary"="administrative"]["admin_level"~"^(6|8|9|10)$"]({BBOX}); out geom;',
    "barrios": f'nwr["place"~"^(suburb|neighbourhood|quarter)$"]({BBOX}); out tags center;',
    "edificios": f'way["building"]({BBOX}); out tags center;',
}


def descargar(nombre, cuerpo):
    destino = DATOS / f"osm_{nombre}.json"
    if destino.exists():
        print(f"{nombre}: ya existe")
        return
    consulta = f"[out:json][timeout:300];{cuerpo}"
    for intento in range(6):
        url = SERVIDORES[intento % len(SERVIDORES)]
        try:
            r = requests.post(url, data={"data": consulta}, headers=UA, timeout=360)
            r.raise_for_status()
            datos = r.json()
            if "remark" in datos:
                raise RuntimeError(datos["remark"])
            destino.write_text(json.dumps(datos, ensure_ascii=False))
            print(f"{nombre}: {len(datos['elements'])} elementos ({url})")
            return
        except Exception as e:
            print(f"{nombre}: falló {url}: {str(e)[:150]}")
            time.sleep(20)
    print(f"{nombre}: SIN DESCARGAR")


if __name__ == "__main__":
    DATOS.mkdir(exist_ok=True)
    for n, c in CONSULTAS.items():
        descargar(n, c)
        time.sleep(5)
