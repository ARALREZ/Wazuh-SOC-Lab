# Project 03 — Safe Active Response Extension

**Current response:** administrator-invoked manual quarantine.
**Proposed extension:** a canary-scoped Wazuh Active Response that automatically quarantines only a dedicated test fixture under the existing Project 03 watch directory.
**Do not deploy this against rules `100031–100037` as a blanket response.** Those rules cover sensitive system paths, while the existing quarantine utility is restricted to direct children of `/opt/wazuh-fim-lab/watch`. More importantly, automatically moving SSH, cron, systemd or other critical configuration files can break the endpoint.

## 1. Design decision

Retain the current manual quarantine tool as the trusted containment engine. Add a separate, narrow Active Response adapter. The adapter must not contain its own file-moving implementation; it validates the Wazuh event and invokes the already-reviewed quarantine utility.

Use reserved Project 03 Rule ID `100038` for a dedicated canary file creation event only. The rule must match one exact filename pattern under the existing lab watch root. It must not match `/etc`, `/home`, `/usr`, arbitrary user files or all FIM alerts.

## 2. Detection rule example

The official Wazuh FIM rule examples use the decoded `file` field for path matching and `554` for a file-added event. Validate this against the current Project 03 rules with `wazuh-logtest` before deployment.

```xml
<group name="local,syscheck,project03,active_response,">
  <rule id="100038" level="12">
    <if_sid>554</if_sid>
    <field name="file" type="pcre2">^/opt/wazuh-fim-lab/watch/p03-ar-canary-[A-Za-z0-9._-]+\.txt$</field>
    <description>Project 03: controlled quarantine canary created in the lab watch directory</description>
    <group>project03,quarantine_canary,</group>
  </rule>
</group>
```

This is deliberately not a generic sensitive-file rule. It fires only for a file whose name matches the canary naming convention. Before using it, confirm that Rule `100038` is unused in the current Manager rule set and that `554` is the correct parent for the event observed by this Agent.

## 3. Active Response configuration

Add the following blocks to the existing Manager `/var/ossec/etc/ossec.conf`. Merge them into the existing `<ossec_config>` document; do not replace the file and do not duplicate any existing `<command>` definition.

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

`location=local` executes the response on the Agent that generated the alert. The custom executable therefore belongs on `my-agent` under `/var/ossec/active-response/bin/`, with root ownership and restrictive permissions. The command definition and trigger block belong in the Manager configuration.

`timeout_allowed=no` is intentional for a one-time quarantine action. Wazuh will not automatically invoke a `delete` action to restore the file. Restore remains an explicit, audited operation using the existing restore command. If you later decide to implement an automatic timeout restore, implement the complete stateful Active Response protocol, including `add`, `delete`, duplicate-key checking and the recovery operation; simply setting `timeout_allowed=yes` is not sufficient.

## 4. Adapter contract

Create `p03-auto-quarantine-canary.py` on the Agent. It must:

1. Read one newline-terminated JSON message from STDIN and parse it with Python's standard `json` module.
2. Reject malformed or incomplete JSON without changing the filesystem.
3. Accept only `command == "add"`.
4. Accept only `parameters.alert.rule.id == "100038"`.
5. Accept only `parameters.alert.agent.id == "001"`.
6. Extract `parameters.alert.syscheck.path` and `parameters.alert.syscheck.sha256_after` from the exact FIM alert structure observed in the lab.
7. Accept only a canonical direct-child file under `/opt/wazuh-fim-lab/watch` whose basename matches `p03-ar-canary-*.txt`.
8. Reject symlinks, hardlinks and non-regular files.
9. Require the dedicated canary marker in the file contents, for example `P03_AUTO_QUARANTINE_CANARY` on the first line.
10. Compare the alert SHA-256 to the current file and reject stale/changed content.
11. Invoke `/usr/local/sbin/wazuh-project03-quarantine` using an argument array (never shell string interpolation).
12. Log accepted, rejected and failed actions with the Wazuh alert ID, rule ID, Agent ID, target path and result. Do not write untrusted alert text directly into a shell command.

Important hardening item: extend the existing quarantine utility with an `expected_sha256` argument and make it compare the expected digest immediately before the atomic rename. A wrapper-only hash check leaves a time-of-check/time-of-use gap between the wrapper and the quarantine command. Preserve the utility's current path, link-count, ownership, atomic-rename, manifest and audit protections.

## 5. Deployment locations

Agent `my-agent`:

```text
/var/ossec/active-response/bin/p03-auto-quarantine-canary.py
/usr/local/sbin/wazuh-project03-quarantine
```

Manager `my-server`:

```text
/var/ossec/etc/ossec.conf
/var/ossec/etc/rules/<existing-project03-rule-file>.xml
```

The custom Active Response executable must be owned by `root:wazuh` and have mode `0750`, consistent with the Wazuh custom Active Response deployment guidance. Confirm the exact interpreter path and script execution under the Agent's Wazuh service environment.

## 6. Validation sequence

Do not enable the trigger until all offline tests pass.

### Offline adapter tests

- Invalid JSON.
- Empty input.
- `command=delete` and any unsupported command.
- Wrong rule ID.
- Wrong Agent ID.
- Missing path or SHA-256.
- Path outside the watch root.
- Nested path, `..`, symlink, hardlink, FIFO and directory.
- Wrong filename prefix.
- Missing canary marker.
- Alert SHA-256 does not match the current file.
- Duplicate alert and replay.
- Quarantine tool non-zero exit.

Every negative case must leave the source file untouched and emit an auditable rejection result.

### Wazuh configuration validation

On the Manager, validate the Active Response configuration with:

```bash
sudo /var/ossec/bin/wazuh-execd -t
sudo /var/ossec/bin/wazuh-analysisd -t
```

Also run the Project 03 regression and confirm Rule `100038` does not collide with any other loaded rule. Do not restart the Manager until the current configuration has been backed up and the diff reviewed.

### Controlled live canary

1. Keep the Active Response disabled while verifying Rule `100038` with `wazuh-logtest`.
2. Create one inert canary file directly inside `/opt/wazuh-fim-lab/watch` with the required prefix and marker.
3. Confirm the Agent generates the FIM event and the Manager raises Rule `100038` for Agent `001`.
4. Enable only the `100038` response block.
5. Repeat with a new test-run ID and verify the source disappears only because the exact quarantine item was created.
6. Verify SHA-256, manifest, owner/mode, audit log and item path.
7. Restore through the existing restore command and verify the original path, SHA-256 and metadata.
8. Confirm unrelated files and all Projects 01, 02, 04 and 05 response blocks remain unchanged.

## 7. Production policy boundary

This canary proves that Wazuh can call the Project 03 quarantine utility safely for one deliberately named lab fixture. It does **not** justify automatically quarantining files under `/etc/ssh`, `/etc/cron*`, `/etc/systemd`, `/home/*/.ssh` or other production-sensitive paths.

A future production response needs a separate per-path policy, file-type/ownership allow-list, dependency analysis, rollback test, incident approval model and test evidence. Keep the current manual analyst workflow for the existing sensitive-file detections until that work is complete.

## References

- Wazuh custom Active Response scripts: https://documentation.wazuh.com/current/user-manual/capabilities/active-response/custom-active-response-scripts.html
- Wazuh Active Response configuration: https://documentation.wazuh.com/current/user-manual/reference/ossec-conf/active-response.html
- Wazuh command configuration: https://documentation.wazuh.com/current/user-manual/reference/ossec-conf/commands.html
- Wazuh custom FIM rules: https://documentation.wazuh.com/current/user-manual/capabilities/file-integrity/creating-custom-fim-rules.html
