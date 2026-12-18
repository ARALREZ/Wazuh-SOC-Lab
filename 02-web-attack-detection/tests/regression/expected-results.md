# Project 02 — Expected Regression and Live-Test Results

**Target platform:** Wazuh 4.14.10-1
**Manager:** `192.168.122.178`
**Agent / Apache2:** `192.168.122.208`
**Authorized test source:** `192.168.122.112`
**Trusted HTTP source:** `192.168.122.1`

This document describes expected behavior. Actual execution results belong in `reports/test-results.md`. Synthetic regression, live HTTP validation and Active Response verification are separate validation layers.

## 1. Expected custom rule levels

| Rule ID | Level | Description |
|---|---:|---|
| `100020` | 6 | Scanner User-Agent |
| `100021` | 10 | SQL Injection |
| `100022` | 10 | Cross-Site Scripting |
| `100023` | 10 | Path Traversal / LFI |
| `100024` | 12 | Command Injection |
| `100025` | 9 | Repeated scanner correlation |
| `100026` | 12 | Multiple high-severity web attacks |
| `100027` | 13 | Scanner followed by attack |
| `100028` | 3 | Trusted source |
| `100029` | 5 | Suspicious URI patterns |

## 2. Positive detection scenarios

| Scenario | Input / condition | Expected custom rule |
|---|---|---|
| Scanner User-Agent | Recognized scanner User-Agent, e.g. `Nikto/2.1.6` | `100020` |
| SQL Injection | URL-encoded `UNION SELECT` pattern | `100021` |
| XSS | Script/XSS request pattern | `100022` |
| Path Traversal | URL-encoded traversal and sensitive-file path | `100023` |
| Command Injection | Command separator/token pattern, e.g. `%3Bid` | `100024` |
| Repeated scanner | Five scanner detections from the same source in the configured 120-second window | `100025` |
| Multiple web attacks | Four qualifying `web_attack_high` matches from the same source in the configured 180-second window, consistent with deployed `frequency=4` | `100026` |
| Repeated same technique | Repeated qualifying SQLi matches may satisfy `100026`; distinct attack categories are not required | `100026` |
| Scanner then attack | Prior scanner activity followed by a supported attack-pattern event from the same source in the configured 300-second window; deployed `frequency=3` | `100027` |
| Trusted benign request | Normal HTTP request from `192.168.122.1` | `100028` |
| Suspicious URI | URI containing `php://`, `data://`, `expect://`, `base64_decode` or `eval(` pattern | `100029` |

### Rule 100026 interpretation

The deployed rule uses `frequency=4` and `timeframe=180`, with `if_matched_group=web_attack_high` and same-source correlation. The 2026-12-08 live alert's `previous_output` contains three prior matching access-log records and its `full_log` contains the event that fired the correlation. Describe the deployed threshold as four matching events in the correlation payload. Do not describe it as three distinct attack techniques.

### Rule 100027 interpretation

The deployed rule uses `frequency=3` and `timeframe=300`. It is order-sensitive and same-source: scanner activity must precede the supported attack event. The 2026-12-08 alert contains two scanner requests in `previous_output` and the subsequent attack-pattern request in `full_log`.

## 3. Negative and boundary scenarios

| Scenario | Expected behavior |
|---|---|
| Scanner activity below the configured `100025` threshold | No `100025` |
| Scanner events split across different source IPs | No cross-source `100025` |
| Fewer than the configured number of qualifying `web_attack_high` matches | No `100026` |
| High-severity attacks from different source IPs | No cross-source `100026` |
| Scanner activity without a later supported attack | No `100027` |
| Scanner and attack from different source IPs | No `100027` |
| Normal benign request from Fedora | `100028` low-severity classification; no custom high-severity Project 02 detection |
| Attack-pattern request from Fedora | Custom Project 02 exclusions apply where configured; built-in Wazuh rules may still alert |
| Ordinary query parameters / ordinary 404 | No custom attack rule unless a defined pattern is present |
| Four SQLi-pattern requests from the same source with 181-second client-side spacing | Individual `100021` alerts; no `100026`, no associated Active Response and no Kali DROP |

The 2026-12-09 scenario is explicitly an **outside-window negative live test**. It uses a one-second margin beyond the 180-second configured window. It does not measure the exact 180.000-second cutoff.

## 4. Correlation and timing caveats

- `100025`: same-source scanner volume; configured threshold five and window 120 seconds.
- `100026`: same-source `web_attack_high` group correlation; configured `frequency=4`, `timeframe=180`; different attack categories are not required.
- `100027`: same-source, order-sensitive scanner-then-attack correlation; configured `frequency=3`, `timeframe=300`.
- Manager alert timestamps are recorded after event collection, forwarding and analysis. A difference between client send time, Apache access-log time and Manager alert time is expected in the distributed pipeline. Compare like-for-like timestamps and preserve the original values.
- A live test using 181-second spacing is useful negative coverage outside the window, but it does not prove exact cutoff behavior at 180.000 seconds.

## 5. Active Response expectations

| Trigger | Command | Location | Timeout |
|---|---|---|---:|
| `100026` | `firewall-drop` | `local` | 600 seconds |
| `100027` | `firewall-drop` | `local` | 600 seconds |

Rules `100021–100024` do not independently trigger firewall blocking.

Live acceptance for a response cycle:
1. Manager correlation alert with triggering rule ID and source IP.
2. Agent Active Response `add`.
3. Actual DROP rule in the Agent firewall.
4. Failed connection from the blocked source during the block.
5. Agent automatic `delete` after timeout.
6. Absence of the managed DROP after deletion.
7. Successful HTTP connection after expiry.

A synthetic `wazuh-logtest` match does not prove any of these network/response conditions.

## 6. Final fast regression inventory

The final all-suite regression was executed on `my-server` on 2026-12-09.

| Suite | Scenarios | PASS | FAIL | Exit code |
|---|---:|---:|---:|---:|
| `all` | 19 | 19 | 0 | 0 |

The suite covers:
- individual scanner, SQLi, XSS, path traversal, command-injection and suspicious-URI detections;
- trusted benign traffic and ordinary/benign negative traffic;
- scanner-correlation behavior below and at its configured threshold;
- `100026` repeated same-technique and mixed-attack correlation plus below-threshold behavior;
- `100027` scanner/attack ordering and source-IP separation;
- trusted-source attack exclusions.

Actual output: `evidence/regression/live-20261209/final-regression.log`.
Manifest: `evidence/regression/live-20261209/SHA256SUMS`.
Output SHA-256: `6ca6da9c59e52e9bb5547f6294daaf4322dcad00b286f8d30d7f8f08514be6ae`.

The fast suite is synthetic and separate from real wall-clock tests. `attack-outside-180s.log` remains a MANUAL boundary fixture; the separate live negative test with 181-second client-side spacing is recorded in `reports/test-results.md` and its evidence directory. A `wazuh-logtest` run must not be described as proof of elapsed-time behavior or Active Response execution.

## 7. Evidence references

- Actual results: `reports/test-results.md`
- Evidence inventory: `evidence/README.md`
- 2026-12-08 Active Response: `evidence/active-response/live-20261208/`
- 2026-12-09 negative live test: `evidence/correlation/live-20261209/rule-100026-outside-window/`
