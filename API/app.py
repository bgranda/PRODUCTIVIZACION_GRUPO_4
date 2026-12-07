"""API Flask - Madrid Airbnb Price Helper.

Recibe las características de un alojamiento del centro de Madrid y devuelve
un precio orientativo por noche (EUR) y un rango típico del 80 %.
"""
import hashlib
import json
import logging
import os
from pathlib import Path

import joblib
import pandas as pd
from flask import Flask, jsonify, render_template, request
from werkzeug.exceptions import HTTPException

BASE_DIR = Path(__file__).resolve().parent
MODEL_DIR = Path(os.environ.get("MODEL_DIR", BASE_DIR / "model"))

# Orden exacto de las 19 columnas que espera el Pipeline (ver MODELO.md)
COLUMNS = [
    "neighbourhood", "location_score", "property_type", "accommodates", "bedrooms",
    "is_studio", "beds", "bathrooms", "minimum_nights", "has_wifi", "has_kitchen",
    "has_air_conditioning", "has_heating", "has_washer", "has_elevator", "has_tv",
    "has_workspace", "has_dishwasher", "has_self_check_in",
]
AMENITIES = [c for c in COLUMNS if c.startswith("has_")]
PROPERTY_TYPES = ["Entire condo", "Entire loft", "Entire rental unit", "Other"]
BATHROOMS = [1, 1.5, 2]
PRICE_MIN, PRICE_MAX = 20.0, 300.0

# Textos en español para la página web de "/"
PROPERTY_TYPE_LABELS = {
    "Entire rental unit": "Apartamento entero",
    "Entire condo": "Piso en edificio (condo)",
    "Entire loft": "Loft",
    "Other": "Otro",
}
AMENITY_LABELS = {
    "has_wifi": "Wifi", "has_kitchen": "Cocina", "has_air_conditioning": "Aire acondicionado",
    "has_heating": "Calefacción", "has_washer": "Lavadora", "has_elevator": "Ascensor",
    "has_tv": "TV", "has_workspace": "Zona de trabajo", "has_dishwasher": "Lavavajillas",
    "has_self_check_in": "Llegada autónoma",
}

logging.basicConfig(level=logging.INFO)
log = logging.getLogger("airbnb-api")


class ValidationError(Exception):
    """Error de validación de la petición (HTTP 400)."""


# ----------------------------------------------------------------- carga ----
def verify_hashes(model_dir: Path) -> None:
    """Comprueba SHA256SUMS antes de cargar el pickle (un pickle puede ejecutar código)."""
    sums = model_dir / "SHA256SUMS"
    if not sums.exists():
        raise RuntimeError(f"Falta {sums}: no se puede verificar el modelo.")
    for line in sums.read_text().splitlines():
        if not line.strip():
            continue
        expected, name = line.split(maxsplit=1)
        name = name.strip().lstrip("*")
        path = model_dir / name
        if not path.exists():
            raise RuntimeError(f"Falta el fichero {name} listado en SHA256SUMS.")
        actual = hashlib.sha256(path.read_bytes()).hexdigest()
        if actual != expected:
            raise RuntimeError(f"Hash incorrecto para {name}: no se carga.")


def _find(obj, *keys):
    """Busca la primera clave existente en un dict (nivel superior o anidado un nivel)."""
    if isinstance(obj, dict):
        for k in keys:
            if k in obj:
                return obj[k]
        for v in obj.values():
            if isinstance(v, dict):
                for k in keys:
                    if k in v:
                        return v[k]
    return None


def load_neighbourhoods(meta: dict) -> dict:
    """Devuelve {barrio: location_score} aceptando dict o lista de objetos."""
    raw = _find(meta, "neighbourhoods", "neighborhoods", "barrios", "location_scores")
    if isinstance(raw, dict):
        return {str(k): float(v["location_score"] if isinstance(v, dict) else v) for k, v in raw.items()}
    if isinstance(raw, list):
        return {str(d["neighbourhood"]): float(d["location_score"]) for d in raw}
    raise RuntimeError("app-metadata.json: no encuentro los barrios con su location_score.")


