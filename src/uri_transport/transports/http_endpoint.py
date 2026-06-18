"""HTTP endpoint normalization for transport profiles."""

from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Any

from .base import profile_options

DEFAULT_CALL_PATH = "/uri/call"


def normalize_base_url(value: str) -> str:
    text = str(value or "").strip().rstrip("/")
    if not text:
        raise ValueError("base_url is required")
    return text


def join_uri_call_path(base_url: str, path: str = DEFAULT_CALL_PATH) -> str:
    base = normalize_base_url(base_url)
    suffix = path if path.startswith("/") else f"/{path}"
    return f"{base}{suffix}"


@dataclass(frozen=True)
class HttpEndpoint:
    url: str

    @classmethod
    def from_profile(cls, profile: dict[str, Any]) -> HttpEndpoint:
        return cls(url=normalize_http_endpoint(profile))


def endpoint_from_profile(profile: dict[str, Any]) -> HttpEndpoint:
    return HttpEndpoint.from_profile(profile)


def _profile_base_url(profile: dict[str, Any]) -> str:
    options = profile_options(profile)
    return str(
        options.get("base_url")
        or os.environ.get("URISYS_HTTP_BRIDGE")
        or ""
    ).strip()


def normalize_http_endpoint(profile: dict[str, Any]) -> str:
    endpoint = str(profile.get("endpoint") or profile.get("url") or "").strip()
    base = _profile_base_url(profile).rstrip("/")
    if endpoint.startswith("http://") or endpoint.startswith("https://"):
        return endpoint
    if base and endpoint:
        path = endpoint if endpoint.startswith("/") else f"/{endpoint}"
        return join_uri_call_path(base, path)
    if base:
        return join_uri_call_path(base, DEFAULT_CALL_PATH)
    raise ValueError("http transport requires endpoint URL or options.base_url / URISYS_HTTP_BRIDGE")


__all__ = [
    "DEFAULT_CALL_PATH",
    "HttpEndpoint",
    "endpoint_from_profile",
    "join_uri_call_path",
    "normalize_base_url",
    "normalize_http_endpoint",
]
