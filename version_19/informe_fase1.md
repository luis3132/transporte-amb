# Fase 1: investigación y datos

Red de transporte masivo del Área Metropolitana de Bucaramanga (propuesta).
Fecha: 30 de diciembre de 2026.

## Resumen

Los datos están descargados. Casi todas las vías existen en OpenStreetMap (OSM), pero en varios puntos OSM no coincide con el recorrido descrito. Necesito tus respuestas a las preguntas del final antes de trazar.

## Población

**Verificado**

- Proyecciones DANE 2026: suman **1.304.153**, igual que la cifra del documento.
- Población por manzana: censo 2018 del DANE, 11.475 manzanas. Es la fuente que quedó; no hizo falta la aproximación por edificios.

| Municipio | Proyección 2026 total | Cabecera 2026 | En manzanas, censo 2018 (cabecera) |
|---|---:|---:|---:|
| Bucaramanga | 618.548 | 607.951 | 513.757 |
| Floridablanca | 315.194 | 302.462 | 264.032 |
| Girón | 177.523 | 157.308 | 131.739 |
| Piedecuesta | 192.888 | 158.430 | 127.391 |

**Propuesta (estimación):** el censo 2018 se queda corto frente a 2026. Para la población a 500 m usaría las manzanas de 2018 escaladas por municipio a la cabecera 2026, y mostraría las dos cifras.

## Equipamientos en OSM (dentro del AMB)

| Tipo | Total | Bucaramanga | Floridablanca | Girón | Piedecuesta |
|---|---:|---:|---:|---:|---:|
| Universidad | 20 | 13 | 6 | 0 | 1 |
| Instituto o técnica | 31 | 25 | 2 | 1 | 3 |
| Colegio | 603 | 270 | 192 | 65 | 76 |
| Hospital | 18 | 9 | 6 | 0 | 3 |
| Clínica | 25 | 16 | 8 | 1 | 0 |
| Centro comercial | 48 | 35 | 6 | 3 | 4 |
| Plaza de mercado | 27 | 20 | 5 | 1 | 1 |
| Terminal o estación de bus | 41 | 14 | 18 | 2 | 7 |
| Estadio | 11 | 5 | 5 | 0 | 1 |
| Edificio de gobierno | 32 | 22 | 4 | 3 | 3 |
| Parque con nombre | 205 | 148 | 31 | 10 | 16 |

Son conteos de lo que hay etiquetado en OSM, sin depurar. OSM no dice qué colegios son "grandes"; propongo estimarlo por el área del predio y la población cercana.

## Vías: documento contra OSM

| Línea | En el documento | Nombre en OSM | Estado |
|---|---|---|---|
| L1 | Vía Bucaramanga–Rionegro (vía al Mar) | Autopista La Cemento - Vijagual, luego Autopista Chimitá | **Difiere** (ver 1) |
| L1 | Café Madrid → Kennedy | Avenida Café Madrid | Conecta |
| L1 | Cra 15 | Avenida Carrera 15 / Carrera 15 | Conecta |
| L1 | Diagonal 15 | Diagonal 15 | Conecta |
| L1 | Viaducto García Cadena | Existe, pero como paso **peatonal** | **Difiere** (ver 2) |
| L1 | Autopistas a Floridablanca y Piedecuesta | Autopista Floridablanca / Autopista Piedecuesta | Conectan |
| L2 | Transversal Oriental | Transversal Oriental | Falta el tramo desde el parque (ver 3) |
| L2 | Unión con la Cra 33 | Viaducto La Flora | Confirmado |
| L2 | Cra 33 → Calle 14 | La Cra 33 no llega a la Calle 14 | **Difiere** (ver 4) |
| L2 | Calle 14, Cra 30, Calle 10, Cra 17, Calle 9, Cra 15 | Avenida Calle 14, Carrera 30, Calle 10, Carrera 17, Calle 9, Carrera 15 | Conectan |
| L3 | Calle 105 | Avenida Calle 105 | Conecta |
| L3 | Transversal Central | Transversal Central | Existe (ver 5) |
| L3 | Av. Los Samanes | Avenida Samanes | **No conecta sola** (ver 6) |
| L4 | Cra 21 norte, Cra 22 sur | Carrera 21 / Carrera 22 | Confirmado por `oneway` |
| L5 | Autopista Bucaramanga–Girón | Autopista Girón | Falta el empalme (ver 7) |
| L5 | Calle 43, Cra 26 en Girón | Calle 43, Carrera 26 | Conectan (ver 8) |
| L6 | Chimitá, Centroabastos, vía Palenque–Café Madrid | Autopista Chimitá | Ruta continua de 5,9 km |