def load_artifacts(model_dir: Path = MODEL_DIR) -> dict:
    verify_hashes(model_dir)
    model = joblib.load(model_dir / "final-model.pkl")
    meta = json.loads((model_dir / "app-metadata.json").read_text())
    rng = json.loads((model_dir / "prediction-range.json").read_text())
    lower = _find(rng, "lower_residual")
    upper = _find(rng, "upper_residual")
    if lower is None or upper is None:
        raise RuntimeError("prediction-range.json: faltan lower_residual / upper_residual.")
    return {
        "model": model,
        "neighbourhoods": load_neighbourhoods(meta),
        "property_types": _find(meta, "property_types") or PROPERTY_TYPES,
        "lower": float(lower),
        "upper": float(upper),
    }


# ------------------------------------------------------------ validación ----
def _as_bool(value, field):
    if isinstance(value, bool):
        return value
    if isinstance(value, (int, float)) and value in (0, 1):
        return bool(value)
    if isinstance(value, str):
        text = value.strip().lower()
        if text in ("true", "1", "yes", "si", "sí"):
            return True
        if text in ("false", "0", "no"):
            return False
    raise ValidationError(f"'{field}' debe ser true o false.")


def _as_int(value, field, lo, hi):
    try:
        number = float(value)
    except (TypeError, ValueError):
        raise ValidationError(f"'{field}' es obligatorio y debe ser un número.")
    if number != int(number) or not lo <= number <= hi:
        raise ValidationError(f"'{field}' debe ser un entero entre {lo} y {hi}.")
    return int(number)


def build_row(data: dict, art: dict) -> pd.DataFrame:
    """Valida la petición y construye la fila de 19 columnas para el modelo."""
    if not isinstance(data, dict):
        raise ValidationError("El cuerpo debe ser un objeto JSON.")

    barrios = {b.lower(): b for b in art["neighbourhoods"]}
    barrio_in = str(data.get("neighbourhood", "")).strip().lower()
    if barrio_in not in barrios:
        raise ValidationError(f"'neighbourhood' no válido. Opciones: {sorted(art['neighbourhoods'])}")
    barrio = barrios[barrio_in]

    ptype = data.get("property_type")
    if ptype not in art["property_types"]:
        raise ValidationError(f"'property_type' no válido. Opciones: {list(art['property_types'])}")

    is_studio = _as_bool(data.get("is_studio", False), "is_studio")
    try:
        bathrooms = float(data.get("bathrooms", 1))
    except (TypeError, ValueError):
        raise ValidationError("'bathrooms' debe ser un número.")
    if bathrooms not in BATHROOMS:
        raise ValidationError(f"'bathrooms' debe ser uno de {BATHROOMS}.")

    row = {
        "neighbourhood": barrio,
        "location_score": art["neighbourhoods"][barrio],   # calculado desde el barrio
        "property_type": ptype,
        "accommodates": _as_int(data.get("accommodates"), "accommodates", 1, 2),
        "bedrooms": 0 if is_studio else 1,                 # calculado desde is_studio
        "is_studio": int(is_studio),
        "beds": _as_int(data.get("beds"), "beds", 1, 2),
        "bathrooms": bathrooms,
        "minimum_nights": _as_int(data.get("minimum_nights"), "minimum_nights", 1, 30),
    }
    for amenity in AMENITIES:
        row[amenity] = int(_as_bool(data.get(amenity, False), amenity))
    return pd.DataFrame([row], columns=COLUMNS)


