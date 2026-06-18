"""Transport adapters for remote URI delegation."""

from .base import LOCAL_TRANSPORTS, TransportAdapter, slim_context, wrap_remote
from .http import HttpAdapter, normalize_http_endpoint, post_json
from .mqtt import (
    MQTT_REQUEST_HOOK,
    MqttAdapter,
    mqtt_available,
    mqtt_bridge_url,
    mqtt_broker_url,
    mqtt_native_request,
)
from .mqtt_topics import resolve_mqtt_topics
from .registry import DEFAULT_REGISTRY, TransportRegistry, delegate_transport_call

__all__ = [
    "DEFAULT_REGISTRY",
    "HttpAdapter",
    "LOCAL_TRANSPORTS",
    "MQTT_REQUEST_HOOK",
    "MqttAdapter",
    "TransportAdapter",
    "TransportRegistry",
    "delegate_transport_call",
    "mqtt_available",
    "mqtt_bridge_url",
    "mqtt_broker_url",
    "mqtt_native_request",
    "normalize_http_endpoint",
    "post_json",
    "resolve_mqtt_topics",
    "slim_context",
    "wrap_remote",
]
