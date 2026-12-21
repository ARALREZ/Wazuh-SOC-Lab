# Project 04 — Linux Credential Access & Account Containment

**Status: COMPLETE — LIVE ACCOUNT CONTAINMENT VALIDATED**

**Implementation/evidence snapshot:** 2026-12-21

**Platform baseline:** Wazuh `4.14.10-1`; Project 00 remains the source of truth for installation, versions and enrollment.

**MITRE ATT&CK:** T1003.008 — OS Credential Dumping: `/etc/passwd` and `/etc/shadow`.

## Overview

Project 04 detects denied attempts to read `/etc/shadow` on the monitored Ubuntu endpoint. Auditd records the syscall with key `shadow_access`; the Wazuh Agent forwards `/var/log/audit/audit.log`; custom rules classify a single denied event, repeated attempts and a critical sequence.

When rule `100042` is generated for the dedicated lab account, Wazuh Active Response executes `p04-lock-test-account.sh` locally on the endpoint. It validates `command=add`, rule `100042`, Agent `001` and an `audit.auid` equal to the current UID of the fixed allow-listed account `p04-labuser` (UID `1008` in the validated run). It also requires effective OpenSSH `UsePAM yes`.

Containment has three stages: (1) `passwd -l` blocks password authentication; (2) `usermod --expiredate 1970-01-02` expires the account so PAM account checks reject public-key SSH authentication; and (3) `loginctl terminate-user` ends existing sessions, followed by a process check and SIGKILL fallback if needed. This is account-level containment, not IP blocking, firewall isolation or host isolation. Services that bypass PAM account checks are outside the demonstrated boundary.

## Lab topology

| Host | Role | Address |
|---|---|---|
| `my-server` | Wazuh Manager, Indexer and Dashboard | `192.168.122.178` |
| `my-agent` | Ubuntu endpoint, Wazuh Agent ID `001`, Auditd | `192.168.122.208` |
| Kali | Authorized SSH test source | `192.168.122.112` |
| Fedora | Administration workstation and repository checkout | `172.16.62.231` |

## Detection rules

Source: `wazuh/rules/linux_credential_access_rules.xml`
Deployed Manager path: `/var/ossec/etc/rules/linux_credential_access_rules.xml`.

| Rule | Level | Detection |
|---|---:|---|
| `100040` | 7 | One denied event with `audit.key=shadow_access` and `audit.success=no`. |
| `100041` | 10 | Repeated denied events for the same `audit.auid`, frequency 3 / timeframe 90 seconds. |
| `100042` | 12 | Critical correlation for the same `audit.auid`, frequency 4 / timeframe 120 seconds. |

The `100042 frequency=4` value is the empirically validated configuration for this lab's Wazuh `4.14.10` rule tree. The supplied regression sequence and live event both produced the critical rule on the fifth denied attempt. Revalidate after changing the parent/child rule logic or Wazuh version; do not treat this tuning as universal for every ruleset.

## Auditd and collection

- Auditd watches `/etc/shadow` with key `shadow_access`.
- Events are collected from `/var/log/audit/audit.log` using one Agent `<localfile>` entry with `log_format=audit`.
- Exactly one active `shadow_access` rule and one Agent localfile reader were confirmed during implementation; a duplicate Auditd rule encountered during setup was removed.
- Reference fragments are in `wazuh/configs/audit.rules` and `wazuh/configs/agent-localfile.conf`. Check existing endpoint configuration before adding either; do not duplicate them.

## Active Response

- Command: `p04-lock-test-account`
- Executable: `p04-lock-test-account.sh`
- Execution: `location=local`
- Trigger: rule `100042` only
- Timeout: `timeout_allowed=no`; recovery is manual after evidence capture
- Target: fixed account `p04-labuser` (UID `1008` in the recorded lab run)

The response script accepts only `command=add`, rule ID `100042`, Agent ID `001`, and a numeric AUID equal to the current UID of `p04-labuser` (UID at least 1000 and distinct from administrator `aralrez`). It refuses to run unless effective `sshd -T` reports `usepam yes`, and refuses to overwrite an unrelated pre-existing account expiration. It verifies the password state `L`, shadow expiration day `1`, session termination and absence of remaining target processes. The username is fixed in the script and is never accepted from alert data.

The Manager fragment is `wazuh/configs/manager-active-response.xml`. It is a fragment for insertion into the existing Manager `/var/ossec/etc/ossec.conf`, not a replacement file. Its `<active-response>` block explicitly sets `<disabled>no</disabled>`.

## Validation results

| Validation | Result |
|---|---|
| Rule/config validation | `wazuh-analysisd -t`: exit 0 |
| Active Response config validation | `wazuh-execd -t`: exit 0 |
| Detection rule regression | **8/8 PASS, 0 FAIL** |
| Active Response local regression | **11/11 PASS, 0 FAIL** |
| Live Manager alert | Rule `100042`, level 12, Agent `my-agent`, AUID `1008` |
| Password containment | `p04-labuser=L`; administrator `aralrez=P` |
| Account/PAM containment | Expiration day `1`; same valid public key rejected by PAM after containment |
| Existing sessions/processes | Long-lived SSH session terminated; no processes remain for UID `1008` |
| Recovery | Password `P`, expiry `never`, administrator `P`; same public key works again |
| Test cleanup | Temporary key removed; original absent `.ssh` directory state restored |

`wazuh-logtest` proves rule matching for synthetic input only. Live Auditd ingestion, Manager alert generation and Active Response are recorded separately above.

## Evidence

See [`evidence/README.md`](evidence/README.md), [`evidence/live-containment-2026-12-21/RESULTS.md`](evidence/live-containment-2026-12-21/RESULTS.md), and [`reports/implementation-status-2026-12-21.md`](reports/implementation-status-2026-12-21.md). Existing screenshots are retained as historical evidence of the earlier password-only implementation; the new live record separately documents public-key rejection, session termination and successful recovery.

## Safety notes

- Use only this isolated lab and systems you own or are authorized to test.
- Run live tests from a genuine SSH login as `p04-labuser`; do not use `sudo -u` because the login AUID may remain the administrator UID.
- Preserve Projects 01–03 rules and their `firewall-drop` response blocks.
- Do not add duplicate Auditd rules or duplicate `audit.log` localfile entries.
- Recovery affects only `p04-labuser`; verify both `p04-labuser=P` and `aralrez=P` after cleanup.
- Project 00 owns installation and enrollment documentation.
