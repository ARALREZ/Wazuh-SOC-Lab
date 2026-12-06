# Project 01 — Validation Evidence Index

**Historical package date:** 2026-12-05
**Final validation status:** 2026-12-06
**Wazuh:** 4.14.10-1

## 1. Accepted regression set

- 17/17 fast cases PASS.
- 5/5 selected slow cases PASS.
- 4/4 focused rule 100005 cases PASS.
- Wazuh analysisd validation PASS.

The accepted regression scope contains 22 selected cases.
One additional boundary case is excluded and is not counted
as passed.

## 2. Evidence contents

- `regression/fast-17.log`: accepted fast regression output.
- `regression/slow-01.log` through `slow-05.log`:
  selected slow regression output.
- `focused-100005/`: four focused rule 100005 test outputs.
- `manager/`: historical Manager configuration and validation
  snapshots.

## 3. Historical configuration note

`manager/active-response-config.txt` is a snapshot from
5 December 2026.

It records the Manager configuration captured at that time.
It must not be interpreted as the final configuration reference
for the later accepted Project 01 policy.

The current Project 01 response configuration is maintained in:

`wazuh/configs/active-response.xml`

It contains response blocks for rules `100002`, `100004`
and `100005`, each with a 600-second timeout.

## 4. Live Active Response follow-up

The initial live test record under
`evidence/active-response/live-20261205/100002/`
preserves the status recorded when that particular cycle
was captured on 5 December.

Subsequent validation confirmed the automatic deletion,
firewall rule removal and restored SSH access.

The final per-rule operational summary is maintained in:

`reports/test-results.md`

## 5. Final status

**DONE — accepted validation scope, 2026-12-06.**

The historical snapshots in this package are retained without
changing their original capture context.
