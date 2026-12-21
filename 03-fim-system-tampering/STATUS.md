# Project 03 — Status

**Last updated:** 2026-12-21  
**Overall status:** IN PROGRESS — core FIM and manual quarantine validated; canary-scoped Active Response live path validated; extended acceptance evidence remains open.  
**Platform:** Wazuh 4.14.10-1; Manager `my-server`; Agent 001 `my-agent`.

## 1. Accepted capabilities

| Capability | Current result | Evidence / qualification |
|---|---|---|
| FIM and Who-data | Validated for the documented monitored paths and scenarios | Rules `100030–100037`; historical live Agent/Manager records |
| Sensitive-change correlation | Historical live validation recorded for `100034` | Same valid `audit_uid`, configured 300-second window |
| Manual quarantine utility | Validated in the lab | Restricted watch root, SHA256, manifest, audit, restore and metadata checks |
| Manual quarantine regression | 19 PASS, 0 SKIP, 0 FAIL on 2026-11-20 | Historical accepted run; see test-run report |
| Canary rule `100038` | Live Agent 001 → Manager alert validated | Test `execd-20261220-002`, alert ID `1797804859.724963` |
| Adapter unit tests | A01–A24 PASS, executed twice | Unit-test result; not by itself proof of a real Active Response invocation |
| Utility tests | Q01–Q06 PASS | Recorded 2026-12-19 results |
| Canary Active Response | One live quarantine cycle validated | Manager alert, adapter audit, payload/manifest and source absence correlated by alert ID |
| Manual restore | PASS for the 2026-12-20 canary | SHA256, device/inode, UID/GID, mode, size, mtime and ACL/xattr checks |

## 2. Active Response scope

The only accepted trigger is rule `100038`, level 12, for a newly added canary directly under `/opt/wazuh-fim-lab/watch`.

The Active Response command is `p03-auto-quarantine-canary`, executed locally on Agent 001. It invokes `p03-auto-quarantine-canary.py`, which validates the Wazuh 4.x message, rule/Agent/event identity, alert ID, path, filename, marker and SHA256 before invoking the existing quarantine utility.

The command is stateless and configured with `timeout_allowed=no`. There is no automatic Wazuh `delete` operation. Restore is manual, explicit and separately audited. Rules `100030–100037` do not trigger this response.

## 3. Latest live run — 2026-12-20

| Field | Recorded value |
|---|---|
| Test ID | `execd-20261220-002` |
| Manager alert | Rule `100038`, level 12 |
| Alert ID | `1797804859.724963` |
| Agent | `001` / `my-agent` |
| Canary path | `/opt/wazuh-fim-lab/watch/p03-ar-canary-execd-20261220-002.txt` |
| SHA256 | `fe9c2e61205b7a48c5f6562f06af9ff2f84c0abb02b575df292e5f1684a247c4` |
| Quarantine item | `/var/lib/wazuh-project03/quarantine/item.goiqpa0z` |
| Manifest | Version 2 |
| Source state | Absent after quarantine |
| Restore | PASS; original path and recorded metadata recovered |

The adapter audit records `accepted` and `quarantine_succeeded` for the same alert ID. The Manager also recorded rule `100030` for the file deletion side effect caused by moving the canary into quarantine. This is not an Active Response `delete`.

The complete report and checksummed evidence are linked in [RESULTS-20261220.md](tests/active-response/RESULTS-20261220.md) and [the evidence register](evidence/README.md).

## 4. Open evidence gaps

The following planned checks are not accepted as PASS from the currently retained package:

- Active Response rule-boundary tests R05–R08 (wrong name, nested path, outside-root path and explicit preservation of the pre-existing FIM rule behavior);
- utility fault/concurrency tests Q14–Q18 (concurrent source modification, audit-write failure, concurrent duplicate, restore failure, and related hardening cases);
- cross-project Active Response preservation checks E01/E08/E09;
- full before/after Manager `ossec.conf` diff and an independent retained execd log extract;
- separate Manager-side evidence for the restore operation (Agent-side restore verification exists; no separate restore FIM event was found in the Manager capture).

These are evidence gaps, not claims that the implementation failed. Do not represent them as passed without new retained test output.

## 5. Change boundary

This documentation closeout does not modify:
- Manager or Agent runtime configuration;
- Wazuh rules or decoders;
- Active Response scripts or the manual quarantine utility;
- evidence payloads from the 2026-12-20 live run.

Operational changes require a separate reviewed change set and a backup before editing active configuration.
