import json

import httpx


class AceStepProviderError(Exception):
    """Raised when ACE-Step rejects a request or returns an invalid response."""


class AceStepProvider:
    def __init__(self, base_url: str, api_key: str | None = None):
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key

    def _headers(self) -> dict:
        headers = {}
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"
        return headers

    def _post(self, path: str, payload: dict):
        try:
            response = httpx.post(
                f"{self.base_url}{path}",
                json=payload,
                headers=self._headers(),
                timeout=30.0,
            )
            response.raise_for_status()
            body = response.json()
        except (httpx.HTTPError, ValueError) as exc:
            raise AceStepProviderError("Could not communicate with ACE-Step.") from exc

        if not isinstance(body, dict) or body.get("code") != 200:
            message = body.get("error") if isinstance(body, dict) else None
            raise AceStepProviderError(message or "ACE-Step returned an invalid response.")
        return body.get("data")

    def submit_generation(self, payload: dict) -> dict:
        data = self._post("/release_task", payload)
        if not isinstance(data, dict) or not data.get("task_id"):
            raise AceStepProviderError("ACE-Step response did not include a task_id.")
        return data

    def query_generation(self, task_id: str) -> dict:
        data = self._post("/query_result", {"task_id_list": [task_id]})
        if not isinstance(data, list) or not data or not isinstance(data[0], dict):
            raise AceStepProviderError("ACE-Step returned no result for this task.")

        item = data[0]
        if item.get("task_id") != task_id:
            raise AceStepProviderError("ACE-Step returned a mismatched task result.")

        result = item.get("result")
        if isinstance(result, str) and result:
            try:
                item["result"] = json.loads(result)
            except json.JSONDecodeError as exc:
                raise AceStepProviderError("ACE-Step returned malformed task result JSON.") from exc
        return item
