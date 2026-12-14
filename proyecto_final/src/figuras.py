"""Las cinco figuras del informe.

Reglas de diseño aplicadas (Unidad 1 y skill dataviz): título declarativo calculado,
foco con color en Chile y gris para el contexto, paleta categórica validada para
daltonismo, un solo eje, grilla tenue, etiquetas directas selectivas, texto
alternativo y fuente en cada figura.
"""

from __future__ import annotations

import logging
import textwrap
from dataclasses import dataclass
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402
import plotly.graph_objects as go  # noqa: E402
from matplotlib.ticker import FuncFormatter  # noqa: E402

import config  # noqa: E402
from datos import serie  # noqa: E402
from historia import Historia, fmt, fmt_signo  # noqa: E402

log = logging.getLogger(__name__)
C = config.COLOR
FUENTE_TXT = f"Fuente: {config.FUENTE} (licencia {config.LICENCIA}). Elaboración propia."


@dataclass
class Figura:
    """Metadatos que la página necesita para mostrar una figura."""

    id: str
    archivo: str
    tipo: str  # "png" o "html"
    titulo: str
    alt: str


def aplicar_estilo() -> None:
    plt.rcParams.update(
        {
            "font.family": ["Segoe UI", "DejaVu Sans", "sans-serif"],
            "font.size": 10.5,
            "text.color": C["texto"],
            "axes.edgecolor": C["eje"],
            "axes.labelcolor": C["texto_2"],
            "axes.linewidth": 0.8,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.grid": True,
            "grid.color": C["grilla"],
            "grid.linewidth": 0.8,
            "xtick.color": C["texto_2"],
            "ytick.color": C["texto_2"],
            "xtick.major.size": 0,
            "ytick.major.size": 0,
            "figure.facecolor": "white",
            "axes.facecolor": "white",
            "savefig.facecolor": "white",
        }
    )


def _porcentaje(x: float, _pos: int) -> str:
    return f"{x:.0f} %"


def _marco(titulo: str, subtitulo: str, alto: float = 6.2, izquierda: float = 0.08,
           espacio_sup: float = 0.45, espacio_inf: float = 0.72, nota: str = ""):
    """Figura con título declarativo, subtítulo y pie de fuente alineados a la izquierda.

    Las distancias se fijan en pulgadas, para que el encabezado no cambie con el alto.
    """
    fig = plt.figure(figsize=(10, alto), dpi=200)
    pulg = 1 / alto
    lineas = textwrap.wrap(titulo, 74)
    y = 1 - 0.28 * pulg
    fig.text(0.04, y, "\n".join(lineas), fontsize=15.5, fontweight="bold",
             va="top", ha="left", color=C["texto"], linespacing=1.2)
    y -= (0.27 * len(lineas) + 0.1) * pulg
    sub = textwrap.wrap(subtitulo, 118)
    fig.text(0.04, y, "\n".join(sub), fontsize=10.5, va="top", ha="left", color=C["texto_2"],
             linespacing=1.3)
    y -= (0.19 * len(sub)) * pulg
    fig.text(0.04, 0.2 * pulg, FUENTE_TXT, fontsize=8.5, color=C["texto_2"], ha="left")
    if nota:
        fig.text(0.96, 0.2 * pulg, nota, fontsize=8.5, color=C["texto_2"], ha="right")
    abajo = espacio_inf * pulg
    ax = fig.add_axes((izquierda, abajo, 0.92 - izquierda, y - espacio_sup * pulg - abajo))
    return fig, ax


def _guardar(fig, ruta: Path) -> None:
    fig.savefig(ruta, dpi=200)
    plt.close(fig)
    log.info("Figura guardada: %s", ruta.name)


def _nombre(iso3: str) -> str:
    return config.NOMBRES_ES.get(iso3, iso3)


# --- 1. Comparación -------------------------------------------------------------------


