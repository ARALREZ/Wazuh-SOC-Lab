# Project 00 — Baseline Test Results

**Report date:** 2026-12-17 (historical sections retain their original dates)
**Repository revision observed before this validation:** `4cfac83161b2b07ddb8e9b7ab42a66db7ed1ea52`  
**Environment:** Wazuh 4.14.10-1; Ubuntu Server/Endpoint 24.04.5 LTS  
**Overall result:** PASS — baseline deployment validated

## 1. Environment and version verification

| Component | Host | Observed version | Result |
|---|---|---:|---|
| Wazuh Manager | my-server | 4.14.10-1 | PASS |
| Wazuh Indexer | my-server | 4.14.10-1 | PASS |
| Wazuh Dashboard | my-server | 4.14.10-1 | PASS |
| Filebeat | my-server | 7.10.2-2 | PASS |
| Wazuh Agent | my-agent | 4.14.10-1 | PASS |

The central Wazuh packages match exactly. The Agent version was explicitly checked against `EXPECTED_WAZUH_VERSION=4.14.10-1`.

The local `verify-wazuh-versions.sh` file SHA256 was:

```text
a46ed5ccc28d68b47330e242e57dba1789243fb7395e390219ef236c7ccdb874
```

Execution results:

- Manager role: PASS; central component versions match; Filebeat reported separately.
- Agent role: PASS; expected Wazuh version confirmed.

## 2. Service and connectivity validation

On `my-server`, `wazuh-manager`, `wazuh-indexer`, `wazuh-dashboard` and `filebeat` all returned `active` and `enabled`.

On `my-agent`, `wazuh-agent` returned `active` and `enabled`. Manager reported Agent `001` / `my-agent` as `Active`. The Agent's configured Manager endpoint was `192.168.122.178:1514/TCP`; `nc -zvw3` to that endpoint succeeded.

Observed Manager listeners were 443, 1514, 1515 and 55000. Indexer ports 9200 and 9300 were bound to loopback.

## 3. Package protection

`apt-mark showhold` confirmed:

- my-server: `filebeat`, `wazuh-dashboard`, `wazuh-indexer`, `wazuh-manager`.
- my-agent: `wazuh-agent`.

The Wazuh APT source was disabled on both VMs using the `WAZUH-SOC-LAB DISABLED` marker. This was an already-applied state and was verified in place. The hold-application script was reviewed but not rerun because the expected holds and disabled source were already active. The version-verification script was executed on both hosts.

Package holds protect the baseline from routine package operations; they are not an upgrade strategy. Any future upgrade must follow the coordinated procedure in [the version policy](../docs/05-version-pinning-and-upgrade-policy.md).

## 4. SSH event-ingestion smoke test

| Field | Result |
|---|---|
| Test run ID | `p00-ssh-ingestion-20261121T195001Z` |
| Source | Kali, 192.168.122.112 |
| Target | my-agent, 192.168.122.208 |
| Agent ID | 001 |
| Manager | my-server, 192.168.122.178 |
| Attempt | One authentication failure using nonexistent user `p00-smoke-invalid` |
| Agent log source | journald |
| Manager alerts | Built-in rule 5710 (two records) and 5503 (one record) |
| Result | PASS |

The Agent journal contained `Invalid user`, `authentication failure`, `Failed password` and connection-close messages. Corresponding events were found in Manager `alerts.json`, attributed to Agent 001 and source IP `192.168.122.112`.

Manager event timestamps were 2026-11-21 19:50:01.526 UTC (5710), 19:50:05.518 UTC (5503) and 19:50:07.520 UTC (5710). Agent journal timestamps were 20:50:01, 20:50:05, 20:50:07 and 20:50:08 at UTC+01:00.

Several log records came from one SSH connection. They are not separate password attempts.

Detailed sanitized record: [SSH event-ingestion evidence](../evidence/ssh-event-ingestion-2026-11-21.md).

## 5. FIM status — historical snapshot (2026-11-21)

The historical 2026-11-10 report confirms Manager-side detection of file creation (554), modification (550) and deletion (553) in the then-used test directory. Dashboard visibility was explicitly not verified in that evidence.

On 2026-11-21, the Agent Syscheck process and real-time Whodata engine were observed running, and the current configured path `/opt/wazuh-fim-lab/watch` was listed with `whodata` and `report_changes`. No new file-operation test was run during this Project 00 closeout; no new FIM PASS is claimed.

Historical evidence: [FIM validation — 2026-11-10](../evidence/fim-validation-2026-11-10.md).

## 6. Acceptance summary

