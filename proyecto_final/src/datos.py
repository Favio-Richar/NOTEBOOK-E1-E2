"""Descarga, caché, limpieza y perfil de calidad de los datos del Banco Mundial.

Orden de búsqueda de cada indicador (manejo de fallas):
1. caché local reciente (``data/cache``, ignorada por git);
2. API del Banco Mundial, con reintentos y espera creciente;
3. caché local antigua, si la API falla;
4. respaldo versionado (``data/respaldo``), si no hay red ni caché.
"""

from __future__ import annotations

import json
import logging
import time
from dataclasses import dataclass
from pathlib import Path

import pandas as pd
import requests

import config

log = logging.getLogger(__name__)


@dataclass
class Indicador:
    """Un indicador descargado, con el origen y la fecha de actualización de la fuente."""

    clave: str
    datos: pd.DataFrame
    origen: str
    actualizado_fuente: str


# --- Descarga ---------------------------------------------------------------------


def descargar_json(url: str, params: dict, reintentos: int = config.REINTENTOS) -> list:
    """GET con reintentos y espera exponencial. Lanza ``RuntimeError`` si todos fallan."""
    ultimo_error: Exception | None = None
    for intento in range(1, reintentos + 1):
        try:
            respuesta = requests.get(url, params=params, timeout=config.TIMEOUT_S)
            respuesta.raise_for_status()
            cuerpo = respuesta.json()
            if not isinstance(cuerpo, list) or len(cuerpo) < 2 or cuerpo[1] is None:
                raise ValueError(f"respuesta inesperada de la API: {str(cuerpo)[:200]}")
            return cuerpo
        except (requests.RequestException, ValueError) as error:
            ultimo_error = error
            log.warning("Intento %d/%d falló para %s: %s", intento, reintentos, url, error)
            if intento < reintentos:
                time.sleep(config.ESPERA_BASE_S * 2 ** (intento - 1))
    raise RuntimeError(f"no se pudo descargar {url}") from ultimo_error


def normalizar_registros(registros: list[dict], clave: str) -> pd.DataFrame:
    """Convierte los registros JSON de la API en una tabla larga y limpia.

    Descarta filas sin código ISO3 y convierte año y valor a número.
    """
    filas = [
        {
            "iso3": r.get("countryiso3code") or "",
            "pais": (r.get("country") or {}).get("value", ""),
            "anio": r.get("date"),
            "valor": r.get("value"),
        }
        for r in registros
    ]
    df = pd.DataFrame(filas, columns=["iso3", "pais", "anio", "valor"])
    df = df[df["iso3"].str.len() == 3].copy()
    df["anio"] = pd.to_numeric(df["anio"], errors="coerce").astype("Int64")
    df["valor"] = pd.to_numeric(df["valor"], errors="coerce")
    df = df.dropna(subset=["anio"])
    df["indicador"] = clave
    return df.reset_index(drop=True)


def _ruta_cache(dir_cache: Path, nombre: str) -> Path:
    return dir_cache / f"{nombre}.json"


