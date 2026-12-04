# Project 10 — Architecture

## Purpose

Monitor cloud control-plane activity and identify suspicious API calls, identity and access-policy changes, exposed storage, security-group modifications and unusual administrative operations.

## Telemetry sources

AWS CloudTrail, IAM, S3, security groups, CloudWatch/EventBridge and Wazuh integration.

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
        +--> project decoder/rules (100110–100119)
        +--> alerts and Dashboard
        |
        v
Analyst triage and evidence collection
        |
        +--> optional, separately validated response
```

## Detection scope

- CloudTrail logging disabled, modified or made inaccessible.
- IAM policy, trust relationship, role or access-key lifecycle changes.
- S3 bucket public-access or encryption-policy changes.
- Security-group rules opened to broad or unexpected network ranges.
- Unusual regions, principals, API operations or failed authorisation patterns.
- Correlation of related cloud events using principal, account, resource and event identifiers.

## Scope boundaries

Project 10 focuses on cloud control-plane audit and configuration activity. Project 11 focuses on vulnerability and patch posture of assets. Use a dedicated low-privilege lab account; do not connect production cloud credentials to this lab.

## Data quality and security

- Validate timestamps, source identity and required event fields.
- Treat every alert field as untrusted input for response actions.
- Normalise identifiers consistently and document any lossy transformation.
- Bound event size, correlation windows and retained test data.
- Keep secrets, tokens, private keys and unredacted personal data out of Git.
- Preserve the Project 00 platform baseline and unrelated project configuration.

## Dependencies

Pin tool versions and document operating-system support before deployment. Separate required components from optional enrichment sources. A sensor or integration being installed is not proof that events reach the Manager.
