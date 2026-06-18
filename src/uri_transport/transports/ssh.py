"""SSH transport — HTTP endpoint alias to remote urisys nodes."""

from __future__ import annotations

from ..models import TransportRequest, TransportResponse
from .http import HttpAdapter


class SshAdapter:
    name = "ssh"

    def __init__(self, http: HttpAdapter | None = None):
        self._http = http or HttpAdapter()

    def call(self, request: TransportRequest) -> TransportResponse:
        endpoint = str(request.profile.get("endpoint") or "").strip()
        if endpoint.startswith("http://") or endpoint.startswith("https://"):
            ssh_request = TransportRequest(
                transport="http",
                source_uri=request.source_uri,
                resolved_uri=request.resolved_uri,
                call_uri=request.call_uri,
                payload=request.payload,
                context=request.context,
                profile={**request.profile, "endpoint": endpoint},
                timeout=request.timeout,
            )
            return self._http.call(ssh_request)
        return TransportResponse(
            ok=False,
            error_type="transport_not_implemented",
            error=f"ssh transport requires http(s) endpoint to remote urisys (got {endpoint!r})",
        )


__all__ = ["SshAdapter"]
