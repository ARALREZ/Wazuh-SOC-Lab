# Project 01 — SSH Brute Force Detection

**Status:** DONE
**Platform:** Wazuh 4.14.10  
**Last updated:** 2026-12-06

## Overview

This project demonstrates SSH authentication threat detection and automated response using Wazuh.

The lab focuses on detecting repeated failed SSH logins, brute-force activity, password spraying, failed public-key authentication and successful authentication following suspicious failed-login activity. Selected high-severity detections can trigger automated IP blocking through Wazuh Active Response.

The project is an applied detection-engineering scenario. Wazuh platform installation and initial agent deployment are documented separately in Project 00.

## Scope

The implementation includes:

- SSH authentication event collection from the monitored Linux endpoint.
- Custom Wazuh detection rules.
- Correlation of authentication events.
- Trusted-source exclusion.
- Active Response using `firewall-drop`.
- Positive, negative, boundary and regression tests.
- Live validation of detection and firewall response.

## Lab

| System | Role | Address |
|---|---|---|
| Kali | Authorized test host | `192.168.122.112` |
| `my-agent` | Monitored Ubuntu endpoint | `192.168.122.208` |
| `my-server` | Wazuh Manager | `192.168.122.178` |
| Fedora | Administration / trusted source | `192.168.122.1` as observed by the Agent |

Wazuh Manager and Agent use package version `4.14.10-1`.

## Detection and Response

The project contains the following custom rules:

| Rule ID | Purpose |
|---|---|
| `100001` | SSH soft detection |
| `100002` | SSH brute-force detection |
| `100003` | Failed public-key authentication |
| `100004` | SSH password spraying |
| `100005` | Successful login following correlated failed authentication |
| `100010` | Trusted-source identification |



<!-- P01_AR_POLICY_START -->
Active Response is configured for rules `100002`, `100004` and `100005`. All three use `firewall-drop`, `location=local` and a 600-second timeout.
<!-- P01_AR_POLICY_END -->

Detailed rule conditions, thresholds and event correlation are documented in the architecture files. The repository XML files are the configuration references for this project.

## Documentation

- [System architecture](architecture/architecture.md)
- [Detection flow](architecture/detection-flow.md)
- [Correlation anchor for rule 100011](architecture/correlation-anchor-100011.md)
- [Test results](reports/test-results.md)
- [Evidence register](evidence/README.md)
- [Expected regression results](tests/regression/expected-results.md)

## Tests

The regression runner is `tests/regression/test_ssh_rules.py`.

It contains 17 fast cases and 6 slow time-window cases. The runner uses the local Wazuh `wazuh-logtest` utility and must be executed on the Wazuh Manager. Run results must be recorded in `reports/test-results.md` only after the corresponding test run has actually completed.

Synthetic `wazuh-logtest` results do not prove live SSH connectivity or firewall enforcement. Those require separate live tests and evidence.

## Current Status

**Status: DONE — accepted validation scope (2026-12-06).**

The project implements and validates SSH soft detection, brute-force detection, public-key authentication failures, password spraying, successful authentication following suspicious failures and trusted-source identification.

Live detection scenarios for rules `100001`, `100002`, `100003`, `100004`, `100005` and `100010` have been validated.

The Active Response path has been validated for `100002`, `100004` and `100005`: Manager alert, Agent execution, actual firewall DROP, blocked TCP/22 connection, automatic deletion and restored SSH access.

Regression evidence: 17/17 fast cases PASS and 5/5 selected slow cases PASS. One additional boundary case was explicitly excluded from the accepted evidence scope and is not counted as passed.

See [Test Results](reports/test-results.md) and [Evidence Register](evidence/README.md) for the validation details.

## Related Project

[Project 00 — Wazuh Installation and Agent Deployment](../00-wazuh-installation-and-agent-deployment/README.md)

<!-- VALIDATION-UPDATE-20261205 -->

## Validation update — 5 December 2026

**Project status: IN PROGRESS**

Wazuh version: 4.14.10-1.

### Detection rules

| Rule | Purpose |
|---|---|
| 100001 | SSH soft detection |
| 100002 | Confirmed SSH brute force |
| 100003 | Public-key authentication failure |
| 100004 | Password spraying |
| 100005 | Successful login following brute-force detection |
| 100010 | Trusted administrative source |
| 100011 | Hidden SSH correlation anchor (`no_log`) |

Trusted administrative source: `192.168.122.1`.

### Validation evidence

- Fast regression: 17/17 PASS.
- Selected slow regression: 5/5 PASS.
- Focused rule 100005 tests: 4/4 PASS.
- `wazuh-analysisd -t`: PASS.

Accepted regression scope: 22 selected cases.

Rules 100002 and 100005 are configured for `firewall-drop`
with a 600-second timeout.

Fresh live Active Response verification and final Git review
remain outstanding.

Evidence: `evidence/validation-20261205/`.

<!-- END VALIDATION-UPDATE-20261205 -->
