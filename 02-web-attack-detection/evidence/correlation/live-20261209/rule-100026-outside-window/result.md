# Project 02 — Rule 100026 Live Negative Window Test

- **Date:** 2026-12-09
- **Result:** PASS
- **Test type:** Live HTTP / negative correlation / outside configured window
**Platform:** Wazuh 4.14.10-1

## 1. Objective

Verify that four SQL injection-pattern HTTP requests from one source,
deliberately separated by 181 seconds, generate individual web attack
detections without producing correlation alert 100026.

This is a negative test outside the configured 180-second correlation
window. It is not a sub-second measurement of the exact window boundary.

## 2. Environment

| Component | Address | Role |
|---|---|---|
| Kali | 192.168.122.112 | HTTP test source |
| my-agent | 192.168.122.208 | Apache2 and Wazuh Agent |
| my-server | 192.168.122.178 | Wazuh Manager |

## 3. Client-side results

Baseline HTTP response: 200.

| Event | Kali request time (UTC) | HTTP |
|---|---|---:|
| 1 | 08:12:26 | 200 |
| 2 | 08:15:27 | 200 |
| 3 | 08:18:28 | 200 |
| 4 | 08:21:29 | 200 |

All four requests completed successfully. The client log records
`EVENTS_SENT=4` and `FOUR REQUESTS COMPLETED`.

## 4. Manager-side results

The Manager recorded four custom SQL Injection alerts:

| Event | Manager alert timestamp (UTC) | Rule |
|---|---|---|
| 1 | 08:12:26.971 | 100021 |
| 2 | 08:15:28.453 | 100021 |
| 3 | 08:18:29.058 | 100021 |
| 4 | 08:21:30.490 | 100021 |

Observed:
- Four alerts with rule ID 100021.
- No alert with rule ID 100026.
- No alert with rule ID 100027.

The Manager timestamps represent the alert-processing path, not the
client's exact request-send timestamps. Differences can include event
collection, forwarding and analysis latency.

## 5. Agent-side results

Apache access log contained all four requests from 192.168.122.112.

The initial and post-test firewall checks showed:
- INPUT policy: ACCEPT.
- FORWARD policy: ACCEPT.
- No Kali-specific DROP rule.
- No Active Response event for rule 100026 on 2026-12-09.

## 6. Interpretation

The 181-second client-side spacing was intentional. It provides a
one-second margin beyond the configured 180-second correlation window.

The test confirms that the four individual requests were detected,
while no 100026 correlation or associated firewall response occurred.

This result must not be interpreted as a precise measurement of the
exact 180.000-second cutoff. The test validates expected negative
behavior outside the configured window with a deliberate timing margin.

## 7. Evidence files

- `kali-client.log` — client requests and HTTP results.
- `manager-alerts.log` — Manager alert monitor.
- `agent-live-monitor.log` — Apache live monitor and initial firewall state.
- `agent-postcheck.log` — post-test firewall and Active Response checks.
- `SHA256SUMS` — integrity manifest.

## 8. Acceptance

| Criterion | Result |
|---|---|
| Baseline HTTP 200 | PASS |
| Four HTTP requests completed | PASS |
| Four individual 100021 alerts | PASS |
| No 100026 correlation | PASS |
| No 100027 correlation | PASS |
| No Active Response for 100026 | PASS |
| No Kali DROP after test | PASS |
| HTTP access maintained | PASS |

**Conclusion:** The negative live test outside the 180-second
correlation window passed.
