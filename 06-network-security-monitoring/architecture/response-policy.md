# Project 06 — Response Policy

## Default behaviour

Detection and alerting only.

## Containment

Use the existing Wazuh firewall-drop command.

Do not develop a custom quarantine executable.

## Trigger requirements

- A dedicated Project 06 rule.
- High-confidence correlated activity.
- Validated source IP.
- Exclusion of trusted and management addresses.
- Verified compatibility with firewall-drop input.

## Execution

- Location: local Agent.
- Command: firewall-drop.
- Initial test timeout: 120 seconds.
- Trigger: proposed rule 100069, subject to acceptance.

## Validation

1. Manager alert.
2. Active Response ADD.
3. Actual firewall DROP.
4. Failed connection from Kali.
5. Automatic DELETE.
6. DROP removal.
7. Successful connection after expiry.

## Safety

Never block the Manager, Agent, VM gateway or trusted
administration workstation.

Never flush the firewall.

No response is enabled before the complete negative,
boundary and recovery validation.
