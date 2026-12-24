"""Tests for UT-01 unified transport contract."""

import pytest

from uri_transport.contract import (
    REQUIRED_TRANSPORTS,
    build_transport_receipt,
    verify_registry_coverage,
)


def test_default_registry_covers_all_seven_transports():
    cov = verify_registry_coverage()
    assert cov["all_registered"] is True
    assert cov["count"] == 7
    assert tuple(cov["transports"].keys()) == REQUIRED_TRANSPORTS


def test_uniform_receipt_across_all_transports():
    for name in REQUIRED_TRANSPORTS:
        ok_receipt = build_transport_receipt(
            transport=name,
            timeout_ms=5000,
            retry_max=2,
            effects=["network"] if name in {"http", "mqtt", "ssh", "websocket", "nats"} else ["device"],
            input_payload={"op": "ping"},
            output_payload={"pong": True},
        )
        assert ok_receipt["ok"] is True
        assert ok_receipt["transport"] == name
        assert len(ok_receipt["receipt_sha256"]) == 64

    err_receipt = build_transport_receipt(
        transport="mqtt",
        timeout_ms=1000,
        retry_max=0,
        effects=["network"],
        input_payload={"op": "pub"},
        error="timeout",
    )
    assert err_receipt["ok"] is False and err_receipt["error"] == "timeout"

    with pytest.raises(ValueError):
        build_transport_receipt(
            transport="carrier_pigeon", timeout_ms=100, retry_max=0, effects=[], input_payload={}
        )
