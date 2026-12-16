# Project 06 — Evidence Register

**Register date:** 16.12.2026
**Evidence policy:** distinguish direct sensor evidence, Wazuh alert evidence, synthetic tests, and operator-transcribed command output. Do not represent a chat transcript summary as an exported raw log or packet capture.

## Evidence inventory

| Evidence ID | Evidence item | Source / recorded value | Status |
|---|---|---|---|
| `P06-E01` | Manager health | `wazuh-manager=active`; `wazuh-analysisd -t` passed; final check around 13:01 CET | Operator output recorded |
| `P06-E02` | Agent health | Agent `001` / `my-agent` status `Active` | Operator output recorded |
| `P06-E03` | Core Suricata alerts | `100062` / SID `1001001`, `100063` / SID `2001219`, `100064` / SID `1001004`; 3 alerts each from Kali `.112` | Operator audit recorded |
| `P06-E04` | Zeek DNS detection | `100066`, level 8; origin `.208`, resolver `.1`, NXDOMAIN | Operator output recorded |
| `P06-E05` | Zeek HTTP detection | `100068`, level 9; Kali `.112` → Agent `.208`; 8 distinct URI values | Operator output recorded |
| `P06-E06` | Shared sensor flow | `192.168.122.112:45679 → 192.168.122.208:22/TCP`; Community ID `1:UQI/BmXSF3oD87YF7t8Mtw23f2g=` | Zeek and Suricata excerpts recorded in operator transcript |
| `P06-E07` | Suricata EVE event pair | Same tuple and Community ID; `event_type=ssh` and `event_type=flow` | Operator output recorded |
| `P06-E08` | Synthetic cross-sensor positive | Zeek then Suricata, same Community ID → `100069`, level 5 | `wazuh-logtest` output recorded |
| `P06-E09` | Synthetic different-ID negative | Different Community IDs → no `100069` | `wazuh-logtest` output recorded |
| `P06-E10` | Synthetic single-source negative | Suricata only → no `100069` | `wazuh-logtest` output recorded |
| `P06-E11` | Final rule audit | Order `100070`, `100071`, `100069`; helper level 1 + `no_log`; correlation level 5 | `FINAL_RULE_CONFIGURATION=PASS` |
| `P06-E12` | Final config hashes | `network_rules.xml` `ac58d594…88a2a4`; `ossec.conf` `dae5143e…51ada5` | Operator output recorded |
| `P06-E13` | Logging policy | `logall=no`, `logall_json=no` after diagnostic attempt | Operator output recorded |

## Evidence storage limitation

The values above are traceable to operator outputs provided during the 16.12.2026 working session. They are not all exported as immutable raw evidence files in this repository. Where raw EVE/Zeek records were printed in the session, preserve the exact excerpts as files if a formal evidence package is required. No PCAP is claimed as a repository artifact.

The detailed interpretation is in `../reports/P06-CLOSEOUT-2026-12-16.md` and `../reports/test-results.md`.

## Hashes and backups

| Host | File / backup | SHA256 |
|---|---|---|
| Manager | `/var/ossec/etc/rules/network_rules.xml` | `ac58d594827092f78de2c8e89c7150b2f7ee1786f440cf846a8e13b61288a2a4` |
| Manager | `/var/backups/p06/network_rules.xml.pre-ingest-debug-20261216T125423` | `ac58d594827092f78de2c8e89c7150b2f7ee1786f440cf846a8e13b61288a2a4` |
| Manager | `/var/ossec/etc/ossec.conf` | `dae5143eebf3a41bf45832f0902a77315f49031fc54655ec3a4492c18a51ada5` |
| Manager | `/var/backups/p06/ossec.conf.pre-temporary-archive-20261216T124411` | `dae5143eebf3a41bf45832f0902a77315f49031fc54655ec3a4492c18a51ada5` |

Hashes are historical verification values from the operator session. Recompute before relying on the files after subsequent changes.
