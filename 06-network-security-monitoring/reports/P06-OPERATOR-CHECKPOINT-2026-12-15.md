# Project 06 — Operator Checkpoint — 2026-12-15

**Status:** `IN PROGRESS`  
**Estimated progress:** approximately **59%** (operational estimate, not a measured completion metric)  
**Repository:** `ARALREZ/Wazuh-SOC-Lab`  
**Scope:** Zeek 9.0.2, Suricata 8.0.8, Wazuh 4.14.10  
**Hosts:** `my-server`, `my-agent`, Kali, Fedora

> This is an interim operator checkpoint. It records observed test results and outstanding questions; it is not the final Project 06 report and does not authorize `COMPLETE` status.

## 1. Confirmed Wazuh ingestion and JSON decoding

### 1.1 Zeek-to-Manager path

A controlled HTTP request from Kali (`192.168.122.112`) to the Agent (`192.168.122.208:80`) returned HTTP `200`. The same test identifier, `P06-ZEEK-HTTP-20261215-01`, was found in:

- Zeek `/opt/zeek/logs/current/http.log`;
- Wazuh Manager `/var/ossec/logs/archives/archives.json`;
- the Agent Apache access log.

The Manager archive record identified:

- `decoder.name`: `json`;
- `location`: `/opt/zeek/logs/current/http.log`;
- `id.orig_h`: `192.168.122.112`;
- `id.resp_h`: `192.168.122.208`;
- `id.resp_p`: `80`;
- `method`: `GET`;
- `status_code`: `200`.

Four archive lines containing the run identifier were preserved at:

`/var/tmp/p06-zeek-ingestion-20261215T085611Z/archive-matches.jsonl`

Recorded SHA-256:

`a475eb5a3883d33f72d4e4bf717b5d539c85c764ebb12acb7a3e6f3e217fe438`

This confirms the tested Zeek HTTP record traversed the Agent logcollector and reached the Manager archive. It does not by itself prove every Zeek log type is ingested continuously.

### 1.2 Manager archive state

The Manager was restarted successfully after `logall_json` was changed back to `no`.

Observed state:

- `/var/ossec/etc/ossec.conf`: `<logall>no</logall>`;
- `/var/ossec/etc/ossec.conf`: `<logall_json>no</logall_json>`;
- `wazuh-manager`: `active/running`;
- `wazuh-analysisd -t`: exit code `0`;
- filesystem at `/var/ossec/logs`: 98 GB total, approximately 58 GB available at the time of check.

The retained `archives.json` was observed at 249,216 bytes with modification time `2026-12-15 08:56:34 UTC`; the Manager service start time was `2026-12-15 08:56:51 UTC`. `archives.json` is retained as evidence and must not be deleted as part of this project.

The Python `ElementTree` parser initially rejected the complete Wazuh configuration because the file contains two top-level `<ossec_config>` elements. A wrapper-root parse subsequently succeeded and found two Wazuh configuration blocks. Do not merge the blocks merely to satisfy a strict single-root XML parser. `xmllint` was not installed; no package was installed just for that utility.

### 1.3 Zeek runtime and source log audit

At the latest recorded status check, Zeek 9.0.2 was running:

- process PID: `11843`;
- interface: `enp1s0`;
- `zeekctl netstats`: `recvd=4162 dropped=0 link=4162`.

The source log audit found valid JSON records and no invalid records in the sampled current files:

| Zeek log | Valid records at audit | Invalid records |
|---|---:|---:|
| `conn.log` | 47 | 0 |
| `http.log` | 12 | 0 |
| `dns.log` | 19 | 0 |
| `ssl.log` | 1 | 0 |
| **Total** | **79** | **0** |

Samples and their SHA-256 digests were saved on `my-agent` under:

`/home/aralrez/p06-zeek-samples-20261215T085931Z/`

The four source files are being collected by Wazuh Agent `localfile` entries using `log_format=json`. Agent logcollector reported analyzing all four Zeek files.

