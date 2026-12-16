# Project 06 — Test Plan and Reproduction

## Test scope

The recorded tests cover sensor operation, Wazuh rule matching, same-flow sensor correlation, negative correlation cases, Manager validation, and service state. A live Wazuh alert for rule `100069` has not been proven.

## Synthetic cross-sensor regression fixtures

Fixtures are stored under `tests/fixtures/`:

- `cross-sensor-positive.jsonl`: Zeek event then Suricata SSH event with the same Community ID.
- `cross-sensor-negative-community-id.jsonl`: same 5-tuple but different Community IDs.
- `cross-sensor-negative-single-sensor.jsonl`: Suricata event only.

Run on the Wazuh Manager after copying the fixture directory to that host:

```bash
sudo /var/ossec/bin/wazuh-logtest < cross-sensor-positive.jsonl
sudo /var/ossec/bin/wazuh-logtest < cross-sensor-negative-community-id.jsonl
sudo /var/ossec/bin/wazuh-logtest < cross-sensor-negative-single-sensor.jsonl
```

Expected results:

| Fixture | Expected final rule |
|---|---|
| Positive | `100069`, level 5 |
| Different Community ID | No `100069` |
| Single sensor | No `100069` |

`wazuh-logtest` processes lines in one session, so the positive fixture deliberately places the Zeek JSON event before the Suricata JSON event.

## Operational validation summary

- Suricata SSH SID mappings `100062–100064`: live alerts observed from Kali.
- Zeek DNS burst `100066`: live alert observed.
- Zeek HTTP 404 URI enumeration `100068`: live alert observed from Kali.
- Controlled common-flow test on port `45679`: Zeek `conn.log` and Suricata EVE both recorded `192.168.122.112:45679 → 192.168.122.208:22/TCP`, Community ID `1:UQI/BmXSF3oD87YF7t8Mtw23f2g=`. Suricata emitted `ssh` and `flow` EVE records.
- `wazuh-analysisd -t`: passed after rule-order correction.
- Manager active and Agent 001 Active after controlled restart.

## Test limitation

Do not claim live `100069` success based only on the synthetic fixture or the sensor-level shared-flow evidence. A valid live acceptance test must initiate a new test flow after the Manager configuration is loaded, prove that both source events reach the Manager, preserve the Manager receipt/processing order, and show rule `100069` in `alerts.json`.

## Safety

- Tests use TCP connection setup and SSH banner retrieval only; no SSH credentials are supplied.
- No P06 firewall isolation is enabled.
- Do not run broad scans or repeat sensor capture diagnostics during documentation closeout.
