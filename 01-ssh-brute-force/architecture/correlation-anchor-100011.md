
# SSH Correlation Anchor — Rule 100011

<!-- VALIDATION-UPDATE-20261205 -->

## Purpose

Rule 100011 is an internal correlation anchor for SSH failures.
It matches base rule 5760, excludes the trusted administrative
source 192.168.122.1 and uses `no_log` to avoid a separate
visible alert for every failed authentication.

## Rule relationships

| Rule | Correlation source | Frequency | Timeframe |
|---|---|---:|---:|
| 100011 | 5760 | — | — |
| 100001 | 100011 | 3 | 120 s |
| 100002 | 100011 | 4 | 120 s |
| 100004 | 100011 | 5 | 300 s |
| 100005 | 100001 | 2 | 300 s |

Rule 100002 uses four prior matching events, corresponding to
the fifth failed authentication in the observed test sequence.

Rule 100004 uses `same_srcip` and `different_user`.

Rule 100005 uses `same_srcip` and `same_user` to correlate a
successful authentication with the prior 100001 soft-detection alert.

## Validation

The accepted validation scope consists of 22 selected regression
cases and four focused rule 100005 scenarios.

## Active Response

Rules 100002 and 100005 use `firewall-drop` with a 600-second
timeout. Fresh live add/drop/delete cycles remain required.

Project status: IN PROGRESS.

<!-- END VALIDATION-UPDATE-20261205 -->
