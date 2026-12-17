# Evidence Manifest — Active Restore 2026-12-17

**Test ID:** p00-active-restore-20261217T081707Z

**Host:** my-server

**Result:** PASS — with documented scope limitation.

## Evidence inventory

| File | Description |
|---|---|
| active-restore-report.md | Test scope, results and limitations |
| test-results.log | Original raw Manager test log |
| source.sha256 | SHA256 recorded from Manager source |
| transfer-checksum-verification.txt | Source, staging and destination verification |
| evidence-manifest.md | This inventory |
| SHA256SUMS | Integrity manifest |

## Raw log integrity

Original Manager file:

`/var/ossec/backups/project00/active-restore-20261217T081707Z/test-results.log`

SHA256:

`004cb1acce29a82cebefd4f87bb0032a9c17b6d1a7eea3380aae73219c709d90`

The original, Manager staging copy and Fedora destination have identical SHA256.

## Test result

- Original configuration backed up.
- Canary comment appended.
- Original file restored to active path.
- SHA256 restored successfully.
- File metadata verified.
- Manager restarted successfully.
- Agent 001 reconnected and returned to Active.

## Scope limitation

The tested configuration file contained comments only.
This validates active-path restoration and service recovery,
not restoration of a modified functional tuning directive.

## Integrity verification

Run:

`sha256sum -c SHA256SUMS`
