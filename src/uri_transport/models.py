"""Shared data models for resolver and transport layers."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class ResolvedTarget:
    """Logical URI resolved to a runtime target profile."""

    logical_uri: str
    resolved_uri: str
    operation: str | None
    target: str
    transport: str
    endpoint: str
    adapter: str | None
    options: dict[str, Any] = field(default_factory=dict)
    profile: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class TransportRequest:
    """Canonical remote delegation request."""

    transport: str
    source_uri: str
    resolved_uri: str
    call_uri: str
    payload: dict[str, Any]
    context: dict[str, Any]
    profile: dict[str, Any]
    timeout: float


@dataclass(frozen=True)
class TransportResponse:
    """Normalized adapter response before wrapping into runtime call result."""

    ok: bool
    body: dict[str, Any] = field(default_factory=dict)
    error_type: str | None = None
    error: str | None = None


__all__ = ["ResolvedTarget", "TransportRequest", "TransportResponse"]
