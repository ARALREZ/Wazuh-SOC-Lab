# Project 12 — Detection Flow

## Event pipeline

1. Generate a controlled activity in the isolated lab.
2. Capture the original event at its native source.
3. Forward the event through the documented collector/Agent path.
4. Confirm receipt and parsing on the Wazuh Manager.
5. Apply built-in and project-specific rules from `100130–100139`.
6. Review alert fields, correlation context and false-positive conditions.
7. Register sanitised source and Manager evidence under `evidence/`.

## Planned detection scenarios

1. Broken Object Level Authorization (BOLA/IDOR) indicators using controlled test object identities.
2. Broken Function Level Authorization and privilege boundary violations.
3. JWT validation failures, expired tokens, incorrect issuer/audience and suspicious token reuse indicators.
4. Mass assignment and unexpected writable-field patterns.
5. Unrestricted resource-consumption indicators such as repeated expensive requests or pagination abuse.
6. Sensitive API endpoint discovery, excessive errors and anomalous request sequences.

## Required event contract

For each scenario, document: event source, timestamp, host/Agent or cloud identity, principal, source/destination or resource identifier, relevant action, expected decoder, expected rule ID and severity, suppression/allow-list behaviour, correlation key and maximum time window. Fields not provided by a source must not be invented.

## Validation distinction

`wazuh-logtest` and local fixture tests validate parsing/rule logic against supplied input. They do not prove source telemetry, forwarding, live alert generation or response execution. Record those as separate validation layers.
