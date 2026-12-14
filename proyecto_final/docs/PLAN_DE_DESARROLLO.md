# Plan de desarrollo · Proyecto Integrador

**Curso:** DPL1056 · Proyecto Integrador «Del dato abierto a la historia publicada»
**Equipo:** Favio Jiménez (`Favio-Richar`) · `Consultor2026`
**Entrega:** lunes 14-12-2026, 23:59 h (Blackboard) · **Defensa:** martes 15-12-2026
**Fuente del enunciado:** `CV_Favio_Jimenez_2026.docxprofesional.docx` (raíz del repositorio; es el enunciado descargado desde Blackboard, con nombre equivocado)

---

## 1. Decisiones acordadas

| # | Decisión |
|---|---|
| 1 | Se usa el **mismo repositorio** `NOTEBOOK-E1-E2`. |
| 2 | Todo el proyecto nuevo vive en la carpeta **`proyecto_final/`**, con su propio `README.md`. |
| 3 | **No se mueve ni se modifica ningún archivo ni README de la E1/E2.** |
| 4 | Única excepción en la raíz: `.github/workflows/pipeline.yml` (archivo nuevo; GitHub solo lee workflows desde esa ruta). |
| 5 | Tema: **energía limpia**, datos del **Banco Mundial** (API de Indicadores v2, licencia CC BY 4.0). |
| 6 | Equipo de **2 integrantes**. |
| 7 | La versión final se publica con la etiqueta anotada **`v2.0.0`** y un Release con notas. |
| 8 | Se trabaja paso a paso: cada paso se explica, se aprueba y se registra en la sección 10 antes de pasar al siguiente. |

## 2. Propuesta de tema (texto para el issue «Propuesta de tema», anexo A)

- **Organización y audiencia:** Ministerio de Energía de Chile, equipo de planificación.
- **Decisión que apoya la página:** a qué ritmo sostener o acelerar el retiro de centrales a carbón y gas.
- **Pregunta 1:** ¿Cuánto avanzó Chile en electricidad limpia desde 2000, frente a América Latina y la OCDE?
- **Pregunta 2:** ¿Los países que limpiaron más su electricidad redujeron más su CO₂ per cápita?
- **Big Idea (tentativa):** Chile ya genera X % de su electricidad sin fósiles, más que la OCDE; mantener el ritmo de retiro del carbón es lo que asegura que las emisiones sigan bajando. *(X se calcula desde los datos.)*
- **Dimensión de comparación:** tiempo (2000–último año) y territorio (Chile, países de América Latina, OCDE, mundo).
- **Riesgos conocidos:** el indicador de solar y eólica llega solo hasta 2021; los agregados regionales llegan hasta 2023; menos países informan después de 2021.

## 3. Datos

| Indicador (Banco Mundial) | Código | Años | Chile, último dato |
|---|---|---|---|
| Electricidad de petróleo, gas y carbón (% del total) | `EG.ELC.FOSL.ZS` | 1990–2025 | 31,8 % (2025) |
| Electricidad hidroeléctrica (% del total) | `EG.ELC.HYRO.ZS` | 1990–2025 | 22,7 % (2025) |
| Electricidad renovable sin hidro (% del total) | `EG.ELC.RNWX.ZS` | 1990–2021 | 26,1 % (2021) |
| Emisiones de CO₂ per cápita (t CO₂e) | `EN.GHG.CO2.PC.CE.AR5` | 1990–2024 | 3,9 t (2024) |

- **Electricidad limpia** = 100 − % fósil (incluye hidro, solar, eólica, geotermia, biomasa y nuclear).
- **Licencia:** CC BY 4.0. Permite reutilizar y publicar, también con fines comerciales, citando la fuente.
- **Hallazgo preliminar:** Chile pasó de 64 % de electricidad fósil (2013) a 32 % (2025).

## 4. Gráficos (la rúbrica pide 4; se hacen 5)

| # | Tipo | Contenido | Formato |
|---|---|---|---|
| 1 | Comparación (barras) | % de electricidad limpia en los países de América Latina; Chile destacado; líneas de la OCDE y de la mediana regional; **título calculado** | PNG |
| 2 | Tendencia (líneas) | Electricidad limpia de Chile, América Latina, OCDE y mundo, 2000–último año; **título calculado** | PNG |
| 3 | Composición (áreas) | Matriz eléctrica de Chile: fósil, hidro y otras limpias; **título calculado** | PNG |
| 4 | Relación (dispersión) | Cambio en electricidad limpia frente a cambio en CO₂ per cápita por país; **título calculado** | PNG |
| 5 | Territorial e interactivo (plotly) | Mapa de América Latina con deslizador por año | HTML |

