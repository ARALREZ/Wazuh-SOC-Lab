# Project 06 — Sensor Configuration

This directory stores domain-native sensor configuration and safe reference material.

- configs/zeek/ — Zeek node, local policy and ZeekControl examples.
- configs/suricata/ — Suricata EVE and signature configuration notes.
- Wazuh-specific fragments belong under wazuh/configs/.
- Custom decoders and rules belong under wazuh/decoders/ and wazuh/rules/.

Configuration safety:
1. Back up the exact live file before any edit.
2. Compare candidate files with the running configuration and preserve unrelated changes.
3. Never replace a complete sensor or Wazuh configuration with a short fragment.
4. Do not commit credentials, private keys, tokens or unredacted connection strings.
5. Record deployed version, file path, interface and validation result.
6. Clearly label examples and placeholders.

The 16 December Zeek recovery is documented in [the Zeek recovery notes](zeek/P06-ZEEK-RECOVERY-NOTES-2026-12-16.md). It did not authorise an ossec.conf edit or duplicate localfile entry.
