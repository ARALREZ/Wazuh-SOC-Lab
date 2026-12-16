# Project 06 — Test Results

**Test date:** 16.12.2026
**Environment:** Wazuh 4.14.10, Zeek 9.0.2, Suricata 8.0.8.
**Overall result:** core tests passed; live Wazuh cross-sensor correlation remains unverified.

## 1. Infrastructure and ingestion

| Test | Result | Recorded observation |
|---|---|---|
| Manager service | PASS | `systemctl is-active wazuh-manager` returned `active` after restart |
| Agent 001 | PASS | `agent_control -i 001` returned `Active` |
| Zeek capture | PASS | Zeek running on `enp1s0`; connection records present |
| Suricata capture/EVE | PASS | Suricata active; EVE file updated and contained SSH events |
| Logcollector source access | PASS | Open file descriptors observed for Zeek `conn.log` and Suricata `eve.json` |
| Native JSON decoder | PASS | Zeek and Suricata fields decoded in `wazuh-logtest` |

## 2. Core detections

| Rule | Scenario | Recorded result |
|---|---|---|
| `100062` | Suricata SID `1001001`, SSH SYN burst | 3 Manager alerts from Kali `.112` |
| `100063` | Suricata SID `2001219`, potential SSH scan | 3 Manager alerts from Kali `.112` |
| `100064` | Suricata SID `1001004`, high-rate SSH activity | 3 Manager alerts from Kali `.112`; checked trusted sources `.1` and `.178` did not trigger the local rule |
| `100065` | Zeek DNS NXDOMAIN base | Level 1 `no_log`; no standalone alert expected |
| `100066` | 8 NXDOMAIN / 120 s | One level-8 alert observed; event origin was Agent `.208`, resolver `.1` |
| `100067` | Zeek HTTP GET 404 base | Level 1 `no_log`; no standalone alert expected |
| `100068` | 8 different HTTP 404 URI values / 120 s | One level-9 alert observed for Kali `.112` → Agent `.208` |

## 3. Same-flow Zeek–Suricata evidence

Controlled test: Kali `192.168.122.112:45679` → Agent `192.168.122.208:22/TCP`.

| Field | Zeek | Suricata |
|---|---|---|
| Source IP | `192.168.122.112` | `192.168.122.112` |
| Source port | `45679` | `45679` |
| Destination IP | `192.168.122.208` | `192.168.122.208` |
| Destination port | `22` | `22` |
| Protocol | `tcp` | `TCP` |
| Community ID | `1:UQI/BmXSF3oD87YF7t8Mtw23f2g=` | `1:UQI/BmXSF3oD87YF7t8Mtw23f2g=` |

Zeek emitted one matching `conn.log` record. Suricata EVE emitted two matching records (`event_type=ssh` and `event_type=flow`) with the same 5-tuple and Community ID. Kali's TCP connection succeeded and the Agent returned an OpenSSH banner. No SSH authentication was performed.

## 4. Rule 100069 — synthetic regression

Final rule definition order: `100070`, `100071`, `100069`.

| Test | Input order | Result |
|---|---|---|
| Positive | Zeek base, then Suricata SSH; same Community ID | `100069`, level 5 — PASS |
| Negative | Zeek base, then Suricata SSH; different Community IDs | No `100069` — PASS |
| Negative | Suricata SSH only | No `100069` — PASS |

Final configuration audit confirmed:

- `100070`: level 1, `no_log`.
- `100071`: level 1, `no_log`.
- `100069`: level 5, `if_sid=100071`, `if_matched_sid=100070`, `same_field=community_id`.
- `frequency=2`, `timeframe=120`.
- `wazuh-analysisd -t`: successful with no WARNING/ERROR in the final validation.

## 5. Live correlation — NOT VERIFIED

No live `100069` alert is certified by the collected results. The sensor-level shared flow is proven, and synthetic rule-engine behaviour is proven, but the Manager-side delivery of both original events in the required order is not.

The archive diagnostics were not consistently synchronized:

- Port `45680`: the archive query found SSH journald and Zeek records; the associated Kali test was not performed while the temporary archive setting was active.
- Port `45681`: the archive query found a journald record; the associated Kali connection was performed after the archive setting had been restored/turned off.
- Port `45682`: the Manager alert query was run before the corresponding Kali test, so it cannot establish the post-test alert outcome.
- Port `45679`: the sensors' matching records were proven, and Manager `alerts.json` showed zero `100069` entries; the raw two-source Manager receipt sequence was not captured.

Temporary `logall_json=yes` was subsequently reverted. Final `ossec.conf` has `logall=no` and `logall_json=no`.

**Conclusion:** `100069` is `EXPERIMENTAL / LIVE VALIDATION PENDING`. It must not be described as a live-validated detection.

## 6. Active Response

No P06 Active Response is enabled. `firewall-drop` for `100068` remains disabled (`disabled=yes`, `location=local`, `timeout=45`). No firewall DROP / DELETE / access-recovery lifecycle is claimed for P06.

## 7. Final host/configuration state

At the last recorded Manager check around 13:01 CET on 16.12.2026:

- `wazuh-analysisd -t` passed.
- `wazuh-manager` was `active`.
- Agent 001 was `Active`.
- `logall=no`, `logall_json=no`.
- `network_rules.xml` SHA256: `ac58d594827092f78de2c8e89c7150b2f7ee1786f440cf846a8e13b61288a2a4`.
- `ossec.conf` SHA256: `dae5143eebf3a41bf45832f0902a77315f49031fc54655ec3a4492c18a51ada5`.

Recorded backups:

- `/var/backups/p06/network_rules.xml.pre-ingest-debug-20261216T125423` — SHA256 `ac58d594827092f78de2c8e89c7150b2f7ee1786f440cf846a8e13b61288a2a4`.
- `/var/backups/p06/ossec.conf.pre-temporary-archive-20261216T124411` — SHA256 `dae5143eebf3a41bf45832f0902a77315f49031fc54655ec3a4492c18a51ada5`.

Recompute all hashes before using them as current-state verification after any later edit.
