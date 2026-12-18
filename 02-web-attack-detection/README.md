# Project 02 — Web Attack Detection and Active Response

**Status:** COMPLETE — operational validation and evidence published
**Last updated:** 2026-12-18
**Platform:** Wazuh 4.14.10-1

## 1. Overview

Project 02 implements web-attack detection for an Apache2 endpoint monitored by Wazuh. It detects scanner activity and common HTTP attack patterns, correlates events from the same source IP, and applies local firewall containment only for the two configured correlation rules.

A matching Apache request demonstrates that a request pattern was detected. It does **not** prove that the application was vulnerable, that a payload executed, or that an exploit succeeded.

## 2. Scope

This project covers Apache2 log collection, custom Wazuh rules `100020–100029`, scanner and attack-pattern detections, trusted-source handling, regression tests, live HTTP validation, and Wazuh Active Response using `firewall-drop` for rules `100026` and `100027`.

Wazuh installation, package/version management, Agent installation/enrollment and baseline connectivity are documented in Project 00. Project 02 assumes that baseline is deployed and does not repeat those procedures.

## 3. Lab topology

| Host | Role | Address |
|---|---|---|
| Kali | Authorized HTTP test source | `192.168.122.112` |
| `my-agent` | Apache2 endpoint and Wazuh Agent | `192.168.122.208` |
| `my-server` | Wazuh Manager, analysis and alerting | `192.168.122.178` |
| Fedora | Administration / trusted HTTP source | `192.168.122.1` as observed by Apache |

## 4. Event path

Kali or Fedora sends HTTP requests to Apache2 on `my-agent`. The Wazuh Agent monitors Apache access/error logs and forwards events to `my-server`. The Manager applies built-in decoders/rules and custom rules `100020–100029`. Only correlation rules `100026` and `100027` are configured to start local `firewall-drop` on the Agent.

## 5. Custom detection rules

The repository rule source is `wazuh/rules/web_attack_rules.xml`; the active Manager file is `/var/ossec/etc/rules/web_attack_rules.xml`.

| Rule ID | Detection | Level | Purpose |
|---|---|---:|---|
| `100020` | Scanner User-Agent | 6 | Identifies known automated scanner User-Agent strings. |
| `100021` | SQL Injection pattern | 10 | Detects SQL injection indicators in decoded HTTP requests. |
| `100022` | Cross-Site Scripting pattern | 10 | Detects common XSS indicators in requests. |
| `100023` | Path Traversal / LFI | 10 | Detects traversal and sensitive-file path patterns. |
| `100024` | Command Injection pattern | 12 | Detects command-separator and command patterns in request URIs. |
| `100025` | Repeated scanner activity | 9 | Correlates scanner detections from one source within 120 seconds. |
| `100026` | Multiple web attacks | 12 | Correlates `web_attack_high` events from one source within 180 seconds; deployed `frequency=4`. |
| `100027` | Scanner followed by attack | 13 | Correlates scanner activity followed by a supported attack event from the same source within 300 seconds; deployed `frequency=3`. |
| `100028` | Trusted source | 3 | Classifies HTTP activity from Fedora (`192.168.122.1`) as trusted/low severity. |
| `100029` | Suspicious URI patterns | 5 | Detects suspicious URI schemes or PHP-related patterns such as `php://`, `data://` and `expect://`. |

### Correlation semantics

- `100025` is a same-source scanner-volume correlation with a five-match threshold and a 120-second window.
- `100026` matches the `web_attack_high` group, requires the same source IP and uses `frequency=4` with `timeframe=180`. It does **not** require four distinct attack techniques. The 2026-12-08 live alert contains three prior matching records in `previous_output` plus the triggering record in `full_log`. Document the deployed behavior as four matching records, not three distinct attack techniques.
- `100027` is order-sensitive and same-source: prior scanner activity must precede a supported exploit-pattern event. The deployed rule uses `frequency=3` and `timeframe=300`; the live alert contained two scanner records followed by the attack-pattern request.
- `100028` is a Project 02 classification/exclusion. It does not globally suppress built-in Wazuh rules; native detections from the trusted address must be distinguished from custom Project 02 rules.

See [Architecture](architecture/architecture.md), [Detection Flow](architecture/detection-flow.md) and [Expected Regression Results](tests/regression/expected-results.md).

## 6. Active Response

The existing Manager `firewall-drop` command is reused. Project 02 configures it only for these correlation rules:

| Trigger | Command | Execution location | Timeout |
|---|---|---|---:|
| `100026` | `firewall-drop` | `local` — Agent associated with alert | 600 seconds |
| `100027` | `firewall-drop` | `local` — Agent associated with alert | 600 seconds |

