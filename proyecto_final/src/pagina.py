"""Genera ``site/index.html``: la página pública del informe.

HTML y CSS estáticos, sin frameworks ni dependencias de compilación, para que
GitHub Actions la regenere y GitHub Pages la sirva tal cual.
"""

from __future__ import annotations

import logging
import shutil
from datetime import datetime
from html import escape
from pathlib import Path

import pandas as pd

import config
from figuras import Figura
from historia import Historia, fmt, fmt_signo

log = logging.getLogger(__name__)

PLANTILLAS = Path(__file__).resolve().parent / "plantillas"
URL_REPO = "https://github.com/grupo3-dpl1056/NOTEBOOK-E1-E2"

# Marca: eje y línea de tendencia de trazo fino; el punto final usa el color de lo limpio.
ICONO_MARCA = (
    '<svg class="marca-icono" viewBox="0 0 24 24" width="24" height="24" fill="none" '
    'stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" '
    'aria-hidden="true" focusable="false">'
    '<path d="M3 3v18h18"/><path d="M7 15l4-4 3 3 5-6"/>'
    '<circle class="marca-punto" cx="19" cy="8" r="1.9" stroke="none"/></svg>'
)
URL_CODIGO = f"{URL_REPO}/tree/main/proyecto_final"

MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto",
         "septiembre", "octubre", "noviembre", "diciembre"]


def ahora_chile() -> datetime:
    """Hora de Chile continental; si el sistema no tiene la zona horaria, usa UTC."""
    try:
        from zoneinfo import ZoneInfo

        return datetime.now(ZoneInfo("America/Santiago"))
    except Exception:  # noqa: BLE001 - Windows sin base de zonas horarias
        from datetime import UTC

        return datetime.now(UTC)


def fecha_larga(momento: datetime) -> str:
    return f"{momento.day} de {MESES[momento.month - 1]} de {momento.year}"


def _e(texto: object) -> str:
    return escape(str(texto))


# --- Bloques ------------------------------------------------------------------------------


def _kpis(h: Historia) -> str:
    c = h.cifras
    tarjetas = [
        (f"{fmt(c['limpia_ultimo'], 0)} %", "de la electricidad sin fósiles",
         f"Chile, {c['anio_ultimo']}"),
        (f"−{fmt(c['fosil_max'] - c['fosil_ultimo'], 0)} pts", "de electricidad fósil",
         f"{c['anio_min_limpia']}–{c['anio_ultimo']}"),
        (f"{fmt_signo(c['brecha_ocde_pp'], 0)} pts", "frente a la OCDE",
         f"electricidad limpia, {c['anio_comparacion']}"),
        (f"{fmt_signo(c['co2_cambio_pct'], 0)} %", "CO₂ per cápita",
         f"{c['anio_pico_co2']}–{c['anio_ultimo_co2']}"),
    ]
    return "\n".join(
        f'<div class="kpi" role="listitem"><p class="kpi-valor">{_e(v)}</p>'
        f'<p class="kpi-etiqueta">{_e(e)}</p><p class="kpi-nota">{_e(n)}</p></div>'
        for v, e, n in tarjetas
    )


def tamano_png(ruta: Path) -> tuple[int, int]:
    """Ancho y alto de un PNG leyendo su cabecera, para reservar el espacio exacto."""
    with open(ruta, "rb") as archivo:
        cabecera = archivo.read(24)
    return int.from_bytes(cabecera[16:20], "big"), int.from_bytes(cabecera[20:24], "big")


