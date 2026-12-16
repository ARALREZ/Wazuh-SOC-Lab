# Project 06 — Detection Flow

## Suricata path

1. Generate controlled traffic in the authorised lab.
2. Confirm the matching native event exists in /var/log/suricata/eve.json on my-agent.
3. Validate JSON and relevant fields without rewriting the original EVE file.
4. Confirm Agent 001 is configured to read the EVE file.
5. Confirm Manager decoding exposes alert.signature_id, src_ip, dest_ip, proto and dest_port where present.
6. Validate built-in parent rule 86601.
7. Validate SID 1001001 → rule 100062; SID 2001219 → 100063; SID 1001004 → 100064.
8. Preserve source evidence and the matching Manager alert with aligned timestamps and identity.

## Zeek path

1. Generate a unique DNS, HTTP or TLS marker from Kali or a controlled endpoint.
2. Confirm packet visibility on my-agent/enp1s0 where troubleshooting a missing event.
3. Confirm the marker appears in the active Zeek JSON log. The current symlink /opt/zeek/logs/current resolves to /opt/zeek/spool/zeek.
4. Confirm the effective Agent localfile configuration points to the intended source and identify where that configuration originates.
5. Confirm Logcollector has opened the current log file; do not rely on an old descriptor to a deleted crash-directory file.
6. Confirm Agent collection and Manager receipt independently. alerts.json contains alerts, not every raw event.
7. Validate decoded fields and matching rules separately from event receipt.

After the 16 December recovery, new conn.log and dns.log existed, but filtered Logcollector output showed deleted previous HTTP/SSL paths and did not show fresh conn/DNS descriptors. Fresh source-to-Manager ingestion is PENDING. Do not add a duplicate localfile entry before establishing configuration provenance.

## Rule contract

| Rule | Positive input | Required negative/boundary checks |
|---:|---|---|
| 100062 | SID 1001001, TCP, destination 22, non-trusted source | seven vs eight SYN; trusted gateway/Manager/Agent; wrong port/protocol/SID |
| 100063 | SID 2001219, TCP, destination 22, non-trusted source | trusted sources; wrong port/protocol/SID |
| 100064 | SID 1001004, TCP, destination 22, non-trusted source | trusted sources; wrong port/protocol/SID |
| 100066 | 8 Zeek NXDOMAIN events within 120 s | below threshold, NOERROR, wrong query type/source/window |
| 100068 | 8 distinct URI HTTP 404 events within 120 s | fewer than 8, repeated URI, non-404, wrong method/window |
| 100069 | Zeek and Suricata SSH base events share Community ID | mismatched ID, only one sensor, missing field, wrong order/window, replay |

Rules 100065, 100067, 100070 and 100071 are level 1 no_log helper rules, not standalone high-severity detections.

## Cross-sensor contract

- Zeek helper: 100070, level 1, no_log.
- Suricata helper: 100071, level 1, no_log.
- Correlation: 100069, level 5, if_sid=100071, if_matched_sid=100070, same_field=community_id, frequency=2, timeframe=120.
- XML order: 100070, 100071, 100069.
- Same-Community-ID synthetic positive passed; mismatched-ID and Suricata-only negatives passed.
- A live TCP/22 flow was recorded by both sensors with Community ID 1:UQI/BmXSF3oD87YF7t8Mtw23f2g=; no live Manager alert 100069 was confirmed.

## Validation distinction

XML parsing validates syntax. wazuh-analysisd -t validates Manager analysis configuration. wazuh-logtest validates matching against supplied records. Source logs validate sensor observation. Agent/Manager receipt evidence validates forwarding. A Manager alert validates rule firing. Firewall state and connection tests validate an actual response; DELETE/expiry plus a fresh successful connection validates recovery. Passing one layer does not prove later layers.
