# Project 00 — Live FIM Agent Operations

**Date:** 2026-12-04
**Test ID:** `p00-fim-live-20261204T091554Z`
**Agent:** `001` — `my-agent`
**Monitored path:** `/opt/wazuh-fim-lab/watch/p00-fim-live-20261204T091554Z.txt`
**Monitoring mode:** `whodata`

## CREATE

- Time: 10:15:54 CET
- Size: 86 bytes
- SHA256: `8bc26b8a472d79e275176b856fb2c194d61188ac24031b48684c7ed3d429c595`
- Owner: `aralrez:aralrez`
- Permissions: `0664`
- Inode: `1310747`
- Result: PASS

## MODIFY

- Time: 10:17:25 CET
- Size: 86 -> 181 bytes
- SHA256 before: `8bc26b8a472d79e275176b856fb2c194d61188ac24031b48684c7ed3d429c595`
- SHA256 after: `5d1d865ff1feddfd7ea91e3b22c4f3d18af1031255aab5fe9fc88f9cea9e6f7e`
- Inode: `1310747` (unchanged)
- Result: PASS

## DELETE

- Time: 10:23:53 CET
- SHA256 before deletion: `5d1d865ff1feddfd7ea91e3b22c4f3d18af1031255aab5fe9fc88f9cea9e6f7e`
- Inode: `1310747`
- Shell verification: `DELETE_RESULT=PASS`
- Shell verification: `FILE_EXISTS=no`
- Result: PASS

## Provenance

Operation details were recorded from the Agent terminal outputs.
Corresponding Manager alerts are stored in `manager-fim-events.jsonl`.
