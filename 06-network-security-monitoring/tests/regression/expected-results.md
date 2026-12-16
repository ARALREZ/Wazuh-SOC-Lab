# Project 06 — Expected Regression Results

**Status:** Mixed. PASS means a completed result is recorded. PENDING means acceptance work remains; it is not an execution claim.

| Case | Scenario | Expected result | Recorded status |
|---:|---|---|---|
| 01 | SID 1001001, TCP destination 22, non-trusted source | Rule 100062 level 7 | Synthetic 7/7 and live PASS |
| 02 | Seven SYN attempts | No SID 1001001 / no rule 100062 | Live boundary PASS |
| 03 | Eight SYN attempts | SID 1001001 and rule 100062 alert | Live PASS |
| 04 | SID 2001219, TCP destination 22 | Rule 100063 level 5 | Synthetic and live PASS |
| 05 | SID 1001004, TCP destination 22 | Rule 100064 level 6 | Synthetic and live PASS |
| 06 | Trusted gateway, Manager or Agent is source | No custom SSH alert for tested exclusions | Tested in recorded matrices |
| 07 | 8 Zeek NXDOMAIN events in 120 s | Rule 100066 level 8; 100065 no_log | Live alert PASS |
| 08 | Below-threshold NXDOMAIN or NOERROR | No rule 100066 | Full regression not documented |
| 09 | 8 distinct URI HTTP 404 events in 120 s | Rule 100068 level 9; 100067 no_log | Live alert PASS |
| 10 | Repeated URI, non-404, wrong method or outside window | No rule 100068 | Full regression not documented |
| 11 | Zeek and Suricata base events share Community ID | Synthetic rule 100069 level 5 | Synthetic PASS |
| 12 | Different Community IDs | No rule 100069 | Synthetic PASS |
| 13 | Only Suricata event | No rule 100069 | Synthetic PASS |
| 14 | Same live SSH flow observed by both sensors | Matching 5-tuple and Community ID | Sensor-level PASS; Manager alert 100069 not observed |
| 15 | Fresh post-recovery Zeek conn/DNS event | Source log → Agent 001 → Manager decoded event | PENDING |
| 16 | Zeek HTTP/SSL after restart where traffic exists | Active protocol log and Agent/Manager receipt | PENDING |
| 17 | Zeek after controlled VM reboot | Persistent startup and fresh log generation | PENDING |
| 18 | P06 response candidate | Correct gate, ADD, real DROP, denied connection, DELETE/expiry and restored access | NOT RUN; response disabled |

Controls:
- Do not infer a live Manager alert from sensor-level evidence.
- Do not infer raw-event receipt from alerts.json alone.
- Do not count multiple Suricata SIDs on one flow_id as independent sensors.
- Preserve helper order 100070, 100071, 100069.
- Preserve P05 IDs 100050–100061.
- Do not change factory rules or enable P06 firewall-drop during regression preparation.

Before claiming PASS, retain exact test input, execution output, tool/version, timestamp and evidence hash. Update this document only from a completed and reviewed test run.
