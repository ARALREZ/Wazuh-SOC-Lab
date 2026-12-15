# Project 06 — Response Policy

## 1. Current decision

**P06 Active Response is DISABLED.** Rules `100062–100064` are alert-only. Rules `100065–100068` are reserved for future alert-only detections. Rule `100069` is only a possible high-confidence response candidate; it is not installed/authorised for response by this checkpoint.

No firewall-drop, host-isolation or external automation action is accepted as part of current P06 status.

## 2. Trust boundaries

The following infrastructure addresses must remain outside an automatic source-block scope:

| Asset | Address | Reason |
|---|---|---|
| VM gateway / DNS resolver | `192.168.122.1` | Gateway and resolver dependency |
| Wazuh Manager | `192.168.122.178` | Management and detection control plane |
| Wazuh Agent | `192.168.122.208` | Monitored endpoint and sensor |

Kali `192.168.122.112` is an authorised lab test source. It must not be hard-coded as a universal malicious indicator; source classification is test-specific.

## 3. Candidate rule policy

A rule may be considered for automated response only if it represents a high-confidence, source-specific and independently validated activity. A single informational scan signature or two SIDs on the same flow are not sufficient by themselves.

Rule `100069` may be considered only after:
- independently validated Suricata and Zeek context;
- explicit source and destination scope;
- strict address parsing and allow-list enforcement;
- exclusion of gateway, Manager, Agent and other management paths;
- malformed-input rejection;
- correct rule-ID and Agent-ID gating;
- duplicate/replay protection and bounded expiry;
- documented add/delete semantics and audit output.

## 4. Mandatory acceptance test sequence

1. Synthetic positive: candidate event is accepted only with the intended rule ID and valid source.
2. Synthetic negatives: wrong rule, wrong Agent, invalid IP, missing fields, IPv6/IPv4 mismatch, trusted infrastructure, stale timestamp and duplicate/replay are rejected.
3. Dry-run: no firewall state changes; structured audit records the planned action.
4. ADD: the expected narrow firewall rule appears with the exact source and bounded timeout.
5. DROP: a controlled connection from the test source is actually denied.
6. Boundary: management, gateway, Manager and Agent traffic stays available.
7. DELETE/expiry: the firewall rule is removed automatically and independently verified.
8. Recovery: the test source can establish the expected connection again.
9. Audit: add, deny, delete and recovery have a common test ID and retained timestamps.

Do not claim Active Response success from a script message alone. Verify the firewall rule and real network behaviour.

## 5. Recovery and fail-safe

- Do not use global firewall flushes.
- Use only a narrow, temporary test-source rule.
- Keep an out-of-band management path.
- Define rollback before ADD.
- If ADD/DELETE state is uncertain, disable the candidate response and restore connectivity manually using the documented narrow rollback.
- Preserve existing Manager services and unrelated container stack.

## 6. Current status

No P06 firewall block has been enabled or accepted. The full ADD/DROP/connection-denial/DELETE/recovery chain remains open. This is intentional and safer than enabling an unvalidated response.
