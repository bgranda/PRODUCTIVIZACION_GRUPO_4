"""Tests con un modelo simulado (no hace falta LightGBM ni el pickle real)."""
import os

os.environ["SKIP_MODEL_LOAD"] = "1"

import pytest  # noqa: E402

from app import COLUMNS, create_app  # noqa: E402


class FakeModel:
    def predict(self, df):
        assert list(df.columns) == COLUMNS and len(df) == 1
        return [120.0]


ART = {
    "model": FakeModel(),
    "neighbourhoods": {"Sol": 0.9, "Embajadores": 0.7},
    "property_types": ["Entire condo", "Entire loft", "Entire rental unit", "Other"],
    "lower": -55.0,
    "upper": 63.0,
}
VALID = {"neighbourhood": "Sol", "property_type": "Entire rental unit", "accommodates": 2,
         "beds": 1, "bathrooms": 1, "minimum_nights": 2, "is_studio": False, "has_wifi": True}


@pytest.fixture()
def client():
    return create_app(ART).test_client()


def test_health(client):
    r = client.get("/health")
    assert r.status_code == 200 and r.json["status"] == "ok"


def test_path_param(client):
    assert client.get("/neighbourhoods/sol").json["location_score"] == 0.9
    assert client.get("/neighbourhoods/Narnia").status_code == 404


def test_post_ok(client):
    r = client.post("/predict", json=VALID)
    assert r.status_code == 200
    assert r.json["predicted_price_eur"] == 120.0
    assert r.json["typical_range_eur"] == {"low": 65.0, "high": 183.0, "coverage": "80%"}


def test_get_query_ok(client):
    r = client.get("/predict", query_string={**VALID, "is_studio": "true", "has_wifi": "1"})
    assert r.status_code == 200


def test_range_clipped(client):
    art = {**ART, "lower": -500.0, "upper": 500.0}
    r = create_app(art).test_client().post("/predict", json=VALID)
    assert r.json["typical_range_eur"]["low"] == 20.0 and r.json["typical_range_eur"]["high"] == 300.0


@pytest.mark.parametrize("change", [
    {"neighbourhood": "Atlantis"}, {"property_type": "Castle"}, {"accommodates": 5},
    {"beds": 0}, {"bathrooms": 3}, {"minimum_nights": 99}, {"has_wifi": "maybe"},
])
def test_validation_errors(client, change):
    r = client.post("/predict", json={**VALID, **change})
    assert r.status_code == 400 and r.json["error"] == "bad_request"


def test_home_page(client):
    r = client.get("/")
    assert r.status_code == 200 and r.mimetype == "text/html"
    html = r.get_data(as_text=True)
    assert "Embajadores" in html and "Apartamento entero" in html and "Wifi" in html


def test_api_index(client):
    r = client.get("/api")
    assert r.status_code == 200 and "GET /health" in r.json["endpoints"]


def test_bad_json_and_routes(client):
    assert client.post("/predict", data="no json", content_type="application/json").status_code == 400
    assert client.get("/nope").status_code == 404
    assert client.delete("/predict").status_code == 405
