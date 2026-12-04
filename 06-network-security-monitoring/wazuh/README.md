# Project 06 — Wazuh Integration Files

- `configs/` — Agent/Manager configuration fragments; merge into the existing configuration after review. Never replace a complete `ossec.conf`.
- `decoders/` — custom decoders only where built-in parsing is insufficient.
- `rules/` — project-specific rules reserved to `100070–100079`.

No rule or integration is accepted merely because a file exists. Validate XML, run `wazuh-analysisd -t` on the Manager where applicable, test synthetic inputs, and then verify live telemetry. Keep unrelated project rules and response blocks intact.