def figura_comparacion(panel: pd.DataFrame, paises: pd.DataFrame, h: Historia, ruta: Path) -> Figura:
    anio = h.cifras["anio_comparacion"]
    latam = set(paises.loc[(paises["region"] == "LCN") & ~paises["es_agregado"], "iso3"])
    datos = (
        panel[(panel["anio"] == anio) & panel["iso3"].isin(latam) & panel["limpia"].notna()]
        .assign(nombre=lambda d: d["iso3"].map(_nombre))
        .sort_values("limpia")
    )
    fig, ax = _marco(h.titulos["comparacion"], h.subtitulos["comparacion"], alto=7.6,
                     izquierda=0.2, espacio_sup=0.15)
    colores = [C["foco"] if i == config.PAIS_FOCO else C["neutro_suave"] for i in datos["iso3"]]
    ax.barh(datos["nombre"], datos["limpia"], color=colores, height=0.68,
            edgecolor="white", linewidth=1)
    ax.grid(axis="y", visible=False)
    ax.set_xlim(0, 100)
    ax.set_ylim(-2.2, len(datos) - 0.4)
    ax.spines["left"].set_visible(False)
    ax.xaxis.set_major_formatter(FuncFormatter(_porcentaje))
    ax.tick_params(axis="y", labelsize=9.5)
    for etiqueta in ax.get_yticklabels():
        if etiqueta.get_text() == _nombre(config.PAIS_FOCO):
            etiqueta.set_fontweight("bold")
            etiqueta.set_color(C["texto"])
    fila_cl = datos[datos["iso3"] == config.PAIS_FOCO]
    if not fila_cl.empty:
        valor = float(fila_cl["limpia"].iloc[0])
        ax.text(valor + 1.2, _nombre(config.PAIS_FOCO), f"{fmt(valor, 0)} %", va="center",
                fontsize=10, fontweight="bold", color=C["texto"])
    c = h.cifras
    referencias = sorted(
        [(c["limpia_ocde_cmp"], C["ocde"], "OCDE"),
         (c["mediana_latam_cmp"], C["region"], "Mediana A. Latina")]
    )
    # Las dos etiquetas van bajo la última barra; si están cerca, se separan a los lados.
    cerca = abs(referencias[0][0] - referencias[1][0]) < 18
    for i, (valor, color, texto) in enumerate(referencias):
        ax.axvline(valor, color=color, linewidth=2, zorder=3)
        alineacion = ("right" if i == 0 else "left") if cerca else "center"
        desplaz = (-1 if i == 0 else 1) * 0.8 if cerca else 0
        ax.text(valor + desplaz, -1.4, f"{texto} {fmt(valor, 0)} %", ha=alineacion, va="center",
                fontsize=9, color=C["texto"], fontweight="bold",
                bbox={"boxstyle": "round,pad=0.3", "fc": "white", "ec": color, "lw": 1.3})
    _guardar(fig, ruta)
    alt = (
        f"Barras horizontales del porcentaje de electricidad limpia en {len(datos)} países de "
        f"América Latina en {anio}. Chile, destacado en azul, llega a {fmt(c['limpia_cl_cmp'], 0)} % "
        f"y ocupa el puesto {c['puesto_latam']}. Líneas de referencia: OCDE "
        f"{fmt(c['limpia_ocde_cmp'], 0)} % y mediana latinoamericana "
        f"{fmt(c['mediana_latam_cmp'], 0)} %."
    )
    return Figura("comparacion", ruta.name, "png", h.titulos["comparacion"], alt)


# --- 2. Tendencia ----------------------------------------------------------------------


