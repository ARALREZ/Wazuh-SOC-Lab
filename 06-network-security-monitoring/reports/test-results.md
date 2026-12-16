> **Historical checkpoint (15 December 2026):** This report preserves results recorded before the 16 December operational closeout and evening Zeek recovery. It is not the latest overall status. For rules 100065–100071 and the Manager/rule audit use [P06-CLOSEOUT-2026-12-16.md](P06-CLOSEOUT-2026-12-16.md). For post-recovery Zeek runtime and Logcollector state use [P06-ZEEK-RECOVERY-ADDENDUM-2026-12-16.md](P06-ZEEK-RECOVERY-ADDENDUM-2026-12-16.md). Historical PASS results remain valid for the specific tests described; they do not prove fresh post-recovery Zeek ingestion.

# Project 06 — Test Results

**Project:** Network Security Monitoring and Intrusion Detection  
**Status:** IN PROGRESS  
**Checkpoint:** 2026-12-15  
**Rule ID ownership:** `100062–100069`

## 1. Environment

| Component | Version / identity | Observed status |
|---|---|---|
| Wazuh Manager | `my-server`, `192.168.122.178`, `4.14.10-1` | Active during validation |
| Wazuh Agent | `my-agent`, Agent `001`, `192.168.122.208`, `4.14.10-1` | Active during validation |
| Test source | Kali, `192.168.122.112` | Authorised lab source |
| Zeek | `9.0.2`, `enp1s0` | Running; conn/dns/http/ssl output |
| Suricata | `8.0.8`, EVE JSON | Local SSH SIDs and EVE collection |
| Operating system | Ubuntu `24.04.5` on Manager and Agent | Recorded baseline |

## 2. Configuration validation

| Test | Result | Notes |
|---|---|---|
| Custom rules XML well-formedness | PASS | Python ElementTree validation |
| Wazuh Manager analysis configuration | PASS | `wazuh-analysisd -t` exit code 0 after rules 100062–100064 deployment |
| Rule ID uniqueness in P06 custom file | PASS | IDs 100062–100064 are distinct |
| Suricata JSON decoding | PASS on sampled records | Built-in JSON decoder extracts event and alert fields |
| Zeek JSON field extraction | PASS on sampled records | Dotted Zeek keys are available in Phase 2 |
| Factory Zeek rule compatibility | LIMITATION | Installed factory rules expect `bro_engine`, absent from reviewed Zeek JSON |
| Manager global archive state | RESTORED | `logall=no`, `logall_json=no`; archive was used only for a bounded diagnostic window |

## 3. Synthetic Wazuh rule tests

| Rule | Matrix | Result |
|---:|---:|---|
| `100062` | Positive SID 1001001; trusted gateway/Manager/Agent; wrong port; wrong protocol; wrong SID | **7/7 PASS** |
| `100063–100064` | Positive SID-specific cases and corrected negative cases | **8/8 PASS** |

The initial two negative expectations for rules 100063/100064 were corrected: the mutated test input had become SID 1001001 and correctly matched rule 100062. After correcting the expected match, the combined matrix passed 8/8. No live rule logic was weakened to force a test pass.

## 4. Live Suricata → Wazuh validation

### Rule 100062 — SSH SYN burst

- Boundary test: seven SYN attempts did not trigger local Suricata SID `1001001` / Wazuh rule `100062`.
- Positive test: eight SYN attempts triggered SID `1001001` and a Manager alert for rule `100062`.
- Manager alert showed Agent `001`, source `192.168.122.112`, destination `192.168.122.208`.
- Result: **LIVE PASS** for the tested threshold and path.

### Rules 100063 and 100064

- Kali-originated SSH connection activity generated Suricata SID `2001219` and SID `1001004`.
- Corresponding Manager alerts for Wazuh rules `100063` and `100064` were observed.
- The two Suricata alerts shared a `flow_id` in the observed sample. They are not independent source events for correlation.
- Result: **LIVE PASS** for the tested alert paths; multi-source correlation is not accepted.

