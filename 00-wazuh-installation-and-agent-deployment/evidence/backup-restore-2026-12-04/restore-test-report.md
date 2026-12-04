# Project 00 — Backup and Restore Test

Date: 2026-12-04T09:37:16+00:00

## Scope

Source: `/var/ossec/etc/local_internal_options.conf`

Backup: `/var/ossec/backups/project00-backup-restore-20261204/local_internal_options.conf`

Restore test target: `/var/ossec/backups/project00-backup-restore-20261204/restore-test/local_internal_options.conf`

The active configuration was not overwritten.

## Results

- Backup checksum: PASS
- Backup integrity: PASS
- Controlled modification of restore target: PASS
- Restore from backup: PASS
- Restored file comparison: PASS
- Original active configuration unchanged: PASS

## SHA256

- Original: 73252a6f47fff93d8ce62ca70a8f9196a216d5e09dc2228758fcf0b0ac77133f
- Backup: 73252a6f47fff93d8ce62ca70a8f9196a216d5e09dc2228758fcf0b0ac77133f
- Restored: 73252a6f47fff93d8ce62ca70a8f9196a216d5e09dc2228758fcf0b0ac77133f
- Original after test: 73252a6f47fff93d8ce62ca70a8f9196a216d5e09dc2228758fcf0b0ac77133f

This was a staged restore validation. No Wazuh service was restarted.
