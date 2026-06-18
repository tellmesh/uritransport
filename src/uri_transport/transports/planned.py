"""Planned transport adapters — registered stubs until full implementation."""

from __future__ import annotations

from ..models import TransportRequest, TransportResponse


class PlannedTransportAdapter:
    """Reserved transport name with explicit not-implemented response."""

    name: str

    def __init__(self, name: str, *, hint: str | None = None):
        self.name = name
        self._hint = hint or f"{name} transport is reserved; use http or mqtt for edge delegate"

    def call(self, request: TransportRequest) -> TransportResponse:
        return TransportResponse(
            ok=False,
            error_type="transport_planned",
            error=self._hint,
        )


class WebSocketAdapter(PlannedTransportAdapter):
    def __init__(self):
        super().__init__("websocket")


class NatsAdapter(PlannedTransportAdapter):
    def __init__(self):
        super().__init__("nats")


class SerialAdapter(PlannedTransportAdapter):
    def __init__(self):
        super().__init__("serial", hint="serial transport is reserved; configure USB/serial bridge via http endpoint")


class UsbAdapter(PlannedTransportAdapter):
    def __init__(self):
        super().__init__("usb", hint="usb transport is reserved; configure device bridge via http endpoint")


__all__ = [
    "NatsAdapter",
    "PlannedTransportAdapter",
    "SerialAdapter",
    "UsbAdapter",
    "WebSocketAdapter",
]