Single-event detections `100021–100024` do not independently trigger firewall blocking. The reference `wazuh/configs/active-response.xml` is a project-specific fragment, not a replacement for the complete Manager `ossec.conf`; the existing `firewall-drop` command definition must not be duplicated.

## 7. Validation summary — 2026-12-09 closeout

### Regression and detection

The final all-suite `wazuh-logtest` regression run was executed on `my-server` on 2026-12-09.

| Suite | Scenarios | PASS | FAIL | Exit code |
|---|---:|---:|---:|---:|
| `all` | 19 | 19 | 0 | 0 |

Evidence: `evidence/regression/live-20261209/final-regression.log` and `evidence/regression/live-20261209/SHA256SUMS`.

- Test script SHA-256: `d28a97efda3427a601471ba35888a61792eabd1fc15db8cadab16f25eb624151`
- Regression output SHA-256: `6ca6da9c59e52e9bb5547f6294daaf4322dcad00b286f8d30d7f8f08514be6ae`

This is synthetic rule-matching evidence. It does not prove wall-clock expiry, live Apache ingestion, Active Response execution, firewall enforcement or network reachability. Those are documented separately in the live evidence sections below. The `attack-outside-180s.log` fixture remains MANUAL and is not counted as a real-time test by `wazuh-logtest`.

### Active Response cycles — 2026-12-08

The Manager's archived JSON alert file and the Agent Active Response log confirm both cycles:

| Trigger | Correlation alert (UTC) | Agent ADD (CET) | Agent DELETE (CET) | Manager response alerts |
|---|---|---|---|---|
| `100026` | `13:15:49.103` | `14:15:49` | `14:25:50` | `651` at `13:15:49.209Z`; `652` at `13:25:51.172Z` |
| `100027` | `13:34:57.229` | `14:34:57` | `14:44:58` | `651` at `13:34:57.517Z`; `652` at `13:44:59.311Z` |

The Agent log intervals are 601 seconds between the displayed ADD and DELETE timestamps. The configured timeout remains 600 seconds; the report retains the timestamps as observed rather than rounding them.

For `100027`, the live cycle also confirmed actual INPUT and FORWARD DROP rules on `my-agent`, HTTP failure (`HTTP 000`) from Kali during the block, automatic DELETE, absence of the Kali DROP entries after expiry, and HTTP 200 on the subsequent baseline check on 2026-12-09.

For `100026`, the 2026-12-08 Manager and Agent records prove the correlation alert and Active Response ADD/DELETE lifecycle. The full firewall/blocked-client/restore path was operator-confirmed in the historical 2026-11-13 live run. Do not imply that a separate HTTP-failure capture was made during the 2026-12-08 `100026` cycle.

### Negative live test outside the 180-second window — 2026-12-09

Kali first confirmed baseline HTTP 200, then sent four SQL-injection-pattern requests with 181-second client-side spacing. Apache recorded all four requests; the Manager generated four `100021` alerts and no `100026` or `100027` alert. No `100026` Active Response occurred, no Kali-specific DROP rule was present in the post-test INPUT/FORWARD inspection, and HTTP remained available.

This is a **negative live test outside the configured window**, not a millisecond-accurate test of the exact 180.000-second cutoff. The Manager alert timestamps are later than the Kali request timestamps due to collection, forwarding and analysis latency. The one-second margin is intentional and is not evidence of a rule defect.

Detailed records are indexed in [Test Results](reports/test-results.md) and [Evidence Register](evidence/README.md).

## 8. Repository contents

The project contains architecture documentation, evidence, reports, attack/inspection scripts, boundary/positive/negative fixtures, the regression runner, and Wazuh rule/configuration references. Runtime evidence is stored under date- and scenario-specific subdirectories and must remain sanitized.

## 9. Limitations

- Detection is based on patterns visible in Apache telemetry, not proof of exploit success or compromise.
- User-Agent matching can be spoofed and is not a standalone proof of malicious intent.
- Correlation uses source IP and configured time windows; NAT, proxies and shared egress can affect attribution.
- The trusted-source entry is a static lab address, not a dynamic identity/CIDR trust system.
- `location=local` applies containment on the monitored Agent, not a perimeter-wide firewall.
- Built-in Wazuh rules may still alert on trusted-source traffic.
- The 2026-12-09 negative test validates spaced requests outside the window; it does not determine the exact cutoff boundary.

## 10. Related documentation

- [Project 00 — Wazuh Installation and Agent Deployment](../00-wazuh-installation-and-agent-deployment/README.md)
- [Architecture](architecture/architecture.md)
- [Detection Flow](architecture/detection-flow.md)
- [Test Results](reports/test-results.md)
- [Closeout Report — 2026-12-09](reports/closeout-2026-12-09.md)
- [Evidence Register](evidence/README.md)
- [Expected Regression Results](tests/regression/expected-results.md)
