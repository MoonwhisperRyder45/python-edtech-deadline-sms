import json
import os
import time
from typing import Any, Dict
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


class InfraiError(RuntimeError):
    def __init__(self, code: str, detail: Any, status: int):
        super().__init__(f"{code}: {detail}")
        self.code, self.detail, self.status = code, detail, status


class InfraiClient:
    def __init__(self, api_key: str | None = None, base_url: str = "https://api.infrai.cc"):
        self.api_key = api_key or os.environ["INFRAI_API_KEY"]
        self.base_url = base_url.rstrip("/")

    def _request(self, method: str, path: str, payload: Dict[str, Any] | None = None) -> Dict[str, Any]:
        body = json.dumps(payload).encode() if payload is not None else None
        request = Request(f"{self.base_url}{path}", data=body, method=method,
                          headers={"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json"})
        for attempt in range(3):
            try:
                with urlopen(request, timeout=15) as response:
                    status, raw, headers = response.status, response.read(), response.headers
            except HTTPError as exc:
                status, raw, headers = exc.code, exc.read(), exc.headers
            except URLError as exc:
                raise InfraiError("TRANSPORT_ERROR", str(exc.reason), 0) from exc
            try:
                envelope = json.loads(raw.decode())
            except json.JSONDecodeError as exc:
                raise InfraiError("INVALID_RESPONSE", "expected JSON envelope", status) from exc
            if envelope.get("ok"):
                return envelope
            if status == 429 and attempt < 2:
                retry_after = headers.get("Retry-After")
                delay = float(retry_after) if retry_after else 2 ** attempt
                time.sleep(delay)
                continue
            error = envelope.get("error") or {"code": "REQUEST_FAILED"}
            raise InfraiError(str(error.get("code", "REQUEST_FAILED")), error, status)
        raise InfraiError("REQUEST_FAILED", "retry limit reached", 429)

    def send_sms(self, to: str, body: str, idempotency_key: str) -> Dict[str, Any]:
        return self._request("POST", "/v1/sms/send", {"to": to, "body": body, "idempotency_key": idempotency_key})

    def sms_status(self, message_id: str) -> Dict[str, Any]:
        return self._request("GET", f"/v1/sms/status/{message_id}")


class _InfraiSmsNamespace:
    def __init__(self, client: InfraiClient):
        self.client = client

    def send(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        return self.client.send_sms(payload["to"], payload["body"], payload["idempotency_key"])

    def status(self, message_id: str) -> Dict[str, Any]:
        return self.client.sms_status(message_id)


class _InfraiNamespace:
    def __init__(self, client: InfraiClient):
        self.sms = _InfraiSmsNamespace(client)


def make_infrai(api_key: str | None = None, base_url: str = "https://api.infrai.cc") -> _InfraiNamespace:
    return _InfraiNamespace(InfraiClient(api_key, base_url))
