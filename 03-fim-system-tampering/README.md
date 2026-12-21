# Project 03 — FIM, Who-data, System Tampering and Controlled Quarantine

**Status:** IN PROGRESS — core FIM and manual quarantine are validated; the canary-scoped Wazuh Active Response path was live-validated on 2026-12-20. Extended boundary, failure-injection and cross-project acceptance evidence remains open.  
**Last operational validation:** 2026-12-20  
**Documentation snapshot:** 2026-12-21  
**Platform baseline:** Wazuh 4.14.10-1. Project 00 remains the source of truth for installation, package management and Agent enrollment.

## 1. Overview

Project 03 monitors file-integrity and selected system-tampering activity on Agent 001 (`my-agent`). Wazuh FIM (`syscheck`) and Who-data provide file-operation context; custom rules classify general FIM events, sensitive account/authentication changes, SSH authorized-key changes, cron/systemd persistence, critical-file deletion, permission/ownership changes and correlated activity.

The project has two distinct response paths:

1. **Manual quarantine** — an administrator reviews an alert and explicitly invokes the restricted quarantine utility. This remains the response for general and sensitive FIM detections.
2. **Canary-only Active Response** — rule `100038` may automatically quarantine only a specially named, marked test file created directly inside `/opt/wazuh-fim-lab/watch`. It is not a general-purpose production-file quarantine policy.

The live canary response path was exercised on 2026-12-20. Its action is a one-time, stateless Active Response `add`; restoration is an explicit manual operation. Wazuh does not issue an automatic `delete` for this command.

## 2. Scope and security boundaries

Included:
- FIM monitoring and custom rules `100030–100038`;
- Who-data attribution using the Audit provider where configured;
- live Agent-to-Manager alert validation;
- positive and negative detection checks;
- manual quarantine and restore with SHA256, manifest and JSONL audit;
- canary-scoped Active Response with strict input and file validation;
- regression, integration and evidence records.

Explicitly excluded:
- automatic quarantine for rules `100030–100037`;
- automatic quarantine of files under `/etc`, `/usr`, `/home`, SSH, cron or systemd paths;
- firewall changes or host isolation;
- automatic restore through Active Response `delete`;
- any claim that a suspicious FIM event alone proves compromise.

**Safety boundary:** `100038` is a controlled lab canary only. Do not broaden its path or filename scope and do not attach the response to the other FIM rules without a separate threat model, allow-list, rollback plan and complete live validation.

## 3. Lab topology

| Host | Role | Operating system | Address |
|---|---|---|---|
| `my-server` | Wazuh Manager, Indexer and Dashboard | Ubuntu 24.04.5 LTS | `192.168.122.178` |
| `my-agent` | Monitored endpoint, Wazuh Agent 001 and FIM | Ubuntu 24.04.5 LTS | `192.168.122.208` |
| `kali` | Authorized test host | Kali Linux | `192.168.122.112` |
| Fedora | Repository and administration workstation | Fedora | `172.16.62.231` observed |

Agent ID: `001`. Manager and Agent baseline: Wazuh `4.14.10-1`. See [Project 00](../00-wazuh-installation-and-agent-deployment/README.md) for the authoritative platform and enrollment record.

## 4. Event and response flow

```text
File operation on my-agent
        |
        v
Wazuh Agent syscheck / Who-data (Audit provider)
        |
        | TCP/1514
        v
my-server — Wazuh Manager
        |
        +--> Project 03 rules 100030–100037
        |        |
        |        +--> alert and analyst investigation
        |        +--> administrator may invoke manual quarantine
        |
        +--> rule 100038 — exact canary CREATE only
                 |
                 v
        Wazuh Active Response on Agent 001
                 |
                 v
        p03-auto-quarantine-canary.py
                 |
                 v
        validate alert, path, marker and SHA256
                 |
                 v
        wazuh-project03-quarantine quarantine
                 |
                 v
        quarantine payload + manifest + JSONL audit
                 |
                 v
        manual, explicit restore after review
```

A normal FIM alert does not invoke quarantine. The automated path is restricted to the separate `100038` canary rule.

## 5. Detection rules

Rule source: `wazuh/rules/fim_system_tampering_rules.xml`.  
Recorded deployed Manager path: `/var/ossec/etc/rules/03_fim_system_tampering_rules.xml`.

