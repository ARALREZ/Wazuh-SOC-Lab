# Deployment Status

Last updated: 2026-12-17

**Overall status: BASELINE, LIVE FIM AND ACTIVE-PATH RESTORE VALIDATED — AUTHENTICATED DASHBOARD UI/API INTEGRATION NOT VERIFIED**

Project 00 acceptance scope is the deployed platform, component versions, service health, Agent enrollment/connectivity, package protection and baseline SSH event ingestion. It does not certify the custom detections or Active Response scenarios in Projects 01–04.

## Milestones

| Step | Milestone | Status | Evidence |
|---:|---|---|---|
| 01 | Inventory and topology review | COMPLETE | Both VMs identified as Ubuntu 24.04.5 LTS; topology and IP addresses rechecked. |
| 02 | Remove the old Wazuh agent | COMPLETE | Historical reinstall record retained. |
| 03 | Remove the old Wazuh server stack | COMPLETE | Historical reinstall record retained. |
| 04 | Clean old Wazuh lab artifacts | COMPLETE | Historical cleanup record retained; Tracecat documentation preserved. |
| 05 | Verify the clean state | COMPLETE | Historical pre-install clean-state check retained. |
| 06 | Install the Wazuh all-in-one server | COMPLETE | Current package versions and all four services reverified on 2026-11-21. |
| 07 | Install the Wazuh agent | COMPLETE | Agent package version and service reverified on 2026-11-21. |
| 08 | Enroll and connect the agent | COMPLETE | Agent 001 (`my-agent`) reported `Active`; TCP/1514 connectivity passed. |
| 09 | SSH event-ingestion smoke test | COMPLETE — LIVE INGESTION | One controlled Kali-to-Agent authentication attempt was present in the Agent journal and Manager alerts. See [SSH evidence](evidence/ssh-event-ingestion-2026-11-21.md). |
| 10 | Real-time FIM validation | COMPLETE — LIVE MANAGER EVENTS | 2026-12-17 CREATE/MODIFY/DELETE verified under rule 100030; screenshots intentionally excluded and authenticated Dashboard UI not claimed. See [FIM evidence](evidence/fim-live-2026-12-17/). |
| 11 | Active configuration restore validation | COMPLETE — ACTIVE-PATH RESTORE, LIMITED SCOPE | 2026-12-17 restore, metadata, Manager restart and Agent reconnection passed; target file contained comments only. See [Active Restore evidence](evidence/active-restore-2026-12-17/). |
| 12 | Agent baseline checker regression | COMPLETE | Fresh Agent run: 20 PASS, 0 WARN, 0 FAIL; local and remote checker SHA256 matched. |
| 13 | Documentation and evidence synchronization | COMPLETE — 2026-12-17 | Project 00 documents and evidence register reconciled with the 2026-12-17 results. |

## Current version and package-hold baseline

| Package | Host | Installed version | Package hold |
|---|---|---:|---|
| `wazuh-manager` | `my-server` | `4.14.10-1` | CONFIRMED |
| `wazuh-indexer` | `my-server` | `4.14.10-1` | CONFIRMED |
| `wazuh-dashboard` | `my-server` | `4.14.10-1` | CONFIRMED |
| `filebeat` | `my-server` | `7.10.2-2` | CONFIRMED |
| `wazuh-agent` | `my-agent` | `4.14.10-1` | CONFIRMED |

Package holds were confirmed using `apt-mark showhold`:

- `my-server`: `filebeat`, `wazuh-dashboard`, `wazuh-indexer`, `wazuh-manager`.
- `my-agent`: `wazuh-agent`.

On both VMs, `/etc/apt/sources.list.d/wazuh.list` contains the Wazuh source disabled with the `WAZUH-SOC-LAB DISABLED` marker. These were pre-existing controls and were verified in place; the hold-application script was not rerun because the expected state was already active.

The version verification script was copied from the repository and executed on both hosts on 2026-11-21:

- Manager role: PASS; Manager, Indexer and Dashboard all `4.14.10-1`; Filebeat `7.10.2-2`.
- Agent role with `EXPECTED_WAZUH_VERSION=4.14.10-1`: PASS.
- Local script SHA256: `a46ed5ccc28d68b47330e242e57dba1789243fb7395e390219ef236c7ccdb874`.

This confirms the installed versions and present holds. It does not constitute an upgrade test.

## Service and network validation — 2026-11-21

On `my-server`, all of the following returned `active` and `enabled`:

- `wazuh-manager`
- `wazuh-indexer`
- `wazuh-dashboard`
- `filebeat`

Observed listeners:

| Port | Bind address | Purpose |
|---:|---|---|
| 443/TCP | `0.0.0.0` | Dashboard HTTPS |
| 1514/TCP | `0.0.0.0` | Agent event communication |
| 1515/TCP | `0.0.0.0` | Agent enrollment |
| 55000/TCP | `0.0.0.0` and `::` | Wazuh API |
| 9200/TCP | Loopback | Indexer API |
| 9300/TCP | Loopback | Indexer transport |

On `my-agent`, `wazuh-agent` returned `active` and `enabled`. Its configured Manager endpoint is `192.168.122.178:1514/TCP`; `nc -zvw3 192.168.122.178 1514` succeeded.

## Agent enrollment evidence

