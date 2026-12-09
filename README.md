# PRODUCTIVIZACION_GRUPO_4Madrid Airbnb Price Helper — API Flask + LightGBM

Grupo 4 · Proyecto de Productivización

API REST en Flask que estima el precio orientativo por noche (EUR) de un alojamiento del centro de Madrid y un rango típico del 80 %. El modelo (Pipeline de scikit-learn + LightGBM) se carga una sola vez al arrancar y se sirve en Render. Cada push pasa por GitHub Actions y cada fusión en main se despliega automáticamente.

    English summary: Flask REST API that estimates a nightly price (EUR) and an 80 % typical range for a short-term rental in central Madrid. LightGBM model, tested by GitHub Actions and auto-deployed to Render from main.

    URL pública: https://madrid-airbnb-api.onrender.com
    Página web interactiva: https://madrid-airbnb-api.onrender.com/
    Estado: https://madrid-airbnb-api.onrender.com/health

    ⚠️ Plan gratuito de Render: el servicio se duerme tras 15 min sin tráfico y la primera petición puede tardar 30–60 s. Abrid /health unos minutos antes de usarlo.

Índice

    Qué hace
    Estructura del repositorio
    Arquitectura
    Ejecutar en local
    Endpoints
    Ejemplos de peticiones y respuestas
    Tests y CI (GitHub Actions)
    Despliegue en Render
    Variables de entorno
    El modelo
    Limitaciones
    Documentación relacionada
    Créditos y licencia

1. Qué hace

Un anfitrión primerizo indica el barrio, el tipo de alojamiento, las plazas, camas, baños, noches mínimas y los servicios (wifi, cocina, aire acondicionado…). La API devuelve:

    predicted_price_eur: precio orientativo por noche, recortado entre 20 y 300 EUR.
    typical_range_eur: rango donde cae el 80 % de los precios reales parecidos.

Cumple los requisitos del enunciado:
Requisito 	Dónde
Ruta de estado 	GET /health
Parámetro en el path 	GET /neighbourhoods/<nombre>
Parámetros en la query 	GET /predict?neighbourhood=Sol&...
Datos en el cuerpo (JSON) 	POST /predict
Modelo cargado al iniciar 	create_app() → load_artifacts() en API/app.py
Manejo de errores 	Errores 400/404/405/500 siempre en JSON
Despliegue público gratuito 	Render (Web Service de Python, sin Docker)
requirements.txt + entorno virtual 	API/requirements.txt, sección 4
2. Estructura del repositorio

PRODUCTIVIZACION_GRUPO_4/
├── .github/workflows/ci.yml   # CI: tests + arranque real con gunicorn
├── render.yaml                # Blueprint de Render (rootDir: API)
├── requirements.txt           # Mismas versiones que API/requirements.txt
├── README.md                  # Este documento
├── API/                       # ← La aplicación que se despliega
│   ├── app.py                 # Flask: rutas, validación, carga del modelo
│   ├── templates/index.html   # Página web de la ruta /
│   ├── model/                 # final-model.pkl, SHA256SUMS, *.json
│   ├── tests/test_api.py      # Tests con modelo simulado
│   ├── body.json              # Petición de ejemplo para POST /predict
│   ├── requirements.txt       # Dependencias fijadas (Python 3.12)
│   ├── .python-version        # 3.12
│   └── README.md              # Detalle de la API
├── model/                     # Copia del modelo + ficha (MODELO.md / MODELO.en.md)
├── notebooks/                 # 01 fuentes de datos · 02 limpieza/EDA · 03 entrenamiento
├── examples/peticiones.json   # Ejemplos de peticiones
└── docs/runbook.md            # Ejecutar, probar, desplegar y resolver fallos

3. Arquitectura

Cliente (navegador, curl, Postman)
        │  HTTP
        ▼
Render · gunicorn (1 worker) ──► Flask (API/app.py)
                                   │
                 ┌─────────────────┼──────────────────┐
                 ▼                 ▼                  ▼
          Validación        Se completan        model.predict(DataFrame)
          de campos         location_score      (Pipeline: imputación +
          (400 si falla)    y bedrooms          one-hot + LightGBM)
                                                     │
                                                     ▼
                                    Precio recortado 20–300 € + rango 80 %
                                                     │
                                                     ▼
                                               Respuesta JSON

Al arrancar, la app comprueba los hashes SHA-256 de model/SHA256SUMS antes de abrir el pickle (un pickle puede ejecutar código). Si un hash no coincide, la app no arranca.
4. Ejecutar en local
Requisitos

    Python 3.12 (con 3.10 el modelo no carga). Comprobar: python3 --version o, en Windows, py -3.12 --version.
    Git.

Paso a paso

1. Clonar el repositorio

git clone https://github.com/bgranda/PRODUCTIVIZACION_GRUPO_4.git
cd PRODUCTIVIZACION_GRUPO_4/API

Todo lo demás se hace dentro de API/.

2. Crear y activar un entorno virtual

macOS / Linux:

