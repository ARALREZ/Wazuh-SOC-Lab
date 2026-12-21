# Project 04 — Live Account Containment Evidence

**Test date:** 2026-12-21

**Test source:** Kali `192.168.122.112`

**Agent:** `my-agent` `192.168.122.208`, ID `001`

**Manager:** `my-server` `192.168.122.178`

**Target:** `p04-labuser`, UID `1008`

**Administrator:** `aralrez`, UID `1000`

This redacted record is transcribed from operator-provided terminal output. It contains no private key, password, API key or authentication secret.

## Local regression

```text
Summary: 11/11 PASS, 0 FAIL
```

Bash syntax checks for the response and cleanup scripts and Python bytecode compilation completed without reported errors. The pre-existing detection regression remains 8/8 PASS.

## Live alert

Manager output:

```json
{
  "timestamp": "2026-12-21T16:26:33.905+0000",
  "agent": "my-agent",
  "rule_id": "100042",
  "auid": "1008"
}
```

## Containment execution

Agent Active Response records:

```text
2026-12-21T17:26:35+01:00 [P04-ActiveResponse] CONTAINED account=p04-labuser uid=1008 rule=100042 auid=1008 password=L expire_day=1 sessions=terminated remaining_processes=0
2026-12-21T17:33:09+01:00 [P04-ActiveResponse] CONTAINED account=p04-labuser uid=1008 rule=100042 auid=1008 password=L expire_day=1 sessions=terminated remaining_processes=0
```

Post-action checks showed password `L`, expiration day `1`, no process for UID `1008`, and no target-user session in `loginctl list-sessions`.

## Public-key baseline and block

Temporary Ed25519 key fingerprint:

```text
SHA256:CxQHeiOueb9ugW2sTbeFyh25/Jtk0kqEGKUjjD1iQvA
```

Before containment, the client explicitly offered the key and SSH reported `Authenticated ... using "publickey"`; the remote command returned `1008`.

After containment, the same key was explicitly offered and accepted at the SSH key-check stage, then PAM rejected the expired account before session creation:

```text
Offering public key: ... SHA256:CxQHeiOueb9ugW2sTbeFyh25/Jtk0kqEGKUjjD1iQvA explicit
Server accepts key: ... SHA256:CxQHeiOueb9ugW2sTbeFyh25/Jtk0kqEGKUjjD1iQvA explicit
Your account has expired; please contact your system administrator.
Connection closed by 192.168.122.208 port 22
```

This is a before/after comparison using the same real key, not an attempt made with a missing client identity.

## Existing-session termination

A pre-existing SSH session printed `P04_EXISTING_SESSION` while running a long-lived command, then reported `Connection to 192.168.122.208 closed by remote host.` The Agent response log reports `sessions=terminated remaining_processes=0`; `pgrep` found no target processes.

## Recovery and post-recovery access

The Agent cleanup script reported:

```text
RECOVERY VERIFIED
p04-labuser: password=P expiry=never
aralrez: password=P
```

The same test key then authenticated successfully and returned:

```text
1008
P04_RECOVERY_OK
```

Final cleanup showed `PASS: original SSH state restored`; both target and administrator remained in password state `P`. The `.ssh` directory and `authorized_keys` did not exist before the test and were removed after it. The temporary client private/public key files were also removed from Kali.

## Evidence interpretation

The Manager alert and Agent logs prove live detection and response execution. The before/after SSH output proves public-key account-policy enforcement. The long-lived SSH output and zero-process check prove session/process termination. Recovery and the post-recovery SSH result prove access restoration. Existing screenshots remain historical evidence of the earlier password-only implementation and are not represented as screenshots of this expanded test.
