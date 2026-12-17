# Project 01 — Test Results

**Report date:** 2026-12-06
**Project status:** DONE — accepted validation scope

## 1. Environment

| Component | Host | Version / Address |
|---|---|---|
| Wazuh Manager | `my-server` | `4.14.10-1` / `192.168.122.178` |
| Wazuh Indexer | `my-server` | `4.14.10-1` |
| Wazuh Dashboard | `my-server` | `4.14.10-1` |
| Filebeat | `my-server` | `7.10.2-2` |
| Wazuh Agent | `my-agent` | `4.14.10-1` / `192.168.122.208` |
| Attacker test host | Kali | `192.168.122.112` |
| Trusted source | Fedora | `192.168.122.1` as observed by Agent |

Operating system on Manager and Agent: Ubuntu 24.04.5 LTS.

## 2. XML and Configuration Validation

| Check | Result | Notes |
|---|---|---|
| Rules XML syntax | PASS | Versioned SSH rules file |
| Active Response XML | PASS | Three response blocks |
| `wazuh-execd -t` | PASS | Exit code 0 |
| `wazuh-analysisd -t` | PASS | Exit code 0 |
| Manager restart | PASS | `wazuh-manager` active |
| systemd startup timeout | PASS | Dedicated 120-second startup override |
| Rule 100002 response | PASS | `firewall-drop`, local, 600 seconds |
| Rule 100004 response | PASS | `firewall-drop`, local, 600 seconds |
| Rule 100005 response | PASS | `firewall-drop`, local, 600 seconds |
| Agent connectivity | PASS | Agent 001 connected to Manager |

The systemd startup timeout and the Active Response timeout are separate settings. Active Response remains configured for 600 seconds.

## 3. Individual `wazuh-logtest` Results

The following synthetic-event tests were observed during Project 01
validation. These are rule-matching results, not live SSH tests.

| Scenario | Expected result | Observed result | Status |
|---|---|---|---|
| 3 failed SSH passwords | 100001 / level 6 | Rule triggered | PASS |
| 5 failed SSH passwords | 100001 and 100002 | 100001 on attempt 3; 100002 on attempt 5 | PASS |
| Trusted source failure | 100010 / level 3 | Trusted rule only | PASS |
| Failed public-key authentication | 100003 / level 6 | Rule triggered | PASS |
| 5 different usernames from one IP | 100004 / level 10 | Rule triggered within the 300-second window | PASS |
| 3 failures followed by successful login | 100001 and 100005 | Both rules triggered | PASS |

### Five failures followed by successful login

Fixture:

`tests/positive/brute-force-success-after-5fails.log`

Tested on the Wazuh Manager using `wazuh-logtest` on 2026-11-12.

| Event | Expected | Observed | Status |
|---:|---|---|---|
| 1 | 5760 / level 5 | 5760 / level 5 | PASS |
| 2 | 5760 / level 5 | 5760 / level 5 | PASS |
| 3 | 100001 / level 6 | 100001 / level 6 | PASS |
| 4 | 5760 / level 5 | 5760 / level 5 | PASS |
| 5 | 100002 / level 10 | 100002 / level 10 | PASS |
| 6 | 100005 / level 14 | 100005 / level 14 | PASS |

**Result:** 6/6 event-level results matched expectations.

This is a synthetic-event test. It does not demonstrate a live
SSH compromise or Active Response execution.

## 4. Regression Tests

| Suite | Accepted cases | Result |
|---|---:|---|
| Fast regression | 17 | 17/17 PASS |
| Selected slow regression | 5 | 5/5 PASS |
| Additional boundary case | 1 | Excluded from accepted evidence |

The accepted regression scope contains 17 fast and 5 selected slow cases. The additional boundary case is not represented as a PASS.

Evidence files are stored under `evidence/validation-20261205/regression/`.

The historical test results remain distinct from live SSH and firewall validation.

## 5. Live SSH Detection Tests

| Rule | Scenario | Live status |
|---|---|---|
| 100001 | SSH soft detection | PASS |
| 100002 | SSH brute force from Kali | PASS |
| 100003 | Failed public-key authentication | PASS |
| 100004 | Password spraying using different accounts | PASS |
| 100005 | Failed authentication followed by successful login | PASS |
| 100010 | Trusted-source identification | PASS |

Test source: Kali `192.168.122.112`.

Monitored Agent: `my-agent`, `192.168.122.208`.

Manager: `my-server`, `192.168.122.178`.

## 6. Active Response and Firewall

All three response-enabled SSH rules use `firewall-drop`,
`location=local` and a 600-second timeout.

| Check | 100002 | 100004 | 100005 |
|---|---|---|---|
| Manager alert | PASS | PASS | PASS |
| Agent AR `add` | PASS | PASS | PASS |
| Actual firewall DROP | PASS | PASS | PASS |
| New TCP/22 connection blocked | PASS | PASS | PASS |
| Automatic `delete` | PASS | PASS | PASS |
| TCP/22 reachable after expiry | PASS | PASS | PASS |
| SSH access restored | PASS | PASS | PASS |

