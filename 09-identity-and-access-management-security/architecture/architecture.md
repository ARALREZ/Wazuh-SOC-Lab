# Project 09 — Architecture

## Purpose

Detect suspicious identity lifecycle and access-control activity in a central identity provider. The project uses a lab IdP such as Keycloak to study authentication anomalies, role changes, token/session abuse indicators and administrative actions.

## Telemetry sources

Keycloak audit/events, OAuth 2.0 and OpenID Connect flow metadata, MFA events, reverse-proxy logs and Wazuh.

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
        +--> project decoder/rules (100100–100109)
        +--> alerts and Dashboard
        |
        v
Analyst triage and evidence collection
        |
        +--> optional, separately validated response
```

## Detection scope

- Repeated authentication failures, credential-stuffing indicators and unusual login patterns.
- MFA enrolment, reset or bypass-related administrative events.
- Unexpected assignment of privileged roles or changes to client/service-account permissions.
- Unusual token issuance, refresh, revocation or client-credential activity where audit fields permit detection.
- Creation, disablement or privilege changes to users and service accounts.
- Correlation of identity-provider events with reverse-proxy or protected-application logs.

## Scope boundaries

Project 09 is provider-neutral in concept but initially uses a Linux-hosted lab identity provider such as Keycloak. It does not depend on Windows, Active Directory or Kerberos. Project 01 covers host SSH authentication; Project 09 covers central identity and application access policy.

## Data quality and security

- Validate timestamps, source identity and required event fields.
- Treat every alert field as untrusted input for response actions.
- Normalise identifiers consistently and document any lossy transformation.
- Bound event size, correlation windows and retained test data.
- Keep secrets, tokens, private keys and unredacted personal data out of Git.
- Preserve the Project 00 platform baseline and unrelated project configuration.

## Dependencies

Pin tool versions and document operating-system support before deployment. Separate required components from optional enrichment sources. A sensor or integration being installed is not proof that events reach the Manager.