*Ajuste durante el desarrollo:* el gráfico interactivo y el territorial se unieron en un mapa con deslizador (aporta algo que una imagen fija no puede), y se agregó el gráfico de composición, que explica de dónde viene el avance.

Cada gráfico lleva título declarativo, foco con color, paleta apta para daltonismo, texto alternativo y fuente. Los 4 títulos de los PNG se calculan desde los datos.

**Regla de calidad agregada:** los promedios del Banco Mundial (América Latina, OCDE, mundo) se usan solo en los años en que informa al menos el 90 % de sus países. Sin esta regla, el promedio mundial salta de 39 % a 51 % en 2023 sin un cambio real.

## 5. Estructura de `proyecto_final/` (anexo B, adaptado a la carpeta)

```
NOTEBOOK-E1-E2/
├── .github/workflows/pipeline.yml   # nuevo, en la raíz (requisito de GitHub)
├── (E1 y E2 sin cambios)
└── proyecto_final/
    ├── docs/PLAN_DE_DESARROLLO.md   # este documento
    ├── src/
    │   ├── pipeline.py              # python src/pipeline.py --salida site
    │   ├── datos.py                 # descarga con caché y manejo de fallas, limpieza
    │   ├── figuras.py               # los 5 gráficos
    │   ├── historia.py              # cifras y títulos calculados
│   ├── config.py                # indicadores, países y paleta
│   └── pagina.py                # genera site/index.html
    ├── tests/                       # 11 pruebas con pytest
    ├── notebooks/exploracion.ipynb  # sin salidas
    ├── data/                        # caché ignorada por git
    ├── .gitignore                   # data/cache/, site/, .env
    ├── requirements.txt             # versiones fijadas + pytest + ruff
    └── README.md                    # los 7 apartados de la rúbrica
```

Ejecución: `cd proyecto_final` → `python src/pipeline.py --salida site`.

## 6. Diseño profesional (skills)

| Skill | Uso |
|---|---|
| Diseño propio | Informe editorial (decisión tomada por Claude a pedido de Favio, para avanzar sin pausas). |
| **`emil-design-eng`** | Pulido de detalles, espaciados y transiciones. |
| **`21st-ui-review`** | Revisión final: accesibilidad, celular y calidad visual (lista de verificación aplicada a mano; la CLI de 21st no está instalada). |
| **`dataviz`** | Solo colores y accesibilidad de los gráficos (paleta apta para daltonismo). |

Restricción técnica: la página la genera Python en GitHub Actions, por lo que es **HTML y CSS estático**, sin frameworks.

## 7. Reparto de trabajo (aporte mínimo: 6 commits, 2 PR con issue, 2 revisiones por integrante)

| PR | Responsable | Contenido | Revisa |
|---|---|---|---|
| A | Favio | `datos.py` (descarga, caché, reintentos, limpieza) + pruebas + ruff + workflow de pruebas | Consultor2026 |
| B | Consultor2026 | `figuras.py` (los 5 gráficos) | Favio |
| C | Favio | `pipeline.py` + `pagina.py` (genera la web) + publicación en GitHub Pages | Consultor2026 |
| D | Consultor2026 | `README.md` con los 7 apartados + notebook de exploración | Favio |

## 8. Tareas por persona

**Claude**
- Escribe el código, las pruebas, el workflow, la página y el README.
- Prueba todo en el computador antes de cada PR.
- Prepara los archivos y los mensajes de commit del compañero.
- Crea la etiqueta `v2.0.0` y el Release al final.

**Favio (manual en GitHub)**
1. Crear el issue «Propuesta de tema» y 4 issues (uno por PR), asignados al responsable.
2. Settings → Pages → Source: **GitHub Actions**.
3. Settings → Branches → proteger `main` (PR con 1 aprobación).
4. Hacer los commits de los PR A y C y abrirlos.
5. Revisar los PR B y D con comentarios concretos.
6. Fusionar los PR y subir las 3 URL a Blackboard.

**Consultor2026**
1. Hacer los commits de los PR B y D.
2. Revisar los PR A y C con comentarios concretos.

**Ambos (para la defensa)**
- Historia de 3 minutos, demostración en vivo y preguntas individuales: cada uno debe poder explicar cualquier parte del código.

## 9. Lista de verificación de la rúbrica

