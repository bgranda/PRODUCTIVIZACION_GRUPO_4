# Manual de Git y GitHub — Grupo 4

**Proyecto:** Madrid Airbnb Price Helper (API Flask + LightGBM)
**Repositorio:** https://github.com/bgranda/PRODUCTIVIZACION_GRUPO_4

Este documento explica en detalle cómo hemos trabajado en equipo con Git y GitHub: la configuración inicial, las **ramas**, los **commits**, los **pull requests**, la integración continua (CI) con GitHub Actions y el despliegue automático en Render. Al final hay una guía para resolver problemas habituales y un registro del historial real del repositorio.

> *English summary: How Git and GitHub were used: one branch per task, small commits with clear messages, pull requests into `main` reviewed by a teammate and gated by GitHub Actions CI, and automatic deployment to Render on every merge.*

---

## Índice

1. [Conceptos básicos](#1-conceptos-básicos)
2. [Configuración inicial (una vez por persona)](#2-configuración-inicial-una-vez-por-persona)
3. [Nuestro flujo de trabajo](#3-nuestro-flujo-de-trabajo)
4. [Ramas](#4-ramas)
5. [Commits](#5-commits)
6. [Pull requests](#6-pull-requests)
7. [CI con GitHub Actions](#7-ci-con-github-actions)
8. [Del merge al despliegue en Render](#8-del-merge-al-despliegue-en-render)
9. [Ejemplo completo paso a paso](#9-ejemplo-completo-paso-a-paso)
10. [Resolver problemas habituales](#10-resolver-problemas-habituales)
11. [Qué no se sube al repositorio](#11-qué-no-se-sube-al-repositorio)
12. [Chuleta de comandos](#12-chuleta-de-comandos)
13. [Historial real del proyecto](#13-historial-real-del-proyecto)

---

## 1. Conceptos básicos

| Concepto | Qué es | En nuestro proyecto |
|---|---|---|
| **Repositorio** | Carpeta del proyecto con todo su historial de cambios | `PRODUCTIVIZACION_GRUPO_4` en GitHub |
| **Clon** | Copia local del repositorio en el ordenador de cada uno | `git clone ...` |
| **Commit** | Una "foto" de los cambios con un mensaje que explica qué se hizo | p. ej. `feat(api): añadir ruta /neighbourhoods/<nombre>` |
| **Rama (branch)** | Línea de trabajo independiente; permite trabajar sin romper `main` | p. ej. `feature/predict-endpoint` |
| **`main`** | Rama principal. Siempre funciona y es la que se despliega | Render despliega desde `main` |
| **Push / Pull** | Subir commits a GitHub / traer los cambios de los demás | `git push`, `git pull` |
| **Pull request (PR)** | Petición para fusionar una rama en `main`, con revisión y tests | Todo cambio entra en `main` por PR |
| **Merge** | Unir los cambios de una rama en otra | Se hace desde el PR en GitHub |

## 2. Configuración inicial (una vez por persona)

**1. Instalar Git** desde https://git-scm.com y comprobarlo:

```bash
git --version
```

**2. Decirle a Git quién eres** (aparece en cada commit):

```bash
git config --global user.name "Nombre Apellido"
git config --global user.email "tu-email@ejemplo.com"
```

**3. Llamar `main` a la rama inicial** (para repos nuevos):

```bash
git config --global init.defaultBranch main
```

**4. Clonar el repositorio:**

```bash
git clone https://github.com/bgranda/PRODUCTIVIZACION_GRUPO_4.git
cd PRODUCTIVIZACION_GRUPO_4
```

**5. Autenticación con GitHub.** Para hacer `push` hace falta identificarse. La forma más sencilla es instalar GitHub CLI y ejecutar `gh auth login`, o usar un *Personal Access Token* como contraseña cuando Git la pida. GitHub ya no acepta la contraseña normal de la cuenta.

**6. Acceso de colaborador.** La propietaria del repositorio añade a cada miembro en **Settings → Collaborators** y cada uno acepta la invitación desde el email.

## 3. Nuestro flujo de trabajo

Usamos un flujo sencillo tipo **GitHub Flow**:

```
           ┌── feature/xxx ──●──●──●──┐  (commits pequeños)
           │                          │ Pull Request + CI + revisión
main ──●───┴──────────────────────────●──────► Render despliega
```

Reglas del equipo:

1. **Nadie trabaja directamente en `main`.** Cada tarea va en su propia rama.
2. **Una rama = una tarea** (un endpoint, los tests, el despliegue, la documentación…).
3. **Commits pequeños y frecuentes**, con mensajes claros.
4. **Todo entra en `main` por pull request**, revisado por otra persona del equipo.
5. **No se fusiona si el CI está en rojo.**
6. Tras fusionar, se borra la rama y todos actualizan su `main`.

## 4. Ramas

### Nombres de rama

| Prefijo | Para qué | Ejemplo |
|---|---|---|
| `feature/` | Funcionalidad nueva | `feature/predict-endpoint`, `feature/web-form` |
| `fix/` | Corrección de un error | `fix/bathrooms-validation` |
| `docs/` | Documentación | `docs/readme`, `docs/git-manual` |
| `ci/` | Integración continua / despliegue | `ci/github-actions`, `ci/render-blueprint` |
| `test/` | Tests | `test/api-errors` |

Siempre en minúsculas, con guiones y sin espacios.

### Crear una rama y trabajar en ella

Antes de crear la rama, actualizar `main`:

```bash
git switch main
git pull origin main
```

Crear la rama y cambiarse a ella:

```bash
git switch -c feature/predict-endpoint
```

(Equivalente antiguo: `git checkout -b feature/predict-endpoint`.)

Ver en qué rama estás y cuáles existen:

```bash
git branch          # ramas locales, * = la actual
git branch -a       # también las remotas
git status          # rama actual y archivos cambiados
```

Subir la rama a GitHub la primera vez:

```bash
git push -u origin feature/predict-endpoint
```

El `-u` deja la rama enlazada; las siguientes veces basta con `git push`.

### Mantener la rama al día con `main`

Si otro compañero ha fusionado cambios en `main` mientras trabajabas:

```bash
git switch main
git pull origin main
git switch feature/predict-endpoint
git merge main
```

Si hay conflictos, ver la [sección 10](#10-resolver-problemas-habituales).

### Borrar una rama ya fusionada

```bash
git switch main
git pull origin main
git branch -d feature/predict-endpoint            # local
git push origin --delete feature/predict-endpoint # remota (o botón "Delete branch" en el PR)
```

## 5. Commits

### El ciclo básico

```bash
git status                     # ¿qué ha cambiado?
git diff                       # ver los cambios línea a línea
git add API/app.py             # preparar un archivo concreto
git add API/tests/             # o una carpeta
git commit -m "feat(api): añadir POST /predict con validación de campos"
git push
```

Recomendación: usar `git add <archivo>` en lugar de `git add .` para no subir por error archivos como `venv/` o `.env`.

### Formato de los mensajes

Seguimos una versión simplificada de *Conventional Commits*:

```
tipo(ámbito): descripción corta en imperativo
```

| Tipo | Cuándo | Ejemplo |
|---|---|---|
| `feat` | Funcionalidad nueva | `feat(api): añadir ruta /neighbourhoods/<nombre>` |
| `fix` | Corrección | `fix(api): aceptar bathrooms=1.5` |
| `test` | Tests | `test(api): casos de error 400 en /predict` |
| `docs` | Documentación | `docs: README con pasos de instalación` |
| `ci` | CI / despliegue | `ci: comprobar checksums del modelo en GitHub Actions` |
| `chore` | Mantenimiento | `chore: fijar versiones en requirements.txt` |
| `refactor` | Reorganizar sin cambiar el comportamiento | `refactor: mover la API a la carpeta API/` |

Buenas prácticas:

- **Un commit = un cambio lógico.** Mejor tres commits pequeños que uno enorme.
- Mensaje en **imperativo** y corto (menos de 72 caracteres): "añadir", "corregir", no "añadido" ni "cosas".
- Si hace falta explicar el porqué, se deja una línea en blanco y se escribe el detalle:

```bash
git commit -m "fix(model): verificar SHA256 antes de cargar el pickle" \
           -m "Un pickle puede ejecutar código al cargarse; si el hash no coincide, la app no arranca."
```

### Ver el historial

```bash
git log --oneline --graph --decorate --all
```

```bash
git log --oneline -- API/app.py     # commits que tocaron un archivo
git show <hash>                     # detalle de un commit
```

### Corregir commits

| Situación | Comando |
|---|---|
| Corregir el mensaje del último commit (aún sin push) | `git commit --amend -m "nuevo mensaje"` |
| Añadir un archivo olvidado al último commit (sin push) | `git add archivo && git commit --amend --no-edit` |
| Sacar un archivo del área de preparación | `git restore --staged archivo` |
| Descartar cambios locales de un archivo | `git restore archivo` (¡se pierden!) |
| Deshacer un commit **ya subido** | `git revert <hash>` (crea un commit que lo deshace, sin reescribir historia) |

**Nunca usar `git push --force` en `main`.**

## 6. Pull requests

### Abrir un pull request

1. Hacer `push` de la rama.
2. En GitHub aparece el aviso **"Compare & pull request"**. Si no, ir a **Pull requests → New pull request**.
3. **base:** `main` ← **compare:** `feature/tu-rama`.
4. Rellenar título y descripción con esta plantilla:

```markdown
## Qué cambia
- Añade POST /predict, que recibe JSON y devuelve precio + rango del 80 %.

## Cómo probarlo
cd API && python -m pytest -v
curl -X POST http://127.0.0.1:5000/predict -H "Content-Type: application/json" -d @body.json

## Checklist
- [ ] Tests en verde en local
- [ ] CI en verde
- [ ] README actualizado si cambia algún endpoint
```

5. En **Reviewers**, asignar a un compañero.
6. **Create pull request.**

Desde la terminal también se puede hacer con GitHub CLI:

```bash
gh pr create --base main --title "feat(api): POST /predict" --body "Qué cambia..."
```

### Revisar un pull request

El revisor:

1. Abre la pestaña **Files changed** y lee el código.
2. Deja comentarios en líneas concretas (botón **+** junto a la línea) si algo no está claro.
3. Si quiere probarlo en local:
   ```bash
   git fetch origin
   git switch feature/predict-endpoint
   cd API && python -m pytest -v
   ```
4. **Review changes** → *Approve* o *Request changes*.

Si se piden cambios, el autor hace nuevos commits en la misma rama y `git push`; el PR se actualiza solo.

### Fusionar

Cuando hay aprobación y el CI está en verde (✔ en la pestaña **Checks**):

1. Botón **Merge pull request** (o *Squash and merge* para dejar un solo commit en `main`).
2. **Confirm merge**.
3. **Delete branch**.
4. Todos actualizan su copia local:
   ```bash
   git switch main
   git pull origin main
   ```

### Proteger `main` (recomendado)

En **Settings → Branches → Add branch protection rule** para `main`:

- ✔ *Require a pull request before merging* (con 1 aprobación).
- ✔ *Require status checks to pass before merging* → seleccionar el job **tests** del CI.

Así es imposible fusionar algo que rompa los tests o subir directamente a `main`.

## 7. CI con GitHub Actions

El archivo `.github/workflows/ci.yml` se ejecuta **en cada push a cualquier rama y en cada pull request hacia `main`**. El job `tests` corre en Ubuntu con Python 3.12, dentro de `API/`:

| Paso | Qué comprueba |
|---|---|
| Instalar dependencias | `pip install -r requirements.txt` con caché |
| Checksums del modelo | `sha256sum -c SHA256SUMS`: el pickle y los JSON no se han modificado |
| Tamaño del modelo | El `.pkl` pesa menos de 100 MB (límite de GitHub) |
| `pytest -v` | Tests de rutas, validación y errores, con modelo simulado |
| Arranque real | Levanta gunicorn y llama a `/health` y `POST /predict` con el modelo real |

Dónde verlo:

- En el PR, sección **Checks** (✔ verde / ✘ rojo).
- En la pestaña **Actions** del repositorio, con el log de cada paso.

Si sale rojo: abrir el paso que falla, leer el error, corregir en la misma rama y hacer `push`; el CI se vuelve a ejecutar solo.

## 8. Del merge al despliegue en Render

`render.yaml` tiene `branch: main` y `autoDeploy: true`. Por tanto:

```
git push (rama) → CI → PR aprobado → merge en main → Render hace build → /health OK → nueva versión online
```

- El build ejecuta `pip install -r requirements.txt` dentro de `API/`.
- Render arranca `gunicorn app:app --bind 0.0.0.0:$PORT ...` y no da el despliegue por bueno hasta que `/health` responde.
- Si el despliegue falla, la versión anterior sigue funcionando.
- Para volver atrás: `git revert <hash>` del commit problemático → PR → merge (o *Rollback* desde el panel de Render).

## 9. Ejemplo completo paso a paso

Tarea: añadir la ruta con parámetro en el path `GET /neighbourhoods/<nombre>`.

```bash
# 1. Partir de main actualizado
git switch main
git pull origin main

# 2. Crear la rama
git switch -c feature/neighbourhood-path

# 3. Programar la ruta en API/app.py y su test en API/tests/test_api.py

# 4. Probar en local
cd API
python -m pytest -v
cd ..

# 5. Commits pequeños
git add API/app.py
git commit -m "feat(api): añadir GET /neighbourhoods/<nombre>"
git add API/tests/test_api.py
git commit -m "test(api): probar barrio válido y 404 en /neighbourhoods/<nombre>"

# 6. Subir la rama
git push -u origin feature/neighbourhood-path

# 7. Abrir el PR en GitHub (o con gh pr create), asignar revisor y esperar al CI

# 8. Tras aprobar y fusionar: limpiar
git switch main
git pull origin main
git branch -d feature/neighbourhood-path
```

## 10. Resolver problemas habituales

### Conflicto al hacer merge

Ocurre cuando dos personas cambian las mismas líneas. Git marca el archivo así:

```
<<<<<<< HEAD
PRICE_MIN, PRICE_MAX = 20.0, 300.0
=======
PRICE_MIN, PRICE_MAX = 25.0, 300.0
>>>>>>> main
```

Pasos:

1. `git status` para ver qué archivos tienen conflicto.
2. Editarlos: dejar la versión correcta y **borrar las marcas** `<<<<<<<`, `=======` y `>>>>>>>`.
3. Probar: `cd API && python -m pytest -v`.
4. Marcar como resuelto y terminar el merge:
   ```bash
   git add API/app.py
   git commit
   ```
5. Si te lías: `git merge --abort` vuelve a como estaba antes.

### Otros problemas

| Problema | Solución |
|---|---|
| `rejected ... (fetch first)` al hacer push | Alguien subió cambios antes: `git pull` y después `git push` |
| He hecho commits en `main` por error (sin push) | `git switch -c feature/mi-rama` (los commits se quedan en la rama nueva), luego `git switch main` y `git reset --hard origin/main` |
| Subí `venv/` o `.env` por error | Añadirlo a `.gitignore` y `git rm -r --cached venv/`, luego commit. Si contenía contraseñas, **cambiarlas** |
| CI falla en "Comprobar los checksums" | Se modificó un archivo de `model/`. Si fue intencionado, regenerar `SHA256SUMS` (ver `docs/runbook.md`) |
| `Permission denied` al hacer push | No eres colaborador o falta autenticación (`gh auth login`) |
| Quiero ver qué cambió en `main` sin fusionar aún | `git fetch origin` y `git log main..origin/main --oneline` |

## 11. Qué no se sube al repositorio

`API/.gitignore` excluye:

```
venv/
.venv/
__pycache__/
*.pyc
.env
```

- **Nunca** se suben contraseñas ni tokens. Las credenciales de Render se comparten por el canal del equipo.
- El modelo (`final-model.pkl`, unos 295 KB) **sí** se sube, porque Render lo necesita para arrancar.
- No usamos datos privados ni sensibles (Inside Airbnb, CC BY 4.0).

## 12. Chuleta de comandos

| Acción | Comando |
|---|---|
| Clonar | `git clone <url>` |
| Estado | `git status` |
| Actualizar main | `git switch main && git pull origin main` |
| Nueva rama | `git switch -c feature/nombre` |
| Cambiar de rama | `git switch nombre` |
| Preparar archivos | `git add <archivo>` |
| Commit | `git commit -m "tipo(ámbito): mensaje"` |
| Subir rama nueva | `git push -u origin feature/nombre` |
| Subir | `git push` |
| Traer cambios | `git pull` |
| Fusionar main en tu rama | `git merge main` |
| Historial | `git log --oneline --graph --all` |
| Deshacer commit subido | `git revert <hash>` |
| Abrir PR desde terminal | `gh pr create --base main` |
| Borrar rama local | `git branch -d feature/nombre` |

## 13. Historial real del proyecto

> Completad esta sección con el historial real antes de entregar. Comandos útiles:
>
> ```bash
> git log --oneline --graph --decorate --all > historial.txt
> git shortlog -sn                 # commits por persona
> gh pr list --state all           # todos los pull requests
> ```
>
> Añadid capturas de pantalla de: la pestaña **Pull requests** (cerrados), un PR con su revisión y el ✔ del CI, la pestaña **Actions** y el gráfico de **Insights → Network**.

### Equipo y responsabilidades

| Integrante | Responsabilidad principal | Ramas |
|---|---|---|
| Michael Arman Partovifar | _[completar]_ | _[completar]_ |
| Beatriz Granda Arroyo | _[completar]_ | _[completar]_ |
| David Cantolla | _[completar]_ | _[completar]_ |
| Ameerah Furjun | _[completar]_ | _[completar]_ |

### Pull requests

| PR | Rama | Autor | Revisor | Qué incluye | CI |
|---|---|---|---|---|---|
| #1 | | | | | ✔ |
| #2 | | | | | ✔ |
| #3 | | | | | ✔ |

### Hitos

| Fecha | Hito |
|---|---|
| | Repositorio creado y colaboradores añadidos |
| | Reorganización: la API pasa a la carpeta `API/` ("nueva propuesta, menos carpetas") |
| | Modelo integrado con verificación SHA-256 |
| | Endpoints `/health`, path, query y JSON terminados |
| | CI con GitHub Actions en verde |
| | Primer despliegue en Render |
| | Documentación final |