The matrix above preserves the accepted operational result for each
trigger. The evidence map below identifies which retained artifacts
can be tied to each trigger and which stages are represented only
by the accepted report result.

### 6.1 Rule 100002 — confirmed SSH brute force

**Scenario:** repeated failed SSH authentication for the same
username from Kali `192.168.122.112`.

Retained, rule-identifiable material:

- [`evidence/100002_brute_force.png`](../evidence/100002_brute_force.png)
  shows the `100002` trigger and the subsequent `651` response event.
- [`evidence/active_responses_log.png`](../evidence/active_responses_log.png)
  contains `add` and `delete` payloads with alert rule ID
  `100002`.
- [`evidence/iptables_drop.png`](../evidence/iptables_drop.png)
  contains the `100002` firewall-drop execution, DROP state and
  cleanup record.
- [Dedicated 100002 live-cycle note](../evidence/active-response/live-20261205/100002/README.md)
  preserves the 2026-12-05 initial observation and 2026-12-06
  recovery follow-up.

**Capture boundary:** the dedicated `live-20261205/100002/` note
and the root-level screenshots from 2026-11-12 are separate capture
sets. They are not represented as one test run.

### 6.2 Rule 100004 — password spraying

**Scenario:** five different usernames from one source IP within
300 seconds. The retained screenshot shows:

- `100004` — SSH Password Spraying from
  `192.168.122.112`, displayed at 2026-12-06 20:55:33.798.
- `651` — Host Blocked by firewall-drop Active Response, displayed
  at 2026-12-06 20:55:35.742.

Evidence: [`evidence/100004-password-spraying.png`](../evidence/100004-password-spraying.png)
and [dedicated 100004 evidence index](../evidence/active-response/live-20261205/100004/README.md).

**Capture boundary:** the retained screenshot directly associates
the trigger with the subsequent Wazuh `651` Active Response event.
It does not independently display the rule-specific firewall DROP,
automatic `delete` or post-expiry SSH recovery. Those outcomes
remain recorded as PASS in the accepted matrix above; dedicated
per-run artifacts for these stages are not currently retained.

### 6.3 Rule 100005 — successful login after suspicious failures

**Scenario:** three failed SSH attempts followed by a valid login
for the same source IP and username.

Retained, rule-identifiable material:

- [`evidence/100005_critical.png`](../evidence/100005_critical.png)
  shows the `100005` critical alert and a subsequent `651`
  Active Response event.
- [`evidence/active_responses_log.png`](../evidence/active_responses_log.png)
  includes an Active Response `add` payload with alert rule ID
  `100005`.
- [`evidence/iptables_drop_kali.png`](../evidence/iptables_drop_kali.png)
  includes the `100005` add payload and source-IP firewall DROP state.
- [Dedicated 100005 evidence index](../evidence/active-response/live-20261205/100005/README.md).

**Capture boundary:** a dedicated rule `100005` `delete` record
and post-expiry SSH recovery capture are not present in the retained
material. Those outcomes remain recorded as PASS in the accepted
matrix above, but are not independently demonstrated by a
rule-specific artifact in the repository.

The screenshots are historical captures. This documentation
reconciliation did not rerun SSH attacks, Active Response, firewall
or recovery tests and did not modify the operational configuration.

## 7. Evidence

Detection screenshots:

- `evidence/100001_soft.png`
- `evidence/100002_brute_force.png`
- `evidence/100003_publickey.png`
- `evidence/100004-password-spraying.png`
- `evidence/100005_critical.png`
- `evidence/100010_trusted_ip.png`

Active Response screenshots:

- `evidence/active_responses_log.png`
- `evidence/ar_blocked_ip.png`
- `evidence/iptables_drop.png`
- `evidence/iptables_drop_kali.png`

Additional validation material:

- `evidence/validation-20261205/`
- `evidence/active-response/live-20261205/100002/README.md` — rule 100002.
- `evidence/active-response/live-20261205/100004/README.md` — rule 100004.
- `evidence/active-response/live-20261205/100005/README.md` — rule 100005.

See `evidence/README.md` for the evidence register.

Repository backup files are excluded from publication. Operational backups on the Manager are maintained separately.

## 8. Current Overall Assessment

**Project status: DONE — accepted validation scope.**

- Detection engineering: six custom detection rules validated.
- Password spraying: live detection and response validated.
- Active Response: complete BLOCK / DELETE / recovery path validated for rules 100002, 100004 and 100005.
- Active Response timeout: 600 seconds.
- Fast regression: 17/17 PASS.
- Selected slow regression: 5/5 PASS.
- Additional boundary case: explicitly excluded from accepted evidence.
- Evidence: screenshots, regression output and configuration validation retained.

The regression result is 17 fast plus 5 selected slow cases. It must not be reported as a complete 6/6 slow-suite execution.
