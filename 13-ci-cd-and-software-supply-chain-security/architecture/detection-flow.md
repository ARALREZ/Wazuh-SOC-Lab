# Project 13 — Detection Flow

## Event pipeline

1. Generate a controlled activity in the isolated lab.
2. Capture the original event at its native source.
3. Forward the event through the documented collector/Agent path.
4. Confirm receipt and parsing on the Wazuh Manager.
5. Apply built-in and project-specific rules from `100140–100149`.
6. Review alert fields, correlation context and false-positive conditions.
7. Register sanitised source and Manager evidence under `evidence/`.

## Planned detection scenarios

1. Overly broad GitHub Actions token permissions and unsafe workflow triggers.
2. Secret exposure in repository content, workflow output or build logs (using synthetic canary secrets only).
3. Vulnerable or unpinned dependencies and compromised/untrusted third-party actions.
4. Container image findings and SBOM generation/validation.
5. Artifact digest mismatch, missing signature or invalid provenance attestation.
6. Policy-gate failures and auditable promotion/rollback of release artifacts.

## Required event contract

For each scenario, document: event source, timestamp, host/Agent or cloud identity, principal, source/destination or resource identifier, relevant action, expected decoder, expected rule ID and severity, suppression/allow-list behaviour, correlation key and maximum time window. Fields not provided by a source must not be invented.

## Validation distinction

`wazuh-logtest` and local fixture tests validate parsing/rule logic against supplied input. They do not prove source telemetry, forwarding, live alert generation or response execution. Record those as separate validation layers.
