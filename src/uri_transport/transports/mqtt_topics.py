"""MQTT topic resolution for native broker round-trips."""

from __future__ import annotations

from typing import Any

from .base import profile_options


def parse_broker(broker: str) -> tuple[str, int]:
    """Parse ``tcp://host:port`` / ``host:port`` / ``host`` into ``(host, port)``."""
    raw = broker.strip()
    for prefix in ("tcp://", "mqtt://", "ssl://", "mqtts://"):
        if raw.startswith(prefix):
            raw = raw[len(prefix) :]
            break
    raw = raw.rstrip("/")
    if ":" in raw:
        host, _, port = raw.rpartition(":")
        return host or "127.0.0.1", int(port or 1883)
    return raw or "127.0.0.1", 1883


def resolve_mqtt_topics(profile: dict[str, Any], request_id: str) -> tuple[str, str, str]:
    """Return ``(publish_topic, response_topic, mode)`` for a native MQTT round-trip."""
    options = profile_options(profile)
    endpoint = str(profile.get("endpoint") or profile.get("topic") or "").strip()
    response = str(options.get("response_topic") or options.get("reply_to") or "").strip()
    if "{request_id}" in endpoint:
        pub = endpoint.replace("{request_id}", request_id)
        sub_template = response or endpoint.replace("/call/", "/response/")
        sub = sub_template.replace("{request_id}", request_id)
        return pub, sub, "legacy"
    base = endpoint.rsplit("/", 1)[0] if "/" in endpoint else endpoint
    reply_to = (response or f"{base}/response/{request_id}").replace("{request_id}", request_id)
    return endpoint, reply_to, "modern"


__all__ = ["parse_broker", "resolve_mqtt_topics"]
