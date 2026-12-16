# Project 06 — Wazuh Integration

This directory documents the Wazuh side of Project 06:
- configs/ — Agent/Manager configuration notes and reviewed fragments.
- decoders/ — custom decoders only when built-in JSON parsing is proven insufficient.
- rules/ — portable P06 rule exports after comparison with the authoritative Manager file.

The tested Manager-side custom rule file is /var/ossec/etc/rules/network_rules.xml. The 16 December closeout recorded rule definition order 100070, 100071, 100069 and the expected correlation attributes. The repository does not yet contain a verified complete portable copy of the live file. Do not fabricate one from a partial rule listing.

Suricata EVE source: /var/log/suricata/eve.json. Zeek active log target: /opt/zeek/spool/zeek; /opt/zeek/logs/current resolves to this directory.

The exact source/provenance of the active Zeek localfile entry remains to be reconciled after recovery. Logcollector showed stale descriptors to deleted HTTP/SSL files; fresh post-recovery Zeek ingestion remains pending. See the [recovery addendum](../reports/P06-ZEEK-RECOVERY-ADDENDUM-2026-12-16.md).

P06 owns 100062–100071. P05 owns 100050–100061; do not reuse those IDs or change P05 Host Isolation rule 100061. Built-in Suricata rule 86601 is the parent for the P06 Suricata detections. Keep P06 Active Response disabled.

Validation: check XML, run wazuh-analysisd -t on the Manager, test positive/negative/boundary inputs with wazuh-logtest, verify fresh source events, confirm Agent collection and Manager receipt, then confirm the expected alert. Built-in parsing is preferred; do not edit factory rules.
