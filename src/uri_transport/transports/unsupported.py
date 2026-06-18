"""Unsupported / unknown transport adapters."""

from __future__ import annotations

from ..models import TransportRequest, TransportResponse


class UnsupportedAdapter:
    name = "unsupported"

    def call(self, request: TransportRequest) -> TransportResponse:
        note = request.profile.get("note") or "transport unsupported on this platform"
        return TransportResponse(ok=False, error_type="transport_unsupported", error=str(note))


class UnknownTransportAdapter:
    def __init__(self, transport: str):
        self.name = transport

    def call(self, request: TransportRequest) -> TransportResponse:
        return TransportResponse(
            ok=False,
            error_type="transport_unknown",
            error=f"unknown transport: {request.transport}",
        )


__all__ = ["UnknownTransportAdapter", "UnsupportedAdapter"]
