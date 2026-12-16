# Project 06 — Detection Flow

## 1. Suricata event path

1. Generate controlled traffic in the authorised lab.
2. Confirm the relevant alert exists in the original `/var/log/suricata/eve.json` on `my-agent`.
3. Validate the JSON object and relevant fields without rewriting the original EVE file.
4. Confirm Wazuh Agent 001 is configured to read the EVE file.
5. Confirm the Manager decodes the event and exposes `alert.signature_id`, `src_ip`, `dest_ip`, `proto` and `dest_port` where present.
6. Validate built-in parent rule `86601`.
7. Validate the exact custom rule contract:
   - SID `1001001` → Wazuh `100062`.
   - SID `2001219` → Wazuh `100063`.
   - SID `1001004` → Wazuh `100064`.
8. Preserve source evidence and the matching Manager alert with the same test time and source identity.

## 2. Zeek event path

1. Generate a unique DNS, HTTP or TLS marker from the authorised Kali host or a controlled endpoint.
2. Confirm packet visibility on `my-agent/enp1s0`; use a bounded packet capture when Zeek does not emit the marker.
3. Confirm the marker appears in the appropriate Zeek JSON log under `/opt/zeek/logs/current/`.
4. Confirm the configured Wazuh Agent reader observes the new line.
5. Confirm Manager-side receipt through a controlled, bounded evidence path. Do not assume that `alerts.json` contains raw events; it contains alerts, not every collected event.
6. Record decoder fields and any matching rule independently from the fact of event receipt.

## 3. Rule test contract

| Rule | Positive input | Required negative/boundary checks |
|---:|---|---|
| `100062` | Suricata SID `1001001`, TCP, destination port 22, non-trusted source | seven-versus-eight SYN threshold; trusted gateway/Manager/Agent sources; wrong port; wrong protocol; wrong SID |
| `100063` | Suricata SID `2001219`, TCP, destination port 22, non-trusted source | trusted sources; wrong port/protocol; wrong SID |
| `100064` | Suricata SID `1001004`, TCP, destination port 22, non-trusted source | trusted sources; wrong port/protocol; wrong SID |

The latest corrected synthetic matrices passed 7/7 for `100062` and 8/8 for `100063–100064`. Live evidence is recorded separately in [test results](../reports/test-results.md).

## 4. Correlation rules

- Same Suricata `flow_id` means same observed flow unless a test demonstrates otherwise.
- Multiple SIDs on one flow are not automatically independent signals.
- Zeek context must match a bounded time window and validated 5-tuple or other documented flow key.
- A missing Zeek record must not be converted into a positive correlation.
- A future correlation rule must have independent positive, negative, boundary and duplicate-flow regression cases.

## 5. Validation distinction

- XML parsing validates XML well-formedness.
- `wazuh-analysisd -t` validates Manager analysis configuration.
- `wazuh-logtest` validates decoder/rule behaviour for supplied input.
- Live source evidence validates the sensor's observation.
- Agent/Manager receipt evidence validates forwarding.
- A Manager alert validates rule firing.
- Firewall state and connection tests validate an actual response.
- DELETE/expiry plus a fresh successful connection validates recovery.

Passing one layer does not imply the later layers passed.
