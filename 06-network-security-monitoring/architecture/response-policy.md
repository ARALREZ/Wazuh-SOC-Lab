# Project 06 — Response Policy

## Current decision

**P06 Active Response is DISABLED.** All rules 100062–100071 are alert-only. No P06 firewall block or automated host-isolation action is accepted.

The firewall-drop configuration associated with rule 100068 remains disabled (disabled=yes, location=local, timeout=45). This is a configuration-state observation, not a tested firewall response. No P06 add, real firewall DROP, actual connection denial, automatic DELETE/expiry or restored-access cycle has been demonstrated.

P05 Host Isolation rule 100061 is outside P06 scope and must not be changed here.

## Trust boundaries

| Asset | Address | Reason |
|---|---|---|
| VM gateway / DNS resolver | 192.168.122.1 | Gateway and resolver dependency |
| Wazuh Manager | 192.168.122.178 | Management and detection control plane |
| Wazuh Agent | 192.168.122.208 | Monitored endpoint and sensor |

These addresses must remain outside any automatic block scope. Kali 192.168.122.112 is an authorised test source, not a universal malicious indicator.

## Candidate policy

A rule may be considered for automated response only if it represents high-confidence, source-specific and independently validated activity. A single informational scan signature or two SIDs on one Suricata flow are not sufficient.

Rule 100069 is experimental cross-sensor correlation, not an authorised response trigger. Its synthetic tests pass, but its live Manager alert remains unverified.

Before any future P06 response is considered, require independent sensor context, explicit source/destination scope, strict address parsing, allow-list enforcement, trusted infrastructure exclusions, malformed-input rejection, correct rule/Agent gating, duplicate/replay protection, bounded expiry and documented add/delete semantics.

## Mandatory acceptance sequence

1. Synthetic positive accepts only the intended rule ID and valid source.
2. Synthetic negatives reject wrong rule, wrong Agent, invalid/missing IP, protocol-family mismatch, trusted infrastructure, stale timestamp and replay.
3. Dry-run makes no firewall changes and records the planned action.
4. ADD creates the expected narrow firewall rule with bounded timeout.
5. DROP is confirmed by an actually denied controlled connection.
6. Management, gateway, Manager and Agent traffic remains available.
7. DELETE/expiry removes the firewall rule and is independently verified.
8. Recovery is confirmed by a fresh successful connection.
9. Add, deny, delete and recovery share a test ID and retained timestamps.

Do not claim Active Response success from a script message alone. Verify firewall state and real network behaviour. Never use global firewall flushes; define narrow rollback and preserve an out-of-band management path.

**Current status:** no P06 firewall block has been enabled or accepted. The full ADD/DROP/connection-denial/DELETE/recovery chain remains untested.