| Criterio | Peso | Cómo se cumple |
|---|---|---|
| A1 · Pregunta, datos y calidad | 10 % | Propuesta con audiencia y decisión; licencia citada; perfil de calidad en la página |
| A2 · Figuras explicativas | 12 % | 5 figuras con título declarativo, foco, paleta accesible, texto alternativo y fuente |
| A3 · Historia | 8 % | Big Idea, 2+ títulos calculados, hallazgos y recomendación |
| B1 · Estructura y reproducibilidad | 10 % | Estructura completa, dependencias fijadas, caché y `site/` ignorados, Codespaces |
| B2 · Flujo colaborativo | 15 % | `main` protegida, issues por tarea, aporte mínimo, etiqueta y Release |
| C1 · Pipeline modular | 12 % | argparse, logging, módulos, caché, manejo de fallas, fecha de actualización |
| C2 · Calidad | 8 % | 3+ pruebas pytest y `ruff check .` sin errores, en cada PR |
| C3 · Automatización y publicación | 15 % | Workflow en `main` y diario por calendario (09:00); GitHub Pages |
| D1 · README técnico | 10 % | 7 apartados, enlace a la página, insignia, reproducción y contribuciones |

**Entrega en Blackboard (3 URL):**
1. Repositorio: `https://github.com/grupo3-dpl1056/NOTEBOOK-E1-E2`
2. Página: `https://grupo3-dpl1056.github.io/NOTEBOOK-E1-E2/`
3. Release: `https://github.com/grupo3-dpl1056/NOTEBOOK-E1-E2/releases/tag/v2.0.0`

## 10. Registro de avance

| Fecha y hora | Paso | Estado |
|---|---|---|
| 14-12-2026 15:24 | Carpeta `proyecto_final/` creada | ✅ Hecho |
| 14-12-2026 15:31 | Plan de desarrollo documentado (este archivo) | ✅ Hecho |
| 14-12-2026 15:35 | Diseño: informe editorial propio (Favio pidió avanzar sin pausas) | ✅ Hecho |
| 14-12-2026 15:38 | `config.py`, `datos.py`, `historia.py`, `figuras.py`, `pagina.py`, `pipeline.py` | ✅ Hecho |
| 14-12-2026 15:39 | Primera ejecución completa del pipeline (19 s) y respaldo versionado | ✅ Hecho |
| 14-12-2026 15:41 | Hallazgo de calidad: promedios con cobertura incompleta → regla del 90 % | ✅ Hecho |
| 14-12-2026 15:42 | 11 pruebas con pytest y `ruff check .` sin errores | ✅ Hecho |
| 14-12-2026 15:45 | Mapa interactivo corregido (abre en el último año) | ✅ Hecho |
| 14-12-2026 15:46 | Revisión de diseño: contraste, ARIA, tamaño de imágenes, zonas táctiles | ✅ Hecho |
| 14-12-2026 15:47 | Prueba sin internet: el pipeline usa el respaldo | ✅ Hecho |
| 14-12-2026 15:47 | Workflow de GitHub Actions (pruebas en PR; publicación en `main` y diaria) | ✅ Hecho |
| 14-12-2026 15:47 | Simulación de CI de los PR A, B y C: todos pasan | ✅ Hecho |
| 14-12-2026 15:48 | Notebook de exploración (sin salidas) y README con los 7 apartados | ✅ Hecho |
| 14-12-2026 | Issues #7 (propuesta), #8, #9, #10 y #11; GitHub Pages activado; `main` protegida (1 aprobación) | ✅ Hecho |
| 14-12-2026 | PR #12 (A, Favio) abierto con 6 commits | ✅ Hecho |
| 14-12-2026 | GitHub Actions bloqueado en la cuenta personal por una verificación de tarjeta fallida (sin deuda; cuenta en plan Free). Ticket enviado a soporte | ⚠️ Incidente |
| 14-12-2026 | Se crea la organización gratuita `grupo3-dpl1056`; Actions probado en un repositorio temporal (éxito) | ✅ Hecho |
| 14-12-2026 | Repositorio transferido a `grupo3-dpl1056`: se conservan issues, PR, Release, etiqueta, ramas, protección de `main`, Pages y permisos | ✅ Hecho |
| 14-12-2026 | Pruebas del PR #12 en GitHub Actions: ruff y pytest en verde | ✅ Hecho |
| 14-12-2026 | Direcciones actualizadas a `github.com/grupo3-dpl1056/NOTEBOOK-E1-E2` y `grupo3-dpl1056.github.io` | ✅ Hecho |
| — | PR #12 aprobado por Consultor2026 y fusionado; PR B, C y D con revisiones cruzadas | ⏳ Favio y Consultor2026 |
| — | Etiqueta `v2.0.0` + Release | ⏳ Pendiente |
| — | Subir las 3 URL a Blackboard | ⏳ Favio |
