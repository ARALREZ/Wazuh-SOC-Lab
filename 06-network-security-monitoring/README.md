# Project 06 — Network Security Monitoring

**Current state (2026-12-16): CORE DETECTIONS VERIFIED / ZEEK RECOVERY IN PROGRESS / RULE 100069 EXPERIMENTAL.**  
**Components:** Wazuh 4.14.10, Zeek 9.0.2, Suricata 8.0.8.  
**P06 rule ownership:** 100062–100071. P05 retains 100050–100061.

## Objective and topology

Project 06 collects network metadata from Zeek and IDS alerts from Suricata on my-agent, forwards structured logs through Wazuh Agent 001, and applies narrowly scoped Manager detections. It is a lab sensor, not a claim of network-wide visibility.

| Role | Host / address | Component |
|---|---|---|
| Manager | my-server, 192.168.122.178 | Wazuh Manager |
| Agent / sensors | my-agent, 192.168.122.208 | Agent 001, Zeek, Suricata |
| Test source | Kali, 192.168.122.112 | Authorised test traffic |
| Gateway / resolver | 192.168.122.1 | Trusted infrastructure |
| Sensor interface | enp1s0 | Zeek and Suricata observation point |

## Telemetry sources

| Sensor | Source | Format |
|---|---|---|
| Zeek | /opt/zeek/spool/zeek/*.log; /opt/zeek/logs/current resolves to this directory | JSON lines |
| Suricata | /var/log/suricata/eve.json | EVE JSON |

Do not add a second Zeek localfile entry merely because the post-recovery Logcollector descriptor audit showed stale descriptors. The effective localfile source and its provenance must be established first.

## Rule registry

| ID | Source / function | Level / acceptance |
|---:|---|---|
| 100062 | Suricata SID 1001001 — SSH SYN burst | 7; live validated |
| 100063 | Suricata SID 2001219 — potential SSH scan | 5; live validated |
| 100064 | Suricata SID 1001004 — high-rate SSH connection activity | 6; live validated |
| 100065 | Zeek DNS NXDOMAIN base | 1, no_log helper |
| 100066 | Zeek DNS — 8 NXDOMAIN / 120 s | 8; live alert validated |
| 100067 | Zeek HTTP GET 404 base | 1, no_log helper |
| 100068 | Zeek HTTP — 8 distinct URI 404 / 120 s | 9; live alert validated |
| 100070 | Zeek conn.log SSH base | 1, no_log helper |
| 100071 | Suricata EVE SSH base | 1, no_log helper |
| 100069 | Zeek + Suricata Community ID correlation | 5; synthetic PASS, live pending |

The XML order for the cross-sensor group is 100070, 100071, 100069. Rule 100069 uses if_sid=100071, if_matched_sid=100070, same_field=community_id, frequency=2 and timeframe=120. Its synthetic positive and negative tests pass, but no matching live Manager alert has been confirmed.

Rule 100064 detects network connection rate, not SSH authentication brute force. Helper rules 100065, 100067, 100070 and 100071 are not standalone high-severity detections.

## Accepted results and current recovery state

The 16 December closeout recorded live Manager alerts for rules 100062–100068, synthetic positive/negative validation for 100069, and a shared TCP/22 flow observed by both sensors. The latter is sensor-level correlation only; it does not prove that both raw events reached the Manager in the order required by 100069.

In the evening recovery, ZeekControl reported PID 4940 running on enp1s0 and netstats showed recvd=784, dropped=0, link=784. Fresh conn.log and dns.log existed. Fresh http.log and ssl.log were not present at the recorded check. Logcollector PID 1454 still held descriptors to deleted pre-recovery HTTP/SSL paths; fresh conn/DNS descriptors were not shown. Therefore fresh post-recovery Zeek-to-Wazuh ingestion remains PENDING. Persistent Zeek startup after VM reboot is also PENDING.

See [16 December closeout](reports/P06-CLOSEOUT-2026-12-16.md) and [Zeek recovery addendum](reports/P06-ZEEK-RECOVERY-ADDENDUM-2026-12-16.md).

## Active Response

All P06 rules 100062–100071 are alert-only. The firewall-drop configuration associated with rule 100068 remains disabled (disabled=yes, location=local, timeout=45). No P06 firewall DROP, connection denial, automatic DELETE/expiry or recovery cycle has been demonstrated. P05 rule 100061 is outside P06 scope and must remain unchanged.

Trusted infrastructure 192.168.122.1, 192.168.122.178 and 192.168.122.208 must never be blocked by a future response design. Kali 192.168.122.112 is an authorised test source, not a universal malicious indicator.

## Documentation

- [Architecture](architecture/architecture.md) · [Detection flow](architecture/detection-flow.md) · [Response policy](architecture/response-policy.md)
- [Sensor configuration](configs/README.md) · [Wazuh integration](wazuh/README.md)
- [Tests](tests/README.md) · [Expected regression results](tests/regression/expected-results.md)
- [Evidence register](evidence/README.md) · [Test results](reports/test-results.md)

## Remaining acceptance work

1. Reconcile the effective Agent localfile configuration and identify its provenance; do not add duplicate entries.
2. Confirm Logcollector opens current Zeek conn.log and dns.log, then run controlled DNS and HTTP probes.
3. Prove a fresh post-recovery Zeek event in the source log, collected by Agent 001 and visible on the Manager with expected path and decoded fields.
4. Trigger and verify new HTTP/SSL records where corresponding traffic is generated.
5. Establish and test persistent Zeek startup after a controlled VM reboot.
6. Re-run rule 100069 with synchronized sensor, Agent and Manager evidence.
7. Keep Active Response disabled unless a separate safety plan and complete ADD/DROP/DELETE/recovery evidence are accepted.
8. Complete evidence sanitisation, manifest reconciliation and P06-only Git review.

**Acceptance decision:** Core rules 100062–100068 have recorded operational validation. Fresh post-recovery Zeek ingestion and live validation of rule 100069 remain open. Project 06 is not COMPLETE.
