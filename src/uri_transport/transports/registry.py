"""Transport adapter registry and delegation orchestration."""

from __future__ import annotations

from typing import Any

from .base import (
    LOCAL_TRANSPORTS,
    TransportAdapter,
    build_transport_request,
    response_to_call_result,
)
from .http import HttpAdapter
from .mqtt import MqttAdapter
from .planned import NatsAdapter, SerialAdapter, UsbAdapter, WebSocketAdapter
from .ssh import SshAdapter
from .unsupported import UnknownTransportAdapter, UnsupportedAdapter

_DEFAULT_ADAPTERS: dict[str, TransportAdapter] = {
    "http": HttpAdapter(),
    "mqtt": MqttAdapter(),
    "ssh": SshAdapter(),
    "websocket": WebSocketAdapter(),
    "nats": NatsAdapter(),
    "serial": SerialAdapter(),
    "usb": UsbAdapter(),
    "unsupported": UnsupportedAdapter(),
}


class TransportRegistry:
    def __init__(self, adapters: dict[str, TransportAdapter] | None = None):
        self._adapters = dict(adapters or _DEFAULT_ADAPTERS)

    def register(self, adapter: TransportAdapter) -> None:
        self._adapters[adapter.name.lower()] = adapter

    def get(self, transport: str) -> TransportAdapter:
        key = (transport or "local").lower()
        if key in LOCAL_TRANSPORTS:
            raise KeyError("local transport is in-process")
        if key in self._adapters:
            return self._adapters[key]
        return UnknownTransportAdapter(key)

    def delegate(
        self,
        *,
        transport: str,
        source_uri: str,
        resolved_uri: str,
        payload: dict[str, Any],
        context: dict[str, Any],
        profile: dict[str, Any],
    ) -> dict[str, Any] | None:
        transport_key = (transport or "local").lower()
        if transport_key in LOCAL_TRANSPORTS:
            return None

        request = build_transport_request(
            transport=transport_key,
            source_uri=source_uri,
            resolved_uri=resolved_uri,
            payload=payload,
            context=context,
            profile=profile,
        )

        if context.get("dry_run"):
            return {
                "ok": True,
                "uri": source_uri,
                "resolved_uri": resolved_uri,
                "transport": transport_key,
                "delegated": True,
                "result": {
                    "dry_run": True,
                    "would_call": request.call_uri,
                    "transport": transport_key,
                },
            }

        try:
            adapter = self.get(transport_key)
            response = adapter.call(request)
            if response is None:
                return None
            return response_to_call_result(request, response)
        except Exception as exc:
            return {
                "ok": False,
                "uri": source_uri,
                "resolved_uri": resolved_uri,
                "transport": transport_key,
                "type": "transport_error",
                "error": str(exc),
            }


DEFAULT_REGISTRY = TransportRegistry()


def delegate_transport_call(
    *,
    transport: str,
    source_uri: str,
    resolved_uri: str,
    payload: dict[str, Any],
    context: dict[str, Any],
    profile: dict[str, Any],
    registry: TransportRegistry | None = None,
) -> dict[str, Any] | None:
    """Return a call result when delegated; ``None`` for local in-process execution."""
    reg = registry or DEFAULT_REGISTRY
    return reg.delegate(
        transport=transport,
        source_uri=source_uri,
        resolved_uri=resolved_uri,
        payload=payload,
        context=context,
        profile=profile,
    )


__all__ = ["DEFAULT_REGISTRY", "TransportRegistry", "delegate_transport_call"]
