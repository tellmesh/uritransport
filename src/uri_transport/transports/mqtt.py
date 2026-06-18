"""MQTT transport adapter (native broker + HTTP bridge fallback)."""

from __future__ import annotations

import os
import uuid
from typing import Any

from ..models import TransportRequest, TransportResponse
from .base import profile_options, slim_context
from .http import post_json
from .mqtt_client import MQTT_REQUEST_HOOK, resolve_mqtt_hook
from .mqtt_request_reply import MqttRequestReply
from .mqtt_topics import resolve_mqtt_topics


def mqtt_bridge_url(profile: dict[str, Any]) -> str | None:
    options = profile_options(profile)
    url = str(options.get("bridge_url") or "").strip()
    return url or os.environ.get("URISYS_MQTT_BRIDGE_URL", "").strip() or None


def mqtt_broker_url(profile: dict[str, Any]) -> str | None:
    options = profile_options(profile)
    url = str(options.get("broker") or "").strip()
    return url or os.environ.get("URISYS_MQTT_BROKER", "").strip() or None


def _resolve_mqtt_available() -> bool | None:
    try:
        import uri_transport as transport_mod

        if "mqtt_available" in transport_mod.__dict__:
            value = transport_mod.__dict__["mqtt_available"]
            if callable(value):
                return bool(value())
            return bool(value)
    except Exception:
        pass
    return None


def mqtt_available() -> bool:
    override = _resolve_mqtt_available()
    if override is not None:
        return override
    if resolve_mqtt_hook() is not None:
        return True
    try:  # pragma: no cover
        import paho.mqtt.client  # noqa: F401

        return True
    except Exception:  # pragma: no cover
        return False


def mqtt_native_request(
    *, broker: str, pub_topic: str, sub_topic: str, body: dict[str, Any], timeout: float
) -> dict[str, Any]:
    from .mqtt_request_reply import mqtt_native_request as _native

    return _native(
        broker=broker,
        pub_topic=pub_topic,
        sub_topic=sub_topic,
        body=body,
        timeout=timeout,
    )


class MqttAdapter:
    name = "mqtt"

    def __init__(self, request_reply: MqttRequestReply | None = None):
        self._request_reply = request_reply or MqttRequestReply()

    def call(self, request: TransportRequest) -> TransportResponse:
        broker = mqtt_broker_url(request.profile)
        bridge = mqtt_bridge_url(request.profile)
        topic = str(request.profile.get("endpoint") or request.profile.get("topic") or "").strip()

        if broker:
            return self._call_native(request, broker=broker)
        if bridge:
            return self._call_bridge(request, bridge=bridge, topic=topic)
        return TransportResponse(
            ok=False,
            error_type="transport_config_error",
            error=(
                "mqtt transport requires options.broker (native) or "
                "options.bridge_url / URISYS_MQTT_BRIDGE_URL (http bridge)"
            ),
        )

    def _call_native(self, request: TransportRequest, *, broker: str) -> TransportResponse:
        if not mqtt_available():
            return TransportResponse(
                ok=False,
                error_type="transport_dependency_missing",
                error=(
                    "native mqtt transport requires paho-mqtt (pip install paho-mqtt) "
                    "or configure options.bridge_url for the HTTP bridge"
                ),
            )
        request_id = uuid.uuid4().hex
        pub_topic, sub_topic, mode = resolve_mqtt_topics(request.profile, request_id)
        if not pub_topic:
            return TransportResponse(
                ok=False,
                error_type="transport_config_error",
                error="mqtt transport requires endpoint topic (e.g. <base>/call/{request_id})",
            )
        envelope: dict[str, Any] = {
            "uri": request.call_uri,
            "payload": request.payload,
            "context": slim_context(request.context),
        }
        if mode == "modern":
            envelope = {"request_id": request_id, "reply_to": sub_topic, **envelope}
        remote = self._request_reply.call(
            broker=broker,
            pub_topic=pub_topic,
            sub_topic=sub_topic,
            body=envelope,
            timeout=request.timeout,
        )
        return TransportResponse(ok=bool(remote.get("ok", True)), body=remote)

    def _call_bridge(self, request: TransportRequest, *, bridge: str, topic: str) -> TransportResponse:
        remote = post_json(
            bridge,
            {
                "topic": topic,
                "uri": request.call_uri,
                "payload": request.payload,
                "context": slim_context(request.context),
                "qos": int(profile_options(request.profile).get("qos", 1)),
            },
            timeout=request.timeout,
        )
        return TransportResponse(ok=bool(remote.get("ok", True)), body=remote)


__all__ = [
    "MQTT_REQUEST_HOOK",
    "MqttAdapter",
    "mqtt_available",
    "mqtt_bridge_url",
    "mqtt_broker_url",
    "mqtt_native_request",
]
