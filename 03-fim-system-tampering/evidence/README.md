# Project 03 — Evidence Register

**Register updated:** 2026-12-21  
**Scenario:** FIM, Who-data, System Tampering and Controlled Quarantine  
**Environment:** Wazuh 4.14.10-1; Manager `my-server`; Agent `my-agent` / ID `001`.

## Evidence policy

Keep evidence tied to a test ID and timestamp. Distinguish source logs, Manager alerts, adapter audit records, utility manifests, screenshots and operator summaries. A file's presence does not prove that its contents have been independently reviewed. Never commit `client.keys`, passwords, private keys, API tokens or other secrets.

The 2026-12-20 canary Active Response evidence is stored under:

`tests/active-response/evidence/adapter-execd-20261220-002/final-closeout-20261220/`

That `final-closeout-20261220` directory is the preferred evidence package for the accepted live canary run. The sibling `agent/` and `manager/` directories are retained earlier captures from the same test ID.

## 1. Existing FIM rule evidence

The root of `evidence/` contains the rule screenshots for `100030–100037`. The PNGs are historical evidence; inspect each image before using it as external portfolio proof.

| Rule | Evidence | Interpretation |
|---|---|---|
| `100030` | `100030-fim-baseline-manager.png` | General FIM event |
| `100031` | `100031_ssh_config_change.png` | Sensitive authentication/configuration change |
| `100032` | `100032-authorized-keys-change-agent.png` | SSH authorized-keys change |
| `100033` | `100033_cron_persistence.png` | Cron persistence change |
| `100034` | `100034-sensitive-change-correlation.png` | Sensitive-change correlation; confirm it is a real alert |
| `100035` | `100035_systemd_change.png` | Systemd persistence change |
| `100036` | `100036_critical_file_deletion.png` | Critical-file deletion; isolated test |
| `100037` | `100037_permissions_change.png` | Permission/ownership change; isolated test |

Historical raw evidence and quarantine utility evidence are indexed in `alerts/`, `whodata/`, `quarantine/` and `../reports/test-runs/`.

## 2. Manual quarantine evidence

The utility evidence in `evidence/quarantine/` includes the quarantine/restore audit extracts and screenshots `quarantine-01` through `quarantine-06`. The 2026-11-20 accepted regression report records 19 PASS, 0 SKIP and 0 FAIL. Earlier reports and the 2026-11-19 negative test remain historical snapshots; do not combine their counts as if they were one execution.

## 3. Canary Active Response evidence — test `execd-20261220-002`

| Evidence ID | Path under `final-closeout-20261220/` | What it establishes |
|---|---|---|
| P03-AR-01 | `manager-live/alert-100038.jsonl` | Manager alert for rule 100038, level 12, Agent 001, canary CREATE and alert ID |
| P03-AR-02 | `agent-live/adapter-audit.jsonl` | Adapter accepted and quarantined the same alert ID |
| P03-AR-03 | `agent-live/live-verification.json` | Source absent; quarantine item, payload SHA256 and manifest version verified |
| P03-AR-04 | `agent-live/quarantine-manifest.json` | Original path, SHA256 and metadata recorded in manifest version 2 |
| P03-AR-05 | `agent-live/payload.snapshot`, `payload-sha256.txt` | Retained payload and its digest |
| P03-AR-06 | `manager-live/alert-delete-100030.jsonl` | FIM delete event caused by moving the canary into quarantine; not an AR delete command |
| P03-AR-07 | `agent-restore/restore-verification.json` | Restored path, SHA256, device/inode, owner/group, mode, size, mtime and ACL/xattr checks |
| P03-AR-08 | `agent-restore/restore-utility-audit.log` | Separate utility restore audit record |
| P03-AR-09 | `manager-restore/p03-trigger-block.xml` | Captured command/trigger block for rule 100038 only |
| P03-AR-10 | `manager-restore/capture-summary.json` | Manager-side inventory summary and restore-alert limitation |

Key identifiers:
- Test ID: `execd-20261220-002`
- Manager alert ID: `1797804859.724963`
- Canary: `/opt/wazuh-fim-lab/watch/p03-ar-canary-execd-20261220-002.txt`
- SHA256: `fe9c2e61205b7a48c5f6562f06af9ff2f84c0abb02b575df292e5f1684a247c4`
- Quarantine item: `/var/lib/wazuh-project03/quarantine/item.goiqpa0z`

### Checksum manifests

The following manifests are committed alongside the evidence:
- `agent/SHA256SUMS`
- `manager/SHA256SUMS`
- `final-closeout-20261220/agent-live/SHA256SUMS`
- `final-closeout-20261220/agent-restore/SHA256SUMS`
- `final-closeout-20261220/manager-live/SHA256SUMS`
- `final-closeout-20261220/manager-restore/SHA256SUMS`

Run `sha256sum -c SHA256SUMS` from the directory containing each manifest to verify its listed files. The manifests are evidence metadata; this documentation update does not recompute or modify their contents.

## 4. Evidence limitations

- `agent-live/active-response-audit-matches.log` is empty. Do not cite it as a positive Active Response log extract. The primary operation trace is `adapter-audit.jsonl`, correlated to the Manager alert ID and the quarantine verification.
- `manager-restore/capture-summary.json` records that no separate restore FIM alert was present in the Manager alert inventory at collection time. Agent-side restore verification and the utility restore audit are present.
- `manager-restore/p03-trigger-block.xml` is the captured trigger block, not a full `ossec.conf` export or a complete before/after Manager configuration diff.
- The evidence package represents one live canary quarantine/restore cycle. It does not prove repeated-run reliability or every planned fault-injection/boundary test.
- A FIM deletion alert created by the quarantine move is not evidence that Active Response received or processed a `delete` command.

## 5. Acceptance checklist for future evidence

1. Preserve the unique test ID and UTC timestamps.
2. Keep Agent source evidence and Manager alert evidence separate.
3. Correlate Manager alert ID with adapter audit record and quarantine item.
4. Verify alert SHA256, payload SHA256 and manifest SHA256 fields agree.
5. Verify source absence after quarantine and restored path after restore.
6. Verify metadata only for the attributes explicitly captured by the test.
7. Keep positive, negative, boundary, fault-injection and regression evidence separately labelled.
8. Do not label `wazuh-logtest` or unit-test output as live Active Response evidence.
9. Do not claim the full Manager configuration was reviewed when only a trigger-block snapshot exists.