| Project 00 acceptance criterion | Result |
|---|---|
| Component versions verified on both VMs | PASS |
| Services active; Agent 001 Active | PASS |
| Package hold implemented and confirmed, or explicitly rejected | PASS — holds confirmed |
| Fresh baseline SSH/event-ingestion evidence | PASS |
| README and STATUS aligned to the same date and status | PASS |

**Historical baseline conclusion (2026-11-21):** the infrastructure and baseline telemetry ingestion scope was validated. The current 2026-12-04 closeout results are documented in the addendum below. This Project 00 report does not certify Projects 01–05 detection or Active Response functionality.
## 7. Live FIM validation — 2026-12-04

**Test ID:** `p00-fim-live-20261204T091554Z`
**Agent:** `001` / `my-agent` / `192.168.122.208`
**Manager:** `my-server` / `192.168.122.178`
**Path:** `/opt/wazuh-fim-lab/watch/p00-fim-live-20261204T091554Z.txt`
**Mode:** Whodata

| Operation | Agent time (CET) | Manager timestamp (UTC) | Event | Rule | Result |
|---|---|---|---|---:|---|
| CREATE | 10:15:54 | 09:15:54.868 | `added` | 100030 | PASS |
| MODIFY | 10:17:25 | 09:17:25.630 | `modified` | 100030 | PASS |
| DELETE | 10:23:53 | 09:23:53.350 | `deleted` | 100030 | PASS |

The MODIFY alert recorded a size transition from 86 to 181 bytes and a
SHA256 transition from
`8bc26b8a472d79e275176b856fb2c194d61188ac24031b48684c7ed3d429c595` to
`5d1d865ff1feddfd7ea91e3b22c4f3d18af1031255aab5fe9fc88f9cea9e6f7e`.
The DELETE event retained the final SHA256 and Whodata audit identity
`aralrez`. The Agent shell verified `FILE_EXISTS=no` after deletion.

All three Manager alerts used rule `100030`, level 5. The rule belongs to
Project 03 and was not changed during Project 00 validation. The operator
confirmed all three events were visible in Dashboard. No Dashboard screenshot
was saved in the evidence directory.

A later repeat run, `p00-fim-live-20261204T094406Z`, is excluded from the
accepted evidence because DELETE occurred before the Manager MODIFY alert
was separately verified; no corresponding Manager/Dashboard records were
archived for that repeat.

Evidence: [FIM manifest](../evidence/fim-live-2026-12-04/evidence-manifest.md),
[Agent operations](../evidence/fim-live-2026-12-04/agent-fim-operations.md),
[Manager JSONL](../evidence/fim-live-2026-12-04/manager-fim-events.jsonl),
[Dashboard verification](../evidence/fim-live-2026-12-04/dashboard-verification.md).

## 8. Backup and staged restore — 2026-12-04

Tested file: `/var/ossec/etc/local_internal_options.conf` (320 bytes,
mode `0640`, owner `root:wazuh`).

Backup: `/var/ossec/backups/project00-backup-restore-20261204/`.

SHA256 for original, backup and restored staged copy:

`73252a6f47fff93d8ce62ca70a8f9196a216d5e09dc2228758fcf0b0ac77133f`

Backup creation, checksum validation, controlled modification of a separate
restore-test copy, restoration from backup, `cmp` comparison and verification
that the active file remained unchanged all passed. `wazuh-manager` remained
active. No service restart was performed. This was a staged restore test,
not a replacement of the active configuration.

Evidence: [backup/restore manifest](../evidence/backup-restore-2026-12-04/evidence-manifest.md).

## 9. Agent baseline checker regression — 2026-12-04

The corrected `scripts/verify-baseline.sh` passed `bash -n` and was executed
on Agent `my-agent`.

| Result | Count |
|---|---:|
| PASS | 20 |
| WARN | 0 |
| FAIL | 0 |
| Final result | PASS |

All five Agent processes were detected, including `wazuh-logcollector`.
The local and remote checker SHA256 values matched:

`9bbab339842044959af33b441770fd51957b72fd90a58b74a1bba446c98d158c`

Evidence: [Agent regression log](../evidence/baseline-2026-12-04/agent-verify-baseline.txt)
and [checker SHA256 record](../evidence/baseline-2026-12-04/checker-sha256.md).

## 10. Current acceptance summary — 2026-12-04

