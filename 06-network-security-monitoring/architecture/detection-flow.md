# Project 06 — Detection Flow

## Event pipeline

1. Generate a controlled activity in the isolated lab.
2. Capture the original event at its native source.
3. Forward the event through the documented collector/Agent path.
4. Confirm receipt and parsing on the Wazuh Manager.
5. Apply built-in and project-specific rules from `100070–100079`.
6. Review alert fields, correlation context and false-positive conditions.
7. Register sanitised source and Manager evidence under `evidence/`.

## Planned detection scenarios

1. Port/service reconnaissance patterns and repeated connection attempts.
2. DNS anomalies, unusual query volume and suspicious domain indicators.
3. Suspicious HTTP methods, URI patterns and unusual user-agent behaviour.
4. TLS certificate, SNI and connection metadata anomalies.
5. Suricata signature alerts correlated with Zeek connection and protocol metadata.
6. Repeated or multi-stage activity grouped by a validated source/destination pair.

## Required event contract

For each scenario, document: event source, timestamp, host/Agent or cloud identity, principal, source/destination or resource identifier, relevant action, expected decoder, expected rule ID and severity, suppression/allow-list behaviour, correlation key and maximum time window. Fields not provided by a source must not be invented.

## Validation distinction

`wazuh-logtest` and local fixture tests validate parsing/rule logic against supplied input. They do not prove source telemetry, forwarding, live alert generation or response execution. Record those as separate validation layers.
