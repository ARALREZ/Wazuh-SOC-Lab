# Project 06 — Network Security Monitoring and Intrusion Detection

**Status:** IN PROGRESS  
**Implementation progress estimate:** 74% (engineering checkpoint; not a completion score)  
**Rule ID ownership:** `100062–100069`  
**Last evidence checkpoint:** 2026-12-15

## 1. Objective

Build a network-monitoring pipeline that collects Zeek protocol metadata and Suricata IDS alerts, forwards structured events through Wazuh Agent 001, parses them on the Wazuh Manager, and produces narrowly scoped detections for network reconnaissance and suspicious SSH activity.

Project 06 is network-side monitoring. It does not replace Project 01 SSH authentication detection, Project 02 application-layer request detection, or Project 05 malware analysis. An IDS signature is an indicator, not proof of compromise.

## 2. Lab topology and pinned components

| Component | Role | Address / identity | Recorded version or state |
|---|---|---|---|
| `my-server` | Wazuh Manager, Indexer, Dashboard | `192.168.122.178` | Wazuh `4.14.10-1` |
| `my-agent` | Sensor endpoint and Wazuh Agent | `192.168.122.208`, Agent `001` | Ubuntu 24.04.5; Wazuh Agent `4.14.10-1` |
| `kali` | Authorised test source | `192.168.122.112` | Controlled lab traffic |
| VM gateway / trusted source | Infrastructure and resolver | `192.168.122.1` | Must never be automatically blocked |
| Zeek | Protocol metadata | `my-agent`, interface `enp1s0` | Zeek `9.0.2` |
| Suricata | Network IDS | `my-agent`, interface `enp1s0` | Suricata `8.0.8` |

The Wazuh Agent reads Zeek JSON logs from `/opt/zeek/logs/current/{conn,dns,http,ssl}.log` and Suricata EVE JSON from `/var/log/suricata/eve.json`. These are separate sources and their events must not be treated as independent signals without validating the flow and time relationship.

## 3. Telemetry and parsing

### Zeek

Zeek is running in standalone mode on `enp1s0`. The current log set includes `conn.log`, `dns.log`, `http.log` and `ssl.log`. Wazuh Agent collection is configured for those four files. JSON field extraction has been verified with `wazuh-logtest`; fields include the dotted Zeek keys such as `id.orig_h`, `id.resp_h`, `id.orig_p` and `id.resp_p`.

A prior controlled HTTP marker (`P06-ZEEK-MANAGER-HTTP-20261215-01`) was observed in Zeek HTTP telemetry, and Manager-side archive samples contained Zeek connection, DNS and HTTP records. The latest HTTP 404 canary is not accepted as a Zeek-to-Manager pass because its concurrent packet capture failed to start.

The installed factory Zeek rules expect a `bro_engine` schema which is not present in the current Zeek JSON records. Factory files are not modified; custom rules must use the fields actually emitted by the installed Zeek version.

### Suricata

Suricata writes structured events to `/var/log/suricata/eve.json`. Wazuh's JSON decoder extracts fields and the built-in rule `86601` provides the generic Suricata-alert parent used by the current custom rules.

Local Suricata SSH signatures:

| SID | Purpose | Use in P06 |
|---:|---|---|
| `1001001` | SSH SYN burst threshold | Parent signal for Wazuh `100062` |
| `1001004` | High-rate SSH connection threshold | Parent signal for Wazuh `100064` |
| `2001219` | ET Potential SSH Scan | Parent signal for Wazuh `100063` |
| `2200121` | `SURICATA Ethertype unknown` | Excluded from P06 detections; extremely noisy and lacks usable source/destination IP fields in the reviewed sample |

EVE JSON was validated from a sampled export. Historical leading-NUL records were handled in the read-only sample extraction; the original EVE log was not rewritten. Do not globally suppress SID `2200121` as a shortcut.

## 4. Wazuh custom rule registry

P06 owns only `100062–100069`. P05 retains `100050–100061`. Do not reuse P05 IDs and do not change factory rules.

| Rule ID | State | Detection contract |
|---:|---|---|
| `100062` | Installed; synthetic and live PASS | Suricata SID `1001001`, TCP destination port 22, with trusted infrastructure source exclusions; level 7 |
| `100063` | Installed; synthetic and live PASS | Suricata SID `2001219`, TCP destination port 22, excluding trusted infrastructure; level 5 |
| `100064` | Installed; synthetic and live PASS | Suricata SID `1001004`, TCP destination port 22, excluding trusted infrastructure; level 6 |
| `100065–100068` | Reserved | Future alert-only protocol detections/correlation; not claimed as implemented |
| `100069` | Reserved candidate | Possible high-confidence response trigger only after all safety and recovery gates pass; not enabled |

