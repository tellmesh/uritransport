# Error Catalog — tellmesh/uritransport

Consumer error catalog required by `wellmanifest/logs`, derived from `src/uri_transport/contract.py` and transport adapters.

## Runtime Exceptions

| Message / Exception | Source | Summary |
| --- | --- | --- |
| `unsupported transport` | `src/uri_transport/contract.py` | Transport name is not in the supported 7-transport contract. |
| `timeout_ms must be a positive integer` | `src/uri_transport/contract.py` | Invalid transport timeout value. |
| `retry_max must be a non-negative integer` | `src/uri_transport/contract.py` | Invalid transport retry limit. |
| `local transport is in-process` | `src/uri_transport/transports/registry.py` | Requested remote adapter resolution for the in-process `local` transport. |
| `mqtt response timeout` | `src/uri_transport/transports/mqtt_client.py` | MQTT response timed out on the subscribed topic. |
| `base_url is required` | `src/uri_transport/transports/http_endpoint.py` | HTTP transport lacked an endpoint URL or `URISYS_HTTP_BRIDGE`. |
