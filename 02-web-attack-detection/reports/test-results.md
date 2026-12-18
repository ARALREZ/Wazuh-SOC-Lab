# Project 02 — Test Results and Operational Validation

**Report date:** 2026-12-09
**Documentation status synchronized:** 2026-12-18
**Project status:** COMPLETE — operational validation and evidence published
**Wazuh baseline:** 4.14.10-1 (installation and package baseline: Project 00)

## 1. Environment

| Component | Host | Role | Address |
|---|---|---|---|
| Wazuh Manager | `my-server` | Central analysis / alerts | `192.168.122.178` |
| Wazuh Agent + Apache2 | `my-agent` | Monitored web endpoint | `192.168.122.208` |
| Test source | Kali | Authorized HTTP test source | `192.168.122.112` |
| Trusted source | Fedora | Administration / trusted HTTP traffic | `192.168.122.1` as observed by Apache |

Project 00 documents Wazuh installation, package versions, Agent enrollment and baseline connectivity. This report records Project 02 validation only.

## 2. Configuration validation

The earlier Project 02 handoff recorded the following configuration checks:

| Check | Result | Scope |
|---|---|---|
| Manager `wazuh-analysisd -t` | PASS | Rule syntax validation; exit code 0 |
| Manager `wazuh-execd -t` | PASS | Active Response command/config validation |
| Agent `wazuh-execd -t` | PASS | Agent-side Active Response validation |
| Agent service | PASS | `wazuh-agent` active |
| Agent-to-Manager state | PASS | Agent ID `001` connected/Active |
| Manager service | PASS | Manager and analysis/response components running |

These are previously recorded validation results, not commands re-executed during the 2026-12-09 documentation closeout. The active rules source remains `wazuh/rules/web_attack_rules.xml`; the 2026-12-09 closeout made no rule-logic or Active Response configuration changes.

## 3. Custom detection results

The operator-confirmed live scenarios cover the complete custom rule range:

| Rule ID | Detection | Level | Result |
|---|---|---:|---|
| `100020` | Scanner User-Agent | 6 | PASS |
| `100021` | SQL Injection | 10 | PASS |
| `100022` | Cross-Site Scripting | 10 | PASS |
| `100023` | Path Traversal / LFI | 10 | PASS |
| `100024` | Command Injection pattern | 12 | PASS |
| `100025` | Repeated scanner correlation | 9 | PASS |
| `100026` | Multiple web attacks | 12 | PASS |
| `100027` | Scanner followed by attack | 13 | PASS |
| `100028` | Trusted source | 3 | PASS |
| `100029` | Suspicious URI | 5 | PASS |

These detections identify request patterns in Apache telemetry. They do not prove that the application executed a command, evaluated a script, disclosed a file, or was successfully exploited.

### Trusted-source interpretation

Rule `100028` classifies the Fedora source at level 3. Project 02's custom exclusions are scoped to its own custom rules; they do not globally disable native Wazuh web rules. Native IDs such as `31508` and `31106` must not be presented as custom Project 02 detections.

## 4. Final fast regression results — 2026-12-09

The final Project 02 all-suite regression was executed on `my-server` using `/var/ossec/bin/wazuh-logtest`.

| Suite | Scenarios | PASS | FAIL | Result | Exit code |
|---|---:|---:|---:|---|---:|
| `all` | 19 | 19 | 0 | PASS | 0 |

Evidence:

- Output: `evidence/regression/live-20261209/final-regression.log`
- Manifest: `evidence/regression/live-20261209/SHA256SUMS`
- Test script SHA-256: `d28a97efda3427a601471ba35888a61792eabd1fc15db8cadab16f25eb624151`
- Output SHA-256: `6ca6da9c59e52e9bb5547f6294daaf4322dcad00b286f8d30d7f8f08514be6ae`

The 19 scenarios cover individual detections, benign/negative traffic, scanner correlation, repeated same-technique and mixed web-attack correlation, scanner-then-attack ordering, source-IP separation and trusted-source exclusions.