def figura_tendencia(panel: pd.DataFrame, h: Historia, ruta: Path) -> Figura:
    fig, ax = _marco(h.titulos["tendencia"], h.subtitulos["tendencia"])
    lineas = [
        ("WLD", "Mundo", C["neutro"], 1.8),
        ("OED", "OCDE", C["ocde"], 2.0),
        ("LCN", "América Latina", C["region"], 2.0),
        (config.PAIS_FOCO, "Chile", C["foco"], 3.0),
    ]
    etiquetas = []
    for iso3, nombre, color, grosor in lineas:
        s = serie(panel, iso3, "limpia")
        ax.plot(s.index, s.values, color=color, linewidth=grosor, solid_capstyle="round",
                zorder=4 if iso3 == config.PAIS_FOCO else 3)
        if s.empty:
            continue
        anio_fin = int(s.index[-1])
        if iso3 != config.PAIS_FOCO and anio_fin < h.cifras["anio_ultimo"]:
            nombre = f"{nombre} ({anio_fin})"
        etiquetas.append([float(s.values[-1]), anio_fin, nombre, color])
    # Separa etiquetas finales que quedarían encimadas (mínimo 4,5 puntos).
    etiquetas.sort(key=lambda e: e[0])
    posiciones = [e[0] for e in etiquetas]
    for i in range(1, len(posiciones)):
        posiciones[i] = max(posiciones[i], posiciones[i - 1] + 4.5)
    x_etiqueta = h.cifras["anio_ultimo"] + 0.6
    for (valor, anio, nombre, color), y in zip(etiquetas, posiciones, strict=True):
        if anio + 0.6 < x_etiqueta:
            ax.plot([anio, x_etiqueta - 0.2], [valor, y], color=color, linewidth=0.8, alpha=0.7)
        ax.text(x_etiqueta, y, f"{nombre} {fmt(valor, 0)} %", va="center", fontsize=9.5,
                color=C["texto"], fontweight="bold" if nombre == "Chile" else "normal")
        ax.plot([anio], [valor], "o", color=color, markersize=5,
                markeredgecolor="white", markeredgewidth=1.5, zorder=5)
    c = h.cifras
    ax.plot([c["anio_min_limpia"]], [c["limpia_min"]], "o", color=C["foco"], markersize=8,
            markeredgecolor="white", markeredgewidth=2, zorder=6)
    ax.annotate(f"Mínimo: {fmt(c['limpia_min'], 0)} % ({c['anio_min_limpia']})",
                xy=(c["anio_min_limpia"], c["limpia_min"]),
                xytext=(c["anio_min_limpia"] - 1, c["limpia_min"] - 17),
                fontsize=9, color=C["texto"], ha="center",
                arrowprops={"arrowstyle": "-", "color": C["texto_2"], "lw": 0.8})
    ax.set_ylim(0, 100)
    ax.set_xlim(config.ANIO_INICIO - 0.5, c["anio_ultimo"] + 7.5)
    ax.set_xticks(range(config.ANIO_INICIO, c["anio_ultimo"] + 1, 5))
    ax.yaxis.set_major_formatter(FuncFormatter(_porcentaje))
    ax.grid(axis="x", visible=False)
    ax.spines["left"].set_visible(False)
    _guardar(fig, ruta)
    alt = (
        f"Líneas del porcentaje de electricidad limpia entre {config.ANIO_INICIO} y "
        f"{c['anio_ultimo']}. Chile baja a un mínimo de {fmt(c['limpia_min'], 0)} % en "
        f"{c['anio_min_limpia']} y sube a {fmt(c['limpia_ultimo'], 0)} % en {c['anio_ultimo']}, "
        "por encima de la OCDE y del mundo."
    )
    return Figura("tendencia", ruta.name, "png", h.titulos["tendencia"], alt)


# --- 3. Composición --------------------------------------------------------------------


def figura_composicion(panel: pd.DataFrame, h: Historia, ruta: Path) -> Figura:
    foco = config.PAIS_FOCO
    datos = pd.DataFrame({
        "otras": serie(panel, foco, "otras_limpias"),
        "hidro": serie(panel, foco, "hidro"),
        "fosil": serie(panel, foco, "fosil"),
    }).dropna()
    fig, ax = _marco(h.titulos["composicion"], h.subtitulos["composicion"])
    capas = [("otras", "Solar, eólica y otras limpias", C["otras"]),
             ("hidro", "Hidroeléctrica", C["hidro"]),
             ("fosil", "Petróleo, gas y carbón", C["fosil"])]
    ax.stackplot(datos.index, *[datos[k] for k, _, _ in capas],
                 colors=[col for _, _, col in capas], edgecolor="white", linewidth=1.2)
    ultimo = datos.index.max()
    base = 0.0
    for clave, nombre, _ in capas:
        valor = float(datos.at[ultimo, clave])
        ax.text(ultimo + 0.6, base + valor / 2, f"{nombre}\n{fmt(valor, 0)} %", va="center",
                fontsize=9.2, color=C["texto"], linespacing=1.15)
        base += valor
    anio_otras = h.cifras.get("anio_otras_supera_hidro")
    if anio_otras is not None:
        ax.axvline(anio_otras, color=C["texto"], linewidth=1, zorder=5)
        ax.text(anio_otras - 0.3, 97, f"{anio_otras}: las otras limpias\nsuperan a la hidro",
                ha="right", va="top", fontsize=9, color=C["texto"],
                bbox={"boxstyle": "round,pad=0.3", "fc": "white", "ec": "none", "alpha": 0.9})
    ax.set_ylim(0, 100)
    ax.set_xlim(datos.index.min(), ultimo + 6.5)
    ax.set_xticks(range(int(datos.index.min()), int(ultimo) + 1, 5))
    ax.yaxis.set_major_formatter(FuncFormatter(_porcentaje))
    ax.grid(False)
    ax.set_axisbelow(False)
    _guardar(fig, ruta)
    c = h.cifras
    alt = (
        f"Áreas apiladas de la matriz eléctrica de Chile entre {datos.index.min()} y {ultimo}. "
        f"En {ultimo}: petróleo, gas y carbón {fmt(c['fosil_ultimo'], 0)} %, hidro "
        f"{fmt(c['hidro_ultimo'], 0)} % y solar, eólica y otras limpias {fmt(c['otras_ultimo'], 0)} %."
    )
    return Figura("composicion", ruta.name, "png", h.titulos["composicion"], alt)


