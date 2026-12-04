# Project 00 — Backup and Restore Evidence

**Date:** 2026-12-04

## Tested file

`/var/ossec/etc/local_internal_options.conf`

## Backup location

`/var/ossec/backups/project00-backup-restore-20261204/`

## SHA256

`73252a6f47fff93d8ce62ca70a8f9196a216d5e09dc2228758fcf0b0ac77133f`

## Result

- Backup created and checksum verified.
- Staged restore copy modified and restored.
- Restored copy compared with backup using `cmp`.
- Original active configuration remained unchanged.
- Wazuh Manager remained active.
- No service restart was performed.

This is a staged restore validation, not a live replacement of the
active configuration.