The fast suite validates synthetic rule matching only. It does not validate real elapsed time in a running Manager, live Apache ingestion, firewall changes, blocked TCP/HTTP connections or automatic timeout expiry. The `attack-outside-180s.log` fixture remains MANUAL; the separate live negative-correlation test is documented in Section 6.

## 5. Live Active Response — 2026-12-08

The deployed Project 02 policy triggers `firewall-drop` only for `100026` and `100027`, with `location=local` and a configured timeout of 600 seconds. Single-event rules `100021–100024` do not independently trigger firewall blocking.

### Rule 100026

| Evidence | Observed value |
|---|---|
| Correlation alert timestamp | `2026-12-08T13:15:49.103Z` |
| Source | `192.168.122.112` |
| Agent ADD | `2026-12-08 14:15:49 CET` |
| Manager alert `651` | `2026-12-08T13:15:49.209Z` |
| Agent DELETE | `2026-12-08 14:25:50 CET` |
| Manager alert `652` | `2026-12-08T13:25:51.172Z` |

The 2026-12-08 archived Manager JSON and Agent Active Response log confirm the rule alert, ADD and DELETE lifecycle. The Agent's recorded ADD-to-DELETE interval is 601 seconds. The configured timeout remains 600 seconds; the displayed one-second difference is retained as observed.

The complete firewall/blocked-client/restore sequence for `100026` was operator-confirmed in the earlier 2026-11-13 live run and is represented by the historical report and existing screenshots. The 2026-12-08 evidence does not independently include a separate Kali HTTP-failure capture tied to that specific `100026` cycle.

### Rule 100027

| Evidence | Observed value |
|---|---|
| Correlation alert timestamp | `2026-12-08T13:34:57.229Z` |
| Source | `192.168.122.112` |
| Agent ADD | `2026-12-08 14:34:57 CET` |
| Manager alert `651` | `2026-12-08T13:34:57.517Z` |
| Agent DELETE | `2026-12-08 14:44:58 CET` |
| Manager alert `652` | `2026-12-08T13:44:59.311Z` |

The Agent log and archived Manager JSON confirm the full alert/response lifecycle. The triggering event contains two prior scanner requests in `previous_output` and the subsequent SQL-injection-pattern request in `full_log`.

The live test handoff also recorded the actual Kali-source DROP rules in INPUT and FORWARD on `my-agent`, and an HTTP attempt from Kali failed with `HTTP 000` during the block. On 2026-12-09, the Agent showed no Kali-specific DROP in INPUT or FORWARD, and the subsequent Kali baseline request returned HTTP 200. No manual firewall deletion was used to complete the timeout cycle.

## 6. Negative live test outside the 180-second window — 2026-12-09

**Test type:** Live HTTP / negative correlation / deliberately outside configured window
**Configured rule:** `100026`, `frequency=4`, `timeframe=180`
**Source:** Kali `192.168.122.112`
**Target:** Apache2 on `my-agent` `192.168.122.208`

### Client-side result

Kali confirmed baseline HTTP 200, then sent four SQL-injection-pattern requests. The client recorded the following send times:

| Event | Kali request time (UTC) | HTTP |
|---|---|---:|
| 1 | `08:12:26` | 200 |
| 2 | `08:15:27` | 200 |
| 3 | `08:18:28` | 200 |
| 4 | `08:21:29` | 200 |

Each client-side interval was 181 seconds. All four requests completed, and the client log recorded `EVENTS_SENT=4`.

### Manager-side result

The Manager recorded four individual `100021` alerts:

| Event | Manager alert timestamp (UTC) | Rule |
|---|---|---|
| 1 | `08:12:26.971` | `100021` |
| 2 | `08:15:28.453` | `100021` |
| 3 | `08:18:29.058` | `100021` |
| 4 | `08:21:30.490` | `100021` |

No `100026` or `100027` alert appeared in the monitored Manager output.

### Agent-side result

Apache access log contained all four Kali requests. The initial and post-test firewall checks showed ACCEPT policies and no Kali-specific DROP in INPUT or FORWARD. No Active Response event for `100026` was found in the 2026-12-09 postcheck.

