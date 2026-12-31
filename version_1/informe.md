# Fase 2: trazado y estaciones

Red de transporte masivo del Área Metropolitana de Bucaramanga (propuesta ciudadana, trazados preliminares).
Fecha: 30 de diciembre de 2026.

## Resumen

Las siete líneas están trazadas sobre las vías de OpenStreetMap (OSM), con sus estaciones. **La validación no pasa completa:** el sentido norte de TVB2 usa una calle que no estaba en tu lista, y hay pendientes fuertes que pueden afectar la credibilidad del monorriel y los tranvías.

| Línea | Km | Estaciones | Habitantes a 500 m (est. 2026) |
|---|---:|---:|---:|
| M1 Monorriel | 32,4 | 28 | 251.151 |
| TVF1 Tranvía | 14,4 por sentido | 28 | 235.668 |
| TVB1 Tranvía | 7,6 | 15 | 126.737 |
| TVB2 Tranvía | 4,3 norte, 4,4 sur | 11 parejas | 90.671 |
| TVG1 Tranvía | 10,3 | 16 | 96.719 |
| L6 BRT | 6,1 | 9 | 14.882 |
| L7 Teleférico | 2,6 | 2 | sin estimar |

**Toda la red (sin contar dos veces a nadie):**

- **654.207 habitantes a 500 m de alguna estación (estimado 2026), el 50,2 %** de 1.304.153.
- Con el censo 2018 sin escalar: 555.350 habitantes.

## Verificado y estimado

**Verificado** contra OSM y el DANE: nombres y geometría de las vías, sentidos de la Cra 21 y la Cra 22, población por manzana del censo 2018 y proyecciones municipales 2026.

**Estimado:** población 2026 por estación (manzanas de 2018 escaladas: Bucaramanga 1,18; Floridablanca 1,15; Girón 1,19; Piedecuesta 1,24), pendientes (satélite de 30 m), barrio de cada estación (punto de barrio más cercano) y la ubicación de las estaciones intermedias.

## Cambios frente a tu documento, ya aplicados

- M1 norte: La Cemento - Vijagual, Autopista Chimitá, Av. Café Madrid y luego otra vez La Cemento - Vijagual (así se llama ahí la Av. del Libertador) hasta la Cra 15.
- TVF1: sale por Carrera 8, Carrera 7 y Av. Bucarica. Sentido norte por Av. Carrera 33A y Av. Calle 14; sentido sur por Cra 30, Quebradaseca y Cra 33. Entendí que tu "Diagonal 33A" es la Av. Carrera 33A, porque no existe otra con ese número.
- TVB1: Transversal Central, Carrera 8, Av. Calle 61, Av. Samanes, calles 57 y 56, Diagonal 15.
- TVB1–TVG1: intercambiador en el Terminal de Transportes (enlace de 81 m).
- TVG1: Av. Carrera 27 entre la Diagonal 15 y la Autopista Girón.

## Por decidir

1. **TVB2 sentido norte.** La Cra 21 no llega a la UIS. La ruta usa la **Calle 11** (unos 640 m) para volver a la Cra 27 y la Calle 9. ¿La apruebas?
2. **Estación "Calle 56".** La Av. Calle 56 cruza la Cra 21 a unos 100 m de La Isla, no a 400 m de Plaza Guarín. La dejé junto a Plaza Guarín, como provisional.
3. **Provenza.** El monorriel y TVB1 quedan a **256 m** (tu máximo era 150 m). Opciones: llevar TVB1 hasta la estación del monorriel o mover esa estación hacia la Calle 105.
4. **Puerta del Sol.** La Isla (TVB1 y TVB2) queda a unos **330 m** del monorriel, unida solo por un paso peatonal. Si quieres un solo gran intercambiador, habría que prolongar TVB1 y TVB2 hasta Puerta del Sol.
5. **Pendientes** (ver abajo).

## Pendientes fuertes

| Línea | Límite | Km por encima del límite (aprox.) | Pico medido |
|---|---:|---:|---:|
| M1 Monorriel | 6 % | 6,0 de 32 | 17 % |
| TVF1 | 8 % | 1,5 (Transversal Oriental) | 19 % |
| TVB1 | 8 % | 1,3 (Transversal Central) | 14 % |
| TVG1 | 8 % | 0,6 (salida de Puerta del Sol) | 14 % |
| TVB2 y L6 | 8 % | 0 | — |

