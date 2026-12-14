# Electricidad limpia en Chile · Observatorio para el Ministerio de Energía

**Big Idea.** Chile ya genera cerca del 68 % de su electricidad sin fósiles, más que la OCDE, y desde 2019 su CO₂ per cápita baja: sostener el retiro del carbón y el gas es lo que asegura que las emisiones sigan cayendo.

**Página publicada:** https://grupo3-dpl1056.github.io/NOTEBOOK-E1-E2/

> Las cifras de la página se recalculan en cada ejecución. Las de este README corresponden a los datos de diciembre de 2026.

Proyecto Integrador · DPL1056 · Grupo 3. Esta carpeta contiene todo el proyecto; las entregas E1 y E2 siguen sin cambios en el resto del repositorio.

## Estado

[![pipeline](https://github.com/grupo3-dpl1056/NOTEBOOK-E1-E2/actions/workflows/pipeline.yml/badge.svg)](https://github.com/grupo3-dpl1056/NOTEBOOK-E1-E2/actions/workflows/pipeline.yml)

El workflow [`pipeline.yml`](../.github/workflows/pipeline.yml) ejecuta `ruff` y `pytest` en cada pull request y, en cada cambio a `main`, todos los días a las 09:00 (hora de Chile) y a pedido, regenera la página y la publica en GitHub Pages.

## Audiencia y decisión

| | |
|---|---|
| **Organización** | Ministerio de Energía de Chile |
| **Audiencia** | Equipo de planificación energética |
| **Decisión** | A qué ritmo sostener o acelerar el retiro de centrales a carbón y gas |
| **Pregunta 1** | ¿Cuánto avanzó Chile en electricidad limpia desde 2000, frente a América Latina y la OCDE? |
| **Pregunta 2** | ¿Los países que limpiaron más su electricidad redujeron más su CO₂ per cápita? |

**Hallazgos principales:** la electricidad fósil de Chile bajó de 64 % (2013) a 32 % (2025); Chile supera a la OCDE desde 2018; el avance viene de solar, eólica y otras limpias, que desde 2021 generan más que la hidro. Entre países, limpiar la electricidad y bajar el CO₂ se asocian débilmente (r ≈ −0,24), porque la electricidad es solo una parte de las emisiones.

**Recomendación:** mantener el calendario de cierre del carbón y priorizar almacenamiento y transmisión para solar y eólica, para que una sequía no se cubra con más fósiles; acompañarlo de medidas en transporte e industria.

## Cómo reproducir

Requisitos: Python 3.12 y conexión a internet (sin internet, el pipeline usa la caché o el respaldo de `data/respaldo/`).

### En GitHub Codespaces

1. En el repositorio: **Code → Codespaces → Create codespace on main**.
2. En la terminal del Codespace:
   ```bash
   cd proyecto_final
   pip install -r requirements.txt
   python src/pipeline.py --salida site
   pytest
   ruff check .
   ```
3. Para ver la página: `python -m http.server 8000 --directory site` y abrir el puerto 8000 que ofrece Codespaces.

### En local (Windows, PowerShell)

```powershell
git clone https://github.com/grupo3-dpl1056/NOTEBOOK-E1-E2.git
cd NOTEBOOK-E1-E2\proyecto_final
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe src\pipeline.py --salida site
.\.venv\Scripts\python.exe -m pytest
.\.venv\Scripts\ruff.exe check .
```

En macOS o Linux: `python3.12 -m venv .venv`, `source .venv/bin/activate` y los mismos comandos.

Abrir `site/index.html` en el navegador. Para que el mapa interactivo cargue, conviene servir la carpeta: `python -m http.server 8000 --directory site`.

### Opciones del pipeline

| Opción | Uso |
|---|---|
| `--salida site` | Carpeta donde se escribe la página |
| `--desde 2000` | Primer año a descargar |
| `--max-edad-cache 24` | Horas que una descarga en caché se considera vigente |
| `--sin-descarga` | No llama a la API: usa la caché o el respaldo versionado |
| `--actualizar-respaldo` | Guarda la descarga como nuevo respaldo en `data/respaldo/` |
| `--nivel-log DEBUG` | Más detalle en los mensajes de registro |

## Estructura

```
proyecto_final/
├── src/
│   ├── pipeline.py        # punto de entrada: argparse, logging y los 4 pasos
│   ├── config.py          # indicadores, países, rutas y paleta
│   ├── datos.py           # descarga con caché, reintentos y respaldo; limpieza; perfil de calidad
│   ├── historia.py        # cifras, títulos calculados, Big Idea, hallazgos y recomendación
│   ├── figuras.py         # las 5 figuras (4 PNG con matplotlib y un mapa interactivo plotly)
│   ├── pagina.py          # escribe site/index.html
│   └── plantillas/estilos.css
├── tests/                 # 11 pruebas con pytest (transformación, fallas y textos)
├── notebooks/             # exploracion.ipynb, guardado sin salidas
├── data/
│   ├── cache/             # descargas de la API (ignorada por git)
│   └── respaldo/          # copia versionada para cuando la API no responde
├── docs/                  # plan de desarrollo del equipo
├── site/                  # página generada (ignorada por git; la publica Actions)
├── pyproject.toml         # configuración de pytest y ruff
├── requirements.txt       # versiones fijadas
├── LICENSE                # MIT (código)
└── .gitignore             # data/cache/, site/, .env
```

El workflow vive en la raíz del repositorio (`.github/workflows/pipeline.yml`) porque GitHub solo lee workflows desde esa ruta.

## Datos

| | |
|---|---|
| **Fuente** | Banco Mundial, World Development Indicators, [API de Indicadores v2](https://datahelpdesk.worldbank.org/knowledgebase/articles/889392) |
| **Licencia** | [CC BY 4.0](https://datacatalog.worldbank.org/public-licenses#cc-by): permite reutilizar y publicar, también con fines comerciales, citando la fuente |
| **Indicadores** | `EG.ELC.FOSL.ZS` electricidad de petróleo, gas y carbón (% del total) · `EG.ELC.HYRO.ZS` electricidad hidroeléctrica (% del total) · `EN.GHG.CO2.PC.CE.AR5` CO₂ per cápita (t CO₂e) |
| **Frecuencia** | Anual; el Banco Mundial actualiza varias veces al año. El pipeline consulta todos los días |
| **Tamaño** | Menos de 5 MB por ejecución; el pipeline completo tarda menos de 1 minuto |
| **Credenciales** | No se requieren; no hay secretos en el repositorio |

**Decisiones de limpieza:** electricidad limpia = 100 − % fósil (incluye hidro, solar, eólica, geotermia, biomasa y nuclear); otras limpias = limpia − hidro, acotado a 0–100; porcentajes fuera de 0–100 se tratan como faltantes; los promedios regionales se usan solo en años en que informa al menos el 90 % de sus miembros.

**Limitaciones conocidas:**
- Rezago de uno o dos años: el último dato de electricidad es de 2025 para Chile y de 2023 para la OCDE.
- Después de 2021 informan menos países (de 211 a ~150). Sin la regla de cobertura, el promedio mundial salta de 39 % a 51 % en 2023 sin que haya un cambio real.
- El indicador de renovables sin hidro se detuvo en 2021; por eso se calcula como diferencia.
- La participación limpia mide generación eléctrica, no el consumo total de energía.
- La dispersión muestra asociación, no causalidad.

## Equipo, contribuciones y uso de IA

| Integrante | GitHub | Rol | Pull requests principales |
|---|---|---|---|
| Favio Jiménez | [@Favio-Richar](https://github.com/Favio-Richar) | Datos, pruebas, pipeline, página y automatización | [PR de Favio](https://github.com/grupo3-dpl1056/NOTEBOOK-E1-E2/pulls?q=is%3Apr+author%3AFavio-Richar) |
| Consultor2026 | [@Consultor2026](https://github.com/Consultor2026) | Figuras, historia, documentación y exploración | [PR de Consultor2026](https://github.com/grupo3-dpl1056/NOTEBOOK-E1-E2/pulls?q=is%3Apr+author%3AConsultor2026) |

Cada pull request fue revisado y aprobado por el otro integrante. `main` está protegida: todo cambio entra por pull request con una aprobación.

**Uso de IA generativa.** Se usó Claude (Anthropic), mediante Claude Code, como asistente para:
- planificar el trabajo y repartirlo en issues y pull requests;
- proponer y revisar el código de `src/`, las pruebas y el workflow;
- detectar el problema de cobertura de los promedios regionales y proponer la regla del 90 %;
- revisar el diseño de las figuras y de la página (paleta apta para daltonismo, accesibilidad).

El equipo decidió la pregunta, la audiencia y la recomendación, revisó cada cambio antes de integrarlo y puede explicar cualquier parte del código. Los datos y las cifras provienen solo del Banco Mundial; ningún número fue generado por la IA.

**Código de terceros:** matplotlib, pandas, numpy, plotly y requests, bajo sus licencias (BSD, MIT, Apache 2.0). La paleta de colores sigue la paleta categórica validada para daltonismo de la skill `dataviz`.
