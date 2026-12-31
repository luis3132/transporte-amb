"""Genera salida/*.geojson, estaciones.csv, pendientes, comparación con el KML y vista_previa.html."""
import csv
import json
import math
import re
import time
import xml.etree.ElementTree as ET
from pathlib import Path

import requests
from shapely.geometry import LineString, Point

from comun import DATOS, RAIZ, _T, xy
from codigos import CODIGO, cod

T = json.loads((DATOS / "trazado.json").read_text())
S = json.loads((DATOS / "estaciones.json").read_text())
SAL = RAIZ / "salida"
ESTILO = {
    "L1": ("L1 · Monorriel Colorados ↔ Paseo del Puente", "#E61A1A", 8),
    "L2": ("L2 · Tranvía Papi Quiero Piña ↔ Cra 15", "#FFA500", 5),
    "L3": ("L3 · Tranvía Portal Provenza ↔ Cra 33", "#2FA82F", 5),
    "L4": ("L4 · Tranvía Cra 21 / Cra 22: La Isla ↔ UIS", "#9C3FB0", 5),
    "L5": ("L5 · Tranvía Puerta del Sol ↔ Girón", "#1E7AD1", 5),
    "L6": ("L6 · BRT Hotel San Juan ↔ Avisin", "#707070", 4),
    "L7": ("L7 · Teleférico Avisin ↔ Aeropuerto Palonegro", "#00C8C8", 4),
}
ESTILO["L8"] = ("L8 · Tranvía Autopista Chimitá ↔ Morrorico", "#8D5524", 5)
ESTILO["L9"] = ("L9 · Tranvía C.C. Delacuesta ↔ San Antonio (centro de Piedecuesta)", "#9BC400", 5)
ESTILO = {l: (cod(n), c, g) for l, (n, c, g) in ESTILO.items()}
TELE = [[-73.1582, 7.1234], [-73.1814, 7.1281]]

# L7 y sus dos estaciones
if not any(e["linea"] == "L7" for e in S["estaciones"]):
    for (lon, lat), nombre in zip(TELE, ("Avisin", "Aeropuerto Palonegro")):
        S["estaciones"].append({"linea": "L7", "nombre": nombre, "tipo": "terminal", "sentido": "", "lat": lat,
                                "lon": lon, "municipio": "Bucaramanga" if nombre == "Avisin" else "Girón",
                                "barrio": "", "pob500_censo2018": 0, "pob500_2026": 0, "equip": [], "ancla": True,
                                "conexiones": ["L6"] if nombre == "Avisin" else [],
                                "justificacion": "Conexión del aeropuerto con la red." +
                                (" Ubicación por confirmar." if nombre == "Avisin" else "")})
for e in S["estaciones"]:
    if e["nombre"] == "Avisin" and "por confirmar" not in e["justificacion"]:
        e["justificacion"] += " Ubicación por confirmar."

lineas = {l: [(t["titulo"], t["coords"]) for t in ts] for l, ts in T.items()}
lineas["L7"] = [("Teleférico", TELE)]

for e in S["estaciones"]:
    if e["nombre"] == "Papi Quiero Piña" and "Estación principal" not in e["justificacion"]:
        e["tipo"] = "intercambiador"
        e["justificacion"] = "Estación principal propuesta (monorriel y tranvía) con cuarto de máquinas. " + e["justificacion"]


def partir(coords, corte):
    """Divide una línea [(lon, lat)] en el punto más cercano a `corte` (lat, lon)."""
    g = LineString([xy(la, lo) for lo, la in coords])
    s = g.project(Point(*xy(*corte)))
    p = g.interpolate(s)
    medio = [round(v, 6) for v in _T.transform(p.x, p.y, direction="INVERSE")]
    antes = [c for c in coords if g.project(Point(*xy(c[1], c[0]))) < s]
    return antes + [medio], [medio] + coords[len(antes):]


# El parque lineal va solo de la Calle 34 a la Calle 56; el tranvía sigue hacia el sur por la misma vía.
CALLE_56 = (7.109662, -73.109830)
dibujo = {l: list(ts) for l, ts in lineas.items()}
i = next(i for i, (t, _) in enumerate(dibujo["L2"]) if t == "Parque lineal Cra 33")
sur, parque = partir(dibujo["L2"][i][1], CALLE_56)
dibujo["L2"][i:i + 1] = [("Cra 33 (al sur de la Calle 56)", sur), ("Parque lineal Cra 33 (Calle 34 – Calle 56)", parque)]