| Acceptance criterion | Result |
|---|---|
| Manager baseline validation | PASS — 26 PASS, 0 WARN, 0 FAIL (terminal result; raw log not archived) |
| Agent baseline validation | PASS — 20 PASS, 0 WARN, 0 FAIL |
| Agent 001 active and TCP/1514 connectivity | PASS |
| Live FIM CREATE on Agent and Manager | PASS |
| Live FIM MODIFY on Agent and Manager | PASS |
| Live FIM DELETE on Agent and Manager | PASS |
| Dashboard visibility for all three events | PASS — operator-confirmed; screenshot not archived |
| Manager FIM records archived | PASS — exactly three JSONL events |
| Backup and staged restore | PASS — active configuration not overwritten |
| Agent checker regression | PASS — 20 PASS, 0 WARN, 0 FAIL |
| Evidence checksums | PASS — all evidence manifests verified |

**Conclusion:** Project 00 closeout validation is complete for the defined
infrastructure baseline, live FIM telemetry, staged backup/restore and
baseline-checker regression scope. This does not certify the attack-specific
detection or Active Response projects. Documented evidence limitations are
that no Dashboard screenshot or raw Manager baseline-checker log was archived.


## 11. Validation results — 2026-12-17

### 11.1 Live FIM

**Test ID:** `p00-fim-dashboard-20261217T083700Z`

| Field | Result |
|---|---|
| Agent | 001 / my-agent |
| Manager | my-server |
| FIM mode | Whodata |
| Rule | 100030 |
| CREATE | PASS — `added`, 08:37:03 UTC |
| MODIFY | PASS — `modified`, 08:37:08 UTC |
| DELETE | PASS — `deleted`, 08:43:29 UTC |
| Manager JSONL validation | PASS — three events |
| Agent deletion check | PASS — file absent |
| SHA256 chain | PASS |

All Manager events identify Agent 001. The audit records identify
user `aralrez`. The modification event records a SHA256 transition;
the delete event retains the final SHA256.

Evidence: `../evidence/fim-live-2026-12-17/`.

Dashboard screenshots were intentionally excluded. Manager-side
alert generation is verified; authenticated visual Dashboard
visibility is not claimed.

### 11.2 Active configuration restore

**Test ID:** `p00-active-restore-20261217T081707Z`

| Check | Result |
|---|---|
| Original backup | PASS |
| Controlled canary modification | PASS |
| Active-path restore | PASS |
| SHA256 restored | PASS |
| File metadata | PASS |
| Manager restart | PASS |
| Agent 001 reconnection | PASS |
| Central services active | PASS |

The raw Manager test log was transferred to Fedora.

| Copy | SHA256 |
|---|---|
| Original Manager log | `004cb1acce29a82cebefd4f87bb0032a9c17b6d1a7eea3380aae73219c709d90` |
| Manager staging copy | Same |
| Fedora repository copy | Same |

The original, staging and destination hashes matched.

**Scope limitation:** `/var/ossec/etc/local_internal_options.conf`
contained comments only. No functional tuning directive was changed.
The test validates active-path restoration and service recovery,
not functional tuning rollback.

Evidence: `../evidence/active-restore-2026-12-17/`.

### 11.3 Indexer, Dashboard and API health

- Authenticated Indexer API requests returned HTTP 200.
- Cluster status: `green`.
- Nodes: 1.
- Active primary shards: 120.
- Unassigned shards: 0.
- Initializing shards: 0.
- Pending tasks: 0.
- Dashboard service: active.
- Dashboard HTTPS `/`: HTTP 302.
- Wazuh API listener: `127.0.0.1:55000`.
- Local unauthenticated API request: HTTP 401.
- Fedora direct TCP/55000 connection: refused.

HTTP 302 establishes endpoint reachability, not authenticated
application health. Authenticated Dashboard UI and Wazuh API plugin
integration were not visually verified and are not claimed as PASS.

Evidence:
- `../evidence/indexer-dashboard-health-2026-12-17/`
- `../evidence/network-hardening-2026-12-17/`
- `infrastructure-health-2026-12-17.md`

### 11.4 Overall 2026-12-17 assessment

| Acceptance item | Result |
|---|---|
| Live FIM CREATE/MODIFY/DELETE | PASS |
| Manager FIM alert records | PASS |
| Agent deletion verification | PASS |
| FIM evidence manifest and checksums | PASS — after checksum verification |
| Active Restore | PASS — limited scope |
| Raw Active Restore log transfer | PASS |
| Active Restore SHA256 | PASS |
| Authenticated Indexer health | PASS |
| Dashboard HTTP endpoint reachability | PASS — HTTP 302 |
| Authenticated Dashboard UI | NOT VERIFIED |
| Dashboard API plugin integration | NOT VERIFIED |
| Dashboard screenshots | INTENTIONALLY OMITTED |
| Upgrade/rollback exercise | NOT EXECUTED |

The 2026-12-17 results validate live FIM telemetry, active-path
configuration restore, Manager service recovery and Indexer health.
They do not establish authenticated visual Dashboard health or
functional tuning rollback.
