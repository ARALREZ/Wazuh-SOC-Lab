# Suricata — Project 06 Configuration Notes

## Deployment

- Host: my-agent (192.168.122.208)
- Version: Suricata 8.0.8
- Interface: enp1s0
- EVE source: /var/log/suricata/eve.json
- Consumer: Wazuh Agent 001

The original EVE file is evidence. Do not rewrite or truncate it to repair malformed historical records. Analyse a read-only copy and record the extraction method.

## Custom signature mapping

| Suricata SID | Purpose | Wazuh rule |
|---:|---|---:|
| 1001001 | SSH SYN burst | 100062 |
| 2001219 | ET Potential SSH Scan | 100063 |
| 1001004 | High-rate SSH connection activity | 100064 |

The Wazuh custom rules use built-in Suricata parent 86601. SID 2200121 (SURICATA Ethertype unknown) was extremely noisy in the reviewed sample and lacked useful source/destination fields. It is excluded from custom P06 detections; no global SID suppression was added.

For each test preserve event type, signature ID, source/destination, protocol, ports and flow_id when available, plus a unique test marker, timestamps, Agent identity and Manager alert. Multiple SIDs sharing one flow_id are not independent sources. Do not describe high-rate connection activity as successful or failed SSH authentication, and do not activate firewall blocking from a Suricata signature alone.