- Agent ID: `001`
- Agent name: `my-agent`
- Agent IP observed in the Manager enrollment log: `192.168.122.208`
- Manager agent list: `ID: 001, Name: my-agent, IP: any, Active`
- Agent configuration points to Manager `192.168.122.178`, TCP port `1514`.
- `/var/ossec/etc/client.keys` exists on the Agent. Never copy its contents into Git.

`IP: any` in the agent list is the displayed registration address in the captured output; the enrollment log separately confirms the requesting source IP. The important result is the `Active` status.

## Baseline SSH event-ingestion result

Test run: `p00-ssh-ingestion-20261121T195001Z`

- Source: Kali, `192.168.122.112`.
- Target: `my-agent`, `192.168.122.208`.
- Manager: `my-server`, `192.168.122.178`.
- Attempt: one SSH password-authentication attempt using the deliberately nonexistent user `p00-smoke-invalid`.
- Agent source: journald; the local journal recorded `Invalid user`, `authentication failure` and `Failed password`.
- Manager alert data: Agent 001 received the corresponding events. Built-in rule `5710` fired for the nonexistent user / failed password, and built-in rule `5503` recorded the PAM authentication failure.
- Result: PASS — the SSH event reached the Agent journal and was processed into Manager alert data.

The several log records are different messages from one SSH connection, not several independent password attempts. This smoke test does not validate Project 01 custom rules, correlation thresholds or firewall Active Response.

## Known observations and boundaries

- The Manager log contained Indexer `503` and missing-index `404` messages during the initial startup window. The captured output does not establish whether those warnings continued after startup. Re-check current Manager and Indexer health if they recur; do not mark them as an active fault based only on old startup messages.
- At the 2026-11-21 checkpoint, no new FIM file-operation test was performed. Subsequent live FIM tests on 2026-12-04 and 2026-12-17 are documented below.
- The server also hosts Tracecat/Temporal containers and volumes. Preserve them.
- Project 00 does not validate attack-specific rules or Active Response from Projects 01–04.
## 2026-12-04 closeout validation

### Baseline and regression

- Manager baseline checker: 26 PASS, 0 WARN, 0 FAIL (observed in the
  2026-12-04 Manager validation session).
- Agent baseline checker: 20 PASS, 0 WARN, 0 FAIL.
- Fresh Agent regression after the checker fix: 20 PASS, 0 WARN, 0 FAIL.
- Updated checker SHA256: `9bbab339842044959af33b441770fd51957b72fd90a58b74a1bba446c98d158c`.
- Agent process checks cover `wazuh-agentd`, `wazuh-logcollector`,
  `wazuh-syscheckd`, `wazuh-modulesd` and `wazuh-execd`.

### Live FIM

Test ID: `p00-fim-live-20261204T091554Z`; Agent `001`; path
`/opt/wazuh-fim-lab/watch/p00-fim-live-20261204T091554Z.txt`.
CREATE, MODIFY and DELETE alerts were received by Manager as `added`,
`modified` and `deleted`, respectively, under rule `100030` (Project 03).
The operator confirmed all three events were visible in Dashboard. A
Dashboard screenshot was not archived. No Project 03 rule or configuration
was changed.

Evidence: `evidence/fim-live-2026-12-04/`.

### Backup and staged restore

`/var/ossec/etc/local_internal_options.conf` was backed up and restored into
a separate staged test copy. Original, backup and restored copy matched
SHA256 `73252a6f47fff93d8ce62ca70a8f9196a216d5e09dc2228758fcf0b0ac77133f`. The active file was not overwritten; Manager remained
active and no service restart occurred.

Evidence: `evidence/backup-restore-2026-12-04/`.

### Closeout scope and limitations

Project 00 is complete for its defined baseline, telemetry-ingestion, live
FIM, staged backup/restore and checker-regression scope. This does not
certify the detection or Active Response scenarios in Projects 01–05. The
Dashboard confirmation is operator-reported without an archived screenshot;
the restore test was staged and did not replace the active configuration.


## 2026-12-17 closeout addendum

### Live FIM

Test `p00-fim-dashboard-20261217T083700Z` passed for CREATE,
MODIFY and DELETE. Manager retained three rule `100030` events
for Agent `001` in Whodata mode. Agent deletion verification passed.

Evidence: `evidence/fim-live-2026-12-17/`.

Dashboard screenshots were intentionally not collected. The
authenticated UI and Dashboard-to-Wazuh-API integration remain
unverified; HTTP 302 alone is not accepted as proof.

### Active Restore

Test `p00-active-restore-20261217T081707Z` passed for backup,
controlled comment modification, active-path restoration,
metadata verification, Manager restart and Agent reconnection.

Original Manager log, Manager staging copy and Fedora copy matched
SHA256:

`004cb1acce29a82cebefd4f87bb0032a9c17b6d1a7eea3380aae73219c709d90`

Scope limitation: the target file contained comments only.

Evidence: `evidence/active-restore-2026-12-17/`.

### Infrastructure health

The authenticated Indexer check returned `green`, 120 active primary
shards and zero unassigned shards. The API listener was restricted
to loopback. Dashboard HTTPS returned HTTP 302.

Authenticated Dashboard UI and API plugin integration were not
visually verified. Upgrade/rollback testing was not executed.

See `reports/infrastructure-health-2026-12-17.md`.
