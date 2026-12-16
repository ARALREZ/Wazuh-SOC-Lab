# P06 — Operator Checkpoint
## 16 December 2026

**Status:** Operational validation in progress  
**Progress:** 91%  
**Scope:** Zeek, Suricata, Wazuh detection and Active Response preparation.

This is an operational checkpoint, not a final project closure.

---

## 1. Infrastructure

| Component | Configuration | Status |
|---|---|---|
| Wazuh Manager | 4.14.10, Ubuntu 24.04 | Active |
| Wazuh Agent | 001, 192.168.122.208 | Active |
| Kali | 192.168.122.112 | Test source |
| Fedora | 192.168.122.1 | Trusted source |
| Zeek | 9.0.2, enp1s0 | Running |
| Suricata | 8.0.8, AF_PACKET, enp1s0 | Running |

Both network monitoring systems collect traffic on enp1s0.

## 2. Zeek — live validation

### DNS — rule 100066

Test marker:
`p06-live-dns-20261216T101039`

Results:
- 8 DNS NXDOMAIN events.
- Source: 192.168.122.208.
- Resolver: 192.168.122.1.
- Destination port: 53.
- 8 records verified in Zeek dns.log.
- 1 Wazuh alert: rule 100066, level 8.
- 0 standalone alerts from base rule 100065.

Result: PASS.

### HTTP — rule 100068

Test marker:
`P06-HTTP-LIVE-20261216T101049`

Results:
- 8 HTTP GET requests.
- 8 HTTP 404 responses.
- Source: 192.168.122.112.
- Destination: 192.168.122.208.
- 8 Zeek HTTP records.
- 1 Wazuh alert: rule 100068, level 9.
- Additional built-in web server alerts from rule 31101.

Result: PASS.

The earlier DNS investigation was caused by case-sensitive string matching in the verification script. DNS names were normalized to lowercase by the DNS handling path. No Zeek configuration change was necessary.

## 3. Suricata — live validation

Suricata configuration test:
`suricata -T = PASS`

Service:
`active`

Capture interface:
`enp1s0`

| Suricata SID | Detection | Wazuh rule | Level | Verified alerts |
|---|---|---:|---:|---:|
| 1001001 | SSH SYN burst | 100062 | 7 | 3 |
| 2001219 | SSH network scan | 100063 | 5 | 3 |
| 1001004 | High-rate SSH | 100064 | 6 | 3 |

All three custom signatures generated EVE events from Kali and corresponding Wazuh alerts.

The trusted Fedora source 192.168.122.1 generated high-rate SSH events in EVE but is excluded from the custom response rules.

SID 1001001 reports a directional warning for toclient traffic. The tested to_server direction works. No change was required for the demonstrated use case.

Result: PASS for the tested traffic direction and conditions.

## 4. Wazuh custom rules

| ID | Purpose | Status |
|---|---|---|
| 100062 | Suricata SSH SYN burst | Live PASS |
| 100063 | Suricata SSH scan | Live PASS |
| 100064 | Suricata high-rate SSH | Live PASS |
| 100065 | Zeek DNS base event | Synthetic/live PASS |
| 100066 | Zeek DNS NXDOMAIN burst | Live PASS |
| 100067 | Zeek HTTP 404 base event | Synthetic/live PASS |
| 100068 | Zeek HTTP enumeration | Live PASS |
| 100069 | Reserved | Not implemented |

The 100069 identifier remains reserved. No multi-signal correlation will be implemented without a demonstrated operational benefit.

All custom rules remain alert-only. P06 Active Response has not been enabled.

## 5. Configuration backups and evidence

### Manager

Rules backup:

`/var/backups/p06/network_rules.xml.before-zeek-deployment-20261216T092416`

SHA256:

`f109a963b78842d8bad3f6f4dbe7b5c36751f73dd11fb39ebec2b0e25c3b9c43`

The backup and original file had identical hashes at creation.

### Agent

Firewall baseline:

`/var/tmp/p06-firewall-baseline-20261216T115841.txt`

SHA256:

`46bf6bb3c54a0040bf6fcf619c9b4962b0788cd70d4628a8b3267cc6fe808825`

Environment:
- iptables 1.8.10 using nf_tables backend.
- firewalld inactive.
- nftables service inactive.
- UFW inactive.
- Existing Wazuh firewall-drop binary is present.

Historical active-response logs contain successful ADD/DELETE sequences for P01 and P02. These are historical evidence, not proof of a P06 response.

### Other useful runtime artifacts

- DNS packet capture: `/var/tmp/p06-dns-pathcheck-20261216T101446.pcap`
- DNS isolation results: `/var/tmp/p06-dns-isolation/`
- Suricata validation: `/var/tmp/p06-suricata-validation.txt`

Runtime artifacts have not yet been copied into this repository's evidence directory.

## 6. Outstanding work

### Priority 1 — Active Response configuration audit

A Python ElementTree attempt to parse the complete Manager ossec.conf returned:

`ParseError: junk after document element: line 352, column 0`

This does not by itself establish that the Wazuh configuration is invalid. The configuration structure must be inspected before any change.

Inspect all command and active-response sections, determine the source field included in actual alerts, and verify compatibility with the Wazuh 4.14.10 firewall-drop executable.

### Priority 2 — Select one justified P06 response

Candidate: HTTP enumeration rule 100068.

Before activation, verify that the alert includes the exact source-IP field required by the 4.x firewall-drop executable.

Do not assume that `id.orig_h`, `src_ip` and `srcip` are interchangeable.

### Priority 3 — Full operational Active Response test

Required proof:

1. Detection alert.
2. Active Response ADD.
3. Actual firewall DROP.
4. Connection blocked from Kali.
5. Automatic DELETE after timeout.
6. Firewall rule removed.
7. Access restored.

Use a short timeout and preserve an independent management route.

### Priority 4 — Final evidence and documentation

After operational tests:
- Archive selected Zeek, Suricata and Wazuh evidence.
- Update the evidence register.
- Update README.md and STATUS.md.
- Update architecture/response-policy.md.
- Update test-results.md.
- Verify repository manifests.
- Review final Git diff and uncommitted changes.

## 7. Completion criteria

P06 must not be declared COMPLETE until:
- DNS and HTTP detections work end-to-end.
- Suricata detections work end-to-end.
- Active Response ADD and actual firewall DROP are verified.
- Automatic DELETE and access recovery are verified.
- Evidence is stored in the repository.
- Documentation and Git diff are reviewed.

---

**Current checkpoint: 91%.**

Suricata, Zeek DNS and Zeek HTTP detections are verified. Active Response and final evidence closeout remain outstanding.
