# Propuesta de transporte público para el Área Metropolitana de Bucaramanga

Propuesta ciudadana para una red de transporte público que conecte la mayoría de los sectores de **Bucaramanga, Floridablanca, Girón y Piedecuesta**, junto con proyectos de espacio público para caminar, moverse en bicicleta y recuperar lugares de la ciudad.

El propósito va más allá de la movilidad: también busca **hacer el área metropolitana más atractiva para el turismo y fortalecer su economía**.

> **Estado:** propuesta preliminar. No es un proyecto oficial ni un estudio de ingeniería. Los trazados y las cifras estimadas deben validarse con estudios técnicos.

## Qué busca

### Movilidad

- Conectar la mayoría de los sectores del área metropolitana con una sola red.
- Acercar los barrios a las líneas principales con rutas alimentadoras.
- Dar más espacio a peatones y ciclistas en corredores hoy dominados por los carros.

### Turismo

- Recuperar puntos turísticos, como el Parque Acuático Lagos.
- Crear lugares que inviten a recorrer la ciudad, como el parque lineal y los sectores peatonales.
- Facilitar la llegada de visitantes, con una conexión por teleférico entre el Aeropuerto Palonegro y la red.

### Economía

- Facilitar el acceso a empleo, estudio, comercio y servicios desde más barrios.
- Favorecer al comercio local con calles más agradables para caminar y quedarse.
- Atraer visitantes e inversión alrededor de los espacios recuperados.

Los beneficios turísticos y económicos son objetivos de la propuesta; todavía no se han cuantificado.

## La red

| Línea | Tipo | Zona que atiende |
|---|---|---|
| M1 | Monorriel | Eje norte–sur: Colorados, Bucaramanga, Floridablanca y Piedecuesta |
| TVF1 | Tranvía | Floridablanca, carrera 33 y UIS |
| TVB1 | Tranvía | Provenza, La Isla y carrera 33 |
| TVB2 | Tranvía | La Isla – UIS |
| TVB3 | Tranvía | Autopista Chimitá, centro y Morrorico |
| TVG1 | Tranvía | Puerta del Sol – Girón |
| TVP1 | Tranvía | Centro de Piedecuesta |
| L6 | BRT (buses de tránsito rápido) | Hotel San Juan – Avisin, por Chimitá |
| L7 | Teleférico | Avisin – Aeropuerto Palonegro (2,6 km y 539 m de desnivel) |

La complementan **22 rutas de bus**: un padrón (bus grande) y 21 alimentadores.

**Cobertura estimada a 2026, a 500 m o menos de una estación o ruta:**

| | Habitantes | Del total |
|---|---:|---:|
| Solo las líneas principales | 756.896 | 58,0 % |
| Con las rutas de bus | 1.144.131 | 87,7 % |

El total es de 1.304.153 habitantes, según las proyecciones del DANE para 2026.

## Espacio público

### Parque lineal Avenida Las Américas / carrera 33
Un parque lineal **entre las calles 34 y 56**, sin carros y con el tranvía TVF1 integrado.

### Carrera 27: menos carriles, más ciudad
Reducir la carrera 27 a **2 carriles entre el Mesón de los Búcaros y la Puerta del Sol**, y destinar el espacio liberado a **ciclovía y zona peatonal**.

### Sector peatonal de la carrera 27 con calles 9 y 10
Hacer peatonal el recorrido que empieza en la **carrera 27 con calle 10**, sigue por la carrera 27 hasta la calle 9 y continúa por la **calle 9 hasta la carrera 26**.

### Parque Acuático Lagos
**Restaurar este punto turístico** e invertir en él para recuperarlo como lugar de recreación.

Estas propuestas aún no tienen estudios de tráfico, costos ni diseño en este repositorio.

## Qué hay en el repositorio

| Archivo | Contenido |
|---|---|
| [`informe.md`](informe.md) | Trazados, estaciones, validación y decisiones pendientes |
| [`alimentadoras.md`](alimentadoras.md) | Rutas de bus y comparación con las de Metrolínea |
| [`informe_fase1.md`](informe_fase1.md) | Exploración inicial de los datos |
| `vista_previa.html` | Mapa interactivo de la red |
| `docs/` | El mismo mapa, listo para GitHub Pages |
| `estaciones.csv` | Estaciones, con población y equipamientos cercanos |
| `salida/` | Líneas y rutas en GeoJSON |
| `version_*/` | Versiones anteriores de la propuesta |

Para ver el mapa, ejecuta esto en la carpeta del proyecto y abre <http://localhost:8000/vista_previa.html>:

```bash
python3 -m http.server 8000
```

## Límites conocidos

- La población de 2026 por zona se estima a partir del censo de 2018.
- Las pendientes se midieron con datos satelitales. Varios tramos de monorriel y tranvía superan el límite recomendado y necesitan un perfil topográfico.
- Faltan por revisar anchos de calle, radios de giro, costos y demanda de pasajeros.

El detalle está en [`informe.md`](informe.md).

## Fuentes

- Vías, barrios y equipamientos: © colaboradores de [OpenStreetMap](https://www.openstreetmap.org/copyright), bajo licencia ODbL.
- Población: DANE, censo 2018 y proyecciones municipales.
- Elevación: SRTM, mediante OpenTopoData.

## Autor y licencia

© 2026 Luis Andres Gonzalez Corzo. **Todos los derechos reservados.**

**Puedes compartir y publicar este README y los informes** (`informe.md`, `informe_fase1.md` y `alimentadoras.md`) sin modificarlos, sin venderlos y citando al autor. También puedes publicar **capturas del mapa** citando a Luis Andres Gonzalez Corzo y a © OpenStreetMap. Cualquier otro uso, incluido copiar el código o el mapa interactivo, requiere su autorización escrita. Los datos de terceros conservan sus propias licencias. Consulta [`LICENSE`](LICENSE).