def _figura(f: Figura, dir_rel: str, dir_salida: Path) -> str:
    ruta = f"{dir_rel}/{f.archivo}"
    if f.tipo == "html":
        return (
            f'<figure class="figura figura-interactiva">'
            f'<iframe src="{_e(ruta)}" title="{_e(f.titulo)}" loading="lazy"></iframe>'
            f'<figcaption><span>{_e(f.alt)}</span>'
            f'<a href="{_e(ruta)}" target="_blank" rel="noopener">Abrir en pantalla completa ↗</a>'
            f"</figcaption></figure>"
        )
    ancho, alto = tamano_png(dir_salida / dir_rel / f.archivo)
    return (
        f'<figure class="figura"><img src="{_e(ruta)}" alt="{_e(f.alt)}" width="{ancho}" '
        f'height="{alto}" loading="lazy" decoding="async">'
        f'<figcaption><span>Imagen PNG de 2000 px, con fuente y licencia incluidas.</span>'
        f'<a href="{_e(ruta)}" download>Descargar PNG</a></figcaption></figure>'
    )


def _tabla(df: pd.DataFrame, encabezados: list[str], clase: str = "") -> str:
    cab = "".join(f"<th scope='col'>{_e(t)}</th>" for t in encabezados)
    filas = "".join(
        "<tr>" + "".join(f"<td>{_e(v)}</td>" for v in fila) + "</tr>"
        for fila in df.itertuples(index=False)
    )
    return f'<div class="tabla-envoltura"><table class="{clase}"><thead><tr>{cab}</tr></thead><tbody>{filas}</tbody></table></div>'


def _tabla_chile(panel: pd.DataFrame) -> tuple[str, pd.DataFrame]:
    cl = panel[panel["iso3"] == config.PAIS_FOCO].copy()
    cl = cl[cl["limpia"].notna() | cl["co2_pc"].notna()].sort_values("anio", ascending=False)
    exportar = cl[["anio", "fosil", "hidro", "otras_limpias", "limpia", "co2_pc"]].round(2)

    def celda(v: float, dec: int = 1) -> str:
        return "—" if pd.isna(v) else fmt(v, dec)

    vista = pd.DataFrame({
        "anio": cl["anio"].astype(int),
        "fosil": cl["fosil"].map(celda),
        "hidro": cl["hidro"].map(celda),
        "otras": cl["otras_limpias"].map(celda),
        "limpia": cl["limpia"].map(celda),
        "co2": cl["co2_pc"].map(lambda v: celda(v, 2)),
    })
    html = _tabla(vista, ["Año", "Fósil %", "Hidro %", "Otras limpias %", "Limpia %",
                          "CO₂ t/hab."], "numerica")
    return html, exportar


def _tabla_calidad(perfil: pd.DataFrame) -> str:
    vista = pd.DataFrame({
        "nombre": perfil["nombre"],
        "codigo": perfil["indicador"].map(config.INDICADORES),
        "paises": perfil["paises_con_dato"],
        "anios": perfil["primer_anio"].astype(str) + "–" + perfil["ultimo_anio"].astype(str),
        "faltantes": perfil["faltantes_pct"].map(lambda v: f"{fmt(v)} %"),
        "rango": perfil["fuera_de_rango"],
        "saltos": perfil["saltos_atipicos"],
    })
    return _tabla(vista, ["Indicador", "Código", "Países con dato", "Años", "Faltantes",
                          "Fuera de rango", "Saltos atípicos"], "numerica")


# --- Página -----------------------------------------------------------------------------


