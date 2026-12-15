# Project 06 — Implementation Status

**Status:** IN PROGRESS  
**Implementation progress estimate:** 74% (engineering checkpoint, not a completion score)  
**Rule ID ownership:** `100062–100069`  
**Last reviewed:** 2026-12-15

## Current accepted state

- [x] Zeek 9.0.2 deployed on `my-agent` / `enp1s0`; `conn`, `dns`, `http` and `ssl` JSON log readers configured in Wazuh Agent 001.
- [x] Suricata 8.0.8 EVE JSON collection configured on Wazuh Agent 001.
- [x] Wazuh Manager JSON parsing verified for sampled Zeek and Suricata events.
- [x] Suricata built-in parent rule `86601` verified with selected fields.
- [x] Custom rules `100062–100064` installed; XML and `wazuh-analysisd -t` validation passed.
- [x] Rule `100062` synthetic matrix 7/7 PASS and live threshold boundary/positive test passed.
- [x] Rules `100063–100064` corrected synthetic matrix 8/8 PASS and live alerts observed.
- [x] Evidence export for rules `100062–100064` SHA-256 verified.
- [x] Live audit of Manager `alerts.json` found zero rule-`1002` events from Agent 001 with a Zeek DNS log location.
- [x] P06 Active Response remains disabled; no firewall blocking is claimed.

## Acceptance gates still open

- [ ] Re-run packet capture with writable log destination; the 2026-12-15 attempt failed before tcpdump started.
- [ ] Verify a fresh DNS event from packet capture through Zeek, Agent and Manager, including NXDOMAIN and NOERROR.
- [ ] Verify fresh HTTP success and 404 markers through Zeek, Agent and Manager.
- [ ] Verify TLS/SSL event coverage and document the limitation of the currently small sample.
- [ ] Investigate Zeek DNS `NOERROR` matching factory rule `1002`; no factory rule or global bad-word list has been modified.
- [ ] Decide whether additional rules `100065–100068` are justified; implement only tested use cases.
- [ ] Design cross-source correlation with flow-level deduplication; rules `100063` and `100064` have shared one Suricata `flow_id` in the observed live test.
- [ ] Test malformed input, wrong rule IDs, trusted-source exclusions, duplicate/replay handling and the full add/DROP/block/delete/recovery path before any use of candidate `100069`.
- [ ] Perform final evidence sanitisation, file hashing, register reconciliation and final repository diff review.

## Known findings and limitations

1. Zeek JSON fields are decoded, but installed factory Zeek rules expect a `bro_engine` field that is not present in the reviewed schema. Factory rules remain unchanged.
2. Factory rule `1002` can match a Zeek DNS `NOERROR` value in synthetic/logtest inputs. The exact live Manager alert audit returned zero matching events; this does not prove complete raw-event delivery.
3. Suricata SID `2200121` (`SURICATA Ethertype unknown`) is highly noisy in the reviewed EVE sample and lacks useful IP fields. It is excluded from custom detection; no global suppression has been applied.
4. The latest HTTP 404 application response was confirmed from Kali (baseline 200, canary 404), but the corresponding Zeek/Manager path was not proven because the concurrent capture failed to start.
5. Global Manager archives are disabled (`logall=no`, `logall_json=no`) after temporary diagnostic use. Do not re-enable them without a scoped backup, retention and storage plan.

## Rule ID registry

| Rule ID | Current state |
|---:|---|
| `100062` | Installed; live alert validated |
| `100063` | Installed; live alert validated |
| `100064` | Installed; live alert validated |
| `100065–100068` | Reserved; no implementation claimed |
| `100069` | Reserved response candidate; disabled and not accepted |

P05 retains `100050–100061`. Do not move or reuse those IDs.

## Scope boundary

Project 06 analyses network-side telemetry. It does not replace Project 01 SSH authentication detection, Project 02 web request-pattern detection or Project 05 malware analysis. An IDS signature is not proof of compromise.

**Current decision:** remain IN PROGRESS. No Active Response or firewall-drop activation is authorised by this status checkpoint.
