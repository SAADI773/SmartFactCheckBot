
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_home_page():
    response = client.get("/")

    assert response.status_code == 200
    assert "SmartFactCheckBot" in response.text


def test_health_check():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_prediction():
    response = client.post(
        "/predict",
        json={
            "text": (
                "Scientists have announced a new technology "
                "for generating electricity."
            )
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["prediction"] in ["REAL", "FAKE"]
    assert 0 <= data["confidence"] <= 100
    assert isinstance(data["explanation"], str)
    assert isinstance(data["influential_tokens"], list)
    assert data["explainability_method"] == "LIME"


def test_short_text_validation():
    response = client.post(
        "/predict",
        json={"text": "Hi"}
    )

    assert response.status_code == 422
