"""Resolver transport delegation — backward-compatible shim.

Implementation lives in :mod:`uri_transports`.
"""

from __future__ import annotations

from .transports import (
    MQTT_REQUEST_HOOK,
    delegate_transport_call,
    mqtt_available,
    mqtt_bridge_url,
    mqtt_broker_url,
    mqtt_native_request,
    normalize_http_endpoint,
    post_json,
    resolve_mqtt_topics,
)
from .transports.base import slim_context, wrap_remote as _wrap_remote

__all__ = [
    "delegate_transport_call",
    "mqtt_available",
    "mqtt_bridge_url",
    "mqtt_broker_url",
    "mqtt_native_request",
    "MQTT_REQUEST_HOOK",
    "normalize_http_endpoint",
    "post_json",
    "resolve_mqtt_topics",
    "_wrap_remote",
]
