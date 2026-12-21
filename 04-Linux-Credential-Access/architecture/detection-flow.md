# Project 04 — Detection Flow

```text
Kali (192.168.122.112)
  |
  | SSH login as p04-labuser
  v
my-agent (192.168.122.208) — Ubuntu / Auditd / Wazuh Agent 001
  |
  | denied access to /etc/shadow
  | Auditd event: key=shadow_access, success=no, auid=1008
  v
/var/log/audit/audit.log
  |
  | one Wazuh localfile reader (log_format=audit)
  v
Wazuh Manager (192.168.122.178)
  |
  +--> 100040 / level 7 — one denied attempt
  +--> 100041 / level 10 — three attempts for same audit.auid in 90s
  +--> 100042 / level 12 — critical sequence for same audit.auid in 120s
         |
         | Active Response enabled only for 100042
         v
my-agent — p04-lock-test-account.sh
  |
  +--> verify command, rule 100042, Agent 001 and AUID
  +--> require effective sshd UsePAM yes
  +--> passwd -l p04-labuser
  +--> usermod --expiredate 1970-01-02 p04-labuser
  +--> loginctl terminate-user p04-labuser
  +--> verify no remaining processes (SIGKILL fallback if needed)
  +--> log CONTAINED to active-responses.log
```

## Important interpretation

The test source IP is useful for describing the SSH connection, but the detection and response are based on local Auditd identity (`audit.auid`), not source-IP blocking. A different AUID must not be combined into one correlation bucket and must not trigger the account lock.

The live test confirmed Manager alert `100042`, account expiration, rejection of the same valid public key previously used for baseline login, termination of an existing SSH session, zero remaining target processes and successful recovery. `wazuh-logtest` remains synthetic evidence and is not a substitute for live telemetry.
