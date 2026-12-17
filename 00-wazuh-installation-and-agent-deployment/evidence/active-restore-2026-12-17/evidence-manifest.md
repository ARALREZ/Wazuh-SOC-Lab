# Evidence Manifest — Active Restore 2026-12-17

**Test ID:** `p00-active-restore-20261217T081707Z`  
**Result:** PASS (with scope limitation documented)

| Evidence | Status | Source |
|---|---|---|
| `active-restore-report.md` | Included | Operator output supplied during the session |
| `test-results.log` | Transfer pending | `/var/ossec/backups/project00/active-restore-20261217T081707Z/test-results.log` on `my-server` |
| `SHA256SUMS` | Pending raw-log transfer | Generate after copying the raw log into this directory |

The target file contained comments only. This proves active-path file restoration and Manager/Agent recovery, not restoration of a functional tuning change.