def generar_pagina(
    dir_salida: Path,
    h: Historia,
    figuras: list[Figura],
    panel: pd.DataFrame,
    perfil: pd.DataFrame,
    cobertura: pd.Series,
    origenes: dict[str, str],
    actualizado_fuente: str,
) -> Path:
    """Escribe ``index.html``, la hoja de estilos y el CSV de Chile en ``dir_salida``."""
    dir_salida.mkdir(parents=True, exist_ok=True)
    (dir_salida / "datos").mkdir(exist_ok=True)
    (dir_salida / ".nojekyll").write_text("", encoding="utf-8")
    shutil.copyfile(PLANTILLAS / "estilos.css", dir_salida / "estilos.css")

    tabla_cl, exportar = _tabla_chile(panel)
    exportar.rename(columns={"anio": "anio", "co2_pc": "co2_t_per_capita"}).to_csv(
        dir_salida / "datos" / "chile_electricidad.csv", index=False
    )

    momento = ahora_chile()
    c = h.cifras
    fig = {f.id: f for f in figuras}
    anio_cob = int(cobertura.index.max())
    cob_2021 = int(cobertura.get(2021, 0))
    origen_txt = ", ".join(sorted(set(origenes.values())))
    hallazgos = "".join(f"<li>{_e(x)}</li>" for x in h.hallazgos)

    secciones_fig = [
        ("comparacion", "Pregunta 1 · Comparación",
         f"En {c['anio_comparacion']}, último año con datos completos de la OCDE, Chile generó "
         f"{fmt(c['limpia_cl_cmp'], 0)} % de su electricidad sin fósiles y ocupó el puesto "
         f"{c['puesto_latam']} de {c['n_latam_cmp']} países latinoamericanos con dato. "
         + (f"Supera a la OCDE de forma sostenida desde {c['anio_supera_ocde']}."
            if c.get("anio_supera_ocde") else "")),
        ("tendencia", "Pregunta 1 · Evolución",
         f"La participación limpia cayó hasta {c['anio_min_limpia']}, cuando el carbón y el gas "
         f"cubrían {fmt(c['fosil_max'], 0)} % de la generación. Desde entonces subió de forma "
         "sostenida."),
        ("composicion", "Pregunta 1 · De dónde viene el avance",
         "La hidro no explica el avance: su aporte baja en los años secos. Lo que crece de "
         "forma constante es la generación solar, eólica y de otras fuentes limpias."),
        ("relacion", "Pregunta 2 · Emisiones",
         f"Chile limpió su electricidad y su CO₂ per cápita cae desde {c['anio_pico_co2']}. "
         "Entre países, sin embargo, la relación es más débil: la electricidad es solo una "
         "parte de las emisiones."),
        ("mapa", "Explorar · Mapa interactivo",
         "Mueva el deslizador o presione Reproducir para ver cómo cambió la región año a año. "
         "Pase el cursor sobre un país para ver su valor."),
    ]
    bloques = []
    for fid, kicker, texto in secciones_fig:
        f = fig[fid]
        bloques.append(
            f'<section class="bloque" id="{fid}" aria-labelledby="t-{fid}">'
            f'<p class="kicker">{_e(kicker)}</p>'
            f'<h2 id="t-{fid}">{_e(f.titulo)}</h2>'
            f'<p class="bajada">{_e(texto)}</p>{_figura(f, "figuras", dir_salida)}</section>'
        )

    html = f"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Electricidad limpia en Chile · Informe para el Ministerio de Energía</title>
<meta name="description" content="{_e(h.big_idea)}">
<meta property="og:title" content="Electricidad limpia en Chile">
<meta property="og:description" content="{_e(h.big_idea)}">
<meta property="og:image" content="figuras/2_tendencia.png">
<meta name="theme-color" content="#0e3d7e">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='%23257de0' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpath d='M3 3v18h18'/%3E%3Cpath d='M7 15l4-4 3 3 5-6'/%3E%3Ccircle cx='19' cy='8' r='2' fill='%2300b894' stroke='none'/%3E%3C/svg%3E">
<link rel="stylesheet" href="estilos.css">
</head>
<body>
<a class="saltar" href="#contenido">Saltar al contenido</a>
<header class="barra">
  <div class="contenedor barra-interior">
    <a class="marca" href="#inicio" aria-label="Inicio">
      {ICONO_MARCA}
      <span>Observatorio de Electricidad Limpia</span>
    </a>
    <p class="actualizado"><span class="punto" aria-hidden="true"></span>Actualizado el {_e(fecha_larga(momento))}</p>
  </div>
  <nav class="contenedor nav" aria-label="Secciones">
    <a href="#resumen">Resumen</a><a href="#comparacion">Comparación</a>
    <a href="#tendencia">Evolución</a><a href="#composicion">Matriz</a>
    <a href="#relacion">Emisiones</a><a href="#mapa">Mapa</a>
    <a href="#hallazgos">Hallazgos</a><a href="#calidad">Calidad de datos</a>
    <a href="#metodologia">Metodología</a>
  </nav>
