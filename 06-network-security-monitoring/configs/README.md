# Project 06 — Configuration Inventory

This directory contains example/reference configurations, not an automatically exported copy of every live configuration file. Verify live host paths and hashes before applying any example.

| Component | Repository location | Live location / notes |
|---|---|---|
| Zeek node settings | `zeek/node.cfg.example` | `my-agent`; capture interface `enp1s0` |
| Zeek local policy | `zeek/local.zeek.example` | JSON logging enabled for Zeek logs |
| ZeekControl settings | `zeek/zeekctl.cfg.example` | Zeek 9.0.2 runtime |
| Suricata | `suricata/` | Live config `/etc/suricata/suricata.yaml`; EVE `/var/log/suricata/eve.json` |
| Wazuh Manager rules | `../wazuh/rules/` | Live Manager file `/var/ossec/etc/rules/network_rules.xml` |
| Wazuh collection | documented in `../wazuh/README.md` | Agent 001 monitors Zeek `conn.log` and Suricata `eve.json` |

## Runtime facts from 16.12.2026

- Zeek and Suricata both used `enp1s0`.
- Zeek `conn.log` and Suricata `eve.json` were open by the Wazuh Logcollector during the operator check.
- Suricata EVE had `community-id: true` and `community-id-seed: 0`.
- Suricata EVE contained both `ssh` and `flow` events for the controlled port-45679 SSH flow.
- Wazuh Manager `ossec.conf` ended with `<logall>no</logall>` and `<logall_json>no</logall_json>`.

The detailed Zeek guide contains earlier deployment notes. The dated addendum `zeek/P06-ZEEK-WAZUH-INTEGRATION-ADDENDUM-2026-12-16.md` supersedes earlier statements that Zeek integration was not yet configured.

**Safety:** do not replace live configuration wholesale with `.example` files. Back up the exact target and verify its SHA256 before a justified change.
