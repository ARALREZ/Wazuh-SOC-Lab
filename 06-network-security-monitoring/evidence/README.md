# Project 06 — Evidence Register

**Register status:** checkpoint updated 2026-12-15. Evidence listed below is retained on the lab hosts unless explicitly stated; this commit does not copy raw operational logs or packet captures into Git.

| Evidence ID | Date (UTC) | Scenario | Source / host | Observed result | Evidence path | SHA-256 / review |
|---|---|---|---|---|---|---|
| P06-E-100062-064-LIVE | 2026-12-15 | Live Suricata → Wazuh rules 100062–100064 | Kali `192.168.122.112`; Agent 001 `192.168.122.208`; Manager `192.168.122.178` | All three custom alerts observed in live test; exported event counts: 100062=2, 100063=1, 100064=1 | Manager: `/home/aralrez/p06-evidence-100062-064-live.jsonl` | `b80bf48d8951b5b6ad168e62cfdd49681307b89860a465a632dcde6b643626ac`; hash verified |
| P06-E-ZEEK-HTTP-01 | 2026-12-15 | Zeek HTTP marker | Agent 001; Zeek `http.log`; Manager archive sample from earlier bounded archive window | Prior marker `P06-ZEEK-MANAGER-HTTP-20261215-01` observed in Zeek HTTP telemetry; archive contained Zeek HTTP samples | Agent: `/opt/zeek/logs/current/http.log`; Manager archive was diagnostic and is now disabled | Operator-verified in session; raw evidence hash not registered |
| P06-E-DNS-1002-AUDIT | 2026-12-15 | Live audit for factory rule 1002 on Zeek DNS | Manager `/var/ossec/logs/alerts/alerts.json` | Zero matching events for rule 1002 + Agent 001 + location containing `zeek` and `dns.log` | Manager alert file; read-only filtered audit | No export hash; bounded result only |
| P06-E-HTTP-404-04 | 2026-12-15 | HTTP baseline and 404 application response | Kali → Agent 001 | Baseline returned HTTP 200; unique canary path returned HTTP 404. Zeek/Manager receipt was not proven in this run because tcpdump failed before capture started. | Kali curl output in terminal history | Not accepted as end-to-end telemetry evidence |

## Synthetic validation records

- Wazuh rule `100062`: corrected positive/negative matrix **7/7 PASS**.
- Wazuh rules `100063–100064`: corrected combined matrix **8/8 PASS**.
- These tests validate rule matching against supplied records; they do not prove source telemetry or response.

## Evidence acceptance notes

- The Manager-side live export hash above was computed and verified on the lab host.
- No raw `alerts.json`, EVE log, Zeek log, credentials, private keys or unreviewed PCAP is included in this Git commit.
- The failed PCAP attempt is recorded as a limitation, not evidence.
- The current Manager alert file is not a raw-event archive. A zero-match alert audit does not prove that every raw event was ingested.
- Global Manager archive logging was returned to `logall=no` and `logall_json=no` after the bounded diagnostic window. Do not re-enable it without a backup, retention and storage plan.
- Before final closeout, transfer only sanitised evidence that is useful to reproduce the acceptance decision, calculate SHA-256, and confirm the registered file hash after transfer.
