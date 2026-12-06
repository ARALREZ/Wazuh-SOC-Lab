# SSH Correlation Anchor — Rule 100011

## Purpose

Rule `100011` is an internal correlation anchor for failed SSH
authentication events.

It matches parent rule `5760`, excludes the trusted administrative
source and uses `no_log` to avoid generating a separate visible
alert for every failed authentication event.

## Rule configuration

| Property | Value |
|---|---|
| Rule ID | `100011` |
| Parent rule | `5760` |
| Trusted source exclusion | `192.168.122.1` |
| Alert suppression | `no_log` |
| Level | 1 |
| Role | Internal correlation anchor |

## Rule relationships

| Rule | Correlation source | Frequency | Timeframe | Additional constraints |
|---|---|---:|---:|---|
| `100011` | `5760` | — | — | Excludes trusted source |
| `100001` | `100011` | 3 | 120 s | `same_srcip` |
| `100002` | `100011` | 4 | 120 s | `same_srcip`, `same_user` |
| `100004` | `100011` | 5 | 300 s | `same_srcip`, `different_user` |
| `100005` | `100001` plus success event | 2 | 300 s | `same_srcip`, `same_user` |

## Detection responsibilities

### Rule 100001

Initial SSH soft detection after three matching failures
within 120 seconds from the same source IP.

### Rule 100002

Confirmed brute-force detection for repeated failures against
the same username from the same source IP.

The observed fifth matching failure produces the custom alert.

### Rule 100004

Password-spraying detection for five different usernames
targeted from one source IP within 300 seconds.

### Rule 100005

Successful authentication correlated with an earlier
`100001` soft-detection event.

The same source IP and username must match within 300 seconds.
The successful authentication is a separate event in the
correlation sequence.

## Active Response policy

The internal anchor does not trigger a response.

Active Response is configured for:

| Rule | Command | Timeout |
|---|---|---:|
| `100002` | `firewall-drop` | 600 seconds |
| `100004` | `firewall-drop` | 600 seconds |
| `100005` | `firewall-drop` | 600 seconds |

Rules `100001`, `100003`, `100010` and `100011` do not
automatically block the source IP.

## Validation

The accepted regression scope consists of:

- 17/17 fast cases PASS.
- 5/5 selected slow cases PASS.
- One additional boundary case excluded from the accepted scope.
- Four focused rule `100005` scenarios PASS.

The live detection and Active Response scenarios are documented
separately in `reports/test-results.md`.

## Status

**DONE — accepted validation scope, 2026-12-06.**