def _leer_cache(ruta: Path) -> dict | None:
    if not ruta.exists():
        return None
    try:
        return json.loads(ruta.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        log.warning("Caché ilegible %s: %s", ruta, error)
        return None


def _edad_horas(ruta: Path) -> float:
    return (time.time() - ruta.stat().st_mtime) / 3600


def obtener_indicador(
    clave: str,
    dir_cache: Path = config.DIR_CACHE,
    max_edad_h: float = config.MAX_EDAD_CACHE_H,
    sin_descarga: bool = False,
    anio_inicio: int = config.ANIO_INICIO,
) -> Indicador:
    """Obtiene un indicador para todos los países, siguiendo el orden de la cabecera."""
    codigo = config.INDICADORES[clave]
    ruta = _ruta_cache(dir_cache, codigo)
    cache = _leer_cache(ruta)

    if cache and _edad_horas(ruta) <= max_edad_h:
        log.info("%s: caché reciente (%.1f h)", codigo, _edad_horas(ruta))
        return _desde_cache(clave, cache, "caché local")

    if not sin_descarga:
        try:
            cuerpo = descargar_json(
                f"{config.API_BASE}/country/all/indicator/{codigo}",
                {"format": "json", "per_page": 20000, "date": f"{anio_inicio}:2100"},
            )
            dir_cache.mkdir(parents=True, exist_ok=True)
            contenido = {"actualizado": cuerpo[0].get("lastupdated", ""), "registros": cuerpo[1]}
            ruta.write_text(json.dumps(contenido), encoding="utf-8")
            log.info("%s: descargado desde la API (%d registros)", codigo, len(cuerpo[1]))
            return _desde_cache(clave, contenido, "API del Banco Mundial")
        except RuntimeError as error:
            log.error("%s: la API no respondió (%s)", codigo, error)

    if cache:
        log.warning("%s: se usa la caché antigua (%.1f h)", codigo, _edad_horas(ruta))
        return _desde_cache(clave, cache, "caché local (antigua)")

    return _desde_respaldo(clave)


def _desde_cache(clave: str, contenido: dict, origen: str) -> Indicador:
    datos = normalizar_registros(contenido["registros"], clave)
    return Indicador(clave, datos, origen, contenido.get("actualizado", ""))


def _desde_respaldo(clave: str) -> Indicador:
    ruta = config.DIR_RESPALDO / "indicadores.csv"
    if not ruta.exists():
        raise RuntimeError("sin red, sin caché y sin respaldo: no hay datos para continuar")
    log.warning("%s: se usa el respaldo versionado %s", clave, ruta)
    todo = pd.read_csv(ruta, dtype={"iso3": str})
    datos = todo[todo["indicador"] == clave].copy()
    datos["anio"] = datos["anio"].astype("Int64")
    return Indicador(clave, datos.reset_index(drop=True), "respaldo versionado", "")


def obtener_paises(
    dir_cache: Path = config.DIR_CACHE, sin_descarga: bool = False
) -> pd.DataFrame:
    """Metadatos de países: región y si la fila es un agregado (OCDE, Mundo, etc.)."""
    ruta = _ruta_cache(dir_cache, "paises")
    contenido = _leer_cache(ruta)
    if contenido is None and not sin_descarga:
        try:
            cuerpo = descargar_json(
                f"{config.API_BASE}/country", {"format": "json", "per_page": 400}
            )
            contenido = {"registros": cuerpo[1]}
            dir_cache.mkdir(parents=True, exist_ok=True)
            ruta.write_text(json.dumps(contenido), encoding="utf-8")
        except RuntimeError as error:
            log.error("Metadatos de países: la API no respondió (%s)", error)
    if contenido is None:
        respaldo = config.DIR_RESPALDO / "paises.csv"
        if not respaldo.exists():
            raise RuntimeError("no hay metadatos de países disponibles")
        log.warning("Metadatos de países desde el respaldo versionado")
        return pd.read_csv(respaldo, dtype=str).assign(
            es_agregado=lambda d: d["es_agregado"] == "True"
        )
    return normalizar_paises(contenido["registros"])


def normalizar_paises(registros: list[dict]) -> pd.DataFrame:
    """Tabla de países con su región; marca los agregados que no son países."""
    filas = [
        {
            "iso3": r["id"],
            "nombre": r["name"],
            "region": r["region"]["id"],
            "es_agregado": r["region"]["value"] == "Aggregates",
        }
        for r in registros
    ]
    return pd.DataFrame(filas)


# --- Transformación -----------------------------------------------------------------


def construir_panel(largo: pd.DataFrame) -> pd.DataFrame:
    """Pasa de formato largo (una fila por indicador) a un panel país-año."""
    panel = largo.pivot_table(
        index=["iso3", "anio"], columns="indicador", values="valor", aggfunc="first"
    ).reset_index()
    panel.columns.name = None
    for clave in config.INDICADORES:
        if clave not in panel:
            panel[clave] = float("nan")
    return panel.sort_values(["iso3", "anio"]).reset_index(drop=True)


def agregar_metricas(panel: pd.DataFrame) -> pd.DataFrame:
    """Calcula la participación limpia y la de otras limpias (solar, eólica, etc.).

    - ``limpia`` = 100 − % fósil. Incluye hidro, solar, eólica, geotermia, biomasa y nuclear.
    - ``otras_limpias`` = limpia − hidro, acotada a [0, 100] para absorber redondeos.
    Los porcentajes fuera de [0, 100] se consideran errores y se dejan como faltantes.
    """
    df = panel.copy()
    for col in ("fosil", "hidro"):
        df.loc[~df[col].between(0, 100), col] = float("nan")
    df["limpia"] = 100 - df["fosil"]
    df["otras_limpias"] = (df["limpia"] - df["hidro"]).clip(lower=0, upper=100)
    return df


def miembros_agregado(paises: pd.DataFrame, agregado: str) -> set[str]:
    """Países que componen un agregado del Banco Mundial (mundo, región u OCDE)."""
    reales = paises.loc[~paises["es_agregado"]]
    if agregado == "WLD":
        return set(reales["iso3"])
    if agregado == "OED":
        return set(config.MIEMBROS_OCDE)
    return set(reales.loc[reales["region"] == agregado, "iso3"])


def validar_agregados(
    panel: pd.DataFrame, paises: pd.DataFrame, umbral: float = config.UMBRAL_COBERTURA_AGREGADO
) -> tuple[pd.DataFrame, dict[str, int]]:
    """Deja como faltantes los años en que un agregado tiene cobertura insuficiente.

    La cobertura de un año es la cantidad de miembros con dato de electricidad, dividida
    por la mayor cantidad observada en cualquier año. Devuelve el panel corregido y el
    último año válido de cada agregado.
    """
    df = panel.copy()
    columnas = ["fosil", "hidro", "limpia", "otras_limpias"]
    ultimo_valido: dict[str, int] = {}
    for agregado in config.AGREGADOS:
        miembros = miembros_agregado(paises, agregado)
        con_dato = df[df["iso3"].isin(miembros) & df["fosil"].notna()].groupby("anio")["iso3"].nunique()
        if con_dato.empty:
            continue
        validos = set(con_dato[con_dato >= umbral * con_dato.max()].index)
        filas = df["iso3"] == agregado
        invalidas = filas & ~df["anio"].isin(validos)
        df.loc[invalidas, columnas] = float("nan")
        restantes = df.loc[filas & df["limpia"].notna(), "anio"]
        if not restantes.empty:
            ultimo_valido[agregado] = int(restantes.max())
    return df, ultimo_valido


def serie(panel: pd.DataFrame, iso3: str, columna: str) -> pd.Series:
    """Serie temporal sin faltantes de un país, indexada por año."""
    filtro = (panel["iso3"] == iso3) & panel[columna].notna()
    return panel.loc[filtro].set_index("anio")[columna].astype(float).sort_index()


def ultimo_anio_comun(panel: pd.DataFrame, iso3s: list[str], columna: str) -> int:
    """Último año en que todos los ``iso3s`` tienen dato en ``columna``."""
    comunes = None
    for iso3 in iso3s:
        anios = set(serie(panel, iso3, columna).index)
        comunes = anios if comunes is None else comunes & anios
    if not comunes:
        raise ValueError(f"no hay un año común para {iso3s} en {columna}")
    return int(max(comunes))


# --- Calidad --------------------------------------------------------------------------


def perfil_calidad(largo: pd.DataFrame, paises: pd.DataFrame, anio_inicio: int) -> pd.DataFrame:
    """Cobertura, faltantes, rango de años y atípicos por indicador (solo países, no agregados).

    Un atípico es un salto interanual mayor a 3 desviaciones estándar del cambio
    de ese indicador entre todos los países.
    """
    reales = set(paises.loc[~paises["es_agregado"], "iso3"])
    filas = []
    for clave, grupo in largo[largo["iso3"].isin(reales)].groupby("indicador"):
        grupo = grupo[grupo["anio"] >= anio_inicio]
        con_dato = grupo.dropna(subset=["valor"])
        cambios = con_dato.sort_values("anio").groupby("iso3")["valor"].diff().dropna()
        umbral = 3 * cambios.std() if len(cambios) > 1 else float("inf")
        fuera_rango = 0
        if clave in ("fosil", "hidro"):
            fuera_rango = int((~con_dato["valor"].between(0, 100)).sum())
        filas.append(
            {
                "indicador": clave,
                "nombre": config.NOMBRES_INDICADORES.get(clave, clave),
                "paises_con_dato": con_dato["iso3"].nunique(),
                "primer_anio": int(con_dato["anio"].min()),
                "ultimo_anio": int(con_dato["anio"].max()),
                "faltantes_pct": round(100 * grupo["valor"].isna().mean(), 1),
                "fuera_de_rango": fuera_rango,
                "saltos_atipicos": int((cambios.abs() > umbral).sum()),
            }
        )
    return pd.DataFrame(filas)


def cobertura_por_anio(panel: pd.DataFrame, paises: pd.DataFrame, columna: str) -> pd.Series:
    """Cantidad de países (no agregados) con dato en ``columna`` cada año."""
    reales = set(paises.loc[~paises["es_agregado"], "iso3"])
    sub = panel[panel["iso3"].isin(reales) & panel[columna].notna()]
    return sub.groupby("anio")["iso3"].nunique()


def guardar_respaldo(largo: pd.DataFrame, paises: pd.DataFrame) -> None:
    """Actualiza el respaldo versionado que se usa cuando no hay red ni caché."""
    config.DIR_RESPALDO.mkdir(parents=True, exist_ok=True)
    largo.to_csv(config.DIR_RESPALDO / "indicadores.csv", index=False)
    paises.to_csv(config.DIR_RESPALDO / "paises.csv", index=False)
    log.info("Respaldo actualizado en %s", config.DIR_RESPALDO)
