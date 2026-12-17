# Evidence Collection

Store sanitized screenshots, terminal output and test notes here.

## Recorded evidence

- [SSH event-ingestion smoke test — 2026-11-21](ssh-event-ingestion-2026-11-21.md): one controlled Kali-to-Agent SSH authentication attempt, local journald records and the corresponding Manager alerts.
- [Historical FIM validation — 2026-11-10](fim-validation-2026-11-10.md): Manager-side create/modify/delete alert generation. Dashboard visibility was not verified in the captured evidence.

## Suggested screenshot evidence

- `server-services-healthy.png`
- `agent-active-in-manager.png`
- `ssh-failed-login-alert.png`
- `fim-file-modified-alert.png`
- `fim-file-created-deleted-alert.png`

Before committing evidence, remove passwords, API tokens, agent keys, private certificates, session cookies, unrelated personal information and secrets. Do not commit `client.keys`, `wazuh-install-files.tar`, or raw credential files.
## Evidence collected — 2026-12-04

### Live FIM

Directory: [`fim-live-2026-12-04/`](fim-live-2026-12-04/)

- `agent-fim-operations.md` — Agent CREATE/MODIFY/DELETE operations, times
  and SHA256 values.
- `manager-fim-events.jsonl` — three actual Manager alerts (`added`,
  `modified`, `deleted`).
- `dashboard-verification.md` — operator-confirmed visibility of all three
  events in Wazuh Dashboard.
- `evidence-manifest.md` and `SHA256SUMS` — evidence inventory and checksums.

Dashboard visibility was operator-confirmed. A Dashboard screenshot was not
archived in this directory.

### Backup and staged restore

Directory: [`backup-restore-2026-12-04/`](backup-restore-2026-12-04/)

Documents the backup and staged restore test for
`/var/ossec/etc/local_internal_options.conf`. The active file was not
overwritten and no service restart was performed.

### Agent checker regression

Directory: [`baseline-2026-12-04/`](baseline-2026-12-04/)

Contains the Agent `verify-baseline.sh` regression output (20 PASS, 0 WARN,
0 FAIL) and the observed matching local/remote checker SHA256 record.


## Evidence collected — 2026-12-17

### Live FIM

Directory: [`fim-live-2026-12-17/`](fim-live-2026-12-17/)

Contains:

- `manager-all-events.jsonl` — CREATE/MODIFY/DELETE Manager events.
- `manager-create-modify.jsonl` — CREATE and MODIFY events.
- `manager-delete.jsonl` — DELETE event.
- `agent-operations.log` — Agent operation record.
- `agent-delete.log` — Agent-side deletion verification.
- `agent-final-inspection.log` — final file metadata and hash.
- `manager-evidence-validation.txt` — Manager evidence validation result.
- `run.env` — test identifiers and file hashes.
- `evidence-manifest.md` and `SHA256SUMS` — inventory and checksums.

Test ID: `p00-fim-dashboard-20261217T083700Z`.

All three Manager events were validated under rule `100030`
for Agent `001` in Whodata mode.

Dashboard screenshots were intentionally excluded. Dashboard
HTTP 302 is documented separately and is not treated as proof
of authenticated UI or plugin/API integration.

### Active configuration restore

Directory: [`active-restore-2026-12-17/`](active-restore-2026-12-17/)

Contains:

- `active-restore-report.md` — test result and scope limitation.
- `test-results.log` — raw Manager terminal log.
- `source.sha256` — original source hash.
- `transfer-checksum-verification.txt` — three-copy hash verification.
- `evidence-manifest.md` and `SHA256SUMS` — inventory and checksums.

Test ID: `p00-active-restore-20261217T081707Z`.

Original Manager, Manager staging and Fedora destination SHA256
values matched.

The tested configuration file contained comments only. This is
active-path restore evidence, not functional tuning rollback evidence.

### Indexer and Dashboard health

Directory: [`indexer-dashboard-health-2026-12-17/`](indexer-dashboard-health-2026-12-17/)

Contains the authenticated Indexer health result, Dashboard HTTP
reachability result and documented limitations.

### API exposure

Directory: [`network-hardening-2026-12-17/`](network-hardening-2026-12-17/)

Contains the API loopback bind and remote access verification.
