# Madrid Airbnb Price Helper — Flask + LightGBM API

[![Español](https://img.shields.io/badge/Idioma-Espa%C3%B1ol-lightgrey?style=for-the-badge)](README.md)
[![English](https://img.shields.io/badge/Language-English-blue?style=for-the-badge)](README.en.md)

**Group 4 · Productionization Project**

A Flask REST API that estimates the approximate nightly price (EUR) of a short-term rental in central Madrid, plus a typical 80 % range. The model (a scikit-learn Pipeline + LightGBM) is loaded once at startup and served on Render. Every push goes through GitHub Actions and every merge into `main` is deployed automatically.

- **Public URL:** https://madrid-airbnb-api.onrender.com
- **Interactive web page:** https://madrid-airbnb-api.onrender.com/
- **Status:** https://madrid-airbnb-api.onrender.com/health

> ⚠️ **Render free plan:** the service sleeps after 15 min without traffic and the first request can take 30–60 s. Open `/health` a few minutes before using it.

## Table of contents

1. [What it does](#1-what-it-does)
2. [Repository structure](#2-repository-structure)
3. [Architecture](#3-architecture)
4. [Run locally](#4-run-locally)
5. [Endpoints](#5-endpoints)
6. [Request and response examples](#6-request-and-response-examples)
7. [Tests and CI (GitHub Actions)](#7-tests-and-ci-github-actions)
8. [Deploying to Render](#8-deploying-to-render)
9. [Environment variables](#9-environment-variables)
10. [The model](#10-the-model)
11. [Limitations](#11-limitations)
12. [Related documentation](#12-related-documentation)
13. [Credits and license](#13-credits-and-license)

## 1. What it does

A first-time host provides the neighbourhood, property type, guests, beds, bathrooms, minimum nights and amenities (wifi, kitchen, air conditioning…). The API returns:

- `predicted_price_eur`: approximate nightly price, clipped between 20 and 300 EUR.
- `typical_range_eur`: the range in which 80 % of similar real prices fall.

It meets the assignment requirements:

| Requirement | Where |
|---|---|
| Status route | `GET /health` |
| Path parameter | `GET /neighbourhoods/<name>` |
| Query parameters | `GET /predict?neighbourhood=Sol&...` |
| Data in the body (JSON) | `POST /predict` |
| Model loaded at startup | `create_app()` → `load_artifacts()` in `API/app.py` |
| Error handling | 400/404/405/500 errors always returned as JSON |
| Free public deployment | Render (Python Web Service, no Docker) |
| `requirements.txt` + virtual environment | `API/requirements.txt`, section 4 |

## 2. Repository structure

```text
PRODUCTIVIZACION_GRUPO_4/
├── .github/workflows/ci.yml   # CI: tests + real startup with gunicorn
├── render.yaml                # Render Blueprint (rootDir: API)
├── run_local.sh               # One-step local start (Git Bash / macOS / Linux)
├── videos_tests/              # Test videos
├── requirements.txt           # Same versions as API/requirements.txt
├── README.md                  # This document (Spanish)
├── README.en.md               # This document (English)
├── API/                       # ← The application that gets deployed
│   ├── app.py                 # Flask: routes, validation, model loading
│   ├── templates/index.html   # Web page served at /
│   ├── model/                 # final-model.pkl, SHA256SUMS, *.json
│   ├── tests/test_api.py      # Tests with a mocked model
│   ├── body.json              # Sample request for POST /predict
│   ├── requirements.txt       # Pinned dependencies (Python 3.12)
│   ├── .python-version        # 3.12
│   └── README.md              # API details
├── model/                     # Copy of the model + model card (MODELO.md / MODELO.en.md)
├── notebooks/                 # 01 data sources · 02 cleaning/EDA · 03 training
├── examples/peticiones.json   # Sample requests
└── docs/runbook.md            # Run, test, deploy and troubleshoot
```

## 3. Architecture

```text
Client (browser, curl, Postman)
        │  HTTP
        ▼
Render · gunicorn (1 worker) ──► Flask (API/app.py)
                                   │
                 ┌─────────────────┼──────────────────┐
                 ▼                 ▼                  ▼
          Field             location_score      model.predict(DataFrame)
          validation        and bedrooms        (Pipeline: imputation +
          (400 on failure)  are filled in       one-hot + LightGBM)
                                                     │
                                                     ▼
                                    Price clipped to 20–300 € + 80 % range
                                                     │
                                                     ▼
                                               JSON response
```

On startup, the app checks the SHA-256 hashes in `model/SHA256SUMS` before opening the pickle (a pickle can execute code). If any hash does not match, the app does not start.

## 4. Run locally

### Requirements

- Python 3.12 (the model does not load on 3.10). Check with `python3 --version` or, on Windows, `py -3.12 --version`.
- Git.

### Quick option: a single script (macOS, Linux and Windows with Git Bash)

Open a terminal (on Windows, **Git Bash**) and paste this. It clones the repository, creates the virtual environment, installs the dependencies and starts the API at http://127.0.0.1:5000:

```bash
git clone https://github.com/bgranda/PRODUCTIVIZACION_GRUPO_4.git && cd PRODUCTIVIZACION_GRUPO_4 && bash run_local.sh
```

If you already have the repository cloned, just run `bash run_local.sh` from its root. The first run installs everything; later runs only start the API. It needs Python 3.12 and Git. The script is at [`run_local.sh`](run_local.sh).

### Step by step (manual)

**1. Clone the repository**

```bash
git clone https://github.com/bgranda/PRODUCTIVIZACION_GRUPO_4.git
cd PRODUCTIVIZACION_GRUPO_4/API
```

Everything else is done inside `API/`.

**2. Create and activate a virtual environment**

macOS / Linux:

```bash
python3.12 -m venv .venv
source .venv/bin/activate
```

Windows (PowerShell):

```powershell
py -3.12 -m venv .venv
.venv\Scripts\activate
python --version   # should say 3.12.x
```

**3. Install the dependencies**

```bash
pip install -r requirements.txt
```

Versions are pinned (flask 3.1.3, gunicorn 23.0.0, lightgbm 4.7.0, scikit-learn 1.9.1, pandas 3.1.1, numpy 2.5.5, joblib 1.6.0, pytest 8.4.2). With other versions the `.pkl` may fail to load.

**4. Start the API**

```bash
python app.py
```

It listens on http://127.0.0.1:5000. On macOS/Linux you can also start it the same way as on Render (gunicorn does not work on Windows):

```bash
gunicorn app:app --bind 0.0.0.0:5000 --workers 1 --timeout 120
```

**5. Try it**

```bash
curl http://127.0.0.1:5000/health
# {"model_loaded": true, "status": "ok"}
```

Or open http://127.0.0.1:5000/ in the browser to use the interactive page.

**6. Run the tests**

```bash
python -m pytest -v
```

## 5. Endpoints

| Method | Route | Description |
|---|---|---|
| GET | `/` | Interactive web page (form that calls `POST /predict`) |
| GET | `/api` | List of routes as JSON |
| GET | `/health` | Service status |
| GET | `/neighbourhoods` | Valid neighbourhoods and property types |
| GET | `/neighbourhoods/<name>` | Neighbourhood info (path parameter) |
| GET | `/predict?...` | Prediction with query parameters |
| POST | `/predict` | Prediction with a JSON body |

### Input fields for `/predict`

| Field | Type | Valid values | Required |
|---|---|---|---|
| `neighbourhood` | text | Embajadores, Universidad, Palacio, Sol, Cortes, Justicia (case-insensitive) | Yes |
| `property_type` | text | Entire condo, Entire loft, Entire rental unit, Other | Yes |
| `accommodates` | integer | 1–2 | Yes |
| `beds` | integer | 1–2 | Yes |
| `bathrooms` | number | 1, 1.5, 2 | No (1) |
| `minimum_nights` | integer | 1–30 | Yes |
| `is_studio` | boolean | true / false | No (false) |
| `has_wifi`, `has_kitchen`, `has_air_conditioning`, `has_heating`, `has_washer`, `has_elevator`, `has_tv`, `has_workspace`, `has_dishwasher`, `has_self_check_in` | boolean | true / false (also 1/0, yes/no) | No (false) |

`location_score` and `bedrooms` are not sent: the API computes them (the first from the neighbourhood, the second is 0 if `is_studio` is true and 1 otherwise).

### Response codes

| Code | When |
|---|---|
| 200 | Successful request |
| 400 | Invalid field or body that is not JSON (`"error": "bad_request"`) |
| 404 | Non-existent route or neighbourhood (`"error": "not_found"`) |
| 405 | Method not allowed (e.g. `DELETE /predict`) |
| 500 | Internal error (logged) |

## 6. Request and response examples

Replace `BASE` with `http://127.0.0.1:5000` (local) or `https://madrid-airbnb-api.onrender.com` (Render).

**Status**

```bash
curl BASE/health
```

```json
{"model_loaded": true, "status": "ok"}
```

**Path parameter**

```bash
curl BASE/neighbourhoods/sol
```

```json
{"location_score": 4.889, "neighbourhood": "Sol"}
```

**JSON body (uses `API/body.json`)**

```bash
curl -X POST BASE/predict -H "Content-Type: application/json" -d @body.json
```

Response (shape only; values depend on the model):

```text
{
  "predicted_price_eur": <price>,
  "typical_range_eur": {"low": <price - 52.6>, "high": <price + 65.1>, "coverage": "80%"},
  "currency": "EUR",
  "unit": "per night",
  "disclaimer": "Precio orientativo para un primer anfitrión, no un precio exacto."
}
```

**Query parameters (can be pasted into the browser)**

```text
BASE/predict?neighbourhood=Sol&property_type=Entire%20loft&accommodates=2&beds=1&bathrooms=1&minimum_nights=3&is_studio=true&has_wifi=true
```

**Windows PowerShell**

```powershell
$body = Get-Content body.json -Raw
Invoke-RestMethod -Uri http://127.0.0.1:5000/predict -Method Post -ContentType "application/json" -Body $body
```

**400 error**

```bash
curl -X POST BASE/predict -H "Content-Type: application/json" -d '{"neighbourhood":"Atlantis"}'
```

```json
{"error": "bad_request", "message": "'neighbourhood' no válido. Opciones: ['Cortes', 'Embajadores', 'Justicia', 'Palacio', 'Sol', 'Universidad']"}
```

**404 error**

```bash
curl BASE/neighbourhoods/Narnia
```

```json
{"error": "not_found", "message": "Barrio 'Narnia' no encontrado.", "valid": ["Cortes", "Embajadores", "..."]}
```

> The `message` and `disclaimer` texts are returned by the API in Spanish.

More examples in [`examples/peticiones.json`](examples/peticiones.json).

## 7. Tests and CI (GitHub Actions)

`API/tests/test_api.py` uses a mocked model, so the tests need neither LightGBM nor the pickle. They check `/health`, the path parameter, `POST` and `GET /predict`, the clipping of the range to 20–300 €, seven 400-error cases, the web page, `/api`, and the 404 and 405 errors.

The workflow `.github/workflows/ci.yml` runs on every push and on every pull request to `main`:

1. Installs Python 3.12 and `API/requirements.txt` (with pip cache).
2. Verifies the model checksums (`sha256sum -c SHA256SUMS`).
3. Checks that the pickle is under 100 MB (GitHub's limit).
4. Runs `pytest`.
5. Starts the real API with gunicorn and tests `/health` and `POST /predict` with `body.json`.

**Team rule:** if CI is red, the PR is not merged, because Render most likely will not start either.

### Test video

Recording of the API tests (dry run and from the web page): [▶ Watch the test video](videos_tests/video-test-merged.mp4). The original recordings are in [`videos_tests/`](videos_tests/).

## 8. Deploying to Render

The configuration lives in `render.yaml` (at the root, because Render only reads the Blueprint there):

```yaml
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
```

### Option A: Blueprint (recommended)

1. Go to https://dashboard.render.com.
2. **New → Blueprint** → connect GitHub and choose `bgranda/PRODUCTIVIZACION_GRUPO_4`.
3. Render shows the `madrid-airbnb-api` service → **Apply**.

### Option B: Manual Web Service

1. **New → Web Service** → choose the repository.
2. Configure:

   | Setting | Value |
   |---|---|
   | Runtime | Python 3 |
   | Branch | `main` |
   | Root Directory | `API` (without this it cannot find `app.py`) |
   | Build Command | `pip install -r requirements.txt` |
   | Start Command | `gunicorn app:app --bind 0.0.0.0:$PORT --workers 1 --timeout 120` |
   | Instance Type | Free |
   | Health Check Path | `/health` |
   | Environment variable | `PYTHON_VERSION` = `3.12.3` |

3. **Create Web Service**. The first build takes a few minutes (it installs LightGBM, scikit-learn and pandas).

With Auto-Deploy, every merge into `main` redeploys. Full flow:

```text
feature branch → push → green CI → Pull Request → merge into main → Render redeploys
```

### Check the deployment

```bash
curl https://madrid-airbnb-api.onrender.com/health
curl -X POST https://madrid-airbnb-api.onrender.com/predict -H "Content-Type: application/json" -d @API/body.json
```

Common problems and fixes: see [`docs/runbook.md`](docs/runbook.md).

## 9. Environment variables

| Variable | Default | Use |
|---|---|---|
| `PYTHON_VERSION` | 3.12.3 (in `render.yaml`) | Python version on Render |
| `PORT` | 5000 locally | Port. On Render, Render sets it |
| `MODEL_DIR` | `API/model` | Model folder, in case it is moved |
| `SKIP_MODEL_LOAD` | unset | Tests only: does not load the real model |

## 10. The model

- **Type:** scikit-learn Pipeline (median imputation + one-hot) followed by a LightGBM regressor. All preprocessing lives inside `final-model.pkl`, so the API only calls `model.predict(DataFrame)`. There is no separate scaler.
- **Data:** Inside Airbnb, 1,209 listings from central Madrid (about 1.3 km around Puerta del Sol), snapshot of 17 Sep 2026. 967 training listings and 242 test listings.
- **Input:** 19 columns in a fixed order (see [`model/MODELO.en.md`](model/MODELO.en.md)).

| Metric (test, 242 listings) | MAE (EUR/night) |
|---|---|
| LightGBM (final) | 33.2 (95 % CI: 30.0–36.8) |
| Baseline (neighbourhood median) | 36.2 (32.8–40.1) |

An improvement of about €3 (8.4 %), Wilcoxon p = 0.008. R² ≈ 0.13. The 80 % range is about €118 wide and covered 85 % of the test cases.

## 11. Limitations

- Central Madrid only, 6 neighbourhoods, a single date.
- Listed prices, not the prices actually charged.
- It overestimates cheap listings and underestimates expensive ones. With June 2026 data the error rises to €42–50.
- It is guidance for a first-time host, not an exact price.
- On Render's free plan, a cold start takes 30–60 s.

## 12. Related documentation

- [`API/README.md`](API/README.md): API details.
- [`docs/runbook.md`](docs/runbook.md): run, test, deploy and troubleshoot.
- [`GIT_manual.md`](GIT_manual.md): how we worked with Git and GitHub (branches, commits, pull requests).
- [`model/MODELO.md`](model/MODELO.md) / [`model/MODELO.en.md`](model/MODELO.en.md): model card.
- [`notebooks/`](notebooks/): data sources, cleaning/EDA and training.

## 13. Credits and license

- **Team (Group 4):** Michael Arman Partovifar, Beatriz Granda Arroyo, David Cantolla and Ameerah Furjun
- **Model:** Partovifar, M. A. *Madrid Airbnb Price Helper*. https://github.com/mpartovifar/fairnight (MIT code).
- **Data:** Inside Airbnb, CC BY 4.0 license. No private or sensitive data is used.
