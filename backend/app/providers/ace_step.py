import httpx


class AceStepProviderError(Exception):
    """Raised when ACE-Step rejects a request or returns an invalid response."""


class AceStepProvider:
    def __init__(self, base_url: str, api_key: str | None = None):
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key

    def submit_generation(self, payload: dict) -> dict:
        headers = {}
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"

        try:
            response = httpx.post(
                f"{self.base_url}/release_task",
                json=payload,
                headers=headers,
                timeout=30.0,
            )
            response.raise_for_status()
            body = response.json()
        except (httpx.HTTPError, ValueError) as exc:
            raise AceStepProviderError("Could not communicate with ACE-Step.") from exc

        if body.get("code") != 200 or not isinstance(body.get("data"), dict):
            message = body.get("error") or "ACE-Step returned an invalid response."
            raise AceStepProviderError(message)

        task_id = body["data"].get("task_id")
        if not task_id:
            raise AceStepProviderError("ACE-Step response did not include a task_id.")

        return body["data"]
