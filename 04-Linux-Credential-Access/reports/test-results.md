# Project 04 — Test Results

**Snapshot:** 2026-11-20 · **Wazuh:** `4.14.10-1`

## Synthetic regression

The Manager regression runner completed **8/8 PASS, 0 FAIL**:

| Scenario | Expected | Observed | Result |
|---|---|---|---|
| One denied event | `100040` | `100040` | PASS |
| Two denied events, same AUID | `100040` | `100040` | PASS |
| Three denied events, same AUID | `100040`, `100041` | `100040`, `100041` | PASS |
| Four denied events, same AUID | `100040`, `100041` | `100040`, `100041` | PASS |
| Five denied events, same AUID | `100040`, `100041`, `100042` | `100040`, `100041`, `100042` | PASS |
| Five denied events, different AUIDs | `100040` only | `100040` | PASS |
| Successful access | No custom IDs | None | PASS |
| Unrelated Auditd key | No custom IDs | None | PASS |

The `100042 frequency=4 timeframe=120` tuning is empirically validated for this lab's current Wazuh 4.14.10 ruleset. Re-run after rule-tree or version changes.

## Live integration

Real SSH session from Kali (`192.168.122.112`) to `my-agent` (`192.168.122.208`) as `p04-labuser`; session UID/loginuid `1008`. Five denied reads of `/etc/shadow` were issued inside the correlation window.

Observed Manager alert:

```json
{
  "timestamp": "2026-11-20T22:23:15.802+0000",
  "rule_id": "100042",
  "level": 12,
  "agent": "my-agent",
  "auid": "1008",
  "key": "shadow_access",
  "success": "no"
}
```

Observed Agent response log:

```text
2026-11-20T23:23:15+01:00 [P04-ActiveResponse] LOCKED password authentication for p04-labuser; rule=100042 auid=1008
```

Account states immediately after response: `p04-labuser L`; `aralrez P`. The repository contains `account-unlocked.png` from recovery as well.

## Configuration checks

- `wazuh-analysisd -t`: exit 0.
- `wazuh-execd -t`: exit 0.
- Manager service after restart: `active`.
- Agent 001: `Active`.
- Auditd `shadow_access` rule: one active match after duplicate removal.
- Agent `audit.log` localfile reader: exactly one entry.

## Evidence

See `evidence/README.md` for the eight screenshots committed with this project. `wazuh-logtest` regression is synthetic evidence; the live Manager alert and Active Response log are recorded separately above.

## Expanded live containment — 2026-12-21

The Agent preflight confirmed target UID `1008`, administrator UID `1000`, password state `P`, account expiry `never`, effective SSH `UsePAM yes`, and an active Wazuh Agent.

Manager emitted rule `100042`, level 12, Agent `my-agent`, AUID `1008`. The Agent recorded `CONTAINED` with password state `L`, expiry day `1`, sessions terminated and zero remaining processes.

A dedicated Ed25519 key was used for a controlled before/after comparison. The same key authenticated before containment and returned UID `1008`. After containment the client explicitly offered the same key; the server accepted the key at the SSH key-check stage, then PAM denied the expired account before creating a session. A separate long-lived SSH session was terminated by the response.

Recovery returned the account to password state `P` and expiry `never`, while administrator `aralrez` remained `P`. The same key then authenticated successfully and returned `P04_RECOVERY_OK`. The temporary key and `.ssh` directory were removed, restoring the original absent state.

## Scope and limitations

Project 04 provides account-level containment through password lock, PAM account expiration and local session/process termination. It does not implement source-IP blocking, firewall DROP or host isolation. Services that bypass PAM account checks are outside the tested boundary.
