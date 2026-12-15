# Project 06 — Operator Addendum: DNS False Positive, STP and Community ID

**Date:** 2026-12-15  
**Project:** `06-network-security-monitoring`  
**Status:** `IN PROGRESS`  
**Purpose:** supplemental operational findings after `P06-OPERATOR-CHECKPOINT-2026-12-15.md`.

> This addendum records observations and provisional conclusions. It is not a final report and does not authorize configuration changes, Suricata suppression, custom rules, or Active Response.

## 1. Wazuh DNS false positive — rule 1002

### Observed

The Manager's stock ruleset defines:

```xml
<var name="BAD_WORDS">core_dumped|failure|error|attack| bad |illegal |denied|refused|unauthorized|fatal|failed|Segmentation Fault|Corrupted</var>

<rule id="1002" level="2">
  <match>$BAD_WORDS</match>
  <description>Unknown problem somewhere in the system.</description>
</rule>
```

A synthetic JSON event with `rcode_name=NOERROR` matched rule `1002` at level 2. Synthetic events with `rcode_name=NXDOMAIN` and `rcode_name=SERVFAIL` did not match in the same `wazuh-logtest` session.

The observed false positive is explained by the substring `ERROR` inside `NOERROR` matching the generic `error` alternative in `BAD_WORDS`.

### Decision

- Do not edit factory file `/var/ossec/ruleset/rules/0020-syslog_rules.xml`.
- Do not change the global `BAD_WORDS` variable.
- Do not suppress rule `1002` globally.
- Design and test a narrowly scoped local exception or event-specific rule only after validating rule ordering and Phase 3 behavior with actual Zeek DNS records.

### Evidence / caveat

The test cases were saved on Manager as `~/p06-logtest/false-positive/dns-cases.jsonl`. The earlier `python3 -m json.tool` invocation was not a valid JSONL validator because the file contains multiple JSON documents; its stderr was suppressed and the command used `|| true`. Validate each line separately before treating the file as formally validated evidence.

## 2. Suricata EVE — full-file audit

### Observed snapshot

The audit of `/var/log/suricata/eve.json` reported:

- Size after scan: `169,913,263` bytes.
- Total lines: `90,359`.
- NUL-prefixed lines: `14`.
- Invalid JSON after stripping leading NUL bytes: `0`.
- Event types:
  - `alert`: `66,476`
  - `stats`: `16,091`
  - `flow`: `3,577`
  - `dns`: `2,382`
  - `mdns`: `628`
  - `http`: `806`
  - `tls`: `136`
  - `ssh`: `107`
  - `fileinfo`: `85`
  - `dhcp`: `71`

Alert signatures observed:

| Signature | Count | SID |
|---|---:|---:|
| `SURICATA Ethertype unknown` | 65,880 | 2200121 |
| `ET INFO GNU/Linux APT User-Agent Outbound likely related to package management` | 338 | 2013504 |
| `CUSTOM SSH: High rate of SSH connections` | 226 | 1001004 |
| `ET SCAN Potential SSH Scan` | 13 | 2001219 |
| `GPL ICMP PING *NIX` | 8 | 2100366 |
| `CUSTOM SSH: Possible brute force - many SYN` | 5 | 1001001 |
| `ET INFO Possible Kali Linux hostname in DHCP Request Packet` | 5 | 2022973 |
| `SURICATA STREAM excessive retransmissions` | 1 | 2210054 |

The `SURICATA Ethertype unknown` records observed in EVE had `in_iface=enp1s0`, `pkt_src=wire/pcap`, and no IP tuple fields.

### Layer-2 observation

A live `tcpdump` capture on `enp1s0` showed Ethernet frames with:

- Destination MAC `01:80:c2:00:00:00`.
- IEEE 802.3 length field and LLC DSAP/SSAP `0x42`.
- `STP 802.1d, Config` decoded by tcpdump.
- Repeated BPDU frames at approximately two-second intervals.

The most recent EVE SID 2200121 sample timestamps were approximately `10:15:27` through `10:15:45` on 2026-12-15. The adjacent tcpdump observation captured STP BPDUs at approximately `10:15:47`, `10:15:49`, and `10:15:51`.

### Assessment

STP BPDU traffic is a strong candidate explanation for the repeating non-IP `2200121` events, but the available EVE records do not contain the raw Ethernet frame or EtherType needed to prove one-to-one identity. A short PCAP capture followed by offline Suricata replay is still required.

### Upstream behavior relevant to SID 2200121

Open Suricata issue #9614 reports that in Suricata 8.0.8 the thresholding path is skipped for packets that are neither IPv4 nor IPv6. The built-in SID 2200121 relies on such thresholding, so it can alert on every matching non-IP frame. The issue reports that `suppress gen_id 1, sig_id 2200121` stops these alerts, but that suppresses the entire signature rather than rate-limiting it.