| Rule ID | Level | Purpose | Validation status |
|---|---:|---|---|
| `100030` | 5 | General FIM event | Live baseline CREATE/MODIFY/DELETE and regression evidence |
| `100031` | 10 | Sensitive account/authentication configuration changes | Live test evidence |
| `100032` | 12 | SSH `authorized_keys` modification | Live test and Who-data evidence |
| `100033` | 12 | Cron persistence configuration modification | Live test evidence |
| `100034` | 14 | Three or more sensitive changes correlated by valid `audit_uid` within 300 seconds | Historical live correlation evidence; do not substitute synthetic evidence |
| `100035` | 12 | Systemd persistence configuration modification | Live test and Who-data evidence |
| `100036` | 13 | Deletion of a monitored critical configuration file | Isolated live test evidence |
| `100037` | 12 | Sensitive file permission or ownership change | Isolated live test evidence |
| `100038` | 12 | Creation of a specifically named canary directly under the lab watch root | Live Agent 001 → Manager alert, 2026-12-20 |

Rule `100038` uses parent SID `554` (file added) and matches only:

`/opt/wazuh-fim-lab/watch/p03-ar-canary-[A-Za-z0-9][A-Za-z0-9_-]{0,63}.txt`

It does not match arbitrary files, nested paths or modification/deletion events. The Active Response adapter independently validates the exact rule ID, level, Agent ID, event type, path, filename, marker and SHA256.

Rule `100034` is a correlation rule. A later correlated alert can become the final alert for an event sequence; therefore rules `100036` and `100037` were tested in isolation. See the rule XML and historical test reports for exact semantics.

## 6. FIM and Who-data configuration

The project-specific reference is `wazuh/configs/agent-fim.conf.example`. It is a fragment, not a replacement for `/var/ossec/etc/ossec.conf`.

Historical monitored paths include `/etc`, `/usr/bin`, `/usr/sbin`, `/bin`, `/sbin`, `/boot`, `/home/aralrez/.ssh`, `/var/spool/cron/crontabs` and `/opt/wazuh-fim-lab/watch`. Who-data uses the Audit provider where configured, with `restart_audit=yes` and `startup_healthcheck=yes`.

The historical path set contains broad and potentially overlapping watches. Assess overlap and event volume before changing it. Preserve unrelated journald, Apache, Auditd, ignore/nodiff and synchronization settings. Back up the active configuration before any operational change.

## 7. Manual quarantine utility

| Item | Value |
|---|---|
| Repository source | `scripts/response/quarantine-file.sh` |
| Deployed command | `/usr/local/sbin/wazuh-project03-quarantine` |
| Allowed source root | `/opt/wazuh-fim-lab/watch` |
| Quarantine root | `/var/lib/wazuh-project03/quarantine` |
| Utility audit log | `/var/log/wazuh-project03-quarantine.log` |
| Owner/mode | `root:root`, `0750` for the utility; protected root-owned storage |

The utility accepts `init`, `quarantine` and `restore`. Quarantine accepts an optional expected SHA256; the expected digest is checked by the utility before the atomic move. It rejects paths outside the allowed root, traversal, symlinks, hardlinks and special files. It writes a manifest and a JSONL audit record. Restore refuses to overwrite an existing destination.

Recorded lab tests cover hash and metadata verification, inode preservation, ACL/xattr examples and restore. These results apply to the tested lab filesystem and examples; do not generalize them to every filesystem or xattr namespace.

See [Manual and automated response tools](scripts/response/README.md).

## 8. Canary-scoped Active Response

### Trigger and execution

Only rule `100038` is connected to the dedicated command:

| Setting | Value |
|---|---|
| Command | `p03-auto-quarantine-canary` |
| Executable | `p03-auto-quarantine-canary.py` |
| Execution location | `local` — Agent that generated the alert |
| Trigger rule | `100038` only |
| Timeout allowed | `no` |
| Protocol | Wazuh 4.x, stateless `add` |

The adapter is stored in the repository at `scripts/response/p03-auto-quarantine-canary.py` and is deployed on Agent 001 under `/var/ossec/active-response/bin/`. It invokes the existing quarantine utility with an argument array; alert data is not interpolated into a shell command.

