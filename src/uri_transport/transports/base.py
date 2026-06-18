"""Transport adapter protocol and shared helpers."""

from __future__ import annotations

from typing import Any, Protocol

from ..models import TransportRequest, TransportResponse

LOCAL_TRANSPORTS = frozenset({"", "local"})


class TransportAdapter(Protocol):
    name: str

    def call(self, request: TransportRequest) -> TransportResponse | None:
        """Return ``None`` when execution should stay in-process (local)."""
        ...


def profile_options(profile: dict[str, Any]) -> dict[str, Any]:
    raw = profile.get("options") or {}
    return dict(raw) if isinstance(raw, dict) else {}


def slim_context(context: dict[str, Any]) -> dict[str, Any]:
    skip = {"config", "runtime", "event_store", "state", "params"}
    slim = {k: v for k, v in context.items() if k not in skip}
    for key in ("request_id", "reply_to", "trace_id", "deadline_ms", "runtime_profile"):
        if key in context and key not in slim:
            slim[key] = context[key]
    return slim


def build_transport_request(
    *,
    transport: str,
    source_uri: str,
    resolved_uri: str,
    payload: dict[str, Any],
    context: dict[str, Any],
    profile: dict[str, Any],
) -> TransportRequest:
    call_uri = resolved_uri or source_uri
    timeout = float(profile_options(profile).get("timeout_ms", 30000)) / 1000.0
    return TransportRequest(
        transport=transport,
        source_uri=source_uri,
        resolved_uri=resolved_uri,
        call_uri=call_uri,
        payload=payload,
        context=context,
        profile=profile,
        timeout=timeout,
    )


def wrap_remote(
    source_uri: str,
    resolved_uri: str,
    transport: str,
    remote: dict[str, Any],
) -> dict[str, Any]:
    out: dict[str, Any] = {
        "ok": bool(remote.get("ok", True)),
        "uri": source_uri,
        "resolved_uri": resolved_uri,
        "transport": transport,
        "delegated": True,
        "result": remote.get("result", remote),
    }
    for key in ("error", "type", "operation", "params"):
        if key in remote:
            out[key] = remote[key]
    return out


def response_to_call_result(
    request: TransportRequest,
    response: TransportResponse,
) -> dict[str, Any]:
    if response.error_type:
        out: dict[str, Any] = {
            "ok": False,
            "uri": request.source_uri,
            "type": response.error_type,
            "error": response.error or "",
        }
        if request.resolved_uri:
            out["resolved_uri"] = request.resolved_uri
        if request.transport:
            out["transport"] = request.transport
        return out
    return wrap_remote(
        request.source_uri,
        request.resolved_uri,
        request.transport,
        response.body,
    )


__all__ = [
    "LOCAL_TRANSPORTS",
    "TransportAdapter",
    "build_transport_request",
    "profile_options",
    "response_to_call_result",
    "slim_context",
    "wrap_remote",
]