# --- 4. Relación -------------------------------------------------------------------------


def figura_relacion(paises: pd.DataFrame, h: Historia, ruta: Path) -> Figura:
    tabla = h.cifras["tabla_relacion"].copy()
    latam = set(paises.loc[paises["region"] == "LCN", "iso3"])
    tabla["grupo"] = "resto"
    tabla.loc[tabla["iso3"].isin(latam), "grupo"] = "latam"
    tabla.loc[tabla["iso3"] == config.PAIS_FOCO, "grupo"] = "foco"
    # Recorte visual de casos extremos: se indican, no se ocultan.
    lim_x, lim_y = (-60, 70), (-80, 150)
    fuera = tabla[~tabla["delta_limpia_pp"].between(*lim_x) | ~tabla["delta_co2_pct"].between(*lim_y)]
    nota = f"{len(fuera)} países con valores extremos se dibujan en el borde." if len(fuera) else ""
    fig, ax = _marco(h.titulos["relacion"], h.subtitulos["relacion"], espacio_sup=0.5,
                     espacio_inf=0.95, nota=nota)
    ax.axhline(0, color=C["eje"], linewidth=1)
    ax.axvline(0, color=C["eje"], linewidth=1)
    estilos = [("resto", C["neutro_suave"], 34, "Resto del mundo"),
               ("latam", C["region"], 46, "América Latina"),
               ("foco", C["foco"], 120, "Chile")]
    for grupo, color, tam, nombre in estilos:
        sub = tabla[tabla["grupo"] == grupo]
        ax.scatter(sub["delta_limpia_pp"].clip(*lim_x), sub["delta_co2_pct"].clip(*lim_y),
                   s=tam, color=color, edgecolor="white", linewidth=1, label=nombre,
                   zorder=5 if grupo == "foco" else 3)
    c = h.cifras
    ax.annotate(f"Chile: {fmt_signo(c['cl_delta_limpia'], 0)} pts limpia,\n"
                f"{fmt_signo(c['cl_delta_co2'], 0)} % CO₂ per cápita",
                xy=(c["cl_delta_limpia"], c["cl_delta_co2"]),
                xytext=(c["cl_delta_limpia"] + 14, c["cl_delta_co2"] + 55), fontsize=9.5,
                fontweight="bold", color=C["texto"],
                arrowprops={"arrowstyle": "-", "color": C["texto"], "lw": 0.9})
    ax.text(lim_x[1], lim_y[0] + 4, "Más limpia y menos CO₂ →", ha="right", fontsize=9,
            color=C["texto_2"])
    ax.set_xlim(*lim_x)
    ax.set_ylim(*lim_y)
    ax.set_xlabel("Cambio en electricidad limpia (puntos porcentuales)")
    ax.set_ylabel("Cambio en CO₂ per cápita (%)")
    ax.legend(loc="lower left", bbox_to_anchor=(0, 1.0), ncol=3, frameon=False, fontsize=9.5,
              handletextpad=0.3, columnspacing=1.4, borderaxespad=0.2)
    _guardar(fig, ruta)
    alt = (
        f"Dispersión de {c['n_paises_relacion']} países: cambio en electricidad limpia frente a "
        f"cambio en CO₂ per cápita entre {config.ANIO_INICIO} y {c['anio_relacion']}. "
        f"Correlación r = {fmt(c['r_relacion'], 2)}. Chile: {fmt_signo(c['cl_delta_limpia'], 0)} "
        f"puntos de electricidad limpia y {fmt_signo(c['cl_delta_co2'], 0)} % de CO₂ per cápita."
    )
    return Figura("relacion", ruta.name, "png", h.titulos["relacion"], alt)


# --- 5. Mapa interactivo ------------------------------------------------------------------


