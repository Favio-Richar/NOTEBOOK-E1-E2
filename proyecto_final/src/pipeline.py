"""Punto de entrada del proyecto: descarga, transforma, grafica y publica.

Uso (desde la carpeta ``proyecto_final``)::

    python src/pipeline.py --salida site

Pasos:
1. descarga los indicadores con caché y manejo de fallas (``datos.py``);
2. los limpia, los transforma y perfila su calidad (``datos.py``);
3. calcula cifras y títulos (``historia.py``) y genera las figuras (``figuras.py``);
4. escribe ``<salida>/index.html`` con la Big Idea, las figuras, los hallazgos,
   las fuentes y la fecha de la última actualización (``pagina.py``).
"""

from __future__ import annotations

import argparse
import logging
import sys
import time
from pathlib import Path

import pandas as pd

import config
import datos
from figuras import generar_figuras
from historia import construir_historia
from pagina import generar_pagina

log = logging.getLogger("pipeline")


def crear_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Genera el informe de electricidad limpia y su página web.",
    )
    parser.add_argument("--salida", type=Path, default=Path("site"),
                        help="carpeta donde se escribe la página (por defecto: site)")
    parser.add_argument("--desde", type=int, default=config.ANIO_INICIO,
                        help=f"primer año a descargar (por defecto: {config.ANIO_INICIO})")
    parser.add_argument("--cache", type=Path, default=config.DIR_CACHE,
                        help="carpeta de la caché de descargas")
    parser.add_argument("--max-edad-cache", type=float, default=config.MAX_EDAD_CACHE_H,
                        help="horas que una descarga en caché se considera vigente")
    parser.add_argument("--sin-descarga", action="store_true",
                        help="no llama a la API: usa la caché o el respaldo versionado")
    parser.add_argument("--actualizar-respaldo", action="store_true",
                        help="guarda los datos descargados como respaldo versionado")
    parser.add_argument("--nivel-log", default="INFO",
                        choices=["DEBUG", "INFO", "WARNING", "ERROR"],
                        help="detalle de los mensajes de registro")
    return parser


def ejecutar(args: argparse.Namespace) -> Path:
    inicio = time.perf_counter()

    log.info("1/4 Descarga de datos (desde %d)", args.desde)
    indicadores = [
        datos.obtener_indicador(clave, args.cache, args.max_edad_cache, args.sin_descarga, args.desde)
        for clave in config.INDICADORES
    ]
    paises = datos.obtener_paises(args.cache, args.sin_descarga)
    largo = pd.concat([i.datos for i in indicadores], ignore_index=True)
    largo = largo[largo["anio"] >= args.desde]
    origenes = {i.clave: i.origen for i in indicadores}
    actualizado = max((i.actualizado_fuente for i in indicadores), default="")
    if args.actualizar_respaldo:
        datos.guardar_respaldo(largo.dropna(subset=["valor"]), paises)

    log.info("2/4 Limpieza, transformación y perfil de calidad")
    panel = datos.agregar_metricas(datos.construir_panel(largo))
    panel, ultimo_valido = datos.validar_agregados(panel, paises)
    for agregado, anio in ultimo_valido.items():
        log.info("   Agregado %s válido hasta %d (cobertura ≥ %d %%)", agregado, anio,
                 round(100 * config.UMBRAL_COBERTURA_AGREGADO))
    perfil = datos.perfil_calidad(largo, paises, args.desde)
    cobertura = datos.cobertura_por_anio(panel, paises, "limpia")
    for fila in perfil.itertuples():
        log.info("   %s: %d países, %d–%d, %.1f %% faltantes, %d saltos atípicos",
                 fila.indicador, fila.paises_con_dato, fila.primer_anio, fila.ultimo_anio,
                 fila.faltantes_pct, fila.saltos_atipicos)

    log.info("3/4 Historia y figuras")
    historia = construir_historia(panel, paises)
    log.info("   Big Idea: %s", historia.big_idea)
    figuras = generar_figuras(panel, paises, historia, args.salida / "figuras")

    log.info("4/4 Página web")
    ruta = generar_pagina(args.salida, historia, figuras, panel, perfil, cobertura,
                          origenes, actualizado)
    log.info("Listo en %.1f s: %s", time.perf_counter() - inicio, ruta)
    return ruta


def main(argv: list[str] | None = None) -> int:
    args = crear_parser().parse_args(argv)
    logging.basicConfig(
        level=args.nivel_log,
        format="%(asctime)s %(levelname)-7s %(name)s: %(message)s",
        datefmt="%H:%M:%S",
    )
    try:
        ejecutar(args)
    except Exception:
        log.exception("El pipeline falló")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