python3.12 -m venv .venv
source .venv/bin/activate

Windows (PowerShell):

py -3.12 -m venv .venv
.venv\Scripts\activate
python --version   # debe decir 3.12.x

3. Instalar las dependencias

pip install -r requirements.txt

Las versiones están fijadas (flask 3.1.3, gunicorn 23.0.0, lightgbm 4.7.0, scikit-learn 1.9.1, pandas 3.1.1, numpy 2.5.5, joblib 1.6.0, pytest 8.4.2). Con otras versiones el .pkl puede fallar al cargar.

4. Arrancar la API

python app.py

Queda en http://127.0.0.1:5000. En macOS/Linux también se puede arrancar igual que en Render (gunicorn no funciona en Windows):

gunicorn app:app --bind 0.0.0.0:5000 --workers 1 --timeout 120

5. Probar

curl http://127.0.0.1:5000/health
# {"model_loaded": true, "status": "ok"}

O abrir http://127.0.0.1:5000/ en el navegador para usar la página interactiva.

6. Ejecutar los tests

python -m pytest -v

5. Endpoints
Método 	Ruta 	Descripción
GET 	/ 	Página web interactiva (formulario que llama a POST /predict)
GET 	/api 	Lista de rutas en JSON
GET 	/health 	Estado del servicio
GET 	/neighbourhoods 	Barrios y tipos de propiedad válidos
GET 	/neighbourhoods/<nombre> 	Info de un barrio (parámetro en el path)
GET 	/predict?... 	Predicción con parámetros en la query
POST 	/predict 	Predicción con cuerpo JSON
Campos de entrada de /predict
Campo 	Tipo 	Valores válidos 	Obligatorio
neighbourhood 	texto 	Embajadores, Universidad, Palacio, Sol, Cortes, Justicia (sin distinguir mayúsculas) 	Sí
property_type 	texto 	Entire condo, Entire loft, Entire rental unit, Other 	Sí
accommodates 	entero 	1–2 	Sí
beds 	entero 	1–2 	Sí
bathrooms 	número 	1, 1.5, 2 	No (1)
minimum_nights 	entero 	1–30 	Sí
is_studio 	booleano 	true / false 	No (false)
has_wifi, has_kitchen, has_air_conditioning, has_heating, has_washer, has_elevator, has_tv, has_workspace, has_dishwasher, has_self_check_in 	booleano 	true / false (también 1/0, si/no) 	No (false)

location_score y bedrooms no se envían: la API los calcula (el primero a partir del barrio, el segundo vale 0 si is_studio es true y 1 si no).
Códigos de respuesta
Código 	Cuándo
200 	Petición correcta
400 	Campo inválido o cuerpo que no es JSON ("error": "bad_request")
404 	Ruta o barrio inexistente ("error": "not_found")
405 	Método no permitido (p. ej. DELETE /predict)
500 	Error interno (se registra en el log)
6. Ejemplos de peticiones y respuestas

Sustituid BASE por http://127.0.0.1:5000 (local) o https://madrid-airbnb-api.onrender.com (Render).

Estado

curl BASE/health

{"model_loaded": true, "status": "ok"}

Parámetro en el path

curl BASE/neighbourhoods/sol

{"location_score": 4.889, "neighbourhood": "Sol"}

Cuerpo JSON (usa API/body.json)

curl -X POST BASE/predict -H "Content-Type: application/json" -d @body.json

{
  "predicted_price_eur": <precio>,
  "typical_range_eur": {"low": <precio - 52.6>, "high": <precio + 65.1>, "coverage": "80%"},
  "currency": "EUR",
  "unit": "per night",
  "disclaimer": "Precio orientativo para un primer anfitrión, no un precio exacto."
}

Parámetros en la query (se puede pegar en el navegador)

BASE/predict?neighbourhood=Sol&property_type=Entire%20loft&accommodates=2&beds=1&bathrooms=1&minimum_nights=3&is_studio=true&has_wifi=true

Windows PowerShell

$body = Get-Content body.json -Raw
Invoke-RestMethod -Uri http://127.0.0.1:5000/predict -Method Post -ContentType "application/json" -Body $body

Error 400

curl -X POST BASE/predict -H "Content-Type: application/json" -d '{"neighbourhood":"Atlantis"}'

{"error": "bad_request", "message": "'neighbourhood' no válido. Opciones: ['Cortes', 'Embajadores', 'Justicia', 'Palacio', 'Sol', 'Universidad']"}

Error 404

curl BASE/neighbourhoods/Narnia

{"error": "not_found", "message": "Barrio 'Narnia' no encontrado.", "valid": ["Cortes", "Embajadores", "..."]}

Más ejemplos en examples/peticiones.json.
7. Tests y CI (GitHub Actions)

API/tests/test_api.py usa un modelo simulado, así que los tests no necesitan LightGBM ni el pickle. Comprueban /health, el parámetro en el path, POST y GET /predict, el recorte del rango a 20–300 €, siete casos de error 400, la página web, /api, y los errores 404 y 405.

