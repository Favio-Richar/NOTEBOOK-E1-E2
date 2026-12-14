"""Pruebas de las funciones de descarga, limpieza y transformación (``src/datos.py``)."""

import math

import pandas as pd
import pytest

import config
import datos


def _registro(iso3, anio, valor, pais="X"):
    return {"countryiso3code": iso3, "country": {"value": pais}, "date": str(anio), "value": valor}


def test_normalizar_registros_descarta_filas_sin_iso3_y_convierte_numeros():
    registros = [
        _registro("CHL", 2020, 51.3, "Chile"),
        _registro("", 2020, 10.0, "Agregado sin código"),
        _registro("ARG", 2021, None, "Argentina"),
    ]
    df = datos.normalizar_registros(registros, "fosil")

    assert list(df["iso3"]) == ["CHL", "ARG"]
    assert df["anio"].tolist() == [2020, 2021]
    assert df.loc[0, "valor"] == pytest.approx(51.3)
    assert math.isnan(df.loc[1, "valor"])
    assert set(df["indicador"]) == {"fosil"}


def test_construir_panel_pasa_de_largo_a_pais_anio():
    largo = pd.DataFrame({
        "iso3": ["CHL", "CHL", "CHL"],
        "anio": [2020, 2020, 2020],
        "valor": [50.0, 30.0, 4.5],
        "indicador": ["fosil", "hidro", "co2_pc"],
    })
    panel = datos.construir_panel(largo)

    assert len(panel) == 1
    fila = panel.iloc[0]
    assert (fila["fosil"], fila["hidro"], fila["co2_pc"]) == (50.0, 30.0, 4.5)


def test_agregar_metricas_calcula_limpia_y_otras_limpias():
    panel = pd.DataFrame({"iso3": ["CHL"], "anio": [2025], "fosil": [31.8], "hidro": [22.7],
                          "co2_pc": [3.9]})
    resultado = datos.agregar_metricas(panel).iloc[0]

    assert resultado["limpia"] == pytest.approx(68.2)
    assert resultado["otras_limpias"] == pytest.approx(45.5)


def test_agregar_metricas_descarta_porcentajes_imposibles_y_acota_otras():
    panel = pd.DataFrame({
        "iso3": ["AAA", "BBB"],
        "anio": [2020, 2020],
        "fosil": [120.0, 10.0],  # fuera de rango -> faltante
        "hidro": [20.0, 90.5],  # limpia 90 - hidro 90,5 = -0,5 -> se acota a 0
        "co2_pc": [1.0, 1.0],
    })
    resultado = datos.agregar_metricas(panel)

    assert math.isnan(resultado.loc[0, "limpia"])
    assert resultado.loc[1, "otras_limpias"] == 0


def test_ultimo_anio_comun_usa_solo_anios_con_dato_en_todos():
    panel = pd.DataFrame({
        "iso3": ["CHL", "CHL", "OED", "OED"],
        "anio": [2023, 2025, 2023, 2025],
        "limpia": [63.6, 68.2, 50.9, float("nan")],
    })

    assert datos.ultimo_anio_comun(panel, ["CHL", "OED"], "limpia") == 2023


def test_validar_agregados_elimina_anios_con_poca_cobertura():
    paises = pd.DataFrame({
        "iso3": ["A", "B", "C", "D", "WLD"],
        "nombre": ["A", "B", "C", "D", "Mundo"],
        "region": ["X", "X", "X", "X", "NA"],
        "es_agregado": [False, False, False, False, True],
    })
    filas = []
    for anio, informan in [(2021, ["A", "B", "C", "D"]), (2022, ["A", "B"])]:
        filas += [{"iso3": i, "anio": anio, "fosil": 50.0, "hidro": 10.0} for i in informan]
        filas.append({"iso3": "WLD", "anio": anio, "fosil": 40.0, "hidro": 10.0})
    panel = datos.agregar_metricas(pd.DataFrame(filas).assign(co2_pc=1.0))

    corregido, ultimo = datos.validar_agregados(panel, paises, umbral=0.9)

    mundo = corregido[corregido["iso3"] == "WLD"].set_index("anio")["limpia"]
    assert mundo[2021] == pytest.approx(60.0)
    assert math.isnan(mundo[2022])  # solo informa el 50 % de los países
    assert ultimo["WLD"] == 2021


def test_obtener_indicador_usa_respaldo_si_la_api_falla(tmp_path, monkeypatch):
    respaldo = tmp_path / "respaldo"
    respaldo.mkdir()
    pd.DataFrame({
        "iso3": ["CHL"], "pais": ["Chile"], "anio": [2024], "valor": [31.6], "indicador": ["fosil"],
    }).to_csv(respaldo / "indicadores.csv", index=False)
    monkeypatch.setattr(config, "DIR_RESPALDO", respaldo)

    def api_caida(*_args, **_kwargs):
        raise RuntimeError("sin red")

    monkeypatch.setattr(datos, "descargar_json", api_caida)

    resultado = datos.obtener_indicador("fosil", dir_cache=tmp_path / "cache")

    assert resultado.origen == "respaldo versionado"
    assert resultado.datos["valor"].tolist() == [31.6]