The adapter requires:
- protocol version 1 and command `add`;
- rule `100038`, level 12 and Agent ID `001`;
- syscheck event `added`;
- a valid alert ID and SHA256;
- a canonical direct-child canary path and matching filename;
- the first-line marker `P03_AUTO_QUARANTINE_CANARY`;
- a current file hash matching the alert;
- no symlink, hardlink, special file or replay of the same alert ID.

It uses a root-owned audit log, protected state directory and runtime lock. See [the adapter design](architecture/active-response-plan.md).

### Recovery model

The response is a one-time quarantine action. `timeout_allowed=no` is intentional. Wazuh does not invoke an automatic `delete` to restore the file. An administrator reviews the quarantine item and explicitly runs the utility's `restore` operation. The restore is separately audited and must verify the original file hash and metadata.

This is not automatic rollback and must not be described as such.

## 9. Validation summary

| Validation layer | Recorded result | Evidence boundary |
|---|---|---|
| Historical quarantine regression | 19 PASS, 0 SKIP, 0 FAIL (2026-11-20) | Manual quarantine utility suite |
| Historical FIM negative integration | 14 base `100030` alerts; no high-severity `100031–100037` alerts for benign fixture operations | Specific test ID and report |
| Adapter tests A01–A24 | PASS, executed twice (2026-12-19 report) | Unit tests; not standalone proof of execd invocation |
| Utility tests Q01–Q06 | PASS (2026-12-19 report) | Expected hash, concurrency lock, atomic quarantine, manifest, restore and JSONL audit |
| Live canary Active Response | PASS (2026-12-20, `execd-20261220-002`) | Manager alert `100038`, adapter audit, quarantined payload and manifest |
| Restore | PASS (same run) | Original path, SHA256, device/inode, UID/GID, mode, size, mtime and ACL/xattr checks recorded |

The final live run is documented in [Active Response results — 2026-12-20](tests/active-response/RESULTS-20261220.md). The evidence package is under [adapter-execd-20261220-002](tests/active-response/evidence/adapter-execd-20261220-002/).

The 2026-12-20 run produced a separate Manager rule `100030` deletion event when the file was moved into quarantine. This is a FIM side-effect event from the move, not a Wazuh Active Response `delete` command.

## 10. Known limitations and open acceptance items

- Automated quarantine is restricted to the inert canary naming/marker convention. It is not enabled for rules `100030–100037` or production-sensitive paths.
- The accepted run uses stateless `add`; restore is manual and separately audited.
- The 2026-12-20 package contains one successful live end-to-end canary cycle. It does not establish repeated-run reliability under load.
- The retained test records do not establish all planned boundary cases R05–R08, fault/concurrency cases Q14–Q18, or the full cross-project Active Response preservation checks E01/E08/E09. These remain evidence gaps unless separately run and archived.
- The package contains a trigger-block snapshot, not a full Manager `ossec.conf` export or complete before/after configuration diff.
- The package's `active-response-audit-matches.log` is empty. The primary operation trace is the adapter JSONL audit record correlated by the same alert ID with the Manager alert and quarantine verification artifacts.
- The Manager restore inventory records no separate FIM alert for the manual restore operation. The Agent-side restore verification is present.
- Do not claim that a canary test validates safe automatic quarantine of arbitrary production files.

**Project status remains IN PROGRESS** until the remaining test/evidence gaps are either completed and retained or explicitly removed from the accepted scope through reviewed documentation.

## 11. Documentation and evidence

- [Status and outstanding work](STATUS.md)
- [Evidence register](evidence/README.md)
- [Test strategy](tests/README.md)
- [Active Response plan](architecture/active-response-plan.md)
- [Active Response test matrix](tests/active-response/README.md)
- [Active Response implementation runbook](tests/active-response/IMPLEMENTATION-RUNBOOK.md)
- [Active Response results — 2026-12-20](tests/active-response/RESULTS-20261220.md)
- [Manual and automated response tools](scripts/response/README.md)
- [Historical results — 2026-12-19](tests/active-response/RESULTS-20261219.md)
- [Project 00 — Wazuh Installation and Agent Deployment](../00-wazuh-installation-and-agent-deployment/README.md)
