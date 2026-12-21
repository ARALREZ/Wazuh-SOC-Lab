# Project 04 — Implementation Status

**Snapshot:** 2026-12-21

**Status:** COMPLETE — LIVE ACCOUNT CONTAINMENT VALIDATED

**Wazuh:** `4.14.10-1`

## Confirmed environment

- Manager: `my-server`, `192.168.122.178`.
- Agent: `my-agent`, `192.168.122.208`, ID `001`, service active.
- Test client: Kali, `192.168.122.112`.
- Dedicated account: `p04-labuser`, UID/loginuid `1008`.
- Administrator: `aralrez`, UID `1000`.
- Effective SSH daemon setting: `UsePAM yes`.

## Completed implementation and validation

- Existing Manager rules `100040–100042` and Auditd collection were retained.
- Detection regression: **8/8 PASS, 0 FAIL**.
- Active Response regression: **11/11 PASS, 0 FAIL**.
- Live Manager alert: rule `100042`, level 12, Agent `001`, AUID `1008`.
- Agent locked password authentication, expired the target account for PAM checks, terminated its sessions and verified zero remaining processes.
- The same valid Ed25519 key authenticated before containment and was rejected by PAM after account expiration.
- A previously established SSH session was terminated.
- Recovery restored password `P`, expiry `never`, administrator state `P`, and successful SSH public-key access.
- Temporary test key and `.ssh` directory were removed; the original absent state was restored.

## Acceptance matrix

| Requirement | Result |
|---|---|
| Detection regression | PASS — 8/8 |
| Active Response regression | PASS — 11/11 |
| Live Manager alert 100042 | PASS |
| Password authentication blocked | PASS |
| Same valid public key rejected after containment | PASS |
| Existing session terminated | PASS |
| No remaining target processes | PASS |
| Recovery and administrator integrity | PASS |
| Post-recovery SSH access | PASS |
| Temporary test material removed | PASS |

## Scope

Project 04 demonstrates account-level containment using password lock, PAM account expiration and local session/process termination. It does not implement source-IP blocking, firewall DROP, host isolation or universal control over services that bypass PAM account checks. Project 00 remains authoritative for platform installation and enrollment.