Reference: https://redmine.openinfosecfoundation.org/issues/9614

### Decision

- Do not disable or suppress SID 2200121 yet.
- Do not change `local.rules` or Suricata threshold configuration yet.
- Confirm with a small STP-only PCAP and offline replay.
- If the events are confirmed benign STP from the lab bridge, document the visibility trade-off before deciding whether to suppress the SID or exclude it only from SIEM ingestion.
- Preserve the active `/var/log/suricata/eve.json` unchanged.

## 3. Zeek / Suricata Community ID

### Zeek capability

The installed Zeek 9.0.2 package contains:

`/opt/zeek/share/zeek/policy/protocols/conn/community-id-logging.zeek`

The script adds an optional `community_id` field to `Conn::Info` and uses seed `0` and Base64 output by default.

A standalone Zeek function test for the tuple:

- `192.168.122.208:38400/udp`
- `192.168.122.1:53/udp`

returned:

`1:FAV/c44s2N23JzlxJ9H+R8Tpcj8=`

Official Zeek references:

- https://docs.zeek.org/en/lts/scripts/policy/protocols/conn/community-id-logging.zeek.html
- https://docs.zeek.org/en/current/customizations.html

### Current state

- Zeek Community ID logging has not yet been enabled in the active site configuration.
- Suricata EVE currently has `community-id: false` and `community-id-seed: 0`.
- A shell attempt to assign `UID='CnDmWo2V9G8ErzthWh'` failed because `UID` is a readonly Bash variable. The intended Zeek `conn.log` / `dns.log` UID correlation therefore remains unverified. Use a different variable name such as `ZEEK_UID` on retry.

Suricata reference for EVE Community ID and matching seeds:

- https://docs.suricata.io/en/suricata-8.0.0/output/eve/eve-json-output.html

### Decision

Community ID is the preferred cross-sensor correlation key for IP flows, provided both sensors use the same seed and actual Zeek/Suricata records produce matching values. Enable it only after backing up both configuration files, validating syntax, and planning controlled restarts. Do not claim end-to-end correlation until the same test flow is observed in both logs with identical `community_id`.

## 4. Live DNS test from Agent

A controlled UDP DNS query from `my-agent` (`192.168.122.208`) to gateway/DNS `192.168.122.1:53` used the unique name:

`p06-agent-dns-20261215t091258z.invalid`

The DNS server returned RCODE `3` (`NXDOMAIN`). Zeek `dns.log` recorded the query, with UID `CnDmWo2V9G8ErzthWh`, source port `38400`, destination port `53`, and `rejected=true`.

The corresponding `conn.log` lookup by UID still needs to be rerun because the previous shell variable name collided with Bash's readonly `UID` variable.

## 5. Wazuh Manager / Agent state

- Manager `logall=no` and `logall_json=no`.
- `wazuh-analysisd -t` returned exit code `0` in the latest reported validation.
- Manager service was `active/running`.
- Agent has four Zeek JSON `localfile` sources (`conn`, `http`, `dns`, `ssl`).
- Agent does not yet collect `/var/log/suricata/eve.json`.
- No custom P06 rules `100062–100069` have been installed.
- No P06 Active Response block has been installed.

## 6. Required next validation steps

1. Correctly correlate Zeek DNS and conn records using `ZEEK_UID`, not `UID`.
2. Locate the same Agent-originated DNS query in Suricata EVE and compare its five-tuple and timestamp.
3. Capture a small STP-only PCAP on `enp1s0` and replay it offline with the installed Suricata rules to confirm whether SID 2200121 fires on those BPDUs.
4. Verify Community ID output from Zeek and Suricata on the same controlled IP flow after backups and coordinated configuration changes.
5. Design a local Wazuh exception for benign DNS only after testing the actual Phase 3 rule behavior; do not modify factory rules.
6. Select Suricata EVE event types and alert handling before adding the EVE `localfile` block to Wazuh Agent.
7. Only then author and test Project 06 rules `100062–100069`.

## 7. Safety boundaries

- P06 owns only `100062–100069`; P05 `100060/100061` remain untouched.
- Rules `100062–100068` are detection/enrichment only.
- `100069` is the only candidate for Active Response and remains disabled until all positive, negative, boundary, source-separation, allow-list, malformed-input and recovery tests pass.
- Do not edit factory Wazuh rules or decoder files.
- Do not clear, truncate, rotate manually, or overwrite active Suricata EVE evidence.
- Do not suppress SID 2200121 before confirming its source and recording the detection trade-off.
- Do not claim Zeek–Suricata correlation until matching Community ID values are observed.
- Do not perform broad Git operations; preserve independent P03/P05 changes.

---

**Current classification:** diagnostic findings recorded; no configuration changes authorized by this addendum. Project 06 remains `IN PROGRESS`.
