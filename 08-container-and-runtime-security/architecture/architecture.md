# Project 08 — Architecture

## Purpose

Monitor container runtime behaviour and identify risky container configuration, unexpected process execution, privilege misuse, namespace or mount anomalies, and suspicious access to host resources.

## Telemetry sources

Docker or Podman events, container runtime logs, Falco, Linux audit telemetry and Wazuh.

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
        +--> project decoder/rules (100090–100099)
        +--> alerts and Dashboard
        |
        v
Analyst triage and evidence collection
        |
        +--> optional, separately validated response
```

## Detection scope

- Privileged containers and dangerous Linux capabilities.
- Unexpected shells, package managers or administrative tools executed inside containers.
- Access to sensitive host paths, runtime sockets or mounted credentials.
- Unexpected container creation, execution, stop or restart activity.
- Suspicious changes to container runtime configuration and security options.
- Falco/runtime events correlated with host-side Wazuh telemetry.

## Scope boundaries

Project 08 covers runtime and workload behaviour. Image composition, dependency vulnerabilities and build provenance belong to Project 13; host-level privilege escalation belongs to Project 07. Kubernetes-specific control-plane detection is not assumed unless a Kubernetes environment is explicitly added and documented.

## Data quality and security

- Validate timestamps, source identity and required event fields.
- Treat every alert field as untrusted input for response actions.
- Normalise identifiers consistently and document any lossy transformation.
- Bound event size, correlation windows and retained test data.
- Keep secrets, tokens, private keys and unredacted personal data out of Git.
- Preserve the Project 00 platform baseline and unrelated project configuration.

## Dependencies

Pin tool versions and document operating-system support before deployment. Separate required components from optional enrichment sources. A sensor or integration being installed is not proof that events reach the Manager.
