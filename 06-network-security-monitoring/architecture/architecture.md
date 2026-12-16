# Project 06 — Architecture

## 1. Purpose and deployment model

Project 06 collects network metadata from Zeek and IDS alerts from Suricata on the monitored Ubuntu endpoint, forwards the structured logs using Wazuh Agent 001, and applies project-specific Wazuh rules on the Manager.

The current sensor deployment is on `my-agent` and interface `enp1s0`. It is a lab sensor, not a claim of network-wide visibility. Visibility is limited to packets observable at that interface and to the protocols/log streams enabled in the installed sensor configuration.

## 2. Lab components

| Component | Address | Responsibility |
|---|---|---|
| `my-server` | `192.168.122.178` | Wazuh Manager, Indexer and Dashboard |
| `my-agent` | `192.168.122.208`, Agent `001` | Zeek, Suricata and Wazuh log collection |
| `kali` | `192.168.122.112` | Authorised test traffic source |
| VM gateway / DNS resolver | `192.168.122.1` | Infrastructure/trusted source; must not be blocked |

Versions recorded at the current checkpoint: Wazuh `4.14.10-1`, Zeek `9.0.2`, Suricata `8.0.8`, Ubuntu `24.04.5`.

## 3. Event pipeline

```text
Kali / lab traffic / gateway traffic
              |
              v
        my-agent : enp1s0
          /           \
         v             v
      Zeek           Suricata
      JSON            EVE JSON
 conn/dns/http/ssl   /var/log/suricata/eve.json
         \             /
          \           /
           v         v
             Wazuh Agent 001
                    |
             authenticated 1514
                    |
                    v
               my-server
             Wazuh Manager
                    |
          JSON decoder / built-ins
             |             |
       Zeek fields      SID alert
             |          rule 86601
             |             |
             +------ custom rules
                    100062–100064
                    |
                 alerts.json
                    |
              analyst triage
                    |
             response disabled
```

## 4. Collection contract

### Zeek

- Source files: `/opt/zeek/logs/current/conn.log`, `dns.log`, `http.log`, `ssl.log`.
- Format: JSON.
- Agent: Wazuh Agent 001 on `my-agent`.
- Required fields depend on the protocol log; examples include `id.orig_h`, `id.resp_h`, `id.orig_p`, `id.resp_p`, `query`, `rcode_name`, `host`, `uri`, `status_code`, `server_name` and `version` where present.
- Dotted field names must be referenced exactly as decoded by the Manager. Do not assume a field exists in every event type.
- Zeek factory rules in the current installation expect `bro_engine`; current JSON records do not supply that field. Do not edit factory rules to force a match.

### Suricata

- Source file: `/var/log/suricata/eve.json`.
- Format: EVE JSON.
- Agent: Wazuh Agent 001 with JSON decoding.
- Built-in parent: rule `86601`.
- SID values used in the current custom rules: `1001001`, `1001004`, `2001219`.
- SID `2200121` is excluded from P06 custom detections because the reviewed records are extremely noisy and have no useful IP fields.

## 5. Custom detection mapping

| Wazuh ID | Suricata SID | Protocol / port | Meaning |
|---:|---:|---|---|
| `100062` | `1001001` | TCP / destination 22 | SSH SYN burst |
| `100063` | `2001219` | TCP / destination 22 | ET potential SSH scan |
| `100064` | `1001004` | TCP / destination 22 | High-rate SSH connections |

The custom rules use the Suricata built-in parent and explicit source/destination/protocol constraints. Trusted addresses `192.168.122.1`, `192.168.122.178` and `192.168.122.208` are excluded from the current source-trigger path. Review the actual live XML before any change.

Rules `100065–100068` are reserved for future alert-only use cases. Rule `100069` is a response candidate only and remains disabled.

## 6. Correlation requirements

- Use a validated source/destination pair, protocol, event time and flow identity.
- Do not count multiple Suricata signatures sharing the same `flow_id` as independent telemetry sources.
- A future Suricata + Zeek correlation must define the join window, handling of missing fields, clock skew, NAT and duplicate events.
- Missing fields must not be fabricated.
- Low-confidence protocol events remain alert-only.

## 7. Data quality and security boundaries

- Preserve the original source logs; sample and transform copies for analysis.
- Validate JSON line-by-line and record malformed-input counts.
- Do not enable global archive logging just to make a test appear successful. Temporary archive use requires a backup, bounded duration and storage/retention plan.
- Treat all alert fields as untrusted input.
- Keep trusted infrastructure outside any automatic block scope.
- Do not replace complete Manager or Agent `ossec.conf` files with fragments.
- Preserve the unrelated service stack on `my-server`.

## 8. Operational status

The Manager has custom rules `100062–100064` installed and synthetically/live validated. P06 Active Response remains disabled. DNS/HTTP/TLS source-to-Manager coverage, additional detection decisions, robust cross-source correlation and any response acceptance remain open. See [STATUS.md](../STATUS.md) and [test results](../reports/test-results.md).
