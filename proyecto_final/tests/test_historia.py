"""Pruebas de las cifras y textos calculados desde los datos (``src/historia.py``)."""

import pandas as pd

from historia import fmt, fmt_signo, primer_anio_sostenido


def test_fmt_usa_coma_decimal_punto_de_miles_y_signo_menos():
    assert fmt(1234.56) == "1.234,6"
    assert fmt(68.2, 0) == "68"
    assert fmt(-0.24, 2) == "−0,24"
    assert fmt(-0.01, 0) == "0"


def test_fmt_signo_agrega_mas_o_menos():
    assert fmt_signo(13.4, 0) == "+13"
    assert fmt_signo(-20.6, 0) == "−21"


def test_primer_anio_sostenido_ignora_ventajas_que_no_se_mantienen():
    chile = pd.Series({2015: 43.6, 2016: 43.3, 2017: 43.9, 2018: 46.2, 2019: 46.6})
    ocde = pd.Series({2015: 42.2, 2016: 43.0, 2017: 44.2, 2018: 44.6, 2019: 46.4})

    # Chile supera en 2015-2016, cae bajo la OCDE en 2017 y la supera desde 2018.
    assert primer_anio_sostenido(chile, ocde) == 2018


def test_primer_anio_sostenido_devuelve_none_si_no_supera_al_final():
    a = pd.Series({2020: 50.0, 2021: 40.0})
    b = pd.Series({2020: 45.0, 2021: 45.0})

    assert primer_anio_sostenido(a, b) is None
