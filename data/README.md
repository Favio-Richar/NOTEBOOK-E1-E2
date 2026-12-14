# Datos de respaldo

Copias de los datos que el notebook descargó de las APIs el 05-12-2026. Se usan solo si las APIs no responden (`USAR_RESPALDO = True` en el notebook). Si el repositorio no está clonado (Colab), el notebook los lee desde `https://raw.githubusercontent.com/Favio-Richar/NOTEBOOK-E1-E2/main/data/`.

| Archivo | Fuente | Licencia | Fecha de descarga |
|---|---|---|---|
| `wdi_global_respaldo.csv` | Banco Mundial, World Development Indicators (API v2): esperanza de vida (SP.DYN.LE00.IN), PIB per cápita PPA (NY.GDP.PCAP.PP.KD), gasto en salud per cápita (SH.XPD.CHEX.PC.CD) y población (SP.POP.TOTL), 2000–2024, 217 economías (5.425 filas) | CC BY 4.0 | 05-12-2026 |
| `osm_rm_respaldo.csv` | © colaboradores de OpenStreetMap, vía API de Overpass: elementos `shop=supermarket` de la Región Metropolitana (606 filas) | ODbL 1.0 | 05-12-2026 |

**Columnas**
- `wdi_global_respaldo.csv`: iso3, anio, esperanza_vida, pib_pc_ppa, gasto_salud_pc, poblacion, nombre, region, ingreso.
- `osm_rm_respaldo.csv`: categoria, osm_tipo, osm_id, lat, lon, nombre, marca, operador, comuna_dir.

**Cómo regenerarlos**
1. Ejecute `notebooks/e1_analisis.ipynb` con `USAR_RESPALDO = False`. El notebook descarga los datos de las APIs y los guarda en la caché `datos/`.
2. Al final de la sección de carga, guarde las tablas `panel` y `super_bruto` con las columnas de arriba:
   `panel[[...]].to_csv("data/wdi_global_respaldo.csv", index=False)` y `super_bruto[[...]].to_csv("data/osm_rm_respaldo.csv", index=False)`.
