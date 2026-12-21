# Project 03 — Active Response Implementation Runbook

**Current result:** One live canary-scoped Active Response quarantine/restore cycle passed on 2026-12-20. Extended acceptance tests remain open.  
**Last operational run:** `execd-20261220-002`  
**Manager / Agent:** Wazuh 4.14.10-1 / Agent `001` (`my-agent`).

## 1. Purpose

A newly created, precisely named and marked canary file under `/opt/wazuh-fim-lab/watch` generates rule `100038`. The Wazuh Active Response command executes locally on Agent 001 and invokes a dedicated adapter. The adapter validates the event and file before calling the existing quarantine utility.

Ordinary file creation, canary modification/deletion and sensitive system-file alerts must not invoke this response.

## 2. Deployed scope

| Item | Value |
|---|---|
| Rule | `100038`, level 12 |
| Rule parent | SID `554` (file-added event) |
| Agent | `001` / `my-agent` |
| Allowed root | `/opt/wazuh-fim-lab/watch` |
| Filename | `p03-ar-canary-<id>.txt` |
| Required first line | `P03_AUTO_QUARANTINE_CANARY` |
| Wazuh command | `p03-auto-quarantine-canary` |
| Executable | `p03-auto-quarantine-canary.py` |
| Execution location | `local` |
| Timeout | `timeout_allowed=no` |
| Deployed quarantine utility | `/usr/local/sbin/wazuh-project03-quarantine` |

The repository adapter source is `scripts/response/p03-auto-quarantine-canary.py`. The manual quarantine utility source is `scripts/response/quarantine-file.sh`.

## 3. Active Response protocol and checks

The adapter accepts Wazuh 4.x protocol version 1 and command `add` only. It validates:
- rule ID `100038` and level `12`;
- Agent ID `001`;
- alert ID;
- syscheck event `added`;
- canonical direct-child path and canary basename;
- regular file, no symlink/hardlink/special-file semantics;
- required marker as the first line;
- SHA256 from the alert equals the current file hash;
- replay-state and runtime-lock conditions.

The adapter invokes the utility using a subprocess argument array, not a shell command string. It records `accepted`, `quarantine_succeeded`, rejected and failed outcomes in `/var/log/wazuh-project03-active-response-canary.jsonl`.

The adapter maintains state under `/var/lib/wazuh-project03/active-response-state` and uses `/var/lib/wazuh-project03/active-response.lock`. The quarantine utility writes its own audit to `/var/log/wazuh-project03-quarantine.log`.

## 4. Configuration boundary

The Manager command and Active Response blocks belong inside the existing `/var/ossec/etc/ossec.conf`. Merge only the required blocks; do not replace the complete configuration or duplicate command definitions.

```xml
<command>
  <name>p03-auto-quarantine-canary</name>
  <executable>p03-auto-quarantine-canary.py</executable>
  <timeout_allowed>no</timeout_allowed>
</command>

<active-response>
  <disabled>no</disabled>
  <command>p03-auto-quarantine-canary</command>
  <location>local</location>
  <rules_id>100038</rules_id>
</active-response>
```

The recorded trigger snippet is retained at `evidence/adapter-execd-20261220-002/final-closeout-20261220/manager-restore/p03-trigger-block.xml`. It is not a complete before/after Manager configuration diff.

## 5. Live result — 2026-12-20

Test ID: `execd-20261220-002`.

- Manager alert: rule `100038`, level 12, ID `1797804859.724963`.
- Agent: `001` / `my-agent`.
- Canary: `/opt/wazuh-fim-lab/watch/p03-ar-canary-execd-20261220-002.txt`.
- SHA256: `fe9c2e61205b7a48c5f6562f06af9ff2f84c0abb02b575df292e5f1684a247c4`.
- Quarantine item: `/var/lib/wazuh-project03/quarantine/item.goiqpa0z`.
- Manifest: version 2.
- Source: absent after quarantine.
- Adapter JSONL: `accepted` and `quarantine_succeeded` with the same alert ID.
- Restore: PASS; the original path was recovered with matching SHA256, device/inode, UID/GID, mode, size, mtime and ACL/xattr verification.

Manager also recorded `100030` for the file deletion side effect of moving the canary to quarantine. This is not an Active Response `delete`.

See [the full result report](RESULTS-20261220.md).

## 6. Recovery procedure

1. Review the alert and adapter audit record.
2. Obtain the exact quarantine item path from the adapter audit and manifest.
3. Confirm that the item belongs to the expected test ID and that its payload SHA256 matches the alert/manifest.
4. Use the existing utility's `restore` operation with the exact item path.
5. Verify the original path, SHA256 and required metadata.
6. Confirm the quarantine item was removed only after successful restore.
7. Retain the restore utility audit record and verification JSON.

Restore is manual. Do not enable a timeout or claim automatic `delete`/restore without a separately designed and tested stateful protocol.

## 7. Historical test coverage

- Rule scenarios corresponding to valid canary creation, ordinary file creation, canary modification/deletion were recorded on 2026-12-19.
- Adapter unit tests A01–A24 passed in two executions.
- Utility Q01–Q06 passed.
- One live Wazuh-triggered canary quarantine/restore cycle passed on 2026-12-20.

The report on 2026-12-19 is retained as a historical checkpoint and is superseded for the live integration status by the 2026-12-20 report.

## 8. Remaining acceptance work

Not evidenced as complete in the retained package:
- rule boundary tests R05–R08;
- utility fault/concurrency tests Q14–Q18;
- end-to-end checks E01/E08/E09, including cross-project response preservation;
- full Manager `ossec.conf` before/after diff and independent execd log extract;
- separate Manager-side restore alert (none was present in the recorded alert inventory).

Do not change operational configuration simply to close a documentation gap. Run only the missing tests that have a concrete purpose, preserve the current configuration, and archive the complete output before changing status.