### Live evidence export

Manager export: `/home/aralrez/p06-evidence-100062-064-live.jsonl`

SHA-256:
```text
b80bf48d8951b5b6ad168e62cfdd49681307b89860a465a632dcde6b643626ac
```

Export counts reported: rule `100062` = 2, `100063` = 1, `100064` = 1. See [evidence register](../evidence/README.md).

## 5. Zeek and DNS/HTTP/TLS validation

- A prior Zeek HTTP marker `P06-ZEEK-MANAGER-HTTP-20261215-01` was observed in `http.log`; previous Manager archive samples included Zeek conn, DNS and HTTP events.
- The latest Kali application test returned baseline HTTP `200` and canary HTTP `404` for `P06-HTTP-404-20261215-04`.
- The concurrent packet capture on `my-agent` did **not** start. The user shell could not open `tcpdump.log` for redirection inside a root-owned directory; the script exited before running its DNS canary. Therefore the latest HTTP 404 result is application-level only, not a current Zeek/Agent/Manager pass.
- Earlier DNS probes returned their expected resolver response codes, but unique marker searches did not locate the events in current Zeek logs. The fresh DNS-to-Manager path remains OPEN.
- TLS/SSL JSON collection exists and field extraction has been sampled, but the reviewed live sample was too small to accept broad TLS coverage.

## 6. Factory rule 1002 false-positive investigation

A Zeek DNS record with `rcode_name=NOERROR` can match generic factory rule `1002` in `wazuh-logtest`, because `NOERROR` contains the substring `ERROR`. This is a confirmed synthetic/logtest interaction.

A read-only audit of Manager `alerts.json` applied all of these filters:
- rule ID exactly `1002`;
- Agent ID exactly `001`;
- location contains both `zeek` and `dns.log`.

Result: **0 matching live alerts**.

Interpretation: no matching alert was present in the current alert file at audit time. This is not proof that no raw NOERROR event reached the Agent or that the event can never alert through another location. No factory rule, global bad-word list or global decoder was changed. A narrow exception is not deployed.

## 7. Noise and correlation limitations

- Suricata SID `2200121` (`SURICATA Ethertype unknown`) generated a very large number of noisy records in the reviewed EVE sample and lacked useful source/destination IP fields. It is not used by P06 custom rules. No global SID suppression was added.
- SIDs `2001219` and `1001004` shared one Suricata `flow_id` in a live sample. A future correlation design must deduplicate by flow.
- Zeek factory rules are not assumed to work with this Zeek JSON schema because the expected `bro_engine` field is absent.
- No complete Suricata+Zeek correlation rule has been accepted yet.

## 8. Active Response

**NOT ENABLED / NOT TESTED.**

No P06 firewall-drop action has been run. The project has not yet validated rule-ID gating, malformed-input handling, trusted-source exclusions for the response component, add, actual firewall DROP, real connection denial, automatic delete/expiry and restored connectivity. Rule `100069` remains a candidate only.

## 9. Next acceptance work

1. Repeat the bounded packet capture with a writable stderr/log target and confirm actual packets are written.
2. Prove fresh DNS NXDOMAIN and NOERROR markers through packet capture → Zeek → Agent → Manager.
3. Prove fresh HTTP 200 and 404 markers through Zeek → Agent → Manager.
4. Expand TLS/SSL live sample coverage.
5. Resolve the factory 1002 investigation without editing factory rules or broad suppressions.
6. Implement only justified alert-only rules within 100065–100068 and regression-test them.
7. Design cross-source correlation with explicit flow deduplication.
8. Only after confidence and safety gates pass, decide whether rule 100069 should be used for a controlled ADD/DROP/DELETE/recovery test.

## 10. Final assessment

**Project status: IN PROGRESS.** Rules `100062–100064` have passed their recorded synthetic and live tests. End-to-end protocol coverage, correlation acceptance and the entire response/recovery path remain open. The project must not be marked COMPLETE at this checkpoint.
