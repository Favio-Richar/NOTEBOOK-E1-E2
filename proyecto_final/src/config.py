"""Parámetros del proyecto: indicadores, países, rutas y paleta.

Todo valor que el resto del código necesite conocer vive aquí, para que un cambio
de alcance (otro año de inicio, otro país foco) se haga en un solo lugar.
"""

from pathlib import Path

# --- Rutas ------------------------------------------------------------------
RAIZ = Path(__file__).resolve().parent.parent
DIR_CACHE = RAIZ / "data" / "cache"
DIR_RESPALDO = RAIZ / "data" / "respaldo"

# --- Fuente: API de Indicadores v2 del Banco Mundial (licencia CC BY 4.0) ----
API_BASE = "https://api.worldbank.org/v2"
FUENTE = "Banco Mundial, World Development Indicators"
LICENCIA = "CC BY 4.0"
URL_LICENCIA = "https://datacatalog.worldbank.org/public-licenses#cc-by"

INDICADORES = {
    "fosil": "EG.ELC.FOSL.ZS",  # electricidad de petróleo, gas y carbón (% del total)
    "hidro": "EG.ELC.HYRO.ZS",  # electricidad hidroeléctrica (% del total)
    "co2_pc": "EN.GHG.CO2.PC.CE.AR5",  # CO2 per cápita sin LULUCF (t CO2e)
}
NOMBRES_INDICADORES = {
    "fosil": "Electricidad de petróleo, gas y carbón (% del total)",
    "hidro": "Electricidad hidroeléctrica (% del total)",
    "co2_pc": "Emisiones de CO₂ per cápita (t CO₂e)",
}

ANIO_INICIO = 2000

# --- Países y agregados -------------------------------------------------------
PAIS_FOCO = "CHL"
AGREGADOS = {"LCN": "América Latina y el Caribe", "OED": "OCDE", "WLD": "Mundo"}
# Miembros de la OCDE (38), para medir la cobertura del agregado "OED".
MIEMBROS_OCDE = {
    "AUS", "AUT", "BEL", "CAN", "CHL", "COL", "CRI", "CZE", "DNK", "EST", "FIN", "FRA", "DEU",
    "GRC", "HUN", "ISL", "IRL", "ISR", "ITA", "JPN", "KOR", "LVA", "LTU", "LUX", "MEX", "NLD",
    "NZL", "NOR", "POL", "PRT", "SVK", "SVN", "ESP", "SWE", "CHE", "TUR", "GBR", "USA",
}
# Un agregado se usa solo en los años en que informa al menos este porcentaje de sus
# miembros, respecto del año de mayor cobertura. Evita saltos falsos cuando faltan países.
UMBRAL_COBERTURA_AGREGADO = 0.9

NOMBRES_ES = {
    "ARG": "Argentina", "BOL": "Bolivia", "BRA": "Brasil", "CHL": "Chile",
    "COL": "Colombia", "CRI": "Costa Rica", "CUB": "Cuba", "CUW": "Curazao",
    "DOM": "Rep. Dominicana", "ECU": "Ecuador", "GTM": "Guatemala", "HND": "Honduras",
    "HTI": "Haití", "JAM": "Jamaica", "MEX": "México", "NIC": "Nicaragua",
    "PAN": "Panamá", "PER": "Perú", "PRY": "Paraguay", "SLV": "El Salvador",
    "SUR": "Surinam", "TTO": "Trinidad y Tobago", "URY": "Uruguay", "VEN": "Venezuela",
    **AGREGADOS,
}

# --- Descarga -------------------------------------------------------------------
TIMEOUT_S = 60
REINTENTOS = 3
ESPERA_BASE_S = 2.0
MAX_EDAD_CACHE_H = 24

# --- Paleta (skill dataviz: categórica validada, apta para daltonismo) -----------
COLOR = {
    "foco": "#257de0",  # Chile (slot 1, azul)
    "region": "#f47230",  # América Latina (slot 2, naranja)
    "ocde": "#00b894",  # OCDE (slot 3, aqua)
    "neutro": "#9c9c9c",  # contexto: resto de países, mundo
    "neutro_suave": "#d9d9d9",
    "fosil": "#666666",
    "hidro": "#257de0",
    "otras": "#00b894",
    "texto": "#191919",
    "texto_2": "#666666",
    "grilla": "#e7e7e7",
    "eje": "#c2c2c2",
}