A separate controlled DNS query from the Agent to `192.168.122.1:53` produced `NXDOMAIN` (RCODE 3). Zeek recorded it in `dns.log` with:

- UID: `CnDmWo2V9G8ErzthWh`;
- origin: `192.168.122.208:38400`;
- responder: `192.168.122.1:53`;
- query: `p06-agent-dns-20261215t091258z.invalid`;
- `rcode_name`: `NXDOMAIN`;
- `rejected`: `true`.

The corresponding UID lookup in the shell was not completed because Bash reserves `UID` as a readonly variable. Use a distinct variable name such as `ZEEK_UID` for subsequent lookups.

## 2. Wazuh decoder and rule findings

### 2.1 Native JSON decoder

Wazuh 4.14.10's built-in `json` decoder successfully decoded all four representative Zeek JSON records in `wazuh-logtest` Phase 2:

- `conn.log`;
- `http.log`;
- `dns.log`;
- `ssl.log`.

The decoder preserved Zeek's dotted field names, including `id.orig_h`, `id.orig_p`, `id.resp_h`, and `id.resp_p`. Fields such as `method`, `status_code`, `query`, `qtype`, `rcode`, `version`, `cipher`, and `established` were also extracted.

**Decision:** do not create a custom JSON decoder at this stage. Continue with the native decoder and design rules against the observed field names. Array-field use (for example DNS `answers`) requires a separate rule-condition test before it is relied upon.

### 2.2 Existing Zeek rules do not match the observed JSON schema by design

The Manager's factory file `/var/ossec/ruleset/rules/0635-owlh-zeek_rules.xml` defines rules `66001–66004` using the `bro_engine` field (`SSH`, `SSL`, `DNS`, `CONN`). The observed Zeek JSON records contain protocol-specific fields and do not contain `bro_engine`.

Do not edit the factory rules. Project 06 rules should use the actual JSON schema and the assigned custom rule range `100062–100069`.

### 2.3 Benign DNS false positive in generic rule 1002

The factory `BAD_WORDS` variable in `/var/ossec/ruleset/rules/0020-syslog_rules.xml` includes the case-insensitive-looking token `error` in the matching expression, and rule `1002` matches `$BAD_WORDS`.

Controlled `wazuh-logtest` inputs established:

| `rcode_name` | Phase 3 result |
|---|---|
| `NOERROR` | Rule `1002`, level 2 |
| `NXDOMAIN` | No rule result |
| `SERVFAIL` | No rule result |

This is a confirmed benign-event false positive for the tested `NOERROR` JSON event. Do not edit the factory `BAD_WORDS` variable or rule `1002`. A narrowly scoped Project 06 rule/exception may be designed after testing the actual Agent-collected event and confirming the relevant parent/child rule behavior.

The three test cases were saved on Manager at:

`$HOME/p06-logtest/false-positive/dns-cases.jsonl`

Note: `python3 -m json.tool` validates a single JSON document, not a multi-line JSONL file. Validate JSONL one line at a time.

## 3. Suricata EVE audit

### 3.1 Sensor and collection state

Suricata service was `active/running`, MainPID `1233`, using AF_PACKET on `enp1s0`. The active process had an open file descriptor to `/var/log/suricata/eve.json`.

The Wazuh Agent configuration inspected during this checkpoint contained the four Zeek `localfile` blocks but no `localfile` block for `/var/log/suricata/eve.json`. Therefore, Suricata EVE ingestion into Wazuh has **not** been confirmed and must not be described as active.

The EVE file was observed at approximately 169.9 MB and continued growing during the audit. Do not truncate, overwrite, rotate manually, or clean the active file.

### 3.2 Full-file audit results

A read-only parse of the current EVE file reported:

- total lines: `90,359`;
- lines beginning with NUL bytes: `14`;
- invalid JSON after stripping leading NUL bytes for parsing: `0`;
- file size before read: `169,903,659` bytes;
- file size after read: `169,913,263` bytes.

Event distribution at that audit:

