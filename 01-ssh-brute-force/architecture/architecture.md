# Architecture — SSH Brute Force Detection & Active Response

## 1. Purpose

Project 01 implements an SSH authentication detection and response
scenario using Wazuh.

The design separates event collection, central analysis, detection,
correlation, alert generation, automated response and validation.

The project distinguishes normal authentication failures, brute-force
activity, password spraying, public-key authentication failures and
successful authentication following suspicious failures.

## 2. Lab topology

| System | Role | Operating system | Address |
|---|---|---|---|
| Kali | Authorized test host | Kali Linux | `192.168.122.112` |
| `my-agent` | Monitored endpoint / Wazuh Agent | Ubuntu 24.04.5 LTS | `192.168.122.208` |
| `my-server` | Wazuh Manager | Ubuntu 24.04.5 LTS | `192.168.122.178` |
| Fedora | Administration / trusted source | Fedora | `192.168.122.1` as observed by Agent |

The trusted-source address is the address observed by the Agent
for Fedora-originated SSH traffic.

Wazuh Manager and Agent package version: `4.14.10-1`.

## 3. Component architecture

```text
+-----------------------+
| Kali test host        |
| 192.168.122.112       |
+-----------+-----------+
            |
            | SSH authentication attempts
            v
+-----------------------+
| my-agent              |
| 192.168.122.208       |
| Ubuntu / Wazuh Agent  |
| SSH / journald        |
+-----------+-----------+
            |
            | Wazuh event forwarding
            | TCP/1514
            v
+-----------------------+
| my-server             |
| 192.168.122.178       |
| Wazuh Manager         |
| Default + custom rules|
+-----------+-----------+
            |
            | Alerts
            v
+-----------------------+
| Wazuh Dashboard       |
| Detection visibility  |
+-----------------------+

For rules 100002, 100004 and 100005:

Wazuh Manager
      |
      | Active Response: firewall-drop
      v
my-agent firewall
      |
      +--> DROP source IP
      |
      +--> automatic DELETE after 600 seconds
```

## 4. Event collection

SSH authentication events are collected on `my-agent` and
forwarded to `my-server` by the Wazuh Agent over TCP/1514.

The deployed environment collects the relevant SSH events through
journald.

Do not configure a second authentication log input without first
checking for duplicate event ingestion.

## 5. Detection and correlation layer

Project rules are maintained in:

`wazuh/rules/ssh_brute_force_rules.xml`

The deployed Manager configuration uses the versioned project rules.

| Rule | Purpose | Level | Condition |
|---|---|---:|---|
| `100010` | Trusted source | 3 | Parent 5760 and source IP `192.168.122.1` |
| `100011` | Internal correlation anchor | 1 | Parent 5760, excludes trusted source, `no_log` |
| `100001` | SSH soft detection | 6 | 3 matching anchor events within 120 seconds, same source IP |
| `100002` | SSH brute force | 10 | Frequency 4, timeframe 120 seconds, same source IP and username |
| `100003` | Public-key failure | 6 | Parent 5716 and `Failed publickey` match |
| `100004` | Password spraying | 10 | Frequency 5, timeframe 300 seconds, same source IP and different usernames |
| `100005` | Successful login after suspicious failures | 14 | Successful authentication correlated with prior rule 100001, same source IP and username, within 300 seconds |

### Rule 100011 — internal correlation anchor

Rule `100011` matches failed SSH authentication events based on
parent rule `5760`.

It excludes the trusted source and uses `no_log`.

The anchor provides a consistent source of authentication-failure
events for rules `100001`, `100002` and `100004`.

It is not intended to create a separate visible alert for every
failed authentication event.

### Rule 100001 — soft detection

Rule `100001` detects three matching failed authentication events
within 120 seconds from the same source IP.

It provides an initial detection signal and is not configured
for automatic firewall blocking.

### Rule 100002 — brute force

Rule `100002` uses:

- `if_matched_sid`: `100011`
- `frequency`: 4
- `timeframe`: 120 seconds
- `same_srcip`
- `same_user`

The observed five-attempt sequence triggers the custom brute-force
alert on the fifth matching authentication failure.

