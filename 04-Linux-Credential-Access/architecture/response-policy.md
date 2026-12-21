# Project 04 — Active Response Policy

## Objective

On critical alert `100042`, contain only the fixed dedicated lab account `p04-labuser`: lock password authentication, expire the account for PAM account checks (including SSH public-key authentication with effective `UsePAM yes`), and terminate current sessions/processes.

## Preconditions

The response script requires:

1. Valid Wazuh JSON on STDIN.
2. `command=add`.
3. Alert rule ID exactly `100042`.
4. Alert Agent ID exactly `001`.
5. Numeric Auditd AUID present.
6. `p04-labuser` exists and has UID >= 1000.
7. Alert AUID equals the current UID of `p04-labuser`.
8. Effective `sshd -T` output reports `usepam yes`.
9. The shadow account-expiry field is unset, `-1`, or the exact P04 marker day; unrelated existing expiry is not overwritten.
10. Password state is verified as `L`, expiry day as `1`, and no target processes remain after session termination.

Any mismatch is skipped or refused and logged. The username is hard-coded; it is never accepted from alert data.

## Manager fragment

`wazuh/configs/manager-active-response.xml` is a fragment for the existing Manager `/var/ossec/etc/ossec.conf`, not a replacement file. Insert the command/response once and preserve Projects 01–03 blocks.

```xml
<command>
  <name>p04-lock-test-account</name>
  <executable>p04-lock-test-account.sh</executable>
  <timeout_allowed>no</timeout_allowed>
</command>
<active-response>
  <disabled>no</disabled>
  <command>p04-lock-test-account</command>
  <location>local</location>
  <rules_id>100042</rules_id>
</active-response>
```

The `disabled` element is mandatory in Wazuh 4.x Active Response blocks. `no` enables the response.

## Recovery and limitations

The response is stateless; automatic unlock is not configured. After evidence capture, an administrator runs `scripts/cleanup_credential.sh`, which unlocks only `p04-labuser`, clears the expiration introduced by the response, and verifies `p04-labuser=P`, expiry `never`, and `aralrez=P`. Any temporary SSH test key must also be removed and the original `.ssh` state restored.

The 2026-12-21 live test confirmed the same valid public key worked before containment, was rejected by PAM after expiration, and worked again after recovery. An existing SSH session was terminated and no target processes remained. This is account-level containment, not host isolation or IP blocking.
