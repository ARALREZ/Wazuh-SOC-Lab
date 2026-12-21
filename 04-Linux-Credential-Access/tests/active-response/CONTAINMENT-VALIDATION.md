# P04 — Live Account Containment Validation Runbook

**Validated:** 2026-12-21

**Target:** `p04-labuser`, UID `1008`

**Agent:** `my-agent`, ID `001`, `192.168.122.208`

**Manager:** `my-server`, `192.168.122.178`

**Test source:** Kali, `192.168.122.112`

## Live sequence and observed outcomes

1. Agent preflight confirmed target UID `1008`, administrator UID `1000`, password state `P`, expiry `never`, effective `UsePAM yes`, and active Wazuh Agent.
2. A dedicated temporary Ed25519 key was installed for the test account. Baseline SSH public-key authentication succeeded and remote `id -u` returned `1008`.
3. A real SSH login generated denied `/etc/shadow` access events. Manager emitted rule `100042`, level 12, Agent `001`, AUID `1008`.
4. Agent Active Response set password state `L`, account expiry day `1`, terminated sessions and verified no remaining processes.
5. The same key was explicitly offered after containment. The SSH server accepted the key at the key-check stage, then PAM denied the expired account before session creation.
6. A pre-existing long-running SSH session was terminated by the response.
7. Recovery restored password `P`, expiry `never`, and preserved administrator password state `P`.
8. The same key authenticated after recovery and returned UID `1008` and `P04_RECOVERY_OK`.
9. Temporary test key material was removed and the original absent `.ssh` directory state was restored.

## Scope

This test demonstrates account-level containment through password lock, PAM account expiration and local session/process termination. It does not demonstrate source-IP blocking, firewall DROP, host isolation or behavior of services that bypass PAM account checks. Full redacted output is recorded in `evidence/live-containment-2026-12-21/RESULTS.md`.
