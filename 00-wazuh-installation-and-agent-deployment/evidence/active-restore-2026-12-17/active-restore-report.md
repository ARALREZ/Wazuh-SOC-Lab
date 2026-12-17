# Project 00 — Active Configuration Restore Test

**Test ID:** `p00-active-restore-20261217T081707Z`  
**Date/time:** 2026-12-17 08:17:07 UTC  
**Host:** `my-server`  
**Target file:** `/var/ossec/etc/local_internal_options.conf`  
**Result:** PASS — active-path restore, metadata verification, Manager restart and Agent reconnection.

## Test scope

The test backed up the active configuration file, appended a temporary canary comment, restored the backup to the original active path, verified the restored file and metadata, restarted Wazuh Manager, and confirmed Agent `001` returned to `Active`.

The file contained only comments (320 bytes); no runtime setting was changed. The test validates active-path file restoration and service recovery after the Manager restart. It does not validate recovery of a changed functional Wazuh tuning directive.

## Evidence locations on `my-server`

- Backup directory: `/var/ossec/backups/project00/active-restore-20261217T081707Z/`
- Backup file: `local_internal_options.conf.original`
- Full test log: `test-results.log`

The raw log has now been transferred to this evidence directory
as `test-results.log`.

The original Manager file, Manager staging copy and Fedora copy were
verified against the same SHA256:

`004cb1acce29a82cebefd4f87bb0032a9c17b6d1a7eea3380aae73219c709d90`.

Transfer verification is recorded in
`transfer-checksum-verification.txt`.

## Results

| Check | Observed value | Result |
|---|---|---|
| Manager precondition | `active` | PASS |
| Agent precondition | ID `001`, `Active` | PASS |
| Original file owner/group | `root:wazuh` | PASS |
| Original mode | `0640` | PASS |
| Original size | `320` bytes | PASS |
| Original SHA256 | `73252a6f47fff93d8ce62ca70a8f9196a216d5e09dc2228758fcf0b0ac77133f` | PASS |
| Backup SHA256 | Same as original | PASS |
| Controlled canary modified file SHA256 | `4ac8e9fe7c3764e405082f4fb27a1a5dc976bb36b502b15451f141576ae31f72` | PASS — change observed |
| Restored active file SHA256 | Same as original | PASS |
| Restored metadata | UID:GID:mode:size `0:110:640:320` | PASS |
| Manager after restart | `active` | PASS |
| Agent 001 after restart | `Active` | PASS |
| Manager / Indexer / Dashboard / Filebeat | All `active` | PASS |
| API listener after restart | `127.0.0.1:55000` | PASS |
| Indexer listeners after restart | Loopback `9200` and `9300` | PASS |

## Interpretation and limitations

- The canary caused a different SHA256, proving the active file was modified during the test.
- The backup was copied back to the original active path using an atomic same-filesystem rename from a temporary restore file.
- The restored file matched the original by SHA256 and metadata.
- `wazuh-manager` restarted successfully and Agent `001` was active immediately after the check.
- The test file contains comments only. No functional `local_internal_options` value was altered or recovered.
- The full raw terminal log is present on the Manager at the path above; repository archiving and SHA256 manifest generation are pending.
