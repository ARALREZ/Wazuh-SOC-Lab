# Project 10 — Detection Flow

## Event pipeline

1. Generate a controlled activity in the isolated lab.
2. Capture the original event at its native source.
3. Forward the event through the documented collector/Agent path.
4. Confirm receipt and parsing on the Wazuh Manager.
5. Apply built-in and project-specific rules from `100110–100119`.
6. Review alert fields, correlation context and false-positive conditions.
7. Register sanitised source and Manager evidence under `evidence/`.

## Planned detection scenarios

1. CloudTrail logging disabled, modified or made inaccessible.
2. IAM policy, trust relationship, role or access-key lifecycle changes.
3. S3 bucket public-access or encryption-policy changes.
4. Security-group rules opened to broad or unexpected network ranges.
5. Unusual regions, principals, API operations or failed authorisation patterns.
6. Correlation of related cloud events using principal, account, resource and event identifiers.

## Required event contract

For each scenario, document: event source, timestamp, host/Agent or cloud identity, principal, source/destination or resource identifier, relevant action, expected decoder, expected rule ID and severity, suppression/allow-list behaviour, correlation key and maximum time window. Fields not provided by a source must not be invented.

## Validation distinction

`wazuh-logtest` and local fixture tests validate parsing/rule logic against supplied input. They do not prove source telemetry, forwarding, live alert generation or response execution. Record those as separate validation layers.
