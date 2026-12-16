# Project 06 — Test Strategy

## Test layers

| Layer | Purpose | Evidence |
|---|---|---|
| Source/config validation | Validate Zeek, Suricata, Agent and Manager state | Commands, versions, exit codes |
| Fixture/unit tests | Validate JSON parsing and event contract | Positive/negative fixtures |
| Boundary tests | Validate thresholds, windows, source exclusions and flow identity | Boundary report |
| Wazuh rule tests | Validate decoder/rule matching with wazuh-logtest | Synthetic output clearly labelled |
| Regression | Detect unintended changes | Full output, version and exit code |
| Live integration | Verify source → Agent → Manager → alert | Matched source and Manager evidence |
| Response/recovery | Validate dry-run, ADD, real DROP, DELETE/expiry and recovery | Firewall state, connection result, audit |

## Current acceptance snapshot — 16 December 2026

- [x] Rule 100062: 7/7 synthetic cases PASS; seven-versus-eight SYN boundary and live alert PASS.
- [x] Rules 100063–100064: corrected combined synthetic matrix 8/8 PASS; live Manager alerts observed.
- [x] Rule 100066: live alert for 8 Zeek NXDOMAIN events within 120 seconds.
- [x] Rule 100068: live alert for 8 distinct URI HTTP 404 events within 120 seconds.
- [x] Rules 100065 and 100067 are level 1 no_log base/helper rules.
- [x] Rule 100069: synthetic positive and negative tests PASS.
- [ ] Rule 100069: live Manager correlation alert.
- [ ] Fresh post-recovery Zeek conn/DNS source → Agent → Manager receipt.
- [ ] Fresh post-recovery Zeek HTTP/SSL logs when relevant traffic is generated.
- [ ] Persistent Zeek startup after VM reboot.
- [ ] Complete P06 response/recovery chain; Active Response remains disabled.

## Rule contracts

| Rule | Positive | Required negatives/boundaries |
|---:|---|---|
| 100062 | SID 1001001, TCP destination 22, non-trusted source | 7 vs 8 SYN; gateway/Manager/Agent; wrong port/protocol/SID |
| 100063 | SID 2001219, TCP destination 22, non-trusted source | trusted sources; wrong port/protocol/SID |
| 100064 | SID 1001004, TCP destination 22, non-trusted source | trusted sources; wrong port/protocol/SID |
| 100066 | 8 Zeek NXDOMAIN events from same source in 120 s | below threshold; NOERROR; wrong query type/source/window |
| 100068 | 8 distinct URI HTTP 404 events from same source in 120 s | fewer than 8; repeated URI; non-404; wrong method/window |
| 100069 | Zeek and Suricata SSH base events share Community ID | mismatched ID; one sensor only; missing field; wrong order/window; replay |

Rule 100064 is network connection-rate detection, not SSH authentication brute force. Rules 100065, 100067, 100070 and 100071 are helpers, not standalone high-severity detections.

For every live test retain a unique marker, timestamps, source host/interface, native sensor event, Agent identity, Manager decoded event or alert, rule ID and SHA-256 of sanitised evidence. alerts.json contains alerts, not every raw event.

Test only authorised lab systems. Do not rewrite original logs, edit factory rules or globally suppress noisy events to force PASS. Keep P06 Active Response disabled until malformed-input, allow-list, boundary and recovery tests pass.
