"""MQTT client protocol and default factory for request/reply transport."""

from __future__ import annotations

import json
import threading
from typing import Any, Callable, Protocol

from .mqtt_topics import parse_broker

MQTT_REQUEST_HOOK: Callable[..., dict[str, Any]] | None = None


class MqttClient(Protocol):
    def publish(self, topic: str, payload: bytes) -> None: ...
    def subscribe(self, topic: str) -> None: ...
    def wait_for_response(self, topic: str, timeout: float) -> dict[str, Any]: ...
    def close(self) -> None: ...


class HookMqttClient:
    """Test seam client delegating to MQTT_REQUEST_HOOK."""

    def __init__(self, hook: Callable[..., dict[str, Any]], *, broker: str, pub_topic: str, sub_topic: str):
        self._hook = hook
        self._broker = broker
        self._pub_topic = pub_topic
        self._sub_topic = sub_topic
        self._body: dict[str, Any] | None = None

    def publish(self, topic: str, payload: bytes) -> None:
        self._body = json.loads(payload.decode("utf-8"))

    def subscribe(self, topic: str) -> None:
        return

    def wait_for_response(self, topic: str, timeout: float) -> dict[str, Any]:
        assert self._body is not None
        return self._hook(
            broker=self._broker,
            pub_topic=self._pub_topic,
            sub_topic=self._sub_topic,
            body=self._body,
            timeout=timeout,
        )

    def close(self) -> None:
        return


class PahoMqttClient:
    """Native paho-mqtt request/reply client."""

    def __init__(self, *, broker: str, pub_topic: str, sub_topic: str, body: dict[str, Any]):
        import paho.mqtt.client as mqtt  # pragma: no cover

        self._pub_topic = pub_topic
        self._sub_topic = sub_topic
        self._body = body
        self._received: dict[str, Any] = {}
        self._done = threading.Event()
        host, port = parse_broker(broker)
        try:
            self._client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
        except AttributeError:  # pragma: no cover
            self._client = mqtt.Client()
        self._client.on_connect = self._on_connect
        self._client.on_subscribe = self._on_subscribe
        self._client.on_message = self._on_message
        self._client.connect(host, port, keepalive=15)
        self._client.loop_start()

    def _on_connect(self, client, _userdata, _flags, _rc, *_a):
        client.subscribe(self._sub_topic)

    def _on_subscribe(self, client, _userdata, _mid, _reason_codes, *_a):
        client.publish(self._pub_topic, json.dumps(self._body))

    def _on_message(self, _client, _userdata, msg):
        try:
            parsed = json.loads(msg.payload.decode("utf-8"))
            self._received["data"] = parsed if isinstance(parsed, dict) else {"result": parsed}
        except Exception:
            self._received["data"] = {}
        self._done.set()

    def publish(self, topic: str, payload: bytes) -> None:
        return

    def subscribe(self, topic: str) -> None:
        return

    def wait_for_response(self, topic: str, timeout: float) -> dict[str, Any]:
        if not self._done.wait(timeout):
            raise TimeoutError(f"mqtt response timeout after {timeout}s on {self._sub_topic}")
        return self._received.get("data", {})

    def close(self) -> None:
        self._client.loop_stop()
        self._client.disconnect()


def resolve_mqtt_hook() -> Callable[..., dict[str, Any]] | None:
    try:
        import uri_transport as transport_mod

        if "MQTT_REQUEST_HOOK" in transport_mod.__dict__:
            return transport_mod.__dict__["MQTT_REQUEST_HOOK"]
    except Exception:
        pass
    return MQTT_REQUEST_HOOK


def default_mqtt_client_factory(
    *, broker: str, pub_topic: str, sub_topic: str, body: dict[str, Any]
) -> MqttClient:
    hook = resolve_mqtt_hook()
    if hook is not None:
        return HookMqttClient(hook, broker=broker, pub_topic=pub_topic, sub_topic=sub_topic)
    return PahoMqttClient(broker=broker, pub_topic=pub_topic, sub_topic=sub_topic, body=body)


__all__ = [
    "HookMqttClient",
    "MQTT_REQUEST_HOOK",
    "MqttClient",
    "PahoMqttClient",
    "default_mqtt_client_factory",
    "resolve_mqtt_hook",
]
