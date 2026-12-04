# Project 07 — Architecture

## Purpose

Detect suspicious attempts to cross Linux privilege boundaries, including unexpected privileged execution, abuse of sudo, changes to SUID/SGID state, capability changes and modifications to sensitive privilege-control files.

## Telemetry sources

Auditd, journald, sudo logs, process/account metadata, file permissions, SUID/SGID and Linux capabilities.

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
        +--> project decoder/rules (100080–100089)
        +--> alerts and Dashboard
        |
        v
Analyst triage and evidence collection
        |
        +--> optional, separately validated response
```

## Detection scope

- Repeated sudo authentication failures and unusual privileged command execution.
- Unexpected changes to SUID/SGID bits or file ownership on monitored paths.
- Changes to Linux file capabilities using privileged administration tools.
- Unexpected membership changes in privileged groups or edits to sudoers policy.
- Suspicious execution context transitions, including unexpected UID/EUID changes where telemetry supports them.
- Correlation of multiple privilege-related events for the same account/process within a bounded interval.

## Scope boundaries

Project 07 focuses on privilege-boundary transitions and local privilege-escalation indicators. Project 04 remains responsible for credential-access detection around /etc/shadow. File-integrity baselines belong to Project 03; Project 07 consumes only the telemetry needed for privilege analysis.

## Data quality and security

- Validate timestamps, source identity and required event fields.
- Treat every alert field as untrusted input for response actions.
- Normalise identifiers consistently and document any lossy transformation.
- Bound event size, correlation windows and retained test data.
- Keep secrets, tokens, private keys and unredacted personal data out of Git.
- Preserve the Project 00 platform baseline and unrelated project configuration.

## Dependencies

Pin tool versions and document operating-system support before deployment. Separate required components from optional enrichment sources. A sensor or integration being installed is not proof that events reach the Manager.
