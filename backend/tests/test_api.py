from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health_endpoint_reports_backend_ready_but_provider_unconfigured():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {
        "status": "ok",
        "service": "sonix-backend",
        "music_generation": "not_configured",
    }


def test_generation_endpoint_does_not_fake_music_generation():
    response = client.post(
        "/api/v1/generations",
        json={"prompt": "A warm acoustic love song"},
    )

    assert response.status_code == 503
    assert response.json()["detail"]["code"] == "MUSIC_PROVIDER_NOT_CONFIGURED"


def test_generation_endpoint_rejects_empty_prompt():
    response = client.post(
        "/api/v1/generations",
        json={"prompt": ""},
    )

    assert response.status_code == 422
