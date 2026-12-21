# Project 04 — Evidence Register

**Current containment snapshot:** 2026-12-21 · Wazuh `4.14.10-1` · Agent `my-agent`, ID `001`.

| File | Evidence | Status |
|---|---|---|
| `100040-soft-detection.png` | Rule 100040 single denied Auditd event | Captured |
| `100041-medium-correlation.png` | Rule 100041 same-AUID correlation | Captured |
| `100042-critical-detection.png` | Live rule 100042, level 12, AUID 1008 | Captured |
| `live-ssh-loginuid.png` | Real SSH login and loginuid 1008 | Captured |
| `regression-summary.png` | Regression runner: 8/8 PASS | Captured |
| `active-response-add.png` | Earlier password-lock response log | Historical password-only evidence |
| `account-locked.png` | Earlier `p04-labuser=L`, `aralrez=P` | Historical password-lock evidence |
| `account-unlocked.png` | Earlier recovery to `P` | Historical recovery evidence |

## Expanded live account-containment evidence — 2026-12-21

See [`live-containment-2026-12-21/RESULTS.md`](live-containment-2026-12-21/RESULTS.md). This record documents the 11/11 Active Response regression, live Manager alert, account expiry, real public-key rejection via PAM, termination of an existing SSH session, zero remaining processes, recovery, successful post-recovery SSH and removal of the temporary key.

The older screenshots remain valid historical records but do not independently prove the expanded December 21 containment.

## Historical correlated live event (2026-11-20)

Manager: rule `100042`, level `12`, Agent `my-agent`, AUID `1008`, key `shadow_access`, success `no`. Agent log: `LOCKED password authentication for p04-labuser; rule=100042 auid=1008`.

Do not commit passwords, hashes, private keys, `client.keys`, tokens or unredacted secrets. Keep `wazuh-logtest` evidence labelled synthetic and distinct from live Manager/Agent evidence.
