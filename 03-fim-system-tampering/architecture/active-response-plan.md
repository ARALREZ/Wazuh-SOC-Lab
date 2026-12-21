# Project 03 — Canary-Scoped Active Response Design and Current State

**Current state:** implemented and live-validated for one controlled canary run on 2026-12-20.  
**Accepted trigger:** rule `100038` only.  
**Agent:** `my-agent` / ID `001`.  
**Recovery:** explicit manual restore; no automatic `delete`.

## 1. Design decision

Keep the existing manual quarantine utility as the file-movement and restore implementation. The Active Response adapter validates the Wazuh alert and canary file, then invokes that utility. The adapter does not implement a separate file-moving mechanism.

The response is intentionally narrower than Project 03's FIM detection scope. Rules `100030–100037` classify general and sensitive system changes; they must not trigger automatic quarantine. Automatically moving SSH, cron, systemd or account configuration can break the endpoint and is outside this project's accepted response policy.

## 2. Canary rule

Rule `100038` is defined in `wazuh/rules/fim_system_tampering_rules.xml`:

- level: 12;
- parent SID: `554` (syscheck file-added event);
- path: direct child of `/opt/wazuh-fim-lab/watch`;
- filename: `p03-ar-canary-[A-Za-z0-9][A-Za-z0-9_-]{0,63}.txt`;
- description identifies controlled Active Response canary creation.

This is a lab canary rule, not a detection for all sensitive-file activity. Rule `100038` has a live Manager alert in test `execd-20261220-002`.

## 3. Active Response configuration

The recorded Manager trigger block is:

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

Merge the block into the existing Manager `/var/ossec/etc/ossec.conf`; never replace the complete file or duplicate an existing command definition. The executable is deployed on Agent 001 under `/var/ossec/active-response/bin/` with root ownership and restrictive permissions.

The evidence package contains the captured trigger block at `tests/active-response/evidence/adapter-execd-20261220-002/final-closeout-20261220/manager-restore/p03-trigger-block.xml`. This is a snippet, not a complete Manager configuration export or before/after diff.

## 4. Adapter contract

Source: `scripts/response/p03-auto-quarantine-canary.py`.

The adapter accepts only:
1. Wazuh 4.x protocol version 1.
2. `command=add` and an empty `extra_args` array.
3. rule ID `100038`, level `12`, Agent ID `001`.
4. a valid alert ID.
5. `syscheck.event=added`.
6. a canonical direct-child path under `/opt/wazuh-fim-lab/watch`.
7. a basename matching the dedicated canary pattern.
8. a regular file without symlink or hardlink semantics.
9. the exact first-line marker `P03_AUTO_QUARANTINE_CANARY`.
10. a SHA256 equal to the current file content and the hash in the alert.

The adapter also rejects duplicate/replayed alert IDs, limits input and canary size, uses a protected root-owned state directory and lock, and emits structured audit records. It invokes `/usr/local/sbin/wazuh-project03-quarantine` with an argument array; it does not interpolate alert fields into a shell command.

Adapter audit log:

`/var/log/wazuh-project03-active-response-canary.jsonl`

Quarantine utility audit log:

`/var/log/wazuh-project03-quarantine.log`

## 5. Recovery model

The configured `timeout_allowed=no` makes this a stateless, one-time quarantine action. Wazuh does not send an automatic `delete` action. A reviewer obtains the exact quarantine item and invokes the utility's `restore` operation after confirming that restoration is appropriate.

Do not describe this as automatic recovery or a complete `add`/`delete` lifecycle. The accepted test verifies a separate manual restore with hash and metadata checks.

## 6. Validation record

The live run `execd-20261220-002` establishes this chain:

1. Manager alert `100038`, ID `1797804859.724963`, for Agent `001`.
2. Adapter audit records `accepted` and `quarantine_succeeded` with the same alert ID.
3. Canary source absent after quarantine.
4. Quarantine item and manifest version 2 present.
5. Payload SHA256 matches the alert/manifest value.
6. Manager recorded rule `100030` for the file deletion side effect of the move; this is not an AR `delete`.
7. Manual restore returned the file to the original path.
8. Restore verification passed for SHA256, device/inode, UID/GID, mode, size, mtime and ACL/xattr state.
9. The adapter did not record a second execution after restore.

See [RESULTS-20261220.md](../tests/active-response/RESULTS-20261220.md) and the [evidence register](../evidence/README.md).

## 7. Remaining validation gaps

Do not mark the following as accepted without new output and evidence:

- rule-boundary R05–R08 (wrong-name, nested path, outside-root and explicit preservation of other FIM rules);
- utility fault/concurrency Q14–Q18 (concurrent modification, audit-log write failure, concurrent duplicate and restore-failure handling);
- cross-project response checks E01/E08/E09;
- complete Manager `ossec.conf` before/after diff and an independent retained execd log extract;
- separate Manager-side restore event (none was found in the recorded alert inventory).

The empty `active-response-audit-matches.log` is not positive evidence. Use the adapter JSONL audit correlated with the Manager alert and quarantine verification artifacts as the recorded operation trace.

## 8. Production policy boundary

This canary validates only the intentionally named/marked lab fixture. It does not authorize automatic quarantine under `/etc/ssh`, `/etc/cron*`, `/etc/systemd`, `/home/*/.ssh` or other production-sensitive paths. A production response requires a separate allow-list, dependency analysis, approval model and recovery test.

## References

- Wazuh custom Active Response scripts: https://documentation.wazuh.com/current/user-manual/capabilities/active-response/custom-active-response-scripts.html
- Wazuh Active Response configuration: https://documentation.wazuh.com/current/user-manual/reference/ossec-conf/active-response.html
- Wazuh command configuration: https://documentation.wazuh.com/current/user-manual/reference/ossec-conf/commands.html
- Wazuh custom FIM rules: https://documentation.wazuh.com/current/user-manual/capabilities/file-integrity/creating-custom-fim-rules.html
