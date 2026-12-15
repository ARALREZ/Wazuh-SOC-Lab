# Project 06 — Network Security Monitoring & Intrusion Detection

**Status:** IN PROGRESS — architecture and baseline validation.
**Wazuh:** 4.14.10
**Rule ID allocation:** 100060–100069

## 1. Objective

Build a practical Network Security Monitoring environment using:

- Suricata — network intrusion detection and EVE JSON telemetry.
- Zeek — network connection and protocol metadata.
- Wazuh Agent — log collection and forwarding.
- Wazuh Manager — custom detection, correlation and alerting.
- Wazuh Active Response — controlled temporary IP containment.

## 2. Lab topology

| Host | Role | Address |
|---|---|---|
| Fedora | Administration and Git | Host workstation |
| my-server | Wazuh Manager | 192.168.122.178 |
| my-agent | Suricata, Zeek, Wazuh Agent | 192.168.122.208 |
| Kali | Authorized test workstation | 192.168.122.112 |

Initial monitoring interface: enp1s0 on my-agent.

Initial scope: traffic to and from my-agent.
This does not claim visibility into the entire libvirt network.

## 3. Detection architecture

1. Network traffic reaches my-agent.
2. Suricata identifies network signatures and writes EVE JSON.
3. Zeek produces connection and protocol metadata.
4. Wazuh Agent collects the selected telemetry.
5. Wazuh Manager decodes and evaluates events.
6. Custom rules classify suspicious activity.
7. High-confidence correlation can trigger Active Response.
8. The analyst verifies containment and recovery.

## 4. Rule IDs

Reserved Project 06 range: 100060–100069.

Rule 100061 currently conflicts with an existing Project 05
Active Response configuration. It must not be reused until
rule ownership is reconciled.

No custom rule is accepted merely because its XML exists.

## 5. Active Response

Use the existing Wazuh firewall-drop command.

No custom quarantine scripts will be developed.

Expected lifecycle:

ALERT -> ADD -> FIREWALL DROP -> BLOCKED CONNECTION
      -> AUTOMATIC DELETE -> CONNECTION RESTORED

Only the approved high-confidence trigger may execute
Active Response.

## 6. Security constraints

- Preserve Projects 00–05.
- Do not replace complete ossec.conf files.
- Do not edit the default Wazuh ruleset.
- Back up active configurations before modification.
- Validate XML and Manager configuration before restarting.
- Never flush the firewall.
- Never automatically block trusted infrastructure.
- Distinguish synthetic tests from live telemetry.
- Do not store secrets in Git.

## 7. Completion requirements

- Suricata live telemetry confirmed.
- Zeek live telemetry confirmed.
- Agent-to-Manager event path verified.
- Custom XML rules validated.
- Positive, negative and boundary regression passed.
- Active Response ADD confirmed.
- Real firewall DROP confirmed.
- Connection blocked.
- Automatic DELETE confirmed.
- Firewall state and connection recovered.
- Evidence and SHA256 manifests retained.
- Documentation and Git diff reviewed.

## 8. Directory structure

See the architecture, configuration, testing and evidence
directories for the implementation and validation records.
