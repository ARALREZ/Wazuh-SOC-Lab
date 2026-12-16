# Project 06 — Evidence Register

**Updated:** 2026-12-16. Raw Zeek/Suricata logs and recovery archives remain on lab hosts unless explicitly stated. No raw packet captures, complete alerts.json or unredacted source logs are included in Git.

| Evidence ID | Date | Scenario | Host / source | Result |
|---|---|---|---|---|
| P06-E-100062-064-LIVE | 2026-12-15 | Suricata → Wazuh 100062–100064 | Kali .112; Agent .208; Manager .178 | All three custom alerts observed; counts 100062=2, 100063=1, 100064=1 |
| P06-E-ZEEK-HTTP-01 | 2026-12-15 | Zeek HTTP marker | Agent 001; Manager archive sample | Marker P06-ZEEK-MANAGER-HTTP-20261215-01 observed in Zeek HTTP telemetry and earlier archive sample |
| P06-E-DNS-1002-AUDIT | 2026-12-15 | Factory rule 1002 audit on Zeek DNS | Manager alerts.json | Zero matches for rule 1002 + Agent 001 + location containing zeek and dns.log |
| P06-E-HTTP-404-04 | 2026-12-15 | HTTP baseline and 404 response | Kali → Agent | Application returned 200 then 404; Zeek/Manager path not proven in that attempt |
| P06-E-CROSS-SENSOR-45679 | 2026-12-16 | Same TCP/22 flow on both sensors | Kali .112:45679 → Agent .208:22 | Both sensors recorded Community ID 1:UQI/BmXSF3oD87YF7t8Mtw23f2g=; Suricata recorded ssh and flow events |
| P06-E-ZEEK-RECOVERY-20261216 | 2026-12-16 | Zeek process/log recovery | my-agent .208 | PID 4940 on enp1s0; netstats recvd=784, dropped=0, link=784; fresh conn.log and dns.log |

## Retained hashes

Manager export for rules 100062–100064:
- Path: /home/aralrez/p06-evidence-100062-064-live.jsonl
- SHA-256: b80bf48d8951b5b6ad168e62cfdd49681307b89860a465a632dcde6b643626ac
- Counts: 100062=2, 100063=1, 100064=1.

Zeek recovery archives on my-agent:
- /var/backups/p06-zeek/spool-before-recovery-20261216T193511Z.tar.gz — SHA-256 3b931caba1c0db2b43e1855bc9c71051beeae31df19c0fd25504b5baca7858c1
- /var/backups/p06-zeek/logs-current-before-recovery-20261216T193511Z.tar.gz — SHA-256 8b75c9ba76ba1372824e6d4d614e7ecefdfad10c734a64feb8043c7eb8330953

## Synthetic test records

- Rule 100062: corrected positive/negative matrix 7/7 PASS.
- Rules 100063–100064: corrected combined matrix 8/8 PASS.
- Rule 100069: same-Community-ID positive and mismatched-ID / single-sensor negative fixtures PASS.

Synthetic tests validate rule matching against supplied records. They do not prove source telemetry, Agent forwarding, Manager receipt or firewall response.

## Limitations and handling

- Same Community ID in both sensors confirms sensor-level flow correlation; it does not prove both raw events reached the Manager in the order required by 100069.
- After Zeek recovery, Logcollector PID 1454 showed descriptors to deleted previous HTTP/SSL files. The filtered output did not show fresh conn/DNS descriptors. A post-recovery controlled Manager event has not yet been retained.
- The previous-boot journal excerpt did not establish the cause of the earlier Zeek termination.
- The failed PCAP attempt on 15 December is a limitation, not evidence.
- alerts.json contains alerts, not all raw input events.
- Manager archive settings were restored to logall=no and logall_json=no after bounded diagnostic use.
- Preserve rotated Zeek logs and crash archives during troubleshooting.
- Before copying new evidence to Git, sanitise it, calculate SHA-256, confirm the destination hash and update this register.