### Rule 100003 — public-key authentication failure

Rule `100003` matches parent rule `5716` and the
`Failed publickey` event.

It identifies failed public-key authentication and does not
automatically block the source IP.

### Rule 100004 — password spraying

Rule `100004` uses:

- `if_matched_sid`: `100011`
- `frequency`: 5
- `timeframe`: 300 seconds
- `same_srcip`
- `different_user`

It detects attempts against multiple usernames from one source IP.

The live test uses five different usernames.

### Rule 100005 — successful login after suspicious failures

Rule `100005` requires a successful authentication event and
correlation with an earlier rule `100001` event.

Its conditions include:

- `if_group`: `authentication_success`
- `if_matched_sid`: `100001`
- `frequency`: 2
- `timeframe`: 300 seconds
- `same_srcip`
- `same_user`

The two correlated events are the earlier soft-detection event
and the subsequent successful authentication.

The validated live scenario consists of three failed SSH attempts
followed by a successful login.

This is a high-severity detection of a potentially compromised
authentication path. The firewall response limits subsequent
communication from the source IP; it does not by itself prove
that an existing SSH session has been terminated or that an
account compromise has been fully remediated.

## 6. Active Response layer

The project configuration reference is:

`wazuh/configs/active-response.xml`

Active Response policy:

| Trigger rule | Command | Location | Timeout |
|---|---|---|---:|
| `100002` | `firewall-drop` | `local` | 600 seconds |
| `100004` | `firewall-drop` | `local` | 600 seconds |
| `100005` | `firewall-drop` | `local` | 600 seconds |

`location=local` executes the response on the endpoint associated
with the triggering event.

The trusted administrative source is excluded from the relevant
detection logic and is maintained in the applicable whitelist.

The whitelist fragment is:

`wazuh/configs/global-whitelist.xml`

It must be merged into the existing Manager global configuration;
it is not a replacement for the complete global configuration.

### Response sequence

1. A response-enabled rule generates an alert.
2. Manager initiates the Active Response.
3. Agent executes `firewall-drop` with the source IP.
4. The firewall installs the DROP rule.
5. New connections from the source are blocked.
6. The configured timeout expires.
7. Active Response executes `delete`.
8. Firewall rules are removed.
9. Connectivity is restored.

The configured timeout for all three Project 01 response rules
is 600 seconds.

Rules `100001`, `100003`, `100010` and `100011` do not trigger
automatic firewall blocking.

## 7. Validation architecture

The project uses the following validation layers:

1. XML syntax and Wazuh Manager configuration validation.
2. Individual synthetic-event testing with `wazuh-logtest`.
3. Fast positive, negative and boundary regression tests.
4. Selected slow time-window regression tests.
5. Live SSH tests from Kali.
6. Manager alert and Agent Active Response validation.
7. Actual firewall DROP verification.
8. Connection-blocking verification.
9. Automatic `delete` and recovery verification.

Synthetic `wazuh-logtest` testing validates rule matching. It does
not independently prove network blocking or Active Response execution.

## 8. Accepted validation results

| Validation | Result |
|---|---|
| Fast regression | 17/17 PASS |
| Selected slow regression | 5/5 PASS |
| Additional boundary case | Excluded from accepted scope |
| Focused rule 100005 tests | 4/4 PASS |
| `wazuh-analysisd -t` | PASS |
| Live detection rules | 100001, 100002, 100003, 100004, 100005, 100010 |
| Live Active Response | 100002, 100004, 100005 |

## 9. Related project files

- Detection rules: `wazuh/rules/ssh_brute_force_rules.xml`
- Active Response: `wazuh/configs/active-response.xml`
- Whitelist fragment: `wazuh/configs/global-whitelist.xml`
- Regression runner: `tests/regression/test_ssh_rules.py`
- Expected results: `tests/regression/expected-results.md`
- Test report: `reports/test-results.md`
- Evidence register: `evidence/README.md`

## 10. Project status

**DONE — accepted validation scope, 2026-12-06.**

The project documents the validated detection, correlation,
response and recovery scenarios. The additional excluded boundary
case is not counted as a passing test.