</header>

<main id="contenido">
<section class="hero" id="inicio">
  <div class="contenedor">
    <p class="eyebrow">Informe para el Ministerio de Energía de Chile · Planificación energética</p>
    <h1>Chile ya genera el <em>{fmt(c['limpia_ultimo'], 0)} %</em> de su electricidad sin fósiles</h1>
    <p class="big-idea"><strong>Big Idea.</strong> {_e(h.big_idea)}</p>
    <div class="kpis" role="list">{_kpis(h)}</div>
  </div>
</section>

<div class="contenedor">
<section class="bloque" id="resumen" aria-labelledby="t-resumen">
  <p class="kicker">Para qué sirve esta página</p>
  <h2 id="t-resumen">Una decisión, dos preguntas</h2>
  <div class="grid-3">
    <article class="tarjeta"><h3>Audiencia</h3><p>Equipo de planificación del Ministerio de Energía de Chile.</p></article>
    <article class="tarjeta"><h3>Decisión</h3><p>A qué ritmo sostener o acelerar el retiro de centrales a carbón y gas.</p></article>
    <article class="tarjeta"><h3>Actualización</h3><p>Se regenera sola todos los días y en cada cambio del código, con los datos más recientes del Banco Mundial.</p></article>
  </div>
  <ol class="preguntas">
    <li><span>P1</span>¿Cuánto avanzó Chile en electricidad limpia desde {config.ANIO_INICIO}, frente a América Latina y la OCDE?</li>
    <li><span>P2</span>¿Los países que limpiaron más su electricidad redujeron más su CO₂ per cápita?</li>
  </ol>
</section>

{''.join(bloques)}

<section class="bloque" id="hallazgos" aria-labelledby="t-hallazgos">
  <p class="kicker">Conclusiones</p>
  <h2 id="t-hallazgos">Hallazgos</h2>
  <ol class="hallazgos">{hallazgos}</ol>
  <aside class="recomendacion" aria-label="Recomendación">
    <p class="kicker">Recomendación para el Ministerio</p>
    <p>{_e(h.recomendacion)}</p>
  </aside>
  <details class="datos">
    <summary>Ver los datos de Chile en una tabla</summary>
    {tabla_cl}
    <p class="nota"><a href="datos/chile_electricidad.csv" download>Descargar CSV</a></p>
  </details>
</section>

<section class="bloque" id="calidad" aria-labelledby="t-calidad">
  <p class="kicker">Perfil de calidad de los datos</p>
  <h2 id="t-calidad">Qué tan completos son los datos</h2>
  <p class="bajada">Cobertura, faltantes y atípicos entre países (sin agregados), desde {config.ANIO_INICIO}.
  Un salto atípico es un cambio interanual mayor a tres desviaciones estándar.</p>
  {_tabla_calidad(perfil)}
  <h3>Decisiones de limpieza</h3>
  <ul class="lista">
    <li><strong>Electricidad limpia = 100 − % fósil.</strong> Incluye hidro, solar, eólica, geotermia, biomasa y nuclear. Se usa este cálculo porque el indicador fósil llega hasta {int(perfil.loc[perfil['indicador'] == 'fosil', 'ultimo_anio'].iloc[0])}, mientras que el de renovables sin hidro se detuvo en 2021.</li>
    <li><strong>Otras limpias = limpia − hidro</strong>, acotado entre 0 y 100 para absorber redondeos de la fuente.</li>
    <li><strong>Porcentajes fuera de 0–100</strong> se tratan como error y se dejan como faltantes.</li>
    <li><strong>Agregados con cobertura mínima.</strong> Los promedios del Banco Mundial (América Latina, OCDE, mundo) se usan solo en los años en que informa al menos el {round(100 * config.UMBRAL_COBERTURA_AGREGADO)} % de sus países miembros. Sin esta regla, el promedio mundial muestra saltos que no son reales cuando dejan de informar decenas de países. Último año válido: {_e(', '.join(f'{config.AGREGADOS[k]} {v}' for k, v in sorted(c['ultimo_valido_agregados'].items(), key=lambda kv: kv[1])))}.</li>
    <li><strong>Agregados fuera del perfil y de la dispersión:</strong> el perfil de calidad y el gráfico de relación usan solo países, para no contar dos veces la misma información.</li>
    <li><strong>Cobertura desigual:</strong> {cob_2021} países informan electricidad en 2021, pero menos en los años siguientes (último año: {anio_cob}). Por eso la comparación usa el último año común a Chile y los agregados, y el mapa muestra solo años con al menos 10 países.</li>
    <li><strong>Saltos atípicos</strong> se conservan: corresponden a cambios reales en países pequeños (una central nueva cambia su matriz) y se señalan en la tabla.</li>
  </ul>
