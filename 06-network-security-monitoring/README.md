# Project 06 — Network Security Monitoring & Intrusion Detection

**Status (16.12.2026):** `CORE_COMPLETE_WITH_KNOWN_LIMITATION`
**Scope:** Zeek + Suricata telemetry collected by Wazuh Agent 001 and analyzed by Wazuh Manager.
**Wazuh:** 4.14.10 · **Zeek:** 9.0.2 · **Suricata:** 8.0.8

> The core P06 detections `100062–100068` are operationally validated. The optional cross-sensor rule `100069` passes synthetic `wazuh-logtest` scenarios, but a live Wazuh alert has not been demonstrated. Keep this limitation explicit. Do not describe `100069` as live-validated.

## 1. Objective and scope

P06 provides network-security telemetry and alerting for selected SSH, DNS and HTTP behaviours. Zeek provides connection/application metadata; Suricata provides IDS/EVE events. Wazuh collects both data sources, decodes JSON and evaluates local rules.

P06 is an alerting/detection project. Automatic host isolation is not enabled for these network detections.

## 2. Lab topology

| Role | Host | Address | Components |
|---|---|---:|---|
| Wazuh Manager | `my-server` | `192.168.122.178` | Wazuh Manager 4.14.10, Indexer, Dashboard |
| Agent and sensors | `my-agent` | `192.168.122.208` | Wazuh Agent 001, Zeek 9.0.2, Suricata 8.0.8 |
| Test source | Kali | `192.168.122.112` | Controlled network tests |
| Capture interface | `enp1s0` | — | Zeek and Suricata observation point |

Primary log paths on `my-agent`:

- Zeek connection log: `/opt/zeek/spool/zeek/conn.log` (the Wazuh archive also reported `/opt/zeek/logs/current/conn.log` as a source location).
- Suricata EVE: `/var/log/suricata/eve.json`.

The Logcollector had open file descriptors for both files during the 16 December checks. The exact origin of the Zeek collection setting was not resolved by the searched `default` shared-group files; do not claim that a specific central `agent.conf` entry was found.

## 3. Detection architecture

```text
my-agent: enp1s0
   ├── Zeek ───── conn.log ───────┐
   └── Suricata ─ eve.json ───────┤
                                  v
                         Wazuh Agent 001
                                  |
                                  v
                         Wazuh Manager
                                  |
                    JSON decoder + local rules
                                  |
                         alerts.json / Indexer
```

Wazuh's native JSON decoder is used. The experimental `source-ip-alias.xml` decoder was removed from the active decoder directory and must not be restored. No additional decoder is required for the currently validated detections.

## 4. Rule registry

| Rule ID | Source | Purpose | Level | Status |
|---|---|---|---:|---|
| `100062` | Suricata SID `1001001` | SSH SYN burst (8 SYN / 30 s / source) | 7 | Live alert validated |
| `100063` | Suricata SID `2001219` | Potential SSH network scan | 5 | Live alert validated |
| `100064` | Suricata SID `1001004` | High-rate SSH activity (10 / 60 s / source) | 6 | Live alert validated |
| `100065` | Zeek DNS | NXDOMAIN base event | 1 | `no_log`; helper rule |
| `100066` | Zeek DNS | 8 NXDOMAIN events / 120 s | 8 | Live alert validated |
| `100067` | Zeek HTTP | HTTP GET 404 base event | 1 | `no_log`; helper rule |
| `100068` | Zeek HTTP | 8 different 404 URI values / 120 s | 9 | Live alert validated |
| `100070` | Zeek `conn.log` | SSH connection base event | 1 | `no_log`; correlation helper |
| `100071` | Suricata EVE | SSH protocol base event (`event_type=ssh`) | 1 | `no_log`; correlation helper |
| `100069` | Zeek + Suricata | Same-Community-ID SSH correlation | 5 | Synthetic PASS; live validation pending |

Rule XML order is significant for the current implementation: `100070`, `100071`, then `100069`.

`100069` is configured with current-event parent `if_sid=100071`, previous-event condition `if_matched_sid=100070`, `same_field=community_id`, `frequency=2`, and `timeframe=120`. This expresses Zeek-first, Suricata-second matching. Do not infer that the live ingest ordering has been validated; the required Manager-side live evidence is still missing.

## 5. Active Response policy

- P06 Active Response is disabled for the current detections.
- `firewall-drop` for `100068` remains configured with `disabled=yes`, `location=local`, `timeout=45`.
- Do not attach Active Response to `100062–100067` or `100069–100071` without a separate false-positive assessment and end-to-end containment test.
- P05 rule `100061` is outside P06 and remains unchanged.

See [`architecture/response-policy.md`](architecture/response-policy.md).

## 6. Validation summary

- Manager `wazuh-analysisd -t`: PASS after the correlation rules were reordered.
- Manager service: `active` after the controlled restart at approximately 13:01 CET on 16.12.2026.
- Agent `001`: `Active` at the same check.
- Suricata and Zeek observed the same controlled flow `192.168.122.112:45679 → 192.168.122.208:22/TCP` with Community ID `1:UQI/BmXSF3oD87YF7t8Mtw23f2g=`.
- Suricata EVE emitted both `ssh` and `flow` records for that tuple.
- `100069` synthetic positive, different-Community-ID negative and single-sensor negative tests passed.
- A live Wazuh alert for `100069` was not demonstrated. Earlier archive/alert queries were not consistently synchronized with their corresponding Kali test, so they cannot prove absence or success of the live correlation.

Full test matrix: [`reports/test-results.md`](reports/test-results.md). Evidence inventory: [`evidence/README.md`](evidence/README.md).

## 7. Configuration integrity

Final operator audit on 16.12.2026 confirmed:

- `network_rules.xml`: SHA256 `ac58d594827092f78de2c8e89c7150b2f7ee1786f440cf846a8e13b61288a2a4`.
- `ossec.conf`: SHA256 `dae5143eebf3a41bf45832f0902a77315f49031fc54655ec3a4492c18a51ada5`.
- `<logall>no</logall>` and `<logall_json>no</logall_json>`.
- `100070` and `100071`: level 1, `no_log`.
- `100069`: level 5, `if_sid=100071`, `if_matched_sid=100070`, `same_field=community_id`.

These hashes identify the files at the recorded final audit; recompute them before relying on them after any subsequent edit.

## 8. Completion boundary

P06 core infrastructure and detections `100062–100068` are ready for documentation closeout. The extra cross-sensor Wazuh rule `100069` remains experimental until a synchronized live test proves both source events reach the Manager and trigger the correlation.

Do not mark the entire extended correlation path as `LIVE_COMPLETE`. Further work on bidirectional correlation, if needed, belongs in the Advanced phase and requires a separately designed rule/test plan.

## 9. Repository layout

```text
06-network-security-monitoring/
├── architecture/
├── configs/
├── evidence/
├── reports/
├── tests/
└── wazuh/
```

Historical operator checkpoints are retained as point-in-time records. This README, `STATUS.md`, and the 16 December closeout report provide the current operational interpretation.