## Diferencias y dudas

1. **Norte de L1.** El nombre "Vía Bucaramanga - Rionegro" solo aparece en un tramo de 30 m. La ruta de Colorados a Café Madrid sale por La Cemento - Vijagual y la Autopista Chimitá (4,8 km). El ancla de Colorados queda a unos 220 m de la vía principal.
2. **García Cadena.** OSM lo tiene como puente peatonal. La Diagonal 15 empalma directo con la Autopista Floridablanca, así que el monorriel puede seguir por la autopista.
3. **Parque de Floridablanca.** Está a unos 780 m de la Transversal Oriental y el documento no dice por dónde salir. Candidatas:
   - A (0,9 km, calles de barrio): Calle 5, Carrera 10A, Calle 4, Carrera 11, Carrera 36, Avenida Bucarica.
   - B (2,1 km, vías más anchas): Carrera 8, Carrera 7, Avenida Bucarica.
4. **Cra 33 a Calle 14.** La Cra 33 termina cerca de la Calle 32. El enlace que existe es la Avenida Carrera 33A (unos 490 m) hasta la Avenida Calle 14.
5. **Transversal Central.** Desde la Calle 105 da un rodeo por el occidente y mide unos 4 km. Pasa a unos 50 m del Terminal de Transportes y 20 m del Puente El Bueno: ahí podría haber un intercambiador L3–L5 que el documento no menciona.
6. **Final de L3.** La Transversal Central no toca la Avenida Samanes. Para pasar por Plaza Mayor y UTS hay que usar la Avenida Calle 61 y vías locales, y de Samanes a La Isla, las calles 57 y 56.
7. **Puerta del Sol a Girón.** La Diagonal 15 no empalma con la Autopista Girón. El enlace es la Avenida Carrera 27 (unos 760 m).
8. **Parque de Girón.** La Cra 26 no llega al punto del ancla: los últimos 270 m van por Calle 31, Cra 27 y Calle 30.

Otros puntos:

- **Avisin** sigue por confirmar. El punto está a 25 m de la Autopista Chimitá.
- **Centroabastos:** el ancla queda a unos 180 m de la autopista; la estación iría sobre la vía.

## Relieve

Elevaciones SRTM (30 m), por OpenTopoData. Hasta ahora solo en las anclas; los perfiles completos salen con el trazado.

- Teleférico: unos 2,6 km en línea recta, de 654 a 1.193 m: **desnivel de 539 m**.
- L5: baja de 951 m en Puerta del Sol a 732 m en el Hotel San Juan.

## Pendiente para la fase 2

- Comparar con el borrador `~/Downloads/Red_Transporte_AMB.kml` (aún no lo he abierto).
- Comprobar la hipótesis de densidad por comunas.
- Ubicar Calle 56, Calle 36, Cra 15 × Calle 9 y Piedecuesta Centro.

## Preguntas para ti

1. ¿Apruebas usar la Autopista La Cemento - Vijagual y la Autopista Chimitá en el norte de L1?
2. Parque de Floridablanca: ¿opción A, B u otra calle?
3. ¿Apruebas la Avenida Carrera 33A para unir la Cra 33 con la Calle 14?
4. ¿La Transversal Central con su rodeo por el Terminal es la que tenías en mente? Si sí, ¿agrego el intercambiador L3–L5?
5. ¿Apruebas la Avenida Carrera 27 como enlace de L5?
6. ¿Apruebas la población escalada a 2026?

## Detalle técnico

- Recuadro: lat 6.95 a 7.20, lon -73.20 a -73.03. 22.198 vías descargadas de Overpass.
- DANE: servicio `MGN2018/Serv_CapaManzanaInt_2018`, campo `TP27_PERSO`; proyecciones `PPED-AreaMun-2018-2042_VP.xlsx`.
- Los scripts `01` a `09` y `comun.py` reproducen las descargas y comprobaciones. Los datos crudos están en `datos/`.
- Las rutas usadas para detectar huecos son de prueba, no el trazado final.
