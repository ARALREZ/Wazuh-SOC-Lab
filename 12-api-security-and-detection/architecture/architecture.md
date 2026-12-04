# Project 12 — Architecture

## Purpose

Detect abuse of API authentication and authorisation boundaries, object-level access controls, function-level permissions, input validation and resource-consumption limits using API-aware telemetry.

## Telemetry sources

API gateway/reverse-proxy logs, application audit events, JWT/OIDC metadata, rate-limit telemetry and Wazuh.

The initial implementation must define the event source, transport, parser/decoder, required fields, timestamp semantics, source identity and failure behaviour. Retain representative sanitised raw events before writing custom rules.

## Logical components

```text
Domain / lab activity
        |
        v
Native telemetry source / sensor
        |  structured events
        v
Collector or Wazuh Agent
        |  authenticated event forwarding
        v
Wazuh Manager
        |
        +--> built-in decoders and rules
        +--> project decoder/rules (100130–100139)
        +--> alerts and Dashboard
        |
        v
Analyst triage and evidence collection
        |
        +--> optional, separately validated response
```

## Detection scope

- Broken Object Level Authorization (BOLA/IDOR) indicators using controlled test object identities.
- Broken Function Level Authorization and privilege boundary violations.
- JWT validation failures, expired tokens, incorrect issuer/audience and suspicious token reuse indicators.
- Mass assignment and unexpected writable-field patterns.
- Unrestricted resource-consumption indicators such as repeated expensive requests or pagination abuse.
- Sensitive API endpoint discovery, excessive errors and anomalous request sequences.

## Scope boundaries

Project 12 focuses on API-specific semantics, identity and object/function authorisation. Project 02 covers general web request attack patterns such as SQLi, XSS and path traversal. A suspicious request is not proof that data was accessed or an operation succeeded.

## Data quality and security

- Validate timestamps, source identity and required event fields.
- Treat every alert field as untrusted input for response actions.
- Normalise identifiers consistently and document any lossy transformation.
- Bound event size, correlation windows and retained test data.
- Keep secrets, tokens, private keys and unredacted personal data out of Git.
- Preserve the Project 00 platform baseline and unrelated project configuration.

## Dependencies

Pin tool versions and document operating-system support before deployment. Separate required components from optional enrichment sources. A sensor or integration being installed is not proof that events reach the Manager.
