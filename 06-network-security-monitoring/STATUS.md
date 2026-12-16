# Project 06 — Implementation Status

**Last updated:** 16.12.2026
**Overall status:** `CORE_COMPLETE_WITH_KNOWN_LIMITATION`
**Scope boundary:** core detections `100062–100068` validated; cross-sensor Wazuh rule `100069` remains experimental pending live validation.

## Confirmed infrastructure

| Component | State | Evidence / note |
|---|---|---|
| Wazuh Manager `my-server` | PASS / active | Wazuh 4.14.10; active after controlled restart around 13:01 CET |
| Wazuh Agent 001 `my-agent` | PASS / Active | Manager `agent_control -i 001` |
| Zeek | PASS | Version 9.0.2; capture interface `enp1s0`; connection records written to `conn.log` |
| Suricata | PASS | Version 8.0.8; AF_PACKET on `enp1s0`; EVE JSON active |
| Logcollector | PASS | Open file descriptors observed for Zeek `conn.log` and Suricata `eve.json` |
| JSON decoding | PASS | Native Wazuh JSON decoder exposes source fields used by the local rules |

## Detection status

| ID | Detection | Status |
|---|---|---|
| `100062` | Suricata SSH SYN burst | Live alert validated |
| `100063` | Suricata potential SSH scan | Live alert validated |
| `100064` | Suricata high-rate SSH activity | Live alert validated; tested trusted sources `.1` and `.178` did not trigger this local rule |
| `100065` | Zeek NXDOMAIN base | `no_log`, helper rule validated |
| `100066` | Zeek NXDOMAIN burst, 8 / 120 s | Live alert validated |
| `100067` | Zeek HTTP 404 base | `no_log`, helper rule validated |
| `100068` | Zeek 404 URI enumeration, 8 distinct URI / 120 s | Live alert validated |
| `100070` | Zeek SSH base | Level 1, `no_log`, configuration audit PASS |
| `100071` | Suricata SSH base | Level 1, `no_log`, configuration audit PASS |
| `100069` | Same-Community-ID Zeek–Suricata correlation | Synthetic tests PASS; live alert not confirmed |

## Final configuration audit — 16.12.2026

The operator's direct XML audit returned `FINAL_RULE_CONFIGURATION=PASS`:

- Rule order: `100070`, `100071`, `100069`.
- `100070`: level 1, `<options>no_log</options>`.
- `100071`: level 1, `<options>no_log</options>`.
- `100069`: level 5; `if_sid=100071`; `if_matched_sid=100070`; `same_field=community_id`.
- `wazuh-analysisd -t`: no WARNING/ERROR in the successful final validation.
- Wazuh Manager: active; Agent 001: Active.

## Logging and response policy

- `logall=no`.
- `logall_json=no` after temporary diagnostic attempts.
- No P06 Active Response is enabled.
- The `firewall-drop` entry for `100068` remains `disabled=yes`, `location=local`, `timeout=45`.
- P05 `100061` remains outside P06 and unchanged.

## Known limitation / deferred work

A sensor-level common flow was confirmed on 16.12.2026:

`192.168.122.112:45679 → 192.168.122.208:22/TCP`
Community ID: `1:UQI/BmXSF3oD87YF7t8Mtw23f2g=`

Zeek recorded one connection row. Suricata EVE recorded `event_type=ssh` and `event_type=flow` for the same tuple and Community ID.

The Wazuh `100069` positive/negative `wazuh-logtest` cases passed. However, the available live `alerts.json` and archive queries were not synchronized correctly with all Kali test attempts. They do not prove a live `100069` alert or establish the Manager-side delivery order. Keep `100069` as `EXPERIMENTAL / LIVE VALIDATION PENDING`.

## Acceptance checklist

- [x] Zeek operational and writing connection telemetry.
- [x] Suricata operational and writing EVE telemetry.
- [x] Wazuh Manager and Agent 001 active.
- [x] Core detections `100062–100068` validated.
- [x] Same flow identified by Zeek and Suricata using 5-tuple and Community ID.
- [x] Synthetic `100069` positive and negative tests passed.
- [x] Final XML rule order, levels and helper `no_log` options audited.
- [x] `logall` and `logall_json` returned to `no`.
- [ ] Live Wazuh alert `100069` confirmed from a synchronized two-source delivery.
- [ ] Evidence exports (raw log excerpts / command outputs) stored as repository artifacts where available.
- [ ] Final local Git diff reviewed and P06 documentation changes committed separately.

**Closeout decision:** core P06 can be presented as implemented with a documented limitation. The optional cross-sensor Wazuh correlation is not certified as live-operational.
