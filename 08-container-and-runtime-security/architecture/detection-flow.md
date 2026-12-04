# Project 08 — Detection Flow

## Event pipeline

1. Generate a controlled activity in the isolated lab.
2. Capture the original event at its native source.
3. Forward the event through the documented collector/Agent path.
4. Confirm receipt and parsing on the Wazuh Manager.
5. Apply built-in and project-specific rules from `100090–100099`.
6. Review alert fields, correlation context and false-positive conditions.
7. Register sanitised source and Manager evidence under `evidence/`.

## Planned detection scenarios

1. Privileged containers and dangerous Linux capabilities.
2. Unexpected shells, package managers or administrative tools executed inside containers.
3. Access to sensitive host paths, runtime sockets or mounted credentials.
4. Unexpected container creation, execution, stop or restart activity.
5. Suspicious changes to container runtime configuration and security options.
6. Falco/runtime events correlated with host-side Wazuh telemetry.

## Required event contract

For each scenario, document: event source, timestamp, host/Agent or cloud identity, principal, source/destination or resource identifier, relevant action, expected decoder, expected rule ID and severity, suppression/allow-list behaviour, correlation key and maximum time window. Fields not provided by a source must not be invented.

## Validation distinction

`wazuh-logtest` and local fixture tests validate parsing/rule logic against supplied input. They do not prove source telemetry, forwarding, live alert generation or response execution. Record those as separate validation layers.