| EVE event type | Count |
|---|---:|
| `alert` | 66,476 |
| `stats` | 16,091 |
| `flow` | 3,577 |
| `dns` | 2,382 |
| `http` | 806 |
| `mdns` | 628 |
| `tls` | 136 |
| `ssh` | 107 |
| `fileinfo` | 85 |
| `dhcp` | 71 |
| **Total** | **90,359** |

Alert signature distribution:

| Signature | SID | Count |
|---|---:|---:|
| `SURICATA Ethertype unknown` | `2200121` | 65,880 |
| `ET INFO GNU/Linux APT User-Agent Outbound likely related to package management` | `2013504` | 338 |
| `CUSTOM SSH: High rate of SSH connections` | `1001004` | 226 |
| `ET SCAN Potential SSH Scan` | `2001219` | 13 |
| `GPL ICMP PING *NIX` | `2100366` | 8 |
| `CUSTOM SSH: Possible brute force - many SYN` | `1001001` | 5 |
| `ET INFO Possible Kali Linux hostname in DHCP Request Packet` | `2022973` | 5 |
| `SURICATA STREAM excessive retransmissions` | `2210054` | 1 |
| **Total** | | **66,476** |

The `SURICATA Ethertype unknown` events had `action=allowed`, severity 3, and did not provide IP/port fields in the extracted event sample. The top-level `in_iface` was `enp1s0`, and `pkt_src` was `wire/pcap`.

The custom SSH alerts observed in the EVE file were allowed alerts, not firewall drops. They must not be treated as proof of containment.

### 3.3 Layer-2 packet observation and SID 2200121 hypothesis

A live `tcpdump` capture on `enp1s0` observed Ethernet/802.3 LLC frames addressed to `01:80:c2:00:00:00`, with DSAP and SSAP `0x42`, decoded by tcpdump as STP 802.1D Configuration BPDUs. Three packets in the latest capture were observed approximately two seconds apart. The capture reported zero kernel packet drops.

The latest ten SID `2200121` events were also approximately two seconds apart and used `enp1s0` / `wire/pcap`. Their timestamps immediately preceded the STP capture, with a matching recurring cadence.

**Interpretation:** STP BPDUs are a strong candidate explanation for the recurring `Ethertype unknown` alerts. This is a temporal and interface correlation, not yet packet-by-packet proof: the sampled EVE records did not expose the Ethernet header or a matching packet identifier. Do not globally suppress SID `2200121` or disable the alert until the specific frame-to-alert relationship and operational impact are established.

The live packet capture showed source MAC `fe:54:00:c9:dd:a8`, destination MAC `01:80:c2:00:00:00`, and root bridge ID beginning `8000.52:54:00:67:bc:5a`. Preserve these as observations, not as proof of the EVE alert's exact source frame.

### 3.4 EVE selection decision remains open

The current event volume is too large to forward indiscriminately to Wazuh. Selection must be based on detection requirements and measured rates. `stats` is a candidate to exclude from SIEM ingestion while retaining local sensor health monitoring; this is a design candidate, not an applied configuration change.

No Suricata EVE `localfile` entry has been added to the Agent. No Suricata configuration or rule has been modified during this checkpoint.

## 4. Community ID correlation capability

The Zeek installation contains:

`/opt/zeek/share/zeek/policy/protocols/conn/community-id-logging.zeek`

The script adds a `community_id` field to `Conn::Info` and uses seed `0` by default. A direct Zeek function test returned a Community ID string for the tested UDP tuple:

`1:FAV/c44s2N23JzlxJ9H+R8Tpcj8=`

Suricata's `/etc/suricata/suricata.yaml` currently has:

```yaml
community-id: false
community-id-seed: 0
```

**Decision:** Community ID is a promising shared correlation key, but it is not yet enabled or validated end-to-end. Before changing either sensor, create verified backups, confirm the exact Zeek load mechanism, enable both with matching seed `0`, deploy in a coordinated window, and compare the same controlled bidirectional flow in both outputs. Do not claim Suricata–Zeek correlation until matching IDs are observed.

## 5. Controlled Kali tests