### Interpretation

The 181-second client-side spacing was intentional. It provides a one-second margin beyond the configured 180-second window. The test passed: individual SQLi detections occurred, while the correlation alert and associated Active Response did not.

This test is **not** a millisecond-accurate measurement of the exact 180.000-second cutoff. Manager timestamps occur after event collection, forwarding and analysis. This timing difference is expected in a distributed event pipeline and is not by itself evidence of a rule defect.

The complete evidence bundle is stored under:

`evidence/correlation/live-20261209/rule-100026-outside-window/`

## 7. Evidence inventory and provenance

The existing repository PNGs are indexed in `evidence/README.md`. The 2026-12-08 Active Response text evidence is grouped under `evidence/active-response/live-20261208/`; the 2026-12-09 negative live test is grouped under `evidence/correlation/live-20261209/rule-100026-outside-window/`.

The archived Manager source was `/var/ossec/logs/alerts/2026/Dec/ossec-alerts-08.json`. Its exported JSONL contains exactly six records: one `100026`, one `100027`, two `651` and two `652`. The first search against the current `alerts.json` returned no matching records; that empty search output is retained separately to document the log-rotation issue.

The GitHub `main` inventory was checked on 2026-12-18. The Active Response text bundle, the negative-live test bundle, the final regression log and all three SHA-256 manifests are present in their documented repository paths. The earlier statement that these files still awaited local Git synchronization/push is superseded. The manifest files are published evidence; their original local verification is recorded in the 2026-12-09 handoff.

## 8. Limitations and interpretation

- Rule matches identify log patterns, not successful exploitation.
- `wazuh-logtest` is synthetic rule-matching evidence, not live response evidence.
- Correlation is source-IP and time-window dependent; NAT/proxies/shared egress affect attribution.
- `location=local` blocks at the Agent, not at a perimeter firewall.
- The 2026-12-09 negative test is outside-window coverage with 181-second client spacing, not a precision cutoff measurement.
- The 2026-12-08 `100026` cycle has ADD/DELETE and Manager `651/652` records; the cycle-specific blocked-client capture is not part of that day's new evidence bundle. Its full live path was confirmed in the earlier 2026-11-13 run.

## 9. Overall assessment

- Custom detections `100020–100029`: operator-confirmed live PASS.
- Final all-suite `wazuh-logtest` regression: 19/19 PASS, 0 FAIL, exit code 0; output and SHA-256 manifest are published.
- `100026` and `100027`: 2026-12-08 correlation alerts and Agent ADD/DELETE are confirmed by the archived Manager and Agent logs.
- Manager Active Response alerts: two `651` and two `652` records, tied to the two December 8 correlation cycles.
- `100027`: live firewall DROP, HTTP 000 during block, automatic DELETE, no DROP after expiry and subsequent HTTP 200 confirmed.
- `100026`: full block/restore path confirmed in the historical 2026-11-13 run; 2026-12-08 ADD/DELETE separately confirmed.
- `100026` negative live test outside 180 seconds: four `100021` alerts, no correlation, no Active Response and no DROP.

**Operational validation and evidence publication are complete.** The relevant evidence directories, manifests and final 19/19 regression output are present on `main`; the documentation status is synchronized by this closeout update.

### Final regression — 2026-12-09

- **Suite:** all
- **Scenarios:** 19
- **PASS:** 19
- **FAIL:** 0
**Exit code:** 0

Executed on `my-server` using `/var/ossec/bin/wazuh-logtest`.

Regression output: `evidence/regression/live-20261209/final-regression.log`

Output SHA-256:
`6ca6da9c59e52e9bb5547f6294daaf4322dcad00b286f8d30d7f8f08514be6ae`

The regression validates Wazuh rule matching. It does not execute Active Response or prove firewall enforcement.

`attack-outside-180s.log` remains a MANUAL wall-clock boundary fixture. The separate live negative-correlation test is documented in the 2026-12-09 evidence.
