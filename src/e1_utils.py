"""Funciones reutilizables del análisis de la Entrega 1 (DPL1056).

Origen: extraídas del notebook ``notebooks/e1_analisis.ipynb``. La proyección a
kilómetros y la lógica de normalización de cadenas se adaptaron del Taller S2
(DPL1056, UDLA, 17-11-2026), según permite la consigna.
"""
import unicodedata

import numpy as np
import pandas as pd
from scipy.spatial import cKDTree

R_TIERRA = 6371.0              # radio medio de la Tierra, en km
LAT0, LON0 = -33.45, -70.65    # centro de referencia: Santiago (Plaza de Armas aprox.)
OTRO = "Independiente u otro"  # etiqueta de los locales que no coinciden con ninguna cadena


def es(valor, decimales=1):
    """Da formato chileno a un número: punto para miles y coma para decimales (12.345,6)."""
    texto = f"{valor:,.{decimales}f}"
    return texto.replace(",", "§").replace(".", ",").replace("§", ".")


def pie_de_fuente(fig, texto, y=-0.02):
    """Agrega la fuente y la licencia al pie de una figura de matplotlib."""
    fig.text(0.01, y, texto, fontsize=8, color="gray", ha="left", va="top")


def sin_tildes(serie):
    """Pasa una serie de texto a minúsculas y sin tildes; los valores nulos quedan como cadena vacía."""
    return serie.fillna("").map(
        lambda s: unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    )


def normalizar_cadena(df, patrones, otro=OTRO):
    """Asigna cada local a una cadena y a su grupo empresarial.

    ``patrones`` es un diccionario ``{cadena: (patrón regex, grupo)}``. Se busca el
    patrón en ``marca`` + ``nombre`` (sin tildes ni mayúsculas) y gana la primera
    coincidencia. Devuelve dos series: ``cadena`` y ``grupo``.
    """
    texto = sin_tildes(df["marca"]) + " " + sin_tildes(df["nombre"])
    cadena = pd.Series(otro, index=df.index)
    grupo = pd.Series(otro, index=df.index)
    for nombre, (patron, holding) in patrones.items():
        coincide = texto.str.contains(patron, regex=True) & (cadena == otro)
        cadena = cadena.mask(coincide, nombre)
        grupo = grupo.mask(coincide, holding)
    return cadena, grupo


def proyectar_km(df, lat0=LAT0, lon0=LON0):
    """Proyección equirectangular local: convierte lat/lon en km respecto de (lat0, lon0).

    El error es menor a 0,1 % a la escala del Gran Santiago.
    """
    x = np.radians(df["lon"] - lon0) * R_TIERRA * np.cos(np.radians(lat0))
    y = np.radians(df["lat"] - lat0) * R_TIERRA
    return df.assign(x_km=x, y_km=y)


def hhi(cuotas_pct):
    """Índice de Herfindahl-Hirschman: suma de las cuotas (en %) al cuadrado, de 0 a 10.000."""
    return float((cuotas_pct ** 2).sum())


def distancia_vecino_mas_cercano(df):
    """Distancia (km) de cada local al local más cercano, con un árbol k-d.

    Requiere las columnas ``x_km`` e ``y_km`` (ver ``proyectar_km``).
    """
    arbol = cKDTree(df[["x_km", "y_km"]].to_numpy())
    d, _ = arbol.query(df[["x_km", "y_km"]].to_numpy(), k=2)   # k=1 es el mismo punto
    return d[:, 1]