SAL.mkdir(exist_ok=True)
for l, (nombre, color, grosor) in ESTILO.items():
    fs = []
    for titulo, coords in dibujo[l]:
        props = {"name": nombre if len(dibujo[l]) == 1 else f"{nombre} · {titulo}",
                 "_umap_options": {"color": color, "weight": grosor, **({"dashArray": "8,8"} if l == "L7" else {})}}
        if titulo.startswith("Parque lineal Cra 33"):
            props["description"] = "Parque lineal Avenida Las Américas / Cra 33, entre las calles 34 y 56 (propuesto, sin carros)."
        fs.append({"type": "Feature", "properties": props, "geometry": {"type": "LineString", "coordinates": coords}})
    for e in S["estaciones"]:
        if e["linea"] != l:
            continue
        grande = e["tipo"] != "intermedia"
        con = cod(", ".join(e["conexiones"])) or "ninguna"
        fs.append({"type": "Feature", "geometry": {"type": "Point", "coordinates": [e["lon"], e["lat"]]},
                   "properties": {"name": e["nombre"],
                                  "description": f"Línea: {nombre}\nConexiones: {con}\n{cod(e['justificacion'])}",
                                  "_umap_options": {"color": color, "iconClass": "Circle",
                                                    "iconSize": 20 if grande else 12}}})
    if l == "L1":
        fs.append({"type": "Feature", "geometry": {"type": "Point", "coordinates": [-73.093865, 7.061961]},
                   "properties": {"name": "Cuarto de máquinas y patio-taller (propuesto)",
                                  "description": "Predio del Portal Papi Quiero Piña, junto a la Calle 200.",
                                  "_umap_options": {"color": "#222222", "iconClass": "Circle", "iconSize": 22}}})
    (SAL / f"{CODIGO[l]}.geojson").write_text(json.dumps({"type": "FeatureCollection", "features": fs}, ensure_ascii=False))

with open(RAIZ / "estaciones.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["linea", "sentido", "nombre", "tipo", "lat", "lon", "municipio", "barrio", "pob500_censo2018",
                "pob500_estimada_2026", "equipamientos_500m", "conexiones", "justificacion"])
    for e in S["estaciones"]:
        w.writerow([CODIGO[e["linea"]], e["sentido"], e["nombre"], e["tipo"], e["lat"], e["lon"], e["municipio"],
                    e["barrio"], e["pob500_censo2018"], e["pob500_2026"],
                    "; ".join(f"{t}: {n}" for t, n, _ in e["equip"]), cod(", ".join(e["conexiones"])), cod(e["justificacion"])])