A controlled Kali DNS request to `192.168.122.1` for a test name under `.invalid` returned `NXDOMAIN` (DNS status `NXDOMAIN`). A controlled HTTP GET from Kali to `192.168.122.208:80` returned HTTP `200`.

The Kali test identifier was:

`P06-CONTROL-20261215T091324Z`

The result confirms the client-side DNS and HTTP outcomes. The corresponding records for this specific Kali run were not yet shown in Zeek or Suricata during this checkpoint. The Agent-originated DNS test described in section 1.3 is separately confirmed in Zeek.

## 6. Repository/documentation audit findings

The Fedora working tree has independent pending changes in P03, P05, and P06. Preserve all of them. Do not use `git reset --hard`, `git clean`, broad stash, `git add .`, or broad restore operations.

The inspected P06 documents still contain stale or contradictory statements:

- `STATUS.md` still claims rule range `100060–100069`, says Zeek is not installed, and lists old blockers;
- `wazuh/README.md` still claims the reserved range is `100060–100069`;
- `README.md` still claims `100060–100069`;
- `configs/zeek/README.md` has an obsolete statement that no Zeek `localfile` collection is configured;
- `configs/zeek/README.md` contains contradictory Active Response instructions: section 10 says only `100069` may be considered, while a later bullet says enable Active Response for `100062–100068`;
- the working tree shows deleted `architecture/architecture.md`, `architecture/detection-flow.md`, and `tests/regression/expected-results.md`;
- untracked `configs/zeek/` and `reports/P06-OPERATOR-CHECKPOINT-2026-12-13.md` are present.

The operator-selected P06 range remains `100062–100069`; P05 retains ownership of `100050–100061`. The Manager search returned no active custom rules `100062–100069` in the checked custom and ruleset directories at the time of the audit.

**Documentation decision:** keep this dated checkpoint as an additive interim record. Reconcile the main P06 README, STATUS, architecture, test expectations, evidence register, and manifests only after operational tests, regression, and Active Response recovery are complete. P03/P05 changes must be reviewed independently.

## 7. Outstanding work and gates

1. Prove or disprove packet-level relationship between STP BPDUs and SID `2200121`; do not suppress the SID prematurely.
2. Validate the latest DNS false-positive behavior against the actual Agent-collected Zeek DNS event, then design a narrowly scoped P06 exception/detection without editing factory rules.
3. Enable and validate Zeek and Suricata Community ID with the same seed, after backups, and demonstrate matching IDs for the same flow.
4. Decide a limited Suricata EVE event subset based on measured volume and required detections; preserve local stats monitoring.
5. Add Suricata collection to Wazuh Agent only after event selection and expected-volume review; back up Agent configuration before any manual edit.
6. Run `wazuh-logtest` against representative actual Suricata EVE records and verify native decoder/rule behavior.
7. Design and test P06 rules `100062–100069` using real fields, positive/negative/boundary/out-of-window/source-separation/malformed-data cases.
8. Allow Active Response only for `100069`, after trusted-source exclusions and all safety gates pass.
9. Prove ADD → actual firewall DROP → Kali connection blocked → automatic DELETE → DROP removed → connectivity restored. Do not manually remove the rule during the timeout test.
10. Complete final documentation, evidence register, SHA-256 manifests, and selective Git review after operational testing.

## 8. Safety constraints

- Do not modify Project 05 IDs `100060/100061` or its configuration.
- Do not use P06 IDs `100070–100079`.
- Do not edit factory Wazuh rules or decoders.
- Do not alter or truncate active `/var/log/suricata/eve.json`.
- Do not add all EVE event types to Wazuh without selection and volume checks.
- Do not create a custom decoder while the native JSON decoder handles the observed records.
- Do not enable Active Response for `100062–100068`.
- Do not activate `100069` before allow-list, malformed-input, source-separation, positive/negative/boundary, and recovery tests pass.
- Do not modify P03/P05 files while documenting P06 unless a separate, explicit review justifies it.
- Do not declare Project 06 `COMPLETE` until all operational and recovery evidence is retained.
