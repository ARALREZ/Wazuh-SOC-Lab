# Project 03 — Active Response Test Plan

**Status:** PLANNED
**Wazuh version:** 4.14.10-1
**Agent:** my-agent / 001
**Rule:** 100038
**Response:** Stateless canary quarantine

## 1. Scope

Active Response is permitted only for rule 100038.

Allowed directory:
/opt/wazuh-fim-lab/watch

Allowed filename:
p03-ar-canary-<unique-id>.txt

Required first line:
P03_AUTO_QUARANTINE_CANARY

Rules 100030-100037 retain their existing behavior.
They must never trigger this quarantine response.

The existing manual quarantine utility remains the
file containment mechanism.

## 2. Rule 100038 tests

| ID | Test | Expected |
|---|---|---|
| R01 | Create correctly named canary | Rule 100038 |
| R02 | Create ordinary file | No 100038 |
| R03 | Modify existing canary | No 100038 |
| R04 | Delete canary | No 100038 |
| R05 | Wrong filename | No 100038 |
| R06 | Nested canary directory | No 100038 |
| R07 | File outside watch root | No 100038 |
| R08 | Existing rules 100030-100037 | Unchanged behavior |

Perform both wazuh-logtest and live Agent-to-Manager tests.

## 3. Adapter tests

| ID | Test | Expected |
|---|---|---|
| A01 | Valid JSON add | Accept |
| A02 | Empty input | Reject |
| A03 | Invalid JSON | Reject |
| A04 | Unsupported protocol version | Reject |
| A05 | Command other than add | Reject |
| A06 | Wrong rule ID | Reject |
| A07 | Wrong Agent ID | Reject |
| A08 | Wrong event type | Reject |
| A09 | Missing alert ID | Reject |
| A10 | Missing path | Reject |
| A11 | Missing SHA256 | Reject |
| A12 | Invalid SHA256 | Reject |
| A13 | Outside-watch path | Reject |
| A14 | Path traversal | Reject |
| A15 | Symlink | Reject |
| A16 | Hardlink | Reject |
| A17 | FIFO or directory | Reject |
| A18 | Wrong filename | Reject |
| A19 | Missing canary marker | Reject |
| A20 | Hash mismatch | Reject |
| A21 | Duplicate/replay | No second quarantine |
| A22 | Missing quarantine utility | Controlled failure |
| A23 | Utility returns non-zero | Controlled failure |
| A24 | Audit log unavailable | Safe failure |

Every negative test must preserve the fixture or leave
a recoverable quarantine payload.

## 4. Quarantine hardening tests

| ID | Test | Expected |
|---|---|---|
| Q14 | Expected hash mismatch | No successful quarantine |
| Q15 | Concurrent source modification | Mismatch detected |
| Q16 | Audit-log write failure | No untracked success |
| Q17 | Concurrent duplicate execution | No duplicate action |
| Q18 | Restore failure | Payload retained |

Existing manual quarantine tests remain unchanged.

## 5. End-to-end Active Response tests

| ID | Test | Expected |
|---|---|---|
| E01 | Rule match without AR configured | Alert only |
| E02 | AR execution on Agent 001 | Adapter invoked |
| E03 | Successful quarantine | Source absent |
| E04 | Hash verification | Alert, payload and manifest agree |
| E05 | Audit verification | Correct JSONL record |
| E06 | Restore | Original file recovered |
| E07 | Post-restore verification | Hash and metadata agree |
| E08 | Ordinary FIM event | No AR execution |
| E09 | Existing P01/P02/P05 responses | Unchanged |

## 6. Wazuh 4.x protocol

Use the Active Response protocol for Wazuh 4.x.

Expected input:
- version 1
- command add
- parameters.alert.rule.id
- parameters.alert.agent.id
- parameters.alert.syscheck.event
- parameters.alert.syscheck.path
- parameters.alert.syscheck.sha256_after
- parameters.alert.id

This is a stateless response.
The adapter accepts add only.

## 7. Safety requirements

- Never connect the response to rules 100030-100037.
- Never use firewall-drop for this scenario.
- Never quarantine files outside the canary scope.
- Validate all JSON fields and filesystem objects.
- Never construct shell commands from alert input.
- Preserve the original quarantine utility protections.
- Verify SHA256 immediately before the atomic move.
- Preserve payload and manifest after failures.
- Do not overwrite an existing restore destination.
- Do not modify unrelated Active Response configuration.

Do not insert a manager Active Response trigger during
rule or offline adapter testing.

Add the dedicated command and trigger only after
all offline acceptance tests pass.

Do not use a manager-level disabled=yes switch to
temporarily suppress this one response: it can disable
Active Response globally for the agents.

## 8. Acceptance criteria

Project 03 Active Response can be accepted only after:

1. Rule 100038 positive and negative tests pass.
2. Existing rules 100030-100037 remain unchanged.
3. Adapter offline tests pass.
4. Quarantine hardening tests pass.
5. Manager configuration validates.
6. Live Active Response executes on Agent 001.
7. Actual canary quarantine succeeds.
8. Manifest, SHA256 and audit are verified.
9. Restore recovers the original file.
10. Evidence is retained and checksummed.

A wazuh-logtest PASS is not proof of Active Response.

## 9. Execution sequence

1. Documentation updates.
2. Add rule 100038.
3. XML and rule-ID validation.
4. Positive/negative wazuh-logtest.
5. Live FIM rule tests with no new AR trigger.
6. Implement adapter.
7. Adapter offline regression.
8. Harden quarantine utility.
9. Fault-injection and concurrency tests.
10. Add dedicated Manager AR command and trigger.
11. Validate configuration.
12. Execute live AR test.
13. Verify quarantine and restore.
14. Full regression and evidence closeout.
