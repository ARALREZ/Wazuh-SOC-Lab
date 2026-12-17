# Project 01 — Evidence Register

**Project:** SSH Brute Force Detection & Active Response
**Environment:** Wazuh 4.14.10-1
**Last reviewed:** 2026-12-17 (repository evidence traceability review; no operational test was rerun)

## 1. Evidence policy

This directory contains screenshots and validation material
associated with the Project 01 lab.

Synthetic `wazuh-logtest` results are distinguished from live
SSH and firewall tests.

Never store passwords, private keys, `client.keys`, API tokens
or other authentication secrets in this directory.

A file being present in Git proves its presence, not automatically
the correctness of every detail visible inside an image. Screenshots
should be visually reviewed before being used as formal portfolio
or audit evidence.

## 2. Detection evidence

| File | Scenario | Repository status |
|---|---|---|
| `100001_soft.png` | SSH soft detection, rule 100001 | Present |
| `100002_brute_force.png` | SSH brute force, rule 100002 | Present |
| `100003_publickey.png` | Public-key failure, rule 100003 | Present |
| `100004-password-spraying.png` | Password spraying, rule 100004 | Present |
| `100005_critical.png` | Successful login following suspicious failures, rule 100005 | Present |
| `100010_trusted_ip.png` | Trusted-source identification, rule 100010 | Present |

## 3. Active Response evidence

The configured response policy applies to rules `100002`, `100004`
and `100005`, each using `firewall-drop`, `location=local` and
a 600-second timeout.

The accepted operational response sequence is:

1. Manager alert for the trigger rule.
2. Active Response `add`.
3. Actual firewall DROP.
4. New TCP/22 connection blocked.
5. Automatic Active Response `delete`.
6. Firewall rule removal.
7. TCP/22 and SSH access restored.

The accepted test report records PASS for all seven checks for all
three triggers. Per-trigger evidence indexes and the limits of the
retained artifacts are recorded below.

### Per-trigger evidence map

| Trigger | Scenario-specific evidence | Active Response evidence retained |
|---|---|---|
| `100002` — brute force | [`100002_brute_force.png`](100002_brute_force.png) | [Per-trigger record](active-response/live-20261205/100002/README.md), [AR log capture](active_responses_log.png), [firewall capture](iptables_drop.png). The root-level captures contain rule `100002` add/delete and firewall DROP details. |
| `100004` — password spraying | [`100004-password-spraying.png`](100004-password-spraying.png) | [Per-trigger record](active-response/live-20261205/100004/README.md). The screenshot shows rule `100004` followed by the Wazuh `651` Active Response event; it does not show a rule-specific firewall/delete/recovery trace. |
| `100005` — successful login after failures | [`100005_critical.png`](100005_critical.png) | [Per-trigger record](active-response/live-20261205/100005/README.md), [AR log capture](active_responses_log.png), [firewall capture](iptables_drop_kali.png). These captures show the `100005` add and DROP state; a dedicated per-rule delete/recovery capture is not retained. |

### Evidence attribution boundaries

- `100002_brute_force.png`, `active_responses_log.png` and
  `iptables_drop.png` contain matching rule `100002` event/response
  material from the 2026-11-12 capture. The directory
  `active-response/live-20261205/100002/` is a separate 2026-12-05
  test-cycle record with a 2026-12-06 follow-up; these capture sets are
  not represented as one test run.
- `100004-password-spraying.png` shows the rule `100004` alert and a
  subsequent `651` event described as
  `Host Blocked by firewall-drop Active Response`. No retained
  per-run artifact independently shows the rule-specific firewall
  DROP, automatic `delete` and restored SSH access for this trigger.
- `100005_critical.png` shows the `100005` alert and subsequent
  `651` event. `active_responses_log.png` includes an Active Response
  `add` payload with rule ID `100005`, and
  `iptables_drop_kali.png` shows the associated source-IP DROP state.
  A dedicated `100005` `delete` and post-expiry SSH recovery record
  is not present in the retained screenshots.
- `ar_blocked_ip.png` has no visible trigger rule ID or test timestamp.
  It is generic supplementary evidence and is not assigned exclusively
  to any one of the three triggers.
- The full BLOCK / DELETE / recovery result remains the accepted result
  recorded in [the test report](../reports/test-results.md#6-active-response-and-firewall).
  The limitations above describe the granularity of the retained
  per-trigger artifacts; they do not silently downgrade or fabricate
  the historical test result.

The live response policy is configured for rules `100002`,
`100004` and `100005`, each with a 600-second timeout.

## 4. Regression evidence

Validation files are stored under:

`validation-20261205/`

Accepted results:

| Suite | Result |
|---|---|
| Fast regression | 17/17 PASS |
| Selected slow regression | 5/5 PASS |
| Additional boundary case | Excluded from accepted scope |
| Focused rule 100005 | 4/4 PASS |
| `wazuh-analysisd -t` | PASS |

The accepted scope is 17 fast and 5 selected slow tests.
It is not represented as a complete 6/6 slow-suite run.

## 5. Historical validation snapshots

Some files under `validation-20261205/` are immutable snapshots
of the state recorded on 5 December 2026.

In particular:

- `manager/active-response-config.txt` is a historical Manager
  configuration snapshot from 5 December. It documents the
  configuration state at that time and does not include the later
  Project 01 `100004` response block.
- The current project configuration reference is
  `wazuh/configs/active-response.xml`, which includes rules
  `100002`, `100004` and `100005`.
- `active-response/live-20261205/100002/README.md` records the
  state of the particular test cycle when it was captured.
  Its follow-up verification is documented separately.

Historical evidence is retained as historical evidence. It must
not be silently rewritten to appear as though it had been captured
after the later configuration and validation updates.

## 6. Evidence acceptance criteria

1. Preserve original timestamps and source information.
2. Identify the relevant Agent, rule ID and scenario.
3. Sanitize unrelated usernames and sensitive information.
4. Correlate Manager alerts with Agent execution and firewall state.
5. Distinguish configuration validation from actual response execution.
6. Record automatic deletion and access recovery separately from
   the initial blocking event.
7. Keep historical snapshots separate from later validation results.

## 7. Project status

**DONE — accepted validation scope, 2026-12-06.**