def predict_price(df: pd.DataFrame, art: dict) -> dict:
    """El Pipeline ya incluye el preprocesado: basta con model.predict(DataFrame)."""
    price = float(art["model"].predict(df)[0])
    price = min(max(price, PRICE_MIN), PRICE_MAX)
    low = min(max(price + art["lower"], PRICE_MIN), PRICE_MAX)
    high = min(max(price + art["upper"], PRICE_MIN), PRICE_MAX)
    return {
        "predicted_price_eur": round(price, 2),
        "typical_range_eur": {"low": round(low, 2), "high": round(high, 2), "coverage": "80%"},
        "currency": "EUR",
        "unit": "per night",
        "disclaimer": "Precio orientativo para un primer anfitrión, no un precio exacto.",
    }


# ------------------------------------------------------------------ app ----
def create_app(artifacts: dict | None = None) -> Flask:
    app = Flask(__name__)
    app.json.ensure_ascii = False
    art = artifacts if artifacts is not None else load_artifacts()
    app.config["ARTIFACTS"] = art
    log.info("Modelo cargado. Barrios: %s", sorted(art["neighbourhoods"]))

    @app.get("/")
    def home():
        """Página web interactiva que llama a POST /predict."""
        return render_template(
            "index.html",
            neighbourhoods=sorted(art["neighbourhoods"].items()),
            property_types=[(p, PROPERTY_TYPE_LABELS.get(p, p)) for p in art["property_types"]],
            amenities=[(a, AMENITY_LABELS[a]) for a in AMENITIES],
        )

    @app.get("/api")
    def index():
        return jsonify(
            service="Madrid Airbnb Price Helper",
            endpoints={
                "GET /": "página web interactiva",
                "GET /api": "esta lista de rutas",
                "GET /health": "estado del servicio",
                "GET /neighbourhoods": "barrios y tipos de propiedad válidos",
                "GET /neighbourhoods/<nombre>": "info de un barrio (parámetro en el path)",
                "GET /predict?neighbourhood=Sol&...": "predicción con parámetros en la query",
                "POST /predict": "predicción con cuerpo JSON",
            },
        )

    @app.get("/health")
    def health():
        return jsonify(status="ok", model_loaded=True)

    @app.get("/neighbourhoods")
    def list_neighbourhoods():
        return jsonify(neighbourhoods=sorted(art["neighbourhoods"]),
                       property_types=list(art["property_types"]))

    @app.get("/neighbourhoods/<name>")
    def neighbourhood_detail(name):
        match = {b.lower(): b for b in art["neighbourhoods"]}.get(name.strip().lower())
        if match is None:
            return jsonify(error="not_found", message=f"Barrio '{name}' no encontrado.",
                           valid=sorted(art["neighbourhoods"])), 404
        return jsonify(neighbourhood=match, location_score=art["neighbourhoods"][match])

    @app.get("/predict")
    def predict_query():
        df = build_row(request.args.to_dict(), art)
        return jsonify(predict_price(df, art))

    @app.post("/predict")
    def predict_body():
        data = request.get_json(silent=True)
        if data is None:
            raise ValidationError("El cuerpo debe ser JSON válido con Content-Type: application/json.")
        df = build_row(data, art)
        return jsonify(predict_price(df, art))

    @app.errorhandler(ValidationError)
    def handle_validation(err):
        return jsonify(error="bad_request", message=str(err)), 400

    @app.errorhandler(404)
    def handle_404(_):
        return jsonify(error="not_found", message="Ruta no encontrada."), 404

    @app.errorhandler(405)
    def handle_405(_):
        return jsonify(error="method_not_allowed", message="Método no permitido."), 405

    @app.errorhandler(Exception)
    def handle_500(err):
        if isinstance(err, HTTPException):
            return jsonify(error=err.name.lower().replace(" ", "_"), message=err.description), err.code
        log.exception("Error interno")
        return jsonify(error="internal_error", message="Error interno del servidor."), 500

    return app


# Gunicorn arranca con `gunicorn app:app`; los tests desactivan la carga real.
if os.environ.get("SKIP_MODEL_LOAD") != "1":
    app = create_app()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)), debug=False)
