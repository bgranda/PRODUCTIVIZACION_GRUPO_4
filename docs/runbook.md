# Runbook: ejecutar, probar y desplegar la API

Cómo ejecutar la API en local, cómo se prueba en CI, cómo se despliega en Render y qué hacer si algo falla. Desplegamos directamente en Render como servicio de Python, sin Docker. La API está en la carpeta `API/`.

## Qué hace falta

- **Python 3.12.** El modelo es un pickle de fairnight y solo funciona bien con Python 3.12 y las versiones fijadas en `API/requirements.txt`. Con Python 3.10 no arranca.
- **Git** y una copia del repositorio.
- **La carpeta `API/model/`** con `final-model.pkl`, `SHA256SUMS`, `prediction-range.json` y `app-metadata.json`. Viene en el repositorio.
- Para desplegar: acceso a la cuenta de Render del equipo (las credenciales están en el canal del equipo, nunca en el repositorio).

## Ejecutar en local

Todo se hace dentro de `API/`:

```bash
cd API
python3.12 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

Arrancar con el servidor de Flask:

```bash
python app.py
```

O con el mismo comando que usa Render (solo macOS y Linux; gunicorn no funciona en Windows):

```bash
gunicorn app:app --bind 0.0.0.0:5000 --workers 1 --timeout 120
```

La API queda en `http://127.0.0.1:5000`. Los ejemplos de peticiones están en `API/README.md`.

## Tests y CI

```bash
cd API
python -m pytest -v
```

GitHub Actions (`.github/workflows/ci.yml`) se ejecuta en cada push y en cada pull request hacia `main`. Con Python 3.12:

1. Instala `API/requirements.txt`.
2. Comprueba los checksums de `API/model/SHA256SUMS`. Si no coinciden, la API no arrancaría.
3. Comprueba que el modelo pesa menos de 100 MB (límite de GitHub).
4. Ejecuta `pytest`.
5. Arranca la API con gunicorn y prueba `/health` y `POST /predict` con `body.json`, es decir, con el modelo real.

Si el CI sale en rojo, no fusionéis el PR: lo más probable es que Render tampoco arranque.

## Variables de entorno

| Variable | Por defecto | Para qué sirve |
| --- | --- | --- |
| `PYTHON_VERSION` | `3.12.3` (en `render.yaml`) | Versión de Python en Render |
| `MODEL_DIR` | `API/model` | Carpeta con el modelo, por si se mueve |
| `PORT` | `5000` en local | Puerto. En Render lo define Render, no hay que tocarlo |
| `SKIP_MODEL_LOAD` | sin definir | Solo para los tests: evita cargar el modelo real |

## Despliegue en Render

La configuración está en `render.yaml`, en la raíz del repo. Render solo lee el Blueprint si está ahí, y el archivo indica `rootDir: API`. Hay dos formas de crear el servicio; usad solo una.

### Opción A: Blueprint (recomendada)

1. Entrar en [Render](https://dashboard.render.com) con la cuenta del equipo.
2. **New** → **Blueprint** → conectar GitHub y elegir `bgranda/PRODUCTIVIZACION_GRUPO_4`.
3. Render muestra el servicio `madrid-airbnb-api`. Pulsar **Apply**.

### Opción B: Web Service a mano

1. **New** → **Web Service** → elegir el repositorio.
2. Ajustes:

| Ajuste | Valor |
| --- | --- |
| Language / Runtime | Python 3 |
| Branch | `main` |
| **Root Directory** | **`API`** (importante: sin esto no encuentra `app.py`) |
| Build Command | `pip install -r requirements.txt` |
| Start Command | `gunicorn app:app --bind 0.0.0.0:$PORT --workers 1 --timeout 120` |
| Instance Type | Free |
| Health Check Path (en Advanced) | `/health` |
| Variable de entorno | `PYTHON_VERSION` = `3.12.3` |

3. **Create Web Service.**

El primer build tarda unos minutos porque instala lightgbm, scikit-learn y pandas. Con Auto-Deploy activado, cada fusión en `main` vuelve a desplegar.

**URL pública:** `https://madrid-airbnb-api.onrender.com`, o la que muestre Render arriba en la página del servicio si ese nombre ya está cogido. Apuntadla en el README y en la presentación.

## Comprobar que funciona

```bash
curl https://<servicio>.onrender.com/health
```

Debe devolver `{"model_loaded": true, "status": "ok"}` con HTTP 200.

```bash
curl https://<servicio>.onrender.com/neighbourhoods/sol
```

```bash
curl -X POST https://<servicio>.onrender.com/predict -H "Content-Type: application/json" -d @API/body.json
```

Debe devolver `predicted_price_eur` y `typical_range_eur`.

## Fallos habituales

| Síntoma | Causa probable | Solución |
| --- | --- | --- |
| `Hash incorrecto para ...: no se carga` y `Worker failed to boot` | `SHA256SUMS` no coincide con los archivos de `API/model/` (por ejemplo, se editó un JSON) | Si el cambio es intencionado, recalcular desde `API/model/`: `shasum -a 256 final-model.pkl prediction-range.json app-metadata.json > SHA256SUMS` (Linux: `sha256sum`). Nunca cambiar el hash de `final-model.pkl` sin saber de dónde viene el pickle. |
| `Could not open requirements file` o `Failed to find attribute 'app' in 'app'` | Root Directory vacío | Poner `API` en Root Directory (o usar el Blueprint). |
| El build falla o el log dice Python 3.13/3.14 | Render no usa Python 3.12 | Comprobar `PYTHON_VERSION=3.12.3` en **Environment** y hacer **Manual Deploy** → **Clear build cache & deploy**. |
| `ModuleNotFoundError`, `AttributeError` o un aviso de versión al cargar el modelo | Versiones distintas de las fijadas | Instalar exactamente `API/requirements.txt` en Python 3.12. |
| Render marca el deploy como fallido aunque la app arranca | El health check no llega | Health Check Path `/health` y `--bind 0.0.0.0:$PORT`. |
| La primera petición tarda 30-60 segundos | El plan gratuito duerme el servicio tras 15 minutos sin tráfico | Normal. Abrir `/health` unos minutos antes de la presentación y tener un vídeo de respaldo. |
| HTTP 400 en `/predict` | Entrada fuera de los valores permitidos | Ver `GET /neighbourhoods` y los campos de `API/README.md`. |
