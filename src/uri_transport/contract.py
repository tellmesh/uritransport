"""Unified transport envelope and receipt contract across all 7 transports (UT-01)."""

from __future__ import annotations

import hashlib
import json
from typing import Any, Mapping, Sequence

from .transports.registry import DEFAULT_REGISTRY

TRANSPORT_CONTRACT_SCHEMA = "tellmesh.uritransport.contract/v1"
REQUIRED_TRANSPORTS: tuple[str, ...] = (
    "http",
    "mqtt",
    "ssh",
    "websocket",
    "nats",
    "serial",
    "usb",
)


def verify_registry_coverage(registry=DEFAULT_REGISTRY) -> dict[str, Any]:
    """Confirm all required transports are registered in the transport registry."""
    present = {name: registry.get(name).name for name in REQUIRED_TRANSPORTS}
    return {
        "schema": TRANSPORT_CONTRACT_SCHEMA,
        "transports": present,
        "count": len(present),
        "all_registered": all(name in present for name in REQUIRED_TRANSPORTS),
    }


def build_transport_receipt(
    *,
    transport: str,
    timeout_ms: int,
    retry_max: int,
    effects: Sequence[str],
    input_payload: Mapping[str, Any],
    output_payload: Mapping[str, Any] | None = None,
    error: str | None = None,
) -> dict[str, Any]:
    """Build a uniform deterministic receipt for any of the 7 transports."""
    key = (transport or "").lower()
    if key not in REQUIRED_TRANSPORTS:
        raise ValueError(f"unsupported transport: {transport!r}")
    if isinstance(timeout_ms, bool) or not isinstance(timeout_ms, int) or timeout_ms <= 0:
        raise ValueError("timeout_ms must be a positive integer")
    if isinstance(retry_max, bool) or not isinstance(retry_max, int) or retry_max < 0:
        raise ValueError("retry_max must be a non-negative integer")

    body: dict[str, Any] = {
        "schema": TRANSPORT_CONTRACT_SCHEMA,
        "transport": key,
        "timeout_ms": timeout_ms,
        "retry_max": retry_max,
        "effects": list(effects),
        "input": dict(input_payload),
        "output": dict(output_payload) if output_payload is not None else None,
        "error": error,
        "ok": error is None,
    }
    encoded = json.dumps(body, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    return {**body, "receipt_sha256": hashlib.sha256(encoded).hexdigest()}
