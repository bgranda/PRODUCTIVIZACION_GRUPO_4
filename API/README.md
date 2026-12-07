# Madrid Airbnb Price Helper – API Flask

API REST que estima el precio orientativo por noche (EUR) de un alojamiento del centro de Madrid
y un rango típico del 80 %. Modelo: `Pipeline` de scikit-learn (imputación + one-hot) + `LightGBM`.
Origen del modelo: https://github.com/mpartovifar/fairnight (código MIT, datos Inside Airbnb CC BY 4.0).

> Sin datos privados ni sensibles. Solo centro de Madrid, 1.209 anuncios, snapshot 17-sep-2026.
> Es una estimación orientativa para un primer anfitrión, no un precio exacto (MAE 33,2 EUR/noche, R² ≈ 0,13).

## Estructura
```
app.py              API Flask (rutas, validación, carga del modelo)
templates/index.html  página web de la ruta /
model/              final-model.pkl, SHA256SUMS, prediction-range.json, app-metadata.json
tests/test_api.py   tests con modelo simulado
requirements.txt    dependencias
render.yaml         configuración de despliegue en Render
```

## 1. Ejecutar en local (desde cero)

1. **Requisitos**: Python 3.12 y git instalados (`python3 --version`).
2. **Clonar el repositorio**: `git clone <URL_DEL_REPO>` y `cd madrid-airbnb-api`.
3. **Carpeta `model/`**: ya incluye los 4 ficheros del modelo (`final-model.pkl`, `prediction-range.json`,
   `app-metadata.json`, `SHA256SUMS`). No los modifiques: si un hash no coincide, la app no arranca.
4. **Entorno virtual**:
   - macOS/Linux: `python3 -m venv venv && source venv/bin/activate`
   - Windows: `python -m venv venv` y luego `venv\Scripts\activate`
5. **Instalar dependencias**: `pip install -r requirements.txt`
   (usa para `lightgbm` la versión del `requirements.txt` del repo `fairnight`, con la que se probó el modelo).
6. **Arrancar**: `python app.py` → http://127.0.0.1:5000
   (o, como en producción: `gunicorn app:app --bind 0.0.0.0:5000`).
7. **Probar**: `curl http://127.0.0.1:5000/health`
8. **Tests** (opcional): `pip install pytest && pytest -q`

Al arrancar, la app **verifica los hashes** de `SHA256SUMS` antes de cargar el pickle (un pickle puede ejecutar código)
y carga el modelo una sola vez.

## 2. Endpoints

| Método | Ruta | Descripción |
|---|---|---|
| GET | `/` | **Página web interactiva**: elige barrio, servicios, etc. y ve el precio al momento |
| GET | `/api` | Lista de rutas en JSON |
| GET | `/health` | Estado del servicio |
| GET | `/neighbourhoods` | Barrios y tipos de propiedad válidos |
| GET | `/neighbourhoods/<nombre>` | **Parámetro en el path**: info del barrio |
| GET | `/predict?...` | **Parámetros en la query**: predicción |
| POST | `/predict` | **Cuerpo JSON**: predicción |

### Campos de entrada
`neighbourhood` (Embajadores, Universidad, Palacio, Sol, Cortes, Justicia), `property_type`
(`Entire condo`, `Entire loft`, `Entire rental unit`, `Other`), `accommodates` (1-2), `beds` (1-2),
`bathrooms` (1, 1.5, 2), `minimum_nights` (1-30), `is_studio` (true/false) y amenities booleanos opcionales
(por defecto false): `has_wifi, has_kitchen, has_air_conditioning, has_heating, has_washer, has_elevator,
has_tv, has_workspace, has_dishwasher, has_self_check_in`.
`location_score` y `bedrooms` **no se envían**: se calculan (desde el barrio y desde `is_studio`).

## 3. Ejemplos

**GET /health**
```
curl http://127.0.0.1:5000/health
{"model_loaded": true, "status": "ok"}
```

**GET /neighbourhoods/sol** (path)
```
curl http://127.0.0.1:5000/neighbourhoods/sol
{"location_score": 4.889, "neighbourhood": "Sol"}
```

**POST /predict** (JSON)
```
curl -X POST http://127.0.0.1:5000/predict -H "Content-Type: application/json" -d '{
  "neighbourhood": "Sol", "property_type": "Entire rental unit", "accommodates": 2,
  "beds": 1, "bathrooms": 1, "minimum_nights": 2, "is_studio": false,
  "has_wifi": true, "has_kitchen": true, "has_air_conditioning": true}'
```
Respuesta (forma; los valores dependen del modelo):
```
{"predicted_price_eur": <precio>, "typical_range_eur": {"low": <x>, "high": <y>, "coverage": "80%"},
 "currency": "EUR", "unit": "per night", "disclaimer": "..."}
```

**GET /predict** (query)
```
curl "http://127.0.0.1:5000/predict?neighbourhood=Sol&property_type=Entire%20loft&accommodates=2&beds=1&bathrooms=1&minimum_nights=3&is_studio=true&has_wifi=true"
```

**Error (400)**
```
curl -X POST http://127.0.0.1:5000/predict -H "Content-Type: application/json" -d '{"neighbourhood":"Atlantis"}'
{"error": "bad_request", "message": "'neighbourhood' no válido. Opciones: [...]"}
```
Códigos: 200 OK, 400 petición inválida, 404 ruta/barrio inexistente, 405 método no permitido, 500 error interno.

## 4. Despliegue en Render (gratis)

1. Sube el repo a GitHub (incluye `model/` completo; el pickle pesa ~295 KB).
2. En https://render.com → **New + → Web Service** → conecta el repo.
3. Configura: Runtime **Python 3**, **Root Directory `API`**, Build Command `pip install -r requirements.txt`,
   Start Command `gunicorn app:app --bind 0.0.0.0:$PORT --workers 1 --timeout 120`,
   Instance type **Free**, variable de entorno `PYTHON_VERSION=3.12.3`.
   (O usa el `render.yaml` incluido con **New + → Blueprint**.)
4. Health Check Path: `/health`. Pulsa **Create Web Service**.
5. Cuando termine, tendrás una URL pública `https://<nombre>.onrender.com`.
   El plan gratuito se "duerme" tras inactividad y la primera petición puede tardar ~1 min:
   **abre `/health` antes de la presentación** y grábate en vídeo como respaldo.

## 5. Documentación técnica (resumen)
- Flask 3 + gunicorn; modelo cargado una vez al arrancar y verificado por SHA-256.
- Validación explícita de cada campo con mensajes claros; errores siempre en JSON.
- La predicción se recorta a 20-300 EUR; el rango del 80 % = predicción + residuos de `prediction-range.json`.
- Límites: solo centro de Madrid, precios publicados (no realizados), sobreestima los baratos y subestima los caros.
