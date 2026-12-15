# Project 06 — Wazuh Integration Files

- `configs/` — Wazuh Agent/Manager configuration fragments. Merge only the reviewed blocks into the existing configuration; never replace the complete `ossec.conf`.
- `decoders/` — custom decoders only if verified built-in parsing is insufficient.
- `rules/` — portable project-specific rules using only P06 IDs `100062–100069`.

## Current live deployment note

The tested Manager-side custom rule file is `/var/ossec/etc/rules/network_rules.xml`. It contains rules `100062–100064` at the current checkpoint. The deployment path is not a claim that the repository contains an authoritative copy of the full live file; a sanitised portable rule artifact must be exported and reviewed before it is added here.

P05 retains rule IDs `100050–100061`. Do not reuse those IDs or copy a P05 rule into P06.

## Validation

1. Validate XML structure.
2. Run `/var/ossec/bin/wazuh-analysisd -t` on the Manager.
3. Test positive, negative and boundary records using `wazuh-logtest`.
4. Confirm a fresh source-side event.
5. Confirm Agent collection and Manager receipt.
6. Confirm the exact custom alert in `alerts.json`.

Built-in Suricata rule `86601` is the current parent for P06 Suricata alert rules. Do not edit factory Wazuh rules. Keep response disabled until the separate response policy has been accepted.
