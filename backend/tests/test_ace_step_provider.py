import httpx
import pytest

from app.providers.ace_step import AceStepProvider, AceStepProviderError


def test_provider_submits_task_and_sends_bearer_token(monkeypatch):
    captured = {}

    def handler(request):
        captured["url"] = str(request.url)
        captured["authorization"] = request.headers.get("Authorization")
        captured["payload"] = request.read()
        return httpx.Response(
            200,
            json={"code": 200, "data": {"task_id": "task-123", "status": "queued"}},
        )

    monkeypatch.setattr(httpx, "post", lambda *args, **kwargs: httpx.Client(
        transport=httpx.MockTransport(handler)
    ).post(*args, **kwargs))

    provider = AceStepProvider("https://ace.example/", "secret-token")
    result = provider.submit_generation({"prompt": "jazz"})

    assert result["task_id"] == "task-123"
    assert captured["url"] == "https://ace.example/release_task"
    assert captured["authorization"] == "Bearer secret-token"
    assert b'"prompt":"jazz"' in captured["payload"]


def test_provider_rejects_invalid_api_response(monkeypatch):
    class FakeResponse:
        def raise_for_status(self):
            return None

        def json(self):
            return {"code": 500, "error": "model unavailable"}

    monkeypatch.setattr(httpx, "post", lambda *args, **kwargs: FakeResponse())

    provider = AceStepProvider("https://ace.example")
    with pytest.raises(AceStepProviderError, match="model unavailable"):
        provider.submit_generation({"prompt": "jazz"})
