import httpx
import pytest

from app.providers.ace_step import AceStepProvider, AceStepProviderError


def mock_post(monkeypatch, handler):
    def fake_post(url, **kwargs):
        request = httpx.Request("POST", url, headers=kwargs.get("headers"))
        response = handler(request, kwargs)
        response.request = request
        return response
    monkeypatch.setattr(httpx, "post", fake_post)


def test_provider_submits_task_and_sends_bearer_token(monkeypatch):
    captured = {}

    def handler(request, kwargs):
        captured["url"] = str(request.url)
        captured["authorization"] = request.headers.get("Authorization")
        captured["payload"] = kwargs["json"]
        return httpx.Response(
            200,
            json={"code": 200, "data": {"task_id": "task-123", "status": "queued"}},
        )

    mock_post(monkeypatch, handler)
    provider = AceStepProvider("https://ace.example/", "secret-token")
    result = provider.submit_generation({"prompt": "jazz"})

    assert result["task_id"] == "task-123"
    assert captured == {
        "url": "https://ace.example/release_task",
        "authorization": "Bearer secret-token",
        "payload": {"prompt": "jazz"},
    }


def test_provider_rejects_invalid_api_response(monkeypatch):
    def handler(request, kwargs):
        return httpx.Response(200, json={"code": 500, "error": "model unavailable"})

    mock_post(monkeypatch, handler)
    provider = AceStepProvider("https://ace.example")
    with pytest.raises(AceStepProviderError, match="model unavailable"):
        provider.submit_generation({"prompt": "jazz"})


def test_provider_queries_task_and_parses_result_json(monkeypatch):
    captured = {}

    def handler(request, kwargs):
        captured["url"] = str(request.url)
        captured["payload"] = kwargs["json"]
        return httpx.Response(
            200,
            json={
                "code": 200,
                "data": [{
                    "task_id": "task-123",
                    "status": 1,
                    "result": '[{"file": "/v1/audio?path=track.mp3"}]',
                }],
            },
        )

    mock_post(monkeypatch, handler)
    result = AceStepProvider("https://ace.example").query_generation("task-123")

    assert captured["url"] == "https://ace.example/query_result"
    assert captured["payload"] == {"task_id_list": ["task-123"]}
    assert result["status"] == 1
    assert result["result"][0]["file"] == "/v1/audio?path=track.mp3"
