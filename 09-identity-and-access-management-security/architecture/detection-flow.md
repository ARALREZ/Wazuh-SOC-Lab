# Project 09 — Detection Flow

## Event pipeline

1. Generate a controlled activity in the isolated lab.
2. Capture the original event at its native source.
3. Forward the event through the documented collector/Agent path.
4. Confirm receipt and parsing on the Wazuh Manager.
5. Apply built-in and project-specific rules from `100100–100109`.
6. Review alert fields, correlation context and false-positive conditions.
7. Register sanitised source and Manager evidence under `evidence/`.

## Planned detection scenarios

1. Repeated authentication failures, credential-stuffing indicators and unusual login patterns.
2. MFA enrolment, reset or bypass-related administrative events.
3. Unexpected assignment of privileged roles or changes to client/service-account permissions.
4. Unusual token issuance, refresh, revocation or client-credential activity where audit fields permit detection.
5. Creation, disablement or privilege changes to users and service accounts.
6. Correlation of identity-provider events with reverse-proxy or protected-application logs.

## Required event contract

For each scenario, document: event source, timestamp, host/Agent or cloud identity, principal, source/destination or resource identifier, relevant action, expected decoder, expected rule ID and severity, suppression/allow-list behaviour, correlation key and maximum time window. Fields not provided by a source must not be invented.

## Validation distinction

`wazuh-logtest` and local fixture tests validate parsing/rule logic against supplied input. They do not prove source telemetry, forwarding, live alert generation or response execution. Record those as separate validation layers.
