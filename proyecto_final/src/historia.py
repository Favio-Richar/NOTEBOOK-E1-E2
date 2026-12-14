"""Textos calculados desde los datos: cifras clave, títulos, Big Idea y hallazgos.

Ningún número de la historia está escrito a mano: si el Banco Mundial publica un
dato nuevo, el pipeline recalcula estas cifras y los títulos cambian solos.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
import pandas as pd

import config
from datos import serie, ultimo_anio_comun, validar_agregados


def fmt(valor: float, decimales: int = 1) -> str:
    """Número con coma decimal y punto de miles (formato chileno)."""
    texto = f"{valor:,.{decimales}f}"
    texto = texto.replace(",", "§").replace(".", ",").replace("§", ".")
    if texto.startswith("-"):
        texto = "−" + texto[1:]  # signo menos tipográfico
    return "0" if texto in {"−0", "−0,0", "−0,00"} else texto


def fmt_signo(valor: float, decimales: int = 1) -> str:
    """Número con signo explícito y menos tipográfico."""
    signo = "+" if valor > 0 else "−" if valor < 0 else ""
    return f"{signo}{fmt(abs(valor), decimales)}"


def primer_anio_sostenido(a: pd.Series, b: pd.Series) -> int | None:
    """Primer año desde el cual ``a`` supera a ``b`` en todos los años siguientes.

    Devuelve ``None`` si en el último año común ``a`` no supera a ``b``.
    """
    comunes = a.index.intersection(b.index).sort_values()
    if comunes.empty:
        return None
    supera = (a.loc[comunes] > b.loc[comunes]).to_numpy()
    if not supera[-1]:
        return None
    inicio = len(supera) - 1
    while inicio > 0 and supera[inicio - 1]:
        inicio -= 1
    return int(comunes[inicio])


def cambio_vs_inicio(
    panel: pd.DataFrame, paises_reales: set[str], anio_inicio: int, anio_fin: int
) -> pd.DataFrame:
    """Cambio por país entre dos años: puntos de electricidad limpia y % de CO₂ per cápita."""
    filas = []
    for iso3, grupo in panel[panel["iso3"].isin(paises_reales)].groupby("iso3"):
        g = grupo.set_index("anio")
        try:
            limpia_0, limpia_1 = g.at[anio_inicio, "limpia"], g.at[anio_fin, "limpia"]
            co2_0, co2_1 = g.at[anio_inicio, "co2_pc"], g.at[anio_fin, "co2_pc"]
        except KeyError:
            continue
        valores = np.array([limpia_0, limpia_1, co2_0, co2_1], dtype=float)
        if np.isnan(valores).any() or co2_0 <= 0:
            continue
        filas.append(
            {
                "iso3": iso3,
                "delta_limpia_pp": limpia_1 - limpia_0,
                "delta_co2_pct": 100 * (co2_1 - co2_0) / co2_0,
            }
        )
    return pd.DataFrame(filas)


@dataclass
class Historia:
    """Cifras y textos de la página, todos derivados del panel."""

    cifras: dict = field(default_factory=dict)
    titulos: dict = field(default_factory=dict)
    subtitulos: dict = field(default_factory=dict)
    big_idea: str = ""
    hallazgos: list[str] = field(default_factory=list)
    recomendacion: str = ""


def construir_historia(panel: pd.DataFrame, paises: pd.DataFrame) -> Historia:
    """Calcula todas las cifras y textos que usan los gráficos y la página."""
    h = Historia()
    foco = config.PAIS_FOCO
    _, ultimo_valido = validar_agregados(panel, paises)
    h.cifras["ultimo_valido_agregados"] = ultimo_valido
    limpia_cl = serie(panel, foco, "limpia")
    fosil_cl = serie(panel, foco, "fosil")
    hidro_cl = serie(panel, foco, "hidro")
    otras_cl = serie(panel, foco, "otras_limpias")
    co2_cl = serie(panel, foco, "co2_pc")
    limpia_ocde = serie(panel, "OED", "limpia")

    # Cifras de Chile
    ult = int(limpia_cl.index.max())
    anio_min = int(limpia_cl.idxmin())
    anio_pico_co2 = int(co2_cl.idxmax())
    ult_co2 = int(co2_cl.index.max())
    c = h.cifras
    c.update(
        anio_ultimo=ult,
        limpia_ultimo=limpia_cl[ult],
        fosil_ultimo=fosil_cl[ult],
        anio_min_limpia=anio_min,
        limpia_min=limpia_cl[anio_min],
        fosil_max=fosil_cl[anio_min],
        anio_pico_co2=anio_pico_co2,
        co2_pico=co2_cl[anio_pico_co2],
        anio_ultimo_co2=ult_co2,
        co2_ultimo=co2_cl[ult_co2],
        co2_cambio_pct=100 * (co2_cl[ult_co2] - co2_cl[anio_pico_co2]) / co2_cl[anio_pico_co2],
    )

    # Comparación: último año con dato válido para Chile y la OCDE (cobertura completa)
    anio_cmp = ultimo_anio_comun(panel, [foco, "OED"], "limpia")
    en_anio = panel[panel["anio"] == anio_cmp].set_index("iso3")["limpia"]
    latam = paises.loc[(paises["region"] == "LCN") & ~paises["es_agregado"], "iso3"]
    region = en_anio[en_anio.index.isin(set(latam))].dropna().sort_values(ascending=False)
    puesto = int(list(region.index).index(foco)) + 1
    c.update(
        anio_comparacion=anio_cmp,
        limpia_cl_cmp=en_anio[foco],
        limpia_ocde_cmp=en_anio["OED"],
        mediana_latam_cmp=float(region.median()),
        n_latam_cmp=len(region),
        puesto_latam=puesto,
        brecha_ocde_pp=en_anio[foco] - en_anio["OED"],
        anio_supera_ocde=primer_anio_sostenido(limpia_cl, limpia_ocde),
    )
    anio_supera_ocde = c["anio_supera_ocde"]

    # Composición: desde cuándo las otras limpias superan a la hidro
    anio_otras = primer_anio_sostenido(otras_cl, hidro_cl)
    c.update(anio_otras_supera_hidro=anio_otras, otras_ultimo=otras_cl[ult], hidro_ultimo=hidro_cl[ult])

    # Relación entre países: cambio en limpia vs cambio en CO2
    reales = set(paises.loc[~paises["es_agregado"], "iso3"])
    anio_rel = ultimo_anio_comun(panel, [foco], "co2_pc")
    anio_rel = min(anio_rel, ultimo_anio_comun(panel, [foco], "limpia"))
    cambios = cambio_vs_inicio(panel, reales, config.ANIO_INICIO, anio_rel)
    r = float(cambios["delta_limpia_pp"].corr(cambios["delta_co2_pct"]))
    fila_cl = cambios.set_index("iso3").loc[foco]
    c.update(
        anio_relacion=anio_rel,
        n_paises_relacion=len(cambios),
        r_relacion=r,
        cl_delta_limpia=fila_cl["delta_limpia_pp"],
        cl_delta_co2=fila_cl["delta_co2_pct"],
    )
    h.cifras["tabla_relacion"] = cambios

    # Títulos (al menos dos calculados desde los datos, rúbrica A3)
    t, s = h.titulos, h.subtitulos
    t["comparacion"] = (
        f"En {anio_cmp}, Chile generó el {fmt(en_anio[foco], 0)} % de su electricidad sin "
        f"fósiles: {fmt(abs(en_anio[foco] - en_anio['OED']), 0)} puntos "
        f"{'más' if en_anio[foco] >= en_anio['OED'] else 'menos'} que la OCDE"
    )
    s["comparacion"] = (
        f"Electricidad limpia (% del total) en {len(region)} países de América Latina con dato, "
        f"{anio_cmp}"
    )
    t["tendencia"] = (
        f"Chile pasó de {fmt(limpia_cl[anio_min], 0)} % de electricidad limpia en {anio_min} "
        f"a {fmt(limpia_cl[ult], 0)} % en {ult}"
    )
    s["tendencia"] = f"Electricidad limpia (% del total), {config.ANIO_INICIO}–{ult}"
    cortos = sorted({a for a in ultimo_valido.values() if a < ult})
    if cortos:
        s["tendencia"] += (
            f". Promedios regionales hasta el último año con cobertura completa ({cortos[0]}"
            f"{'–' + str(cortos[-1]) if len(cortos) > 1 else ''})"
        )
    if anio_otras is not None:
        t["composicion"] = (
            f"Desde {anio_otras}, solar, eólica y otras limpias generan más electricidad "
            "que la hidro en Chile"
        )
    else:
        t["composicion"] = (
            f"En {ult}, la hidro sigue aportando más que solar, eólica y otras limpias en Chile"
        )
    s["composicion"] = f"Matriz eléctrica de Chile por origen (% del total), {config.ANIO_INICIO}–{ult}"
    if r <= -0.3:
        t["relacion"] = (
            f"Los países que más limpiaron su electricidad redujeron más su CO₂ "
            f"(r = {fmt(r, 2)})"
        )
    elif r >= 0.3:
        t["relacion"] = f"Limpiar la electricidad no bastó para bajar el CO₂ (r = {fmt(r, 2)})"
    else:
        t["relacion"] = (
            f"Limpiar la electricidad no garantiza bajar el CO₂: la relación entre países "
            f"es débil (r = {fmt(r, 2)})"
        )
    s["relacion"] = (
        f"Cambio {config.ANIO_INICIO}–{anio_rel} en {len(cambios)} países: electricidad "
        "limpia (puntos) frente a CO₂ per cápita (%)"
    )
    t["mapa"] = "América Latina: cuánta electricidad se genera sin fósiles, año a año"

    # Big Idea, hallazgos y recomendación
    comparador = "más" if en_anio[foco] >= en_anio["OED"] else "menos"
    h.big_idea = (
        f"Chile ya genera el {fmt(limpia_cl[ult], 0)} % de su electricidad sin fósiles, "
        f"{comparador} que la OCDE, y desde {anio_pico_co2} su CO₂ per cápita baja: "
        "sostener el retiro del carbón y el gas es lo que asegura que las emisiones sigan cayendo."
    )
    supera_txt = (
        f"; la supera de forma sostenida desde {anio_supera_ocde}" if anio_supera_ocde else ""
    )
    if otras_cl[ult] > hidro_cl[ult]:
        motor = (
            f"El avance viene de solar, eólica y otras limpias: en {ult} aportaron "
            f"{fmt(otras_cl[ult], 0)} % de la electricidad, frente a {fmt(hidro_cl[ult], 0)} % "
            "de la hidro, que sube y baja con la lluvia."
        )
    else:
        motor = (
            f"La hidro sigue siendo la principal fuente limpia ({fmt(hidro_cl[ult], 0)} % en {ult}), "
            f"pero solar, eólica y otras limpias ya aportan {fmt(otras_cl[ult], 0)} %."
        )
    h.hallazgos = [
        f"Chile redujo la electricidad de petróleo, gas y carbón de {fmt(fosil_cl[anio_min], 0)} % "
        f"en {anio_min} a {fmt(fosil_cl[ult], 0)} % en {ult}: "
        f"{fmt(fosil_cl[anio_min] - fosil_cl[ult], 0)} puntos menos.",
        f"En {anio_cmp}, Chile ({fmt(en_anio[foco], 0)} %) superó a la OCDE "
        f"({fmt(en_anio['OED'], 0)} %){supera_txt}. En América Latina ocupó el puesto {puesto} "
        f"de {len(region)} países con dato (mediana regional: {fmt(region.median(), 0)} %).",
        motor,
        f"El CO₂ per cápita de Chile cayó {fmt(abs(c['co2_cambio_pct']), 0)} % entre "
        f"{anio_pico_co2} y {ult_co2} ({fmt(co2_cl[anio_pico_co2])} → {fmt(co2_cl[ult_co2])} t).",
        f"Entre {len(cambios)} países, limpiar la electricidad y bajar el CO₂ se asocian con "
        f"r = {fmt(r, 2)}: la electricidad es solo una parte de las emisiones "
        "(transporte e industria pesan también).",
    ]
    h.recomendacion = (
        "Mantener el calendario de cierre de centrales a carbón y priorizar almacenamiento y "
        "transmisión para solar y eólica, de modo que una sequía que reduzca la hidro no se "
        "cubra con más fósiles. Acompañarlo de medidas en transporte e industria, porque la "
        "electricidad limpia por sí sola no garantiza bajar las emisiones totales."
    )
    return h
