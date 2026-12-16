# Project 06 — Response Policy

**Policy date:** 16.12.2026
**Default mode:** alert-only / passive monitoring.

## Default behaviour

P06 uses Zeek and Suricata to provide network telemetry and Wazuh local rules to identify selected network behaviours. Detection does not automatically imply containment. Current P06 rules are alert-only or internal `no_log` correlation helpers.

## Rule-level policy

| Rule ID | Detection | Response |
|---|---|---|
| `100062` | SSH SYN burst | Alert only; no Active Response |
| `100063` | Potential SSH network scan | Alert only; no Active Response |
| `100064` | High-rate SSH activity | Alert only; no Active Response |
| `100065` | DNS NXDOMAIN base | `no_log`; no Active Response |
| `100066` | DNS NXDOMAIN burst | Alert only; no Active Response |
| `100067` | HTTP 404 base | `no_log`; no Active Response |
| `100068` | HTTP 404 URI enumeration | Alert only; `firewall-drop` configuration remains disabled |
| `100070` | Zeek SSH base | Level 1, `no_log` |
| `100071` | Suricata SSH base | Level 1, `no_log` |
| `100069` | Cross-sensor SSH correlation | Level 5 alert; no Active Response; live validation pending |

## Containment

The existing `firewall-drop` Active Response entry associated with rule `100068` is retained but disabled:

```xml
<active-response>
  <disabled>yes</disabled>
  <command>firewall-drop</command>
  <location>local</location>
  <rules_id>100068</rules_id>
  <timeout>45</timeout>
</active-response>
```

This is a disabled configuration entry, not evidence of an operational containment workflow. No P06 firewall DROP, automatic delete, or access-recovery test is claimed.

## Trigger requirements for any future response

Do not enable automated blocking solely on an SSH scan, SYN burst, high-rate connection pattern, DNS NXDOMAIN burst, or HTTP 404 enumeration. A future response must have a justified detection threshold, explicit trusted-source exclusions, false-positive analysis, and an isolated test plan.

Before enabling an Active Response, verify the entire lifecycle: rule alert, Active Response ADD, actual firewall DROP, blocked connection, timeout/DELETE, and restored access. Keep the action scoped to the intended agent/source and preserve rollback access.

## Execution and validation

- P06 current status: no Active Response enabled.
- Do not add P06 responses to `100062–100071` without a new approved design and test evidence.
- P05 rule `100061` and its host-isolation configuration are separate and must not be modified as part of P06.

## Safety

- Prefer alerting over automatic containment when evidence is incomplete.
- Never describe the disabled `firewall-drop` entry as tested or operational.
- Do not alter the manager-wide response stack while closing P06 documentation.
