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
