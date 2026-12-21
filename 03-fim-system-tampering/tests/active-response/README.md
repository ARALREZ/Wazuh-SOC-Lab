# Project 03 — Active Response Test Matrix

**Status:** PARTIALLY VALIDATED — one live canary quarantine/restore cycle passed on 2026-12-20; extended boundary and fault-injection checks remain open.  
**Wazuh:** 4.14.10-1 · **Agent:** `my-agent` / `001` · **Trigger:** `100038`.

## 1. Scope

Active Response is permitted only for rule `100038`. It accepts a canary file created directly inside `/opt/wazuh-fim-lab/watch`, with basename `p03-ar-canary-<id>.txt` and first-line marker `P03_AUTO_QUARANTINE_CANARY`.

Rules `100030–100037` retain their existing alert/manual-investigation behavior and are not Active Response triggers.

The command uses a stateless Wazuh 4.x `add`. `timeout_allowed=no`; restore is a separate manual utility operation.

## 2. Detection tests

| ID | Test | Expected | Retained result |
|---|---|---|---|
| R01 | Create correctly named and marked canary | Rule `100038` | PASS — live canary alert |
| R02 | Create ordinary file | Rule `100030`, not `100038` | PASS — recorded |
| R03 | Modify a canary | Rule `100030`, not `100038` | PASS — recorded |
| R04 | Delete a canary | Rule `100030`, not `100038` | PASS — recorded |
| R05 | Wrong canary filename | No `100038` | Not evidenced in the retained final package |
| R06 | Nested canary path | No `100038` | Not evidenced in the retained final package |
| R07 | File outside watch root | No `100038` | Not evidenced as a live rule-boundary test |
| R08 | Existing rules `100030–100037` retain expected behavior | No regression | Partial historical evidence; dedicated closeout check remains open |

The 2026-12-19 result report also records an ordinary-file deletion classified by `100030`. Do not relabel that row as the R05 wrong-filename test.

## 3. Adapter unit tests

| ID | Coverage | Retained result |
|---|---|---|
| A01–A24 | Protocol, malformed input, wrong rule/Agent/event, missing fields, invalid hash, path traversal, links/special files, marker/hash mismatch, replay, utility errors and audit destination | PASS; two executions recorded on 2026-12-19 |

These are unit tests. They do not prove that Wazuh execd invoked the adapter.

## 4. Quarantine utility tests

| ID | Test | Retained result |
|---|---|---|
| Q01 | Incorrect expected SHA256 | PASS |
| Q02 | Concurrent execution lock | PASS |
| Q03 | Atomic quarantine | PASS |
| Q04 | Manifest version 2 | PASS |
| Q05 | Restore | PASS |
| Q06 | JSONL audit | PASS |
| Q14–Q18 | Additional hardening/fault tests, including concurrent modification, audit failure, duplicate execution and restore failure | Not evidenced as a completed accepted suite |

Keep the earlier Q01–Q06 results distinct from the later Q14–Q18 plan. Do not imply the latter have passed.

## 5. End-to-end Active Response tests

| ID | Test | Retained result |
|---|---|---|
| E01 | Rule match with no AR trigger configured remains alert-only | Not evidenced in the final package |
| E02 | Wazuh-triggered adapter execution on Agent 001 | PASS — correlated alert ID and adapter JSONL audit |
| E03 | Successful quarantine; source absent | PASS |
| E04 | Alert, payload and manifest SHA256 agree | PASS |
| E05 | Adapter audit record exists for the alert | PASS |
| E06 | Manual restore | PASS |
| E07 | Restored file hash and captured metadata agree | PASS |
| E08 | Ordinary FIM event does not invoke adapter | Not evidenced as a dedicated closeout assertion |
| E09 | Existing P01/P02/P04/P05 Active Response configuration remains unchanged | Not evidenced by a complete before/after Manager configuration diff |

The accepted live run is `execd-20261220-002`; see [RESULTS-20261220.md](RESULTS-20261220.md).

## 6. Safety requirements

- Never attach this response to rules `100030–100037`.
- Never use `firewall-drop` for this scenario.
- Never quarantine outside the exact canary path and filename scope.
- Validate JSON, rule ID, Agent ID, event type, alert ID, path, marker and SHA256.
- Do not interpolate alert data into shell commands.
- Preserve the original quarantine utility and its audit/manifest protections.
- Never overwrite an existing restore destination.
- Keep the payload if restore or audit operations fail.
- Preserve unrelated project configurations.
- Do not interpret a FIM deletion alert caused by a quarantine move as an Active Response `delete`.

## 7. Acceptance boundary

The 2026-12-20 run demonstrates one live canary `add` → quarantine → explicit manual restore cycle. It does not certify every planned boundary/fault/cross-project check or automatic `delete`/restore behavior. Keep the project status IN PROGRESS until the remaining evidence gaps are completed or the accepted scope is formally narrowed and reviewed.
