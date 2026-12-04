# Project 07 — Detection Flow

## Event pipeline

1. Generate a controlled activity in the isolated lab.
2. Capture the original event at its native source.
3. Forward the event through the documented collector/Agent path.
4. Confirm receipt and parsing on the Wazuh Manager.
5. Apply built-in and project-specific rules from `100080–100089`.
6. Review alert fields, correlation context and false-positive conditions.
7. Register sanitised source and Manager evidence under `evidence/`.

## Planned detection scenarios

1. Repeated sudo authentication failures and unusual privileged command execution.
2. Unexpected changes to SUID/SGID bits or file ownership on monitored paths.
3. Changes to Linux file capabilities using privileged administration tools.
4. Unexpected membership changes in privileged groups or edits to sudoers policy.
5. Suspicious execution context transitions, including unexpected UID/EUID changes where telemetry supports them.
6. Correlation of multiple privilege-related events for the same account/process within a bounded interval.

## Required event contract

For each scenario, document: event source, timestamp, host/Agent or cloud identity, principal, source/destination or resource identifier, relevant action, expected decoder, expected rule ID and severity, suppression/allow-list behaviour, correlation key and maximum time window. Fields not provided by a source must not be invented.

## Validation distinction

`wazuh-logtest` and local fixture tests validate parsing/rule logic against supplied input. They do not prove source telemetry, forwarding, live alert generation or response execution. Record those as separate validation layers.