El workflow .github/workflows/ci.yml se ejecuta en cada push y en cada pull request hacia main:

    Instala Python 3.12 y API/requirements.txt (con caché de pip).
    Verifica los checksums del modelo (sha256sum -c SHA256SUMS).
    Comprueba que el pickle pesa menos de 100 MB (límite de GitHub).
    Ejecuta pytest.
    Arranca la API real con gunicorn y prueba /health y POST /predict con body.json.

Regla del equipo: si el CI está en rojo, no se fusiona el PR, porque lo más probable es que Render tampoco arranque.
8. Despliegue en Render

La configuración está en render.yaml (en la raíz, porque Render solo lee el Blueprint ahí):

services:
  - type: web
    name: madrid-airbnb-api
    runtime: python
    plan: free
    branch: main
    rootDir: API
    buildCommand: pip install -r requirements.txt
    startCommand: gunicorn app:app --bind 0.0.0.0:$PORT --workers 1 --timeout 120
    healthCheckPath: /health
    autoDeploy: true
    envVars:
      - key: PYTHON_VERSION
        value: 3.12.3

Opción A: Blueprint (recomendada)

    Entrar en https://dashboard.render.com.
    New → Blueprint → conectar GitHub y elegir bgranda/PRODUCTIVIZACION_GRUPO_4.
    Render muestra el servicio madrid-airbnb-api → Apply.

Opción B: Web Service a mano

    New → Web Service → elegir el repositorio.
    Configurar:

Ajuste 	Valor
Runtime 	Python 3
Branch 	main
Root Directory 	API (sin esto no encuentra app.py)
Build Command 	pip install -r requirements.txt
Start Command 	gunicorn app:app --bind 0.0.0.0:$PORT --workers 1 --timeout 120
Instance Type 	Free
Health Check Path 	/health
Variable de entorno 	PYTHON_VERSION = 3.12.3

    Create Web Service. El primer build tarda unos minutos (instala LightGBM, scikit-learn y pandas).

Con Auto-Deploy, cada fusión en main vuelve a desplegar. Flujo completo:

rama feature → push → CI verde → Pull Request → merge en main → Render redespliega

Comprobar el despliegue

curl https://madrid-airbnb-api.onrender.com/health
curl -X POST https://madrid-airbnb-api.onrender.com/predict -H "Content-Type: application/json" -d @API/body.json

Problemas habituales y soluciones: ver docs/runbook.md.
9. Variables de entorno
Variable 	Por defecto 	Uso
PYTHON_VERSION 	3.12.3 (en render.yaml) 	Versión de Python en Render
PORT 	5000 en local 	Puerto. En Render lo pone Render
MODEL_DIR 	API/model 	Carpeta del modelo, por si se mueve
SKIP_MODEL_LOAD 	sin definir 	Solo para los tests: no carga el modelo real
10. El modelo

    Tipo: Pipeline de scikit-learn (imputación por mediana + one-hot) seguido de un regresor LightGBM. Todo el preprocesado va dentro de final-model.pkl, así que la API solo llama a model.predict(DataFrame). No hay scaler aparte.
    Datos: Inside Airbnb, 1.209 anuncios del centro de Madrid (unos 1,3 km alrededor de la Puerta del Sol), snapshot del 17-sep-2026. 967 anuncios de entrenamiento y 242 de test.
    Entrada: 19 columnas en orden fijo (ver model/MODELO.md).

Métrica (test, 242 anuncios) 	MAE (EUR/noche)
LightGBM (final) 	33,2 (IC 95 %: 30,0–36,8)
Baseline (mediana del barrio) 	36,2 (32,8–40,1)

Mejora de unos 3 € (8,4 %), Wilcoxon p = 0,008. R² ≈ 0,13. El rango del 80 % mide unos 118 € de ancho y cubrió el 85 % de los casos de test.
11. Limitaciones

    Solo centro de Madrid, 6 barrios, una única fecha.
    Precios publicados, no los realmente cobrados.
    Sobreestima los alojamientos baratos y subestima los caros. Con datos de junio de 2026 el error sube a 42–50 €.
    Es una orientación para un primer anfitrión, no un precio exacto.
    En el plan gratuito de Render, el arranque en frío tarda 30–60 s.

12. Documentación relacionada

    API/README.md: detalle de la API.
    docs/runbook.md: ejecutar, probar, desplegar y resolver fallos.
    GIT.md: cómo hemos trabajado con Git y GitHub (ramas, commits, pull requests).
    model/MODELO.md / model/MODELO.en.md: ficha del modelo.
    notebooks/: fuentes de datos, limpieza/EDA y entrenamiento.

13. Créditos y licencia

    Equipo (Grupo 4): Michael Arman Partovifar, Beatriz Granda Arroyo, David Cantolla y Ameerah Furjun
    Modelo: Partovifar, M. A. Madrid Airbnb Price Helper. https://github.com/mpartovifar/fairnight (código MIT).
    Datos: Inside Airbnb, licencia CC BY 4.0. No se usan datos privados ni sensibles.
