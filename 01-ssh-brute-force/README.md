# Project 01 — SSH Brute Force Detection

**Status:** DONE — accepted validation scope
**Platform:** Wazuh 4.14.10-1
**Last validated:** 2026-12-06

## Overview

Project 01 implements SSH authentication threat detection and automated
response using Wazuh.

The scenario covers repeated failed SSH authentication, brute-force
activity, password spraying, public-key authentication failures,
successful authentication following suspicious failures and trusted
administrative source identification.

Selected high-severity detections trigger automated IP containment
through Wazuh Active Response and the `firewall-drop` command.

## Scope

The project includes:

- SSH authentication event collection.
- Custom Wazuh detection rules.
- Event correlation and hidden correlation anchors.
- Trusted-source exclusion.
- Active Response and firewall enforcement.
- Positive, negative and boundary test cases.
- Fast and slow regression tests.
- Live SSH and firewall validation.
- Evidence retention and validation documentation.

## Lab environment

| System | Role | Address |
|---|---|---|
| Kali | Authorized test host | `192.168.122.112` |
| `my-agent` | Monitored Ubuntu endpoint | `192.168.122.208` |
| `my-server` | Wazuh Manager | `192.168.122.178` |
| Fedora | Administration / trusted source | `192.168.122.1` as observed by Agent |

Wazuh Manager and Agent package version: `4.14.10-1`.

Operating system on Manager and Agent: Ubuntu 24.04.5 LTS.

## Detection rules

The project uses six user-facing detection and identification rules
and one internal correlation anchor.

| Rule ID | Purpose | Level |
|---|---|---:|
| `100001` | SSH soft detection | 6 |
| `100002` | Confirmed SSH brute force | 10 |
| `100003` | Failed public-key authentication | 6 |
| `100004` | SSH password spraying | 10 |
| `100005` | Successful login following correlated failures | 14 |
| `100010` | Trusted-source identification | 3 |
| `100011` | Hidden SSH failure correlation anchor (`no_log`) | 1 |

Rule `100011` is an internal correlation mechanism. It suppresses
individual anchor alerts and supplies matching events to the
higher-level detection rules.

## Active Response policy

Active Response is enabled for the following rules:

| Rule ID | Command | Location | Timeout |
|---|---|---|---:|
| `100002` | `firewall-drop` | `local` | 600 seconds |
| `100004` | `firewall-drop` | `local` | 600 seconds |
| `100005` | `firewall-drop` | `local` | 600 seconds |

The response blocks are maintained in:

`wazuh/configs/active-response.xml`

The response policy intentionally does not block on rules
`100001`, `100003`, `100010` or the internal anchor `100011`.

Rule `100001` provides an initial detection signal.
Rule `100003` identifies a public-key authentication failure.
Rule `100010` identifies the trusted administrative source.

Not every authentication anomaly should automatically cause
firewall containment.

The trusted source is `192.168.122.1`, as observed by the Agent.

## Correlation model

The internal rule `100011` matches failed SSH authentication events
from non-trusted sources.

The main detection rules use source IP, username and event-window
constraints to separate brute force activity from password spraying.

Rule `100005` correlates a successful authentication event with
an earlier `100001` soft-detection event for the same source IP
and username within the configured time window.

See:

- [System architecture](architecture/architecture.md)
- [Detection flow](architecture/detection-flow.md)
- [Correlation anchor 100011](architecture/correlation-anchor-100011.md)

## Regression tests

The regression runner is:

`tests/regression/test_ssh_rules.py`

The runner defines:

- 17 fast regression cases.
- 6 slow time-window cases.

Accepted validation results:

| Test suite | Result |
|---|---|
| Fast regression | 17/17 PASS |
| Selected slow regression | 5/5 PASS |
| Additional boundary case | Excluded from accepted scope |
| Focused rule 100005 tests | 4/4 PASS |
| `wazuh-analysisd -t` | PASS |

The accepted regression scope is 17 fast and 5 selected slow cases.
The additional boundary case is not counted as passed.

Synthetic `wazuh-logtest` results are separate from live SSH
and firewall validation.

## Live validation

Live SSH detection has been validated for:

- Rule `100001`.
- Rule `100002`.
- Rule `100003`.
- Rule `100004`.
- Rule `100005`.
- Rule `100010`.

The Active Response path has been validated for rules
`100002`, `100004` and `100005`.

The validated response sequence is:

1. Manager generates the triggering alert.
2. Active Response executes `add` on the Agent.
3. Firewall receives the DROP rule.
4. New TCP/22 connections from the blocked source are rejected
   or time out.
5. Active Response executes automatic `delete` after the
   configured 600-second timeout.
6. Firewall block is removed.
7. TCP/22 connectivity and SSH access are restored.

The 100002 recovery test on 2026-12-06 confirmed renewed TCP/22
availability and successful SSH authentication from Kali.

The 100004 scenario uses five different usernames.
The 100005 scenario uses three failed SSH attempts followed by
a successful authentication.

The configured Active Response timeout remains 600 seconds.

## Evidence

The evidence register is maintained in:

`evidence/README.md`

Test results are maintained in:

`reports/test-results.md`

The accepted validation package is stored under:

`evidence/validation-20261205/`

Some files in that directory are historical snapshots from
2026-12-05. Their original contents are retained. The final
validation status and later operational results are recorded
separately in the current report.

## Current status

**DONE — accepted validation scope (2026-12-06).**

Detection, correlation, regression testing and the configured
Active Response scenarios have been validated.

The project is considered complete within the documented
accepted validation scope. The excluded boundary case is not
represented as a passing test.

## Related project

[Project 00 — Wazuh Installation and Agent Deployment](../00-wazuh-installation-and-agent-deployment/README.md)
