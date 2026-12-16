# Project 06 — Architecture

## Purpose and deployment model

Project 06 collects network metadata from Zeek and IDS alerts from Suricata on my-agent, forwards structured logs through Wazuh Agent 001, and applies project-specific Wazuh rules on my-server. Both sensors observe interface enp1s0. This lab sensor does not imply network-wide visibility.

## Lab components

| Component | Address / identity | Responsibility |
|---|---|---|
| my-server | 192.168.122.178 | Wazuh Manager, Indexer, Dashboard |
| my-agent | 192.168.122.208, Agent 001 | Zeek, Suricata, Wazuh collection |
| Kali | 192.168.122.112 | Authorised test source |
| VM gateway / resolver | 192.168.122.1 | Trusted infrastructure |

Recorded versions: Ubuntu 24.04.5, Wazuh 4.14.10-1, Zeek 9.0.2, Suricata 8.0.8.

## Event pipeline

~~~text
Kali / lab / gateway traffic
             |
             v
       my-agent : enp1s0
          /         \
         v           v
       Zeek       Suricata
    JSON logs      EVE JSON
          \        /
           \      /
          Wazuh Agent 001
                 |
          authenticated 1514
                 |
                 v
             my-server
           Wazuh Manager
                 |
       JSON / built-in parsing
          |              |
       Zeek fields    Suricata SID
          |            parent 86601
          +------ P06 custom rules
                 100062–100071
                       |
                   alerts.json
                       |
                 analyst triage
                       |
               response disabled
~~~

## Collection contract

### Zeek

- Standalone node on my-agent, interface enp1s0.
- Physical active directory: /opt/zeek/spool/zeek.
- Symlink: /opt/zeek/logs/current resolves to /opt/zeek/spool/zeek.
- Expected protocol files when matching events occur: conn.log, dns.log, http.log and ssl.log.
- Format: JSON lines.
- Fields depend on log type; examples include id.orig_h, id.resp_h, id.orig_p, id.resp_p, query, rcode_name, host, uri, status_code, server_name and version.
- Dotted fields must be referenced as decoded by the Manager; do not assume every event contains every field.

Post-recovery observation on 16 December: ZeekControl reported PID 4940 running; netstats showed recvd=784, dropped=0, link=784. Fresh conn.log and dns.log existed. Fresh http.log and ssl.log were not present at that check. Logcollector descriptors shown were stale deleted HTTP/SSL paths and did not show fresh conn/DNS descriptors. Fresh ingest is PENDING.

### Suricata

- Source: /var/log/suricata/eve.json, EVE JSON.
- Built-in parent: Wazuh rule 86601.
- SIDs used by custom detections: 1001001, 1001004, 2001219.
- SID 2200121 (SURICATA Ethertype unknown) was very noisy in the reviewed sample and lacked useful IP fields; excluded from P06 custom detections without global suppression.

## Rule mapping

| Wazuh ID | Source | Meaning |
|---:|---|---|
| 100062 | Suricata SID 1001001 | SSH SYN burst; level 7 |
| 100063 | Suricata SID 2001219 | Potential SSH scan; level 5 |
| 100064 | Suricata SID 1001004 | High-rate SSH connection activity; level 6 |
| 100065 | Zeek DNS | NXDOMAIN base; level 1, no_log |
| 100066 | Zeek DNS | 8 NXDOMAIN / 120 s; level 8 |
| 100067 | Zeek HTTP | GET 404 base; level 1, no_log |
| 100068 | Zeek HTTP | 8 distinct URI 404 / 120 s; level 9 |
| 100070 | Zeek conn.log | SSH base; level 1, no_log |
| 100071 | Suricata EVE | SSH base; level 1, no_log |
| 100069 | Zeek + Suricata | Community ID correlation; level 5, live pending |

The cross-sensor XML order is 100070, 100071, 100069. Rule 100069 uses if_sid=100071, if_matched_sid=100070, same_field=community_id, frequency=2 and timeframe=120. Synthetic positive and negative tests passed; the live Manager alert is not confirmed.

A shared Community ID in both sensor logs proves sensor-level flow correlation only. It does not prove both original events reached the Manager in the required order. Multiple Suricata SIDs on one flow_id are not independent sources.

## Data quality and security boundaries

- Preserve original source logs; sample and transform copies.
- Validate JSON line-by-line and record malformed-input counts.
- Do not enable global archive logging just to make a test appear successful.
- Treat all alert fields as untrusted input.
- Keep 192.168.122.1, .178 and .208 outside any future automatic block scope.
- Do not replace complete Manager or Agent ossec.conf files with fragments.
- Preserve unrelated Manager services and P05 configuration.

## Operational status

Rules 100062–100068 have recorded operational validation. Post-recovery Zeek process and fresh conn/DNS log generation were observed, but fresh Logcollector ingestion and Manager receipt remain pending. Rule 100069 is experimental: synthetic PASS, live pending. Active Response remains disabled.

See [STATUS.md](../STATUS.md), [detection flow](detection-flow.md), [response policy](response-policy.md), and the [closeout](../reports/P06-CLOSEOUT-2026-12-16.md) and [recovery addendum](../reports/P06-ZEEK-RECOVERY-ADDENDUM-2026-12-16.md).
