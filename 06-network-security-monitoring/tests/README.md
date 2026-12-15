# Project 06 — Test Strategy

## 1. Test layers

| Layer | Purpose | Evidence |
|---|---|---|
| Source/config validation | Validate Zeek, Suricata, Wazuh Agent and Manager configuration | Command output, versions and exit code |
| Fixture/unit tests | Validate JSON parsing and the event contract | Positive and negative fixtures |
| Boundary tests | Validate thresholds, windows, source exclusions and flow identity | Boundary report |
| Wazuh rule tests | Validate decoder/rule matching with `wazuh-logtest` | Synthetic output clearly labelled |
| Regression | Detect unintended changes across accepted cases | Complete run output, version and exit code |
| Live integration | Verify source → Agent → Manager → alert | Matched source/Manager evidence |
| Response/recovery | Validate dry-run, ADD, real DROP, expiry/DELETE and recovery | Firewall state, connection result and audit evidence |

## 2. Accepted rule cases at 2026-12-15

- [x] Rule `100062`: 7/7 synthetic cases PASS.
- [x] Rule `100062`: live seven-SYN boundary and eight-SYN positive test PASS.
- [x] Rules `100063–100064`: corrected 8/8 synthetic cases PASS.
- [x] Rules `100063–100064`: live Manager alerts observed.
- [ ] DNS NXDOMAIN and NOERROR end-to-end source-to-Manager markers.
- [ ] HTTP 200 and 404 end-to-end Zeek-to-Manager markers for the current canary.
- [ ] Sufficient TLS/SSL live samples and expected-field verification.
- [ ] Factory rule `1002` false-positive boundary reviewed and any scoped exception regression-tested.
- [ ] Suricata + Zeek flow correlation and duplicate-event handling.
- [ ] Response malformed-input, allow-list, add/DROP/delete/expiry and recovery matrix.

## 3. Rule contracts

| Rule | Positive | Required negatives/boundaries |
|---:|---|---|
| `100062` | SID `1001001`, TCP, destination 22, non-trusted source | threshold 7 vs 8; gateway/Manager/Agent; wrong port/protocol/SID |
| `100063` | SID `2001219`, TCP, destination 22, non-trusted source | trusted sources; wrong port/protocol/SID |
| `100064` | SID `1001004`, TCP, destination 22, non-trusted source | trusted sources; wrong port/protocol/SID |

Do not label rule `100064` as SSH authentication brute force. It detects high-rate network connection activity.

## 4. Source-to-Manager evidence requirements

For each protocol test retain:
- unique test marker and UTC timestamp;
- source host and interface;
- packet capture or native source event where justified;
- Zeek or Suricata event with the marker/flow identifiers;
- Agent identity and collection confirmation;
- Manager decoded event or alert;
- matching rule ID and relevant fields;
- SHA-256 of retained evidence after sanitisation.

The Manager `alerts.json` file contains alerts, not all raw input events. A missing alert is not proof that the raw event was not collected. Use an appropriately bounded source/collector test to distinguish those cases.

## 5. Safety

- Test only in the isolated lab or against explicitly authorised systems.
- Do not rewrite original Zeek or Suricata logs to repair sample records.
- Never edit factory Wazuh rules or globally suppress noisy events to make a test pass.
- Preserve Projects 00–05 and the unrelated Manager/Agent configuration.
- Keep P06 Active Response disabled until malformed-input, allow-list, boundary and recovery tests pass.
- A synthetic match is not proof of live telemetry; a script message is not proof of firewall state or a real network block.