# ---------- pendientes (SRTM 30 m cada 100 m) ----------
cache = DATOS / "perfiles.json"
perfiles = json.loads(cache.read_text()) if cache.exists() else {}
for l, ts in lineas.items():
    for titulo, coords in ts:
        g = LineString([xy(la, lo) for lo, la in coords])
        clave = f"{l} {titulo} {g.length:.0f}"
        if clave in perfiles:
            continue
        ss = [min(i * 100, g.length) for i in range(int(g.length // 100) + 2)]
        pts = [g.interpolate(s) for s in ss]
        ll = [_T.transform(p.x, p.y, direction="INVERSE") for p in pts]
        alt = []
        for i in range(0, len(ll), 100):
            r = requests.get("https://api.opentopodata.org/v1/srtm30m", timeout=60,
                             headers={"User-Agent": "mapa-transporte-research/1.0"},
                             params={"locations": "|".join(f"{la:.6f},{lo:.6f}" for lo, la in ll[i:i + 100])})
            r.raise_for_status()
            alt += [x["elevation"] for x in r.json()["results"]]
            time.sleep(1.1)
        perfiles[clave] = {"linea": l, "titulo": titulo, "s": ss, "msnm": alt, "ll": ll}
        cache.write_text(json.dumps(perfiles))
pend = {}
for p in perfiles.values():
    if p["linea"] == "L7":  # el teleférico va por cable: la pendiente del terreno no aplica
        continue
    z = p["msnm"]
    z = [sorted(z[max(i - 1, 0):i + 2])[len(z[max(i - 1, 0):i + 2]) // 2] for i in range(len(z))]  # quita picos
    lim = 6 if p["linea"] == "L1" else 8
    tramos = []
    for i in range(len(z) - 1):
        d = p["s"][i + 1] - p["s"][i]
        if d > 50 and abs(z[i + 1] - z[i]) / d * 100 > lim:
            tramos.append((p["s"][i], 100 * (z[i + 1] - z[i]) / d, p["ll"][i]))
    pend.setdefault(p["linea"], []).extend((p["titulo"], *t) for t in tramos)
(DATOS / "pendientes.json").write_text(json.dumps(pend, ensure_ascii=False))

# ---------- comparación con el borrador KML ----------
kml = Path.home() / "Downloads" / "Red_Transporte_AMB.kml"
borrador = []
if kml.exists():
    ns = {"k": "http://www.opengis.net/kml/2.2"}
    nuestras = [LineString([xy(la, lo) for lo, la in c]) for ts in lineas.values() for _, c in ts]
    for pm in ET.parse(kml).getroot().iter("{http://www.opengis.net/kml/2.2}Placemark"):
        nombre = pm.findtext("k:name", "", ns)
        pt = pm.find(".//k:Point/k:coordinates", ns)
        ls = pm.find(".//k:LineString/k:coordinates", ns)
        leer = lambda n: [tuple(map(float, c.split(",")[:2])) for c in n.text.split()]
        if pt is not None:
            lo, la = leer(pt)[0]
            cerca = min(S["estaciones"], key=lambda e: math.dist(xy(la, lo), xy(e["lat"], e["lon"])))
            borrador.append(("estación", nombre, round(math.dist(xy(la, lo), xy(cerca["lat"], cerca["lon"]))), cerca["nombre"]))
        elif ls is not None:
            pts = [Point(*xy(la, lo)) for lo, la in leer(ls)]
            d = [min(g.distance(p) for g in nuestras) for p in pts]
            borrador.append(("línea", nombre, round(max(d)), f"{sum(x > 50 for x in d)}/{len(d)} vértices a más de 50 m"))
(DATOS / "comparacion_kml.json").write_text(json.dumps(borrador, ensure_ascii=False))

# ---------- vista previa ----------
datos = json.dumps({l: json.loads((SAL / f"{CODIGO[l]}.geojson").read_text()) for l in ESTILO}, ensure_ascii=False)
enlaces = json.dumps(S["enlaces"], ensure_ascii=False)
nombres = json.dumps({l: v for l, v in ESTILO.items()}, ensure_ascii=False)
_a = SAL / "alimentadores.geojson"
alim = _a.read_text() if _a.exists() else '{"type":"FeatureCollection","features":[]}'
pagina = f"""<!DOCTYPE html><html lang="es"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="description" content="Propuesta ciudadana preliminar de transporte público para el Área Metropolitana de Bucaramanga. No es un proyecto oficial.">
<meta name="author" content="Luis Andres Gonzalez Corzo">
<title>Propuesta de transporte público · Área Metropolitana de Bucaramanga</title>
<link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css">
<script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
<style>html,body,#m{{height:100%;margin:0}}.leaflet-tile{{filter:grayscale(.6) brightness(1.05)}}.leaflet-control-layers{{font-size:11px;line-height:1.25;max-width:290px;max-height:88vh;overflow:auto}}.leaflet-control-layers label{{margin:1px 0}}</style></head>
<body><div id="m"></div><script>
const D={datos}, E={enlaces}, N={nombres}, F={alim};
const m=L.map('m',{{zoomSnap:.25}}).setView([7.09,-73.11],12);
L.tileLayer('https://tile.openstreetmap.org/{{z}}/{{x}}/{{y}}.png',{{maxZoom:19,attribution:'Propuesta ciudadana preliminar, no oficial · © 2026 Luis Andres Gonzalez Corzo · Mapa base <a href="https://www.openstreetmap.org/copyright">© OpenStreetMap</a>'}}).addTo(m);
const capas={{}}, todo=L.featureGroup(), rotulos=[];
for(const [l,fc] of Object.entries(D)){{
  const g=L.geoJSON(fc,{{
    style:f=>f.properties._umap_options,
    pointToLayer:(f,ll)=>{{const o=f.properties._umap_options, big=o.iconSize>12;
      return L.circleMarker(ll,{{radius:big?8:5,color:big?'#222':'#fff',weight:big?3:1.5,fillColor:o.color,fillOpacity:1}})}},
    onEachFeature:(f,c)=>{{c.bindPopup('<b>'+f.properties.name+'</b><br>'+(f.properties.description||'').replace(/\\n/g,'<br>'));
      if(f.geometry.type==='Point'){{c.bindTooltip(f.properties.name,{{direction:'right'}});rotulos.push(c)}}}}
  }}).addTo(m);
  capas['<span style="color:'+N[l][1]+'">■</span> '+N[l][0]]=g; todo.addLayer(g);
}}
for(const e of E) L.polyline(e.coords.map(c=>[c[1],c[0]]),{{color:'#222',weight:3,dashArray:'2,6'}}).bindTooltip('Enlace peatonal '+e.m+' m').addTo(m);
const R={{}}, flechas=L.layerGroup();
const verF=()=>m.getZoom()>=15?flechas.addTo(m):flechas.remove(); m.on('zoomend',verF);
for(const f of F.features){{ const c=f.properties.name.split(' · ')[0]; (R[c]=R[c]||[]).push(f) }}
for(const [cod,fs] of Object.entries(R)){{
  const color=fs[0].properties._umap_options.color, tit=fs[0].properties.name.replace(/ \\(ida\\)$/,'');
  const g=L.geoJSON({{type:'FeatureCollection',features:fs}},{{
    style:f=>({{...f.properties._umap_options, dashArray:f.properties.name.endsWith('(vuelta)')?'7,6':null}}),
    pointToLayer:(f,ll)=>L.circleMarker(ll,{{radius:3,color:color,weight:1.5,fillColor:'#fff',fillOpacity:1}}),
    onEachFeature:(f,c)=>c.bindTooltip(f.properties.name,{{sticky:true}})}}).addTo(m);
  for(const f of fs) if(f.geometry.type==='LineString'){{   // flechas de sentido cada ~180 m
    const c=f.geometry.coordinates; let s=90;
    for(let i=1;i<c.length;i++){{
      const a=L.latLng(c[i-1][1],c[i-1][0]), b=L.latLng(c[i][1],c[i][0]), d=a.distanceTo(b); s+=d;
      if(s>=180&&d>8){{ s=0; const k=Math.cos(a.lat*Math.PI/180), r=Math.atan2((b.lng-a.lng)*k,b.lat-a.lat)*180/Math.PI;
        flechas.addLayer(L.marker([(a.lat+b.lat)/2,(a.lng+b.lng)/2],{{interactive:false,icon:L.divIcon({{className:'',iconSize:[12,12],
          html:'<div style="transform:rotate('+r+'deg);color:'+color+';font:bold 12px/12px sans-serif;text-align:center;text-shadow:0 0 2px #fff,0 0 2px #fff">▲</div>'}})}})) }} }} }}
  capas['<span style="color:'+color+'">■</span> '+tit]=g;
}}
L.control.layers(null,capas,{{collapsed:innerWidth<700}}).addTo(m);
const h=location.hash.slice(1).split(',').map(Number);
if(h.length===3) m.setView([h[0],h[1]],h[2]); else m.fitBounds(todo.getBounds());
verF();
addEventListener('hashchange',()=>{{const k=location.hash.slice(1).split(',').map(Number); if(k.length===3) m.setView([k[0],k[1]],k[2])}});
</script></body></html>"""
(RAIZ / "vista_previa.html").write_text(pagina, encoding="utf-8")
WEB = RAIZ / "docs"  # carpeta para GitHub Pages
WEB.mkdir(exist_ok=True)
(WEB / "index.html").write_text(pagina, encoding="utf-8")
(WEB / ".nojekyll").touch()

for l, ts in lineas.items():
    km = sum(LineString([xy(la, lo) for lo, la in c]).length for _, c in ts) / 1000
    est = [e for e in S["estaciones"] if e["linea"] == l]
    print(l, f"{km:.2f} km", len(est), "puntos", len({e['nombre'] for e in est}), "estaciones")
for l, xs in sorted(pend.items()):
    print("pendiente", l, len(xs), "tramos; máx", round(max((abs(x[2]) for x in xs), default=0), 1), "%")
for b in borrador:
    print("kml", b)
