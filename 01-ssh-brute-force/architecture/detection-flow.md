# Detection Flow — SSH Brute Force Detection

## 1. Event source

The Wazuh Agent on `my-agent` collects SSH authentication events
and forwards them to `my-server`.

Test source:

- Kali: `192.168.122.112`

Monitored endpoint:

- `my-agent`: `192.168.122.208`

Manager:

- `my-server`: `192.168.122.178`

## 2. Correlation anchor

Failed authentication events from non-trusted sources are matched
by internal rule `100011`.

The anchor:

- Uses parent rule `5760`.
- Excludes trusted source `192.168.122.1`.
- Uses `no_log`.
- Supplies matching events to higher-level rules.

The anchor is not a user-facing alert and does not trigger
Active Response.

## 3. Detection paths

### SSH soft detection — 100001

Three matching authentication failures from the same source IP
within 120 seconds trigger rule `100001`.

### SSH brute force — 100002

Repeated failures for the same username and source IP are
correlated through rule `100011`.

The configured threshold is `frequency=4` and
`timeframe=120`, with the observed custom alert on the
fifth matching event.

Rule `100002` triggers Active Response.

### Public-key failure — 100003

A failed public-key authentication event is matched through
parent rule `5716` and the `Failed publickey` condition.

It generates a detection alert but does not automatically
trigger firewall blocking.

### Password spraying — 100004

Rule `100004` correlates five failed authentication events
from the same source IP with different usernames within
300 seconds.

Rule `100004` triggers Active Response.

### Successful authentication after failures — 100005

Rule `100005` correlates an authentication-success event
with a prior `100001` event for the same source IP and username
within 300 seconds.

The validated scenario uses three failed attempts followed
by a successful authentication.

Rule `100005` triggers Active Response.

### Trusted source — 100010

Rule `100010` identifies failed SSH authentication from
the trusted administrative source `192.168.122.1`.

It is not a firewall-blocking rule.

## 4. Active Response policy

| Trigger | Response | Timeout |
|---|---|---:|
| `100002` | `firewall-drop` | 600 seconds |
| `100004` | `firewall-drop` | 600 seconds |
| `100005` | `firewall-drop` | 600 seconds |

The response is executed locally on the affected Agent.

## 5. Firewall enforcement and recovery

For response-enabled rules, the validated sequence is:

```text
Authentication events
        |
        v
Wazuh Manager analysis
        |
        v
Custom detection alert
        |
        v
Active Response add
        |
        v
firewall-drop on my-agent
        |
        v
Actual firewall DROP
        |
        v
New SSH connection blocked
        |
        v
600-second timeout
        |
        v
Active Response delete
        |
        v
Firewall rule removal
        |
        v
TCP/22 and SSH access restored
```

The complete response and recovery path has been validated
for rules `100002`, `100004` and `100005`.

## 6. Validation boundaries

Synthetic event tests validate Wazuh rule matching.

Live SSH and firewall tests separately validate:

- The source of the event.
- The Manager alert.
- Agent Active Response execution.
- Actual firewall state.
- Connection blocking.
- Automatic removal.
- Recovery of SSH access.

Blocking a source IP does not by itself prove termination of
an already-established SSH session or complete remediation
of a potentially compromised account.

## 7. Project status

**DONE — accepted validation scope, 2026-12-06.**
