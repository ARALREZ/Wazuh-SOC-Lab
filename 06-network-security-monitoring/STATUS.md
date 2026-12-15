# Project 06 — Implementation Status

**Status:** IN PROGRESS — design and baseline validation.
**Rule IDs:** 100060–100069
**Platform:** Wazuh 4.14.10

## Baseline observations

| Component | Current observation |
|---|---|
| Wazuh Manager service | Active |
| Wazuh remoted | Reported not running |
| Wazuh Agent | Active |
| Suricata | Installed |
| Zeek | Not installed |
| Agent interface | enp1s0 |
| Agent firewall | iptables-nft |
| firewall-drop | Present |
| Kali | Reachable through Agent network |

## Outstanding blockers

- Investigate Manager remoted.
- Reconcile Project 05 / Project 06 rule ID collision.
- Confirm actual sensor log paths.
- Confirm network visibility and capture direction.
- Review existing firewall-drop implementation.

## Acceptance checklist

- [ ] Architecture approved.
- [ ] Suricata configuration validated.
- [ ] Zeek installed and configured.
- [ ] EVE JSON collection confirmed.
- [ ] Zeek logs collection confirmed.
- [ ] Wazuh custom XML rules implemented.
- [ ] Wazuh configuration validation passed.
- [ ] Synthetic regression passed.
- [ ] Live source-to-Manager telemetry passed.
- [ ] Active Response ADD passed.
- [ ] Firewall DROP passed.
- [ ] Connection blocking passed.
- [ ] Automatic DELETE passed.
- [ ] Recovery passed.
- [ ] Evidence registered.
- [ ] Final Git audit completed.

No test is marked PASS without retained evidence.
