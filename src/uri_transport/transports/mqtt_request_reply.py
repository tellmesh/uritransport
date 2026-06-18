"""MQTT request/reply primitive — publish envelope and wait for one response."""

from __future__ import annotations

import json
from typing import Any, Callable

from .mqtt_client import MqttClient, default_mqtt_client_factory


class MqttRequestReply:
    def __init__(self, client_factory: Callable[..., MqttClient] | None = None):
        self._client_factory = client_factory or default_mqtt_client_factory

    def call(
        self,
        *,
        broker: str,
        pub_topic: str,
        sub_topic: str,
        body: dict[str, Any],
        timeout: float,
    ) -> dict[str, Any]:
        client = self._client_factory(
            broker=broker,
            pub_topic=pub_topic,
            sub_topic=sub_topic,
            body=body,
        )
        try:
            client.subscribe(sub_topic)
            client.publish(pub_topic, json.dumps(body).encode("utf-8"))
            return client.wait_for_response(sub_topic, timeout)
        finally:
            client.close()


def mqtt_native_request(
    *, broker: str, pub_topic: str, sub_topic: str, body: dict[str, Any], timeout: float
) -> dict[str, Any]:
    """Publish *body* to *pub_topic* and wait for one response on *sub_topic*."""
    return MqttRequestReply().call(
        broker=broker,
        pub_topic=pub_topic,
        sub_topic=sub_topic,
        body=body,
        timeout=timeout,
    )


__all__ = ["MqttRequestReply", "mqtt_native_request"]