Rule `100064` describes high-rate SSH connection activity. It is not proof of successful or failed SSH authentication and must not be labelled an authentication brute-force detection.

The live test for `100063` and `100064` observed both alerts on the same Suricata `flow_id`. They are two signatures on one observed flow, not two independent telemetry sources. Any future correlation rule must account for this to avoid duplicate escalation.

## 5. DNS false-positive finding

The generic factory rule `1002` can match Zeek DNS JSON where `rcode_name=NOERROR`, because the string contains the substring `ERROR` used by the factory bad-word expression. This behaviour was reproduced with `wazuh-logtest` against synthetic and previously archived Zeek DNS input.

A live audit of `/var/ossec/logs/alerts/alerts.json` found **zero** events meeting all of these conditions: rule `1002`, Agent `001`, and a location containing both `zeek` and `dns.log`. This is a bounded finding about the alert file; it does not prove that every raw DNS event was ingested or that the issue cannot occur in another path.

Do not edit factory rule `1002`, the factory bad-word list or the global syslog rules. A narrowly scoped exception may be designed only after the actual source path and rule ordering are verified.

## 6. Response policy

All P06 detections are alert-only at this checkpoint. Wazuh Active Response remains disabled for P06. Do not enable `firewall-drop` or any other blocking action yet.

Trusted infrastructure that must remain excluded from automatic blocking includes the gateway/resolver `192.168.122.1`, Manager `192.168.122.178` and Agent `192.168.122.208`. The Kali source `192.168.122.112` is an authorised test source, not a permanent production allow-list entry.

Rule `100069` is only a future candidate. Before any activation, the project must prove malformed-input rejection, source and destination allow-list handling, rule-ID gating, duplicate/replay behaviour, add/DROP, actual connection denial, automatic delete/expiry and successful recovery of access.

## 7. Confirmed validation at this checkpoint

- XML syntax for the custom Manager rule file was validated.
- `wazuh-analysisd -t` passed after deploying rules `100062–100064`.
- Rule `100062` synthetic matrix: 7/7 PASS, including positive match and trusted-source, wrong-port, wrong-protocol and wrong-SID negatives.
- Rules `100063–100064` corrected synthetic matrix: 8/8 PASS.
- Rule `100062` live boundary: seven SYN attempts did not trigger the configured SID/rule; eight SYN attempts triggered Suricata SID `1001001` and Wazuh rule `100062`.
- Rules `100063` and `100064` were observed in live Manager alerts from Kali-originated SSH connection activity.
- Manager-side evidence export for rules `100062–100064` was SHA-256 verified.
- A live Manager audit found zero Zeek DNS events matching factory rule `1002` under the exact filters described above.

The authoritative detail and limitations are in [test results](reports/test-results.md) and the [evidence register](evidence/README.md).

## 8. Open acceptance work

1. Re-run the DNS/HTTP packet-capture diagnostic with corrected file permissions and verify packet visibility, Zeek log creation, Agent collection and Manager receipt. The previous PCAP attempt did not start because shell redirection to a root-owned directory failed.
2. Complete current DNS, HTTP and TLS source-to-Manager tests with unique markers and retained source-side plus Manager-side evidence.
3. Investigate the Zeek DNS `NOERROR`/factory-rule-`1002` interaction using a narrowly scoped test. Do not change factory rules.
4. Implement and validate only the required remaining alert-only detections within `100065–100068`; do not fill reserved IDs merely for completeness.
5. Design a correlation contract that deduplicates Suricata signatures sharing a flow and requires an independently validated Zeek context.
6. Complete response safety design and recovery validation before considering `100069`.
7. Update final evidence manifest and repository-wide documentation only after operational tests are complete.

## 9. Definition of completion

Project 06 is not COMPLETE until source-to-Manager paths for the required protocols are proven, positive/negative/boundary regression is reproducible, false-positive and correlation boundaries are understood, response is either safely validated end-to-end or explicitly retained as disabled, and evidence is sanitised, hashed and registered. Current status remains **IN PROGRESS**.
