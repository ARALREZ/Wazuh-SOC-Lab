# Project 00 — Infrastructure Health Snapshot

**Report date:** 2026-12-17  
**Environment:** Wazuh 4.14.10-1; Ubuntu Server/Endpoint 24.04.5 LTS  
**Report type:** verified operational snapshot; not final project closeout.

## Executive result

The infrastructure baseline was operational during the 2026-12-17 verification. Wazuh Manager, Indexer, Dashboard and Filebeat were active after the controlled Manager restart. Agent `001` (`my-agent`) was active and reconnected. The Indexer authenticated successfully and reported cluster health `green`, 120 active primary shards and zero unassigned shards. The Dashboard HTTPS endpoint returned HTTP 302 from both the Manager and Fedora. Wazuh API TCP/55000 was bound to loopback and refused a direct connection from Fedora.

This snapshot does **not** close Project 00. Fresh FIM Dashboard screenshot evidence and a controlled upgrade/rollback exercise remain outstanding. Dashboard HTTP 302 is not treated as proof of authenticated application/plugin health.

## Topology and versions

| Host | Role | Address | OS |
|---|---|---|---|
| `my-server` | Manager, Indexer, Dashboard, Filebeat | `192.168.122.178` | Ubuntu 24.04.5 LTS |
| `my-agent` | Wazuh Agent 001 | `192.168.122.208` | Ubuntu 24.04.5 LTS |
| `kali` | Authorized lab test source | `192.168.122.112` | Kali Linux |
| `fedora` | Administration workstation | Observed previously as `172.16.62.231`; VM-side source in selected tests is `192.168.122.1` | Fedora |

| Component | Host | Version | Verification |
|---|---|---:|---|
| Wazuh Manager | my-server | 4.14.10-1 | package query, 2026-12-17 08:03 UTC |
| Wazuh Indexer | my-server | 4.14.10-1 | package query, authenticated health check |
| Wazuh Dashboard | my-server | 4.14.10-1 | package query, service and HTTP check |
| Filebeat | my-server | 7.10.2-2 | package query, service active |
| Wazuh Agent | my-agent | 4.14.10-1 | package query, service and enrollment check |

## Services and Agent

After the active-restore test and Manager restart, the following services reported `active`:

- `wazuh-manager`
- `wazuh-indexer`
- `wazuh-dashboard`
- `filebeat`
- `wazuh-agent` on `my-agent`

Manager reported Agent ID `001`, name `my-agent`, status `Active`. The Agent's configured Manager endpoint was `192.168.122.178:1514/TCP`; an independent `nc` connectivity check succeeded.

## Network exposure verification

| Port | Component | Observed bind | Result |
|---:|---|---|---|
| 443/TCP | Dashboard | `0.0.0.0` | Fedora TCP connected; HTTPS returned 302 |
| 1514/TCP | Agent events | `0.0.0.0` | Agent connectivity succeeded |
| 1515/TCP | Enrollment | `0.0.0.0` | Listener observed; source restriction should be reviewed separately |
| 55000/TCP | Wazuh API | `127.0.0.1` | Local HTTP 401; Fedora connection refused |
| 9200/TCP | Indexer REST | `[::ffff:127.0.0.1]` | Loopback only; authenticated local API succeeded |
| 9300/TCP | Indexer transport | `[::ffff:127.0.0.1]` | Loopback only |

Active API configuration: `host: ['127.0.0.1']`. Current file SHA256: `438441b9b7066db7f3f99559bc224238d3c53e39377de173e535071142fc7752`. This is the current configuration hash, not a backup hash. The current verification confirmed the effective state; it did not perform the original API bind change.

Dashboard configuration pointed to the local Wazuh API at `https://127.0.0.1:55000` and Indexer at `https://127.0.0.1:9200`.

## Indexer health

Authenticated calls to the Indexer succeeded using the existing admin credential from the protected installation archive; the credential was not displayed or changed.