def figura_mapa(panel: pd.DataFrame, paises: pd.DataFrame, h: Historia, ruta: Path) -> Figura:
    latam = set(paises.loc[(paises["region"] == "LCN") & ~paises["es_agregado"], "iso3"])
    datos = panel[panel["iso3"].isin(latam) & panel["limpia"].notna()].copy()
    # Solo años con al menos 10 países, para que el mapa no quede casi vacío.
    por_anio = datos.groupby("anio")["iso3"].nunique()
    anios = sorted(int(a) for a in por_anio[por_anio >= 10].index)
    datos["nombre"] = datos["iso3"].map(_nombre)
    escala = [[0, "#cce3fd"], [0.25, "#84b9f3"], [0.5, "#338ced"], [0.75, "#1b64be"],
              [1, "#0e3d7e"]]

    def capa(anio: int) -> go.Choropleth:
        d = datos[datos["anio"] == anio]
        return go.Choropleth(
            locations=d["iso3"], z=d["limpia"].round(1), text=d["nombre"],
            zmin=0, zmax=100, colorscale=escala, marker_line_color="white", marker_line_width=0.8,
            colorbar={"title": {"text": "% limpia"}, "ticksuffix": " %", "len": 0.6, "thickness": 12},
            hovertemplate="<b>%{text}</b><br>Electricidad limpia: %{z:.1f} %<extra></extra>",
        )

    ultimo = anios[-1]
    fig = go.Figure(data=[capa(ultimo)],
                    frames=[go.Frame(data=[capa(a)], name=str(a)) for a in anios])
    animar = {"mode": "immediate", "frame": {"duration": 450, "redraw": True},
              "transition": {"duration": 0}}
    fig.update_layout(
        font={"family": "system-ui, -apple-system, Segoe UI, sans-serif", "color": C["texto"]},
        margin={"l": 0, "r": 0, "t": 36, "b": 10}, height=640, paper_bgcolor="white",
        geo={"projection_type": "natural earth", "lataxis_range": [-57, 33],
             "lonaxis_range": [-118, -33], "showcountries": True, "countrycolor": "white",
             "showcoastlines": False, "showland": True, "landcolor": "#efefef",
             "showframe": False, "bgcolor": "rgba(0,0,0,0)"},
        sliders=[{
            "active": len(anios) - 1, "x": 0.22, "len": 0.76, "pad": {"t": 30},
            "currentvalue": {"prefix": "Año: ", "font": {"size": 14}},
            "steps": [{"label": str(a), "method": "animate", "args": [[str(a)], animar]}
                      for a in anios],
        }],
        updatemenus=[{
            "type": "buttons", "direction": "left", "x": 0.0, "y": 0, "xanchor": "left",
            "yanchor": "top", "pad": {"t": 42}, "showactive": False,
            "buttons": [
                {"label": "▶ Reproducir", "method": "animate",
                 "args": [[str(a) for a in anios], {**animar, "fromcurrent": False}]},
                {"label": "❚❚ Pausa", "method": "animate",
                 "args": [[None], {"mode": "immediate", "frame": {"duration": 0, "redraw": False}}]},
            ],
        }],
        annotations=[{"text": FUENTE_TXT, "x": 0, "y": 1.0, "xref": "paper", "yref": "paper",
                      "showarrow": False, "xanchor": "left", "yanchor": "bottom",
                      "font": {"size": 11, "color": C["texto_2"]}}],
    )
    # Plotly no aplica el año activo del deslizador al cargar: se lleva al último año.
    al_cargar = (
        "var gd = document.getElementById('{plot_id}');"
        f"Plotly.animate(gd, ['{ultimo}'], {{mode: 'immediate', frame: {{duration: 0, redraw: true}},"
        " transition: {duration: 0}});"
    )
    fig.write_html(ruta, include_plotlyjs="cdn", full_html=True, post_script=al_cargar,
                   config={"displaylogo": False, "responsive": True,
                           "modeBarButtonsToRemove": ["select2d", "lasso2d"]})
    log.info("Figura guardada: %s", ruta.name)
    alt = (
        f"Mapa interactivo de América Latina coloreado según el porcentaje de electricidad "
        f"limpia, con un deslizador de {anios[0]} a {ultimo}; abre en {ultimo}. Más oscuro "
        "significa más limpia. Al pasar el cursor sobre un país se ve su valor."
    )
    return Figura("mapa", ruta.name, "html", h.titulos["mapa"], alt)


def generar_figuras(panel: pd.DataFrame, paises: pd.DataFrame, h: Historia,
                    dir_figuras: Path) -> list[Figura]:
    """Genera las cinco figuras en ``dir_figuras`` y devuelve sus metadatos."""
    aplicar_estilo()
    dir_figuras.mkdir(parents=True, exist_ok=True)
    return [
        figura_comparacion(panel, paises, h, dir_figuras / "1_comparacion.png"),
        figura_tendencia(panel, h, dir_figuras / "2_tendencia.png"),
        figura_composicion(panel, h, dir_figuras / "3_composicion.png"),
        figura_relacion(paises, h, dir_figuras / "4_relacion.png"),
        figura_mapa(panel, paises, h, dir_figuras / "5_mapa_interactivo.html"),
    ]
