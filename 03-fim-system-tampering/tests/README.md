# Project 03 — Test Strategy

Project 03 keeps FIM detection, Who-data, manual quarantine and canary-only Active Response as separate validation layers. Do not infer success in one layer from a result in another.

## Test layers

| Layer | Location | Host | Purpose |
|---|---|---|---|
| Rule source/config validation | `wazuh/rules/fim_system_tampering_rules.xml` | Fedora / Manager | XML syntax and `wazuh-analysisd -t` |
| Live FIM/Who-data integration | `tests/integration/check-fim-alerts.py` | `my-server` | Verify Manager alerts for a specific test ID |
| Manual quarantine regression | `tests/regression/run-quarantine-regression.sh` | `my-agent` | Quarantine/restore, SHA256, manifest, metadata and path restrictions |
| Adapter unit tests | `tests/active-response/test_adapter.py` | Fedora / test environment | A01–A24 input, file-type, hash, replay and failure validation |
| Live Active Response | `tests/active-response/evidence/adapter-execd-20261220-002/` | Agent 001 / Manager | Correlate rule 100038 alert, adapter audit, quarantine and restore |
| Evidence capture | `scripts/evidence/` | `my-agent` | Capture and register the relevant evidence |

## Accepted recorded results

- The manual quarantine regression on 2026-11-20 recorded 19 PASS, 0 SKIP and 0 FAIL.
- The historical live negative FIM test recorded 14 base rule `100030` alerts and no high-severity `100031–100037` matches for its benign fixture operations.
- Adapter unit tests A01–A24 recorded PASS in two executions (2026-12-19).
- Utility tests Q01–Q06 recorded PASS (2026-12-19).
- One live canary Active Response and manual restore cycle was recorded on 2026-12-20. See [the final result report](active-response/RESULTS-20261220.md).

## Open evidence gaps

The retained evidence does not establish all planned tests R05–R08, Q14–Q18 or cross-project checks E01/E08/E09. These remain open until complete command output and relevant Manager/Agent records are retained. The trigger-block file is a snippet, not a full Manager configuration diff.

## Safety and evidence

- Use only the isolated lab and authorized hosts.
- Create canaries only under `/opt/wazuh-fim-lab/watch`, using a unique test ID.
- Cleanup must remove only fixtures created by its own test ID.
- Never remove unrelated quarantine items, `baseline.txt`, existing evidence or another run's fixtures.
- Do not use `git clean`, `git reset --hard`, `git add -A` or a global stash.
- Rules `100030–100037` must not be connected to the canary Active Response.
- Never claim production-path quarantine based on a canary test.

A `wazuh-logtest` PASS proves rule matching only. Unit-test PASS proves the tested adapter logic only. Live Active Response requires correlated Manager alert, adapter audit and filesystem evidence.