- Cluster: `wazuh-cluster`.
- Status: `green`.
- Nodes: 1 data node / 1 cluster manager.
- Active primary shards: 120.
- Active shards: 120.
- Unassigned shards: 0.
- Initializing shards: 0.
- Pending tasks: 0.
- Shard activity: 100%.
- `.opendistro_security`: green.
- `.kibana_1`: green.

One `_cat/shards` query returned HTTP 400 because `expand_wildcards` was not accepted by that endpoint. The cluster and per-index health endpoints returned HTTP 200 and green; the 400 is recorded as a query-parameter mismatch, not a cluster fault.

## Dashboard health

`wazuh-dashboard` was active. Local and Fedora HTTPS requests to `/` returned HTTP 302. This confirms service-level reachability and redirect behavior. The authenticated Wazuh Dashboard UI and its API integration still require a human visual verification; the 302 response alone is not sufficient to mark that criterion complete.

## Active configuration restore

Test `p00-active-restore-20261217T081707Z` passed. The active file `/var/ossec/etc/local_internal_options.conf` was backed up, modified with a canary comment, restored to the same active path and verified.

- Original, backup and restored SHA256: `73252a6f47fff93d8ce62ca70a8f9196a216d5e09dc2228758fcf0b0ac77133f`.
- Modified canary SHA256: `4ac8e9fe7c3764e405082f4fb27a1a5dc976bb36b502b15451f141576ae31f72`.
- Original/restored metadata: UID:GID:mode:size `0:110:640:320` (`root:wazuh`, mode `0640`, 320 bytes).
- Manager restart: PASS.
- Agent 001 reconnection: PASS.
- All four central services: active.

Scope limitation: the file contained comments only, so the test validated active-path file restoration and service recovery but did not exercise restoration of a changed functional tuning directive. Raw log: `/var/ossec/backups/project00/active-restore-20261217T081707Z/test-results.log` on Manager; repository transfer and SHA256 manifest remain pending.

## Resource and operational observations

- Indexer node sample: heap 73%, reported RAM 98%, CPU 48%, load averages 1.87 / 2.63 / 2.76.
- Nearby host sample: 7.8 GiB RAM total, 2.7 GiB available, swap 1.8/4.0 GiB used.
- Disk allocation: 43.1 GB used of 97.8 GB; 54.7 GB available (44%).
- Indexer startup briefly logged Security-index initialization and shard availability errors around 08:02–08:04 UTC. At the authenticated check around 08:10 UTC the cluster was green with all 120 primary shards active. No index deletion or Security plugin repair was performed.
- Separate Indexer log warnings noted an unavailable auditlog default endpoint, a missing SQL datasource master key warning and a compliance salt warning. Review the auditlog configuration separately; these messages did not correspond to a red cluster in the captured health check.

## Open items — do not mark COMPLETE

1. Perform a fresh FIM CREATE/MODIFY/DELETE test with Manager JSONL and actual Dashboard screenshots. The first 2026-12-17 attempt aborted at a protected-file read (`PermissionError`) before any file operation; it is not evidence of FIM failure or success. Correct the read-only config check to use `sudo` while keeping file operations under `aralrez`.
2. Confirm authenticated Dashboard UI and Wazuh API plugin health visually.
3. Archive the raw Active Restore log from the Manager and generate `SHA256SUMS`.
4. Record the API configuration backup path and backup checksum if such a backup exists; the current file hash alone does not satisfy this evidence item.
5. Run upgrade/rollback only in isolated test VMs, with coordinated snapshots of Manager and Agent and regression checks. No upgrade/rollback execution is claimed here.
6. Review Indexer auditlog endpoint configuration and monitor RAM/heap/swap under representative workload.

## Evidence references

- `../evidence/active-restore-2026-12-17/`
- `../evidence/network-hardening-2026-12-17/`
- `../evidence/indexer-dashboard-health-2026-12-17/`

This is an interim infrastructure health snapshot. Update `STATUS.md`, `README.md`, `reports/test-results.md` and the evidence register together during final closeout after the remaining operational tests are complete.
