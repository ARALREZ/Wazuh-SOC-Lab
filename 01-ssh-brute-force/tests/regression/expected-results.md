# SSH Brute Force — Expected Regression Results

**Target release:** Wazuh 4.14.10-1
**Manager:** `192.168.122.178`
**Agent:** `192.168.122.208`
**Attacker:** `192.168.122.112`
**Trusted source:** `192.168.122.1`

This file defines expected rule behavior. Actual executed results
are recorded in `reports/test-results.md` and the validation
evidence directory.

## 1. Expected custom rule levels

| Rule | Purpose | Level |
|---|---|---:|
| 100001 | SSH soft detection | 6 |
| 100002 | SSH brute force | 10 |
| 100003 | Public-key failure | 6 |
| 100004 | Password spraying | 10 |
| 100005 | Successful login following suspicious failures | 14 |
| 100010 | Trusted-source identification | 3 |
| 100011 | Internal correlation anchor | 1 |

Rule `100011` uses `no_log` and is not intended to produce
a separate visible alert for each matching failure.

## 2. Positive scenarios

| Scenario | Expected custom rule |
|---|---|
| 3 failed passwords from one source within 120 seconds | 100001 |
| 5 failed passwords for the same username | 100001, 100002 |
| 10 failed passwords for the same username | 100001, 100002 |
| Failed public-key authentication | 100003 |
| 5 different usernames from one source within 300 seconds | 100004 |
| 3 failures followed by successful login for the same source and username | 100001, 100005 |
| 5 failures followed by successful login | 100001, 100002, 100005 |
| 8 failures followed by successful login | 100001, 100002, 100005 |
| Trusted source failed authentication | 100010 only |

## 3. Correlation details

### Rule 100001

- Anchor: `100011`.
- Frequency: 3.
- Timeframe: 120 seconds.
- Constraint: `same_srcip`.

### Rule 100002

- Anchor: `100011`.
- Frequency: 4.
- Timeframe: 120 seconds.
- Constraints: `same_srcip`, `same_user`.

The observed five-attempt sequence generates rule `100002`
on the fifth matching failed authentication event.

### Rule 100004

- Anchor: `100011`.
- Frequency: 5.
- Timeframe: 300 seconds.
- Constraints: `same_srcip`, `different_user`.

The scenario requires five different usernames from one source IP.

### Rule 100005

- Successful event group: `authentication_success`.
- Prior correlation event: `100001`.
- Frequency: 2.
- Timeframe: 300 seconds.
- Constraints: `same_srcip`, `same_user`.

The rule correlates the earlier soft-detection event with
the subsequent successful authentication event.

## 4. Negative and boundary scenarios

| Scenario | Expected behavior |
|---|---|
| 2 failed passwords | No `100001` or `100002` |
| 4 failed passwords | `100001` only |
| 5 failures outside the 120-second window | No `100002` |
| 4 different usernames | No `100004` |
| 5 failures for one username | No password-spraying alert |
| Mixed source IP addresses | No cross-source correlation |
| Success for a different username | No `100005` |
| Success from a different source IP | No `100005` |
| Success after 300 seconds | No `100005` |
| Trusted source failures | `100010` only |

## 5. Regression inventory

The runner defines:

- 17 fast cases.
- 6 slow time-window cases.

The accepted validation result is:

| Suite | Accepted cases | Result |
|---|---:|---|
| Fast regression | 17 | 17/17 PASS |
| Selected slow regression | 5 | 5/5 PASS |
| Additional boundary case | 1 | Excluded from accepted scope |

The additional boundary case is not counted as passed.

Four focused tests for rule `100005` are also recorded separately
and all four passed.

The accepted 17 + 5 regression count must not be presented
as a complete 17 + 6 slow-suite execution.

## 6. Active Response policy

Only the following rules trigger automatic firewall blocking:

| Rule | Command | Location | Timeout |
|---|---|---|---:|
| 100002 | `firewall-drop` | `local` | 600 seconds |
| 100004 | `firewall-drop` | `local` | 600 seconds |
| 100005 | `firewall-drop` | `local` | 600 seconds |

Rules `100001`, `100003`, `100010` and `100011` do not
trigger automatic firewall blocking.

A regression result does not independently prove Active Response.
Live firewall verification is recorded separately.

## 7. Validation references

- Runner: `tests/regression/test_ssh_rules.py`
- Actual results: `reports/test-results.md`
- Evidence: `evidence/validation-20261205/`
- Evidence register: `evidence/README.md`

**Status: DONE — accepted validation scope, 2026-12-06.**