</section>

<section class="bloque" id="metodologia" aria-labelledby="t-metodologia">
  <p class="kicker">Metodología y fuentes</p>
  <h2 id="t-metodologia">Cómo se construye esta página</h2>
  <div class="grid-2">
    <div>
      <h3>Fuente</h3>
      <p>{_e(config.FUENTE)}, API de Indicadores v2. Licencia <a href="{_e(config.URL_LICENCIA)}">{_e(config.LICENCIA)}</a>: permite reutilizar y publicar citando la fuente.</p>
      <ul class="lista">
        {''.join(f"<li><code>{_e(cod)}</code> · {_e(config.NOMBRES_INDICADORES[k])}</li>" for k, cod in config.INDICADORES.items())}
      </ul>
      <p class="nota">Última actualización informada por la fuente: {_e(actualizado_fuente or 'no informada')}. Origen de los datos en esta ejecución: {_e(origen_txt)}.</p>
    </div>
    <div>
      <h3>Proceso automático</h3>
      <ol class="lista">
        <li><code>datos.py</code> descarga los indicadores con caché, reintentos y un respaldo si la API falla.</li>
        <li>Limpia y transforma los datos, y calcula el perfil de calidad.</li>
        <li><code>historia.py</code> calcula las cifras y los títulos desde los datos.</li>
        <li><code>figuras.py</code> genera los gráficos; <code>pagina.py</code> escribe esta página.</li>
        <li>GitHub Actions lo ejecuta todos los días y en cada cambio, y publica en GitHub Pages.</li>
      </ol>
      <p class="nota">Limitaciones: los datos tienen uno o dos años de rezago; la participación limpia es de generación eléctrica, no del consumo total de energía; la dispersión muestra asociación, no causalidad.</p>
    </div>
  </div>
</section>
</div>
</main>

<footer class="pie">
  <div class="contenedor pie-interior">
    <div>
      <p class="marca">{ICONO_MARCA} Observatorio de Electricidad Limpia</p>
      <p class="nota">Proyecto Integrador DPL1056 · Grupo 3 · Favio Jiménez y Consultor2026.</p>
      <p class="nota">Página generada automáticamente por <code>src/pipeline.py</code> el {_e(momento.strftime('%d-%m-%Y %H:%M'))} ({_e(momento.tzname() or 'UTC')}).</p>
    </div>
    <div class="pie-enlaces">
      <a href="{URL_CODIGO}">Código fuente ↗</a>
      <a href="datos/chile_electricidad.csv" download>Datos de Chile (CSV)</a>
      <a href="{_e(config.URL_LICENCIA)}">Licencia de los datos ↗</a>
    </div>
  </div>
</footer>
</body>
</html>
"""
    ruta = dir_salida / "index.html"
    ruta.write_text(html, encoding="utf-8")
    log.info("Página escrita: %s", ruta)
    return ruta