El satélite mide el terreno, no la calzada: en puentes, cortes y zonas edificadas exagera. Aun así, **conviene un perfil topográfico antes de presentar TVF1 y TVB1 como tranvía**, porque un concejal con conocimiento técnico puede cuestionarlo. Los puntos exactos están en `datos/pendientes.json`.

## Validación

| Comprobación | Resultado |
|---|---|
| Vértices a menos de 15 m de una vía esperada: TVF1 | Todos |
| M1, TVB1, TVG1, L6 | Casi todos; fallan 6, 4, 9 y 2 vértices en glorietas, un retorno y enlaces sin nombre |
| TVB2 sur | 3 vértices (Calle 50A y Calle 58) |
| **TVB2 norte** | **61 vértices: Calle 11 y glorieta de San Francisco** |
| Líneas que se devuelven sobre sí mismas | Ninguna detectada |
| Intercambiadores a 150 m o menos | Todos, salvo Provenza (256 m) y Puerta del Sol–La Isla (330 m) |

En dobles calzadas, la línea va por el separador cuando las dos están a 30 m o menos; si están más separadas, sigue una sola calzada.

## Estaciones con separación mayor a la indicada

Son zonas casi sin habitantes, así que no puse estaciones de relleno:

- M1: Colorados a Claveriano (3,0 km), Abadías a UPB (2,7 km), UPB a La Españolita (2,9 km) y La Españolita a Piedecuesta Norte (1,7 km).
- TVG1: La Gran Ladera a Hotel San Juan (2,8 km).
- L6: Río de Oro I a Avisin (2,0 km).

## Anclas que quedaron a más de 150 m de tu coordenada

El punto está lejos de la vía de la línea, y la estación va sobre la vía: El Poblado (367 m), Plaza Guarín (318 m), Hospital del Norte (277 m), Terminal de Transportes en TVG1 (251 m), Provenza en TVB1 (248 m), Chimitá (242 m), Colorados (223 m), Cabecera (214 m) y Centroabastos (183 m).

## Curvas que llaman la atención

- Entre Portal del Norte y la Calle 9 el monorriel recorre unos 2,5 km: la vía rodea por el occidente y no hay una más directa en OSM.
- La Transversal Central hace curvas cerradas junto al Terminal. Un tranvía puede tener problemas con esos radios; no los medí.

## Densidad por comunas (censo 2018)

Calculada sobre el área total de cada comuna, incluidas laderas.

- Las comunas 1 y 2 de Bucaramanga son densas (151 y 185 hab/ha), pero no las más densas.
- Ciudadela (264) y Morrorico (261) están arriba. **Morrorico no lo atiende ninguna línea.**
- El Centro sale bajo (62), al contrario de la hipótesis.
- En Floridablanca, Caldas-Reposo llega a 309.

## Puntos por confirmar

- **Avisin:** usé tu coordenada (junto a la Autopista Chimitá). Tu borrador KML lo ponía 1,2 km al suroccidente.
- **Teleférico:** 2,6 km y 539 m de desnivel.
- Nombres de estaciones intermedias: conviene que alguien de la ciudad los revise en `estaciones.csv`.

## Archivos

- `salida/M1, TVF1, TVB1, TVB2, TVG1, L6 y L7.geojson`: líneas y estaciones de cada capa.
- `estaciones.csv`: población, equipamientos, barrio y justificación.
- `vista_previa.html`: mapa con las capas. Ábrelo desde un servidor local; como archivo suelto, el fondo puede no cargar.

## Detalle técnico

- Orden de ejecución: `01` y `02` (descargas), `10_trazado.py`, `13_estaciones.py`, `14_entregas.py`; `12` y `16` validan.
- El resto de scripts numerados son comprobaciones de apoyo.
- Intermedias: se eligen en cruces, maximizando población a 500 m más un peso por universidades, hospitales, comercio y vías principales.
- Elevación: OpenTopoData SRTM 30 m, muestra cada 100 m.
