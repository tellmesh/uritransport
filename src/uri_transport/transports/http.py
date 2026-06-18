"""HTTP transport adapter."""

from __future__ import annotations

import json
from typing import Any
from urllib import request

from ..models import TransportRequest, TransportResponse
from .base import slim_context
from .http_endpoint import normalize_http_endpoint

__all__ = ["HttpAdapter", "normalize_http_endpoint", "post_json"]


def post_json(url: str, body: dict[str, Any], *, timeout: float = 30) -> dict[str, Any]:
    data = json.dumps(body).encode("utf-8")
    req = request.Request(url, data=data, headers={"Content-Type": "application/json"}, method="POST")
    with request.urlopen(req, timeout=timeout) as resp:
        raw = resp.read().decode("utf-8")
        if not raw.strip():
            return {}
        parsed = json.loads(raw)
        return parsed if isinstance(parsed, dict) else {"result": parsed}


class HttpAdapter:
    name = "http"

    def call(self, request: TransportRequest) -> TransportResponse:
        endpoint = normalize_http_endpoint(request.profile)
        remote = post_json(
            endpoint,
            {"uri": request.call_uri, "payload": request.payload, "context": slim_context(request.context)},
            timeout=request.timeout,
        )
        return TransportResponse(ok=bool(remote.get("ok", True)), body=remote)
