# Salud de Chile y supermercados de la Región Metropolitana

**Big Idea P1.** Para el Gobierno Regional, que Chile obtenga más años de vida de los que predice su gasto en salud implica proteger la atención primaria que explica ese rendimiento, porque perder esa eficiencia costaría años de vida que el mayor ingreso no compensa.

**Big Idea P2.** Para el Gobierno Regional, que cuatro grupos empresariales concentren la mayor parte de los supermercados implica vigilar la competencia local y apoyar alternativas de abastecimiento de barrio donde la oferta esté más espaciada, porque el acceso a alimentos a precios competitivos depende de la cercanía y de la competencia.

Análisis para el Gobierno Regional Metropolitano · DPL1056 · GRUPO 3

## 1. Título y Big Idea

Este repositorio responde dos preguntas con datos abiertos. La primera mira a Chile frente al mundo (Banco Mundial). La segunda mira cómo se distribuyen los supermercados dentro de la Región Metropolitana (OpenStreetMap). Las dos Big Ideas de arriba resumen lo que la contraparte debería hacer con los resultados.

## 2. Preguntas

| | Pregunta | Fuente |
|---|---|---|
| **P1** | ¿Logra Chile más años de vida que las economías con un ingreso y un gasto en salud similares, y se mantuvo esa ventaja frente a América Latina entre 2000 y hoy? | Banco Mundial · WDI |
| **P2** | ¿Está la oferta de supermercados de la Región Metropolitana concentrada en pocos grupos empresariales y en pocas zonas de la ciudad? | OpenStreetMap · `shop=supermarket` |

## 3. Hallazgos

### Hallazgo 1 · Con su gasto en salud, Chile vive 3,1 años más de lo que predice la tendencia mundial

![Gráfico B2: Chile queda 3,1 años sobre la tendencia mundial de esperanza de vida según el gasto en salud, por encima del 77 % de las economías](figures/b2_relacion.png)

### Hallazgo 2 · La ventaja de Chile sobre la mediana latinoamericana se amplió: de 5,0 años en 2000 a 6,0 en 2024

![Gráfico B3, 2000–2024: la brecha de esperanza de vida entre Chile y la mediana de América Latina sube de 5,0 a 6,0 años](figures/b3_evolucion.png)

### Hallazgo 3 · Cuatro grupos controlan el 66 % de los supermercados de la RM (HHI 1.299, moderadamente concentrado) y el vecino más cercano está a 323 m en el centro y a 437 m en la periferia

![Mapa de densidad y gráfico de barras B5: Walmart, SMU, Cencosud y Falabella suman el 66 % de los 606 supermercados de la RM, con un HHI de 1.299](figures/b5_geoespacial.png)

Los otros dos gráficos están en el notebook y en `figures/`:
- **B1** (`figures/b1_distribucion.png`): Chile (81,2 años) queda en la mitad inferior de las economías de ingreso alto: supera solo al 44 % (2023).
- **B4** (`figures/b4_interactiva.html`, interactivo): Entre 2000 y 2024, Chile avanza con el ingreso y termina en el puesto 2 de 37 economías latinoamericanas en esperanza de vida.

## 4. Cómo reproducir

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/Favio-Richar/NOTEBOOK-E1-E2/blob/refactor/funciones-src/E2_repo/dpl1056-supermercados-rm/notebooks/e1_analisis.ipynb)

Las dependencias analíticas están fijadas en `requirements.txt`: `matplotlib==3.11.2`, `numpy==2.4.1`, `pandas==3.0.0`, `plotly==7.2.0`, `requests==2.32.5`, `scipy==1.18.1` y `seaborn==0.13.2`.

### Ejecución local en Windows con VS Code

Se requiere Git, Python 3.12 y las extensiones Python y Jupyter de VS Code.

1. Clone la rama del trabajo y entre a la carpeta del proyecto:
   ```powershell
   git clone --branch refactor/funciones-src https://github.com/Favio-Richar/NOTEBOOK-E1-E2.git
   cd NOTEBOOK-E1-E2\E2_repo\dpl1056-supermercados-rm
   ```
2. Cree un entorno virtual e instale las dependencias declaradas:
   ```powershell
   py -3.12 -m venv .venv
   .\.venv\Scripts\python.exe -m pip install -r requirements.txt
   ```
3. Abra `notebooks/e1_analisis.ipynb` en VS Code y seleccione el intérprete de `.venv` como kernel. Si VS Code solicita soporte de kernel, instale `ipykernel` en ese entorno:
   ```powershell
   .\.venv\Scripts\python.exe -m pip install ipykernel
   ```
4. Ejecute las celdas en orden con **Run All**. Se requiere conexión a internet para consultar las APIs; el notebook guarda la caché en `datos/` y exporta los gráficos en `figures/`.

Si las APIs no responden, usar los respaldos de `data/`. Las funciones reutilizables del análisis están en `src/e1_utils.py`.

## 5. Estructura

| Carpeta o archivo | Contenido |
|---|---|
| `notebooks/` | `e1_analisis.ipynb`: el notebook del análisis (sin salidas), con carga de datos, limpieza, los cinco gráficos B1–B5 y los hallazgos. |
| `figures/` | Los gráficos exportados por el notebook: `b1_distribucion.png`, `b2_relacion.png`, `b3_evolucion.png`, `b5_geoespacial.png` y `b4_interactiva.html`. |
| `data/` | Respaldos CSV de las dos APIs (`wdi_global_respaldo.csv` y `osm_rm_respaldo.csv`), con un `README.md` que indica la fuente, la licencia y la fecha de descarga. |
| `src/` | `e1_utils.py`: funciones reutilizables para formato numérico, normalización, proyección, HHI y distancias. |
| `requirements.txt` | Versiones exactas de las bibliotecas usadas. |
| `LICENSE` | Licencia MIT del código. |
| `.gitignore` | Excluye la caché de las APIs, el entorno virtual, archivos de Jupyter y secretos. |

## 6. Fuentes y licencias

- **Banco Mundial, World Development Indicators** (API v2): licencia [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
- **© colaboradores de OpenStreetMap**, vía API de Overpass: licencia [ODbL](https://opendatacommons.org/licenses/odbl/).
- **Código**: licencia MIT (ver `LICENSE`).

## 7. Equipo, contribuciones y uso de IA

| Integrante | Usuario GitHub | Rol | Pull requests principales |
|---|---|---|---|
| Favio Jiménez | Favio-Richar | Estructura del repositorio, notebook, datos y figuras | [#2](https://github.com/Favio-Richar/NOTEBOOK-E1-E2/pull/2), [#4](https://github.com/Favio-Richar/NOTEBOOK-E1-E2/pull/4) |
| Roberto Muñoz Velazco | Consultor2026 | README, refactorización a `src/` y revisión | Pendiente de crear |

**Uso de IA.** Se usó Claude (Anthropic) para estructurar el notebook, redactar textos y revisar código; el equipo revisó esos aportes. GitHub Copilot en VS Code apoyó la extracción de funciones a `src/e1_utils.py`, el cambio de imports, la configuración para localizar el módulo localmente y en Colab, y la documentación de ejecución. Como revisión humana, el integrante examinó y aprobó el diff del módulo antes del primer commit y confirmó la identidad de Git. Con Copilot se compararon las funciones extraídas con las del notebook, se comprobó el JSON y la sintaxis de sus 18 celdas de código y se verificó la detección local de `src/`. No se ejecutó el notebook completo ni se revalidaron las cifras: esa prueba queda pendiente, pues no se instalaron las dependencias.
