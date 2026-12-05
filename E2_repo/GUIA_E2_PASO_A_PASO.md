# Guía E2 · paso a paso para 2 integrantes (vence domingo 06-12, 23:59)
A = Favio (Favio-Richar) · B (Roberto) = compañero. Cada uno hace sus commits, PR y revisiones con SU propia cuenta de GitHub. Nadie hace commits en nombre del otro.

## 0. Preparación (A y B, ~30 min)
1. A (GitHub): Settings → General → renombrar el repo a `dpl1056-supermercados-rm`. Settings → Collaborators → agregar a B. B acepta la invitación (correo o github.com/notifications). Necesitan el usuario de GitHub de Roberto para invitarlo como colaborador y para completar el README.
2. A y B clonan el repo en una carpeta limpia: `cd ~/Documents` y `git clone https://github.com/Favio-Richar/dpl1056-supermercados-rm.git`. (No trabajen dentro de la carpeta NOTEBOOK-E1-E2: trae material de clase.)
3. Cuando B ya clonó, A protege main: Settings → Branches → Add classic branch protection rule → main → Require a pull request before merging (1 aprobación) y Do not allow bypassing. Desde aquí TODO entra por PR.
4. Los archivos listos están en `NOTEBOOK-E1-E2\E2_repo\dpl1056-supermercados-rm\`. Cópienlos al repo clonado solo cuando el paso lo indique (así cada commit es un cambio lógico).
5. Cada PR usa la plantilla: `## Qué cambia` · `## Por qué` · `## Cómo verificar` · `## Figura antes y después (si aplica)` · `Closes #n`. El otro integrante lo revisa (Files changed → comentario sustantivo, no "ok" → Approve) y el autor hace Merge (Create a merge commit).

## 1. Issues (cada uno crea y se asigna los suyos en Assignees; con criterio de aceptación)
- #1 (A) Estructura base: LICENSE, requirements.txt y .gitignore corregido. Criterio: `pip install -r requirements.txt` funciona y git status no muestra caché.
- #2 (A) Notebook, respaldos y figuras en el repo. Criterio: 4 PNG en figures/ y data/README.md con fuente, licencia y fecha.
- #3 (B) README con Big Idea, hallazgos e insignia de Colab. Criterio: 7 apartados en orden y las figuras se ven en GitHub.
- #4 (B) Extraer funciones reutilizables del notebook a src/. Criterio: el notebook importa de src/ y corre completo.
- #5 (A) Leer los respaldos desde data/ por URL raw. Criterio: el notebook corre desde la insignia de Colab sin subir archivos.

## 2. Pull requests y commits (mensaje en formato tipo: descripción, máximo 60 caracteres)
Los commits con (+cuerpo) llevan un segundo `-m` que explica POR QUÉ.
| PR | Autor | Rama | Cierra | Commits | Revisa |
|---|---|---|---|---|---|
| 1 | A | chore/estructura-base | #1 | 1 `chore: retira notebook del taller S2` (git rm del archivo del docente) · 2 `fix: corrige __pycache__ en .gitignore` (+cuerpo) · 3 `chore: agrega licencia MIT` · 4 `chore: fija versiones en requirements.txt` (+cuerpo) | B |
| 2 | A | feat/notebook-datos-figuras | #2 | 5 `feat: agrega notebook E1 sin salidas` · 6 `data: agrega respaldos WDI y OSM` · 7 `docs: documenta fuente y licencia de los datos` (+cuerpo) · 8 `feat: exporta las figuras B1-B5 a figures/` | B |
| 3 | B | docs/readme-big-idea | #3 | 1 `docs: agrega título, Big Idea y preguntas` · 2 `docs: agrega hallazgos con figuras` (+cuerpo) · 3 `docs: agrega insignia de Colab y pasos` · 4 `docs: agrega estructura, fuentes y licencia` · 5 `docs: agrega equipo y uso de IA` (+cuerpo) | A |
| 4 | B | refactor/funciones-src | #4 | 6 `feat: crea src/e1_utils.py con funciones` (es, proyectar_km, hhi, normalizar_cadena) · 7 `refactor: el notebook importa desde src/` (+cuerpo) · 8 `docs: describe src/ en el README` (línea del conflicto, ver sección 3) | A |
| 5 | A | fix/respaldo-url-raw | #5 | 9 `fix: lee respaldos desde URL raw de data/` (+cuerpo) · 10 `docs: aclara la lectura de respaldos en el README` (línea del conflicto, ver sección 3) | B |
Orden sugerido: PR 1 y PR 2 (A, revisa B); luego en paralelo PR 3 y PR 4 (B, revisa A) y PR 5 (A, revisa B). Con esto cada uno supera los 8 commits. Repartan el trabajo en al menos 4 días distintos entre el 24-11 y el 06-12 (sábado 05 y domingo 06 ya cuentan; si no alcanza, el criterio de días quedará en "Bueno").

## 3. Conflicto obligatorio (PR 4 y PR 5)
Ambos editan la MISMA línea del README: "Si las APIs no responden, usar los respaldos de data/." (B le agrega la mención de src/; A explica la URL raw). Fusionen primero uno de los dos; el segundo mostrará "This branch has conflicts". Resolución (guía S5): `git switch SU-RAMA` → `git merge main` → abrir README.md en VS Code (Current / Incoming / Both) → borrar las marcas de conflicto (líneas con siete signos menor, siete iguales o siete mayor) → `git add README.md` → `git commit --no-edit` → `git push`. Luego comenten en el PR: **archivo** (README.md), **causa** (dos ediciones paralelas de la misma línea), **criterio** (se conservaron ambas informaciones porque son complementarias).

## 4. Cierre (A, antes de las 23:59 del domingo)
1. `git switch main` · `git pull` · verifica que el notebook corre desde la insignia de Colab y que las figuras se ven en el README.
2. Completa en el README los marcadores (nombre del compañero, usuario y números de PR) mediante un último PR aprobado por B.
3. `git tag -a v1.0.0 -m "Versión estable para la contraparte"` · `git push origin v1.0.0`.
4. GitHub → Releases → Draft a new release → tag v1.0.0 → notas: cambios respecto de la E1 con enlaces a los 5 PR y limitaciones (cobertura temporal del WDI; sesgo de mapeo voluntario de OSM) → Publish release.
5. Blackboard → Entrega 2: URL del repo (https://github.com/Favio-Richar/dpl1056-supermercados-rm) y URL del Release (la del repo más /releases/tag/v1.0.0). El repo debe seguir público.

## Checklist final
- [ ] .gitignore sin caché ni secretos
- [ ] B es colaborador y main exige 1 aprobación
- [ ] cada uno tiene 8 o más commits en Conventional Commits (2 o más con cuerpo)
- [ ] cada uno tiene un PR propio aprobado por el otro con Closes #n
- [ ] cada uno revisó un PR ajeno con comentario sustantivo
- [ ] un PR documenta el conflicto
- [ ] la insignia abre el notebook y corre
- [ ] las figuras del README se ven
- [ ] v1.0.0 y Release apuntan al último commit de main
