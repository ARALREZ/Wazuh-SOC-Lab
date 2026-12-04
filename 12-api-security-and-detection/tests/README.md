# Project 12 — Test Strategy

## Test layers

| Layer | Purpose | Evidence
|---|---|
| Source/config validation | Validate sensor, source-tool and Wazuh configuration syntax | Command output and exit code |
| Fixture/unit tests | Validate parsers, normalisation and individual detection contracts | Positive/negative fixture results |
| Boundary tests | Validate thresholds, time windows, identity/resource separation and allow-lists | Boundary test report |
| Wazuh rule tests | Validate decoder/rule matching using `wazuh-logtest` | Synthetic output clearly labelled |
| Regression | Detect unintended changes across the complete scenario set | Full run output, version and exit code |
| Live integration | Verify native source → collector → Manager → alert | Sanitised source and Manager records |
| Response/recovery | Validate dry-run, guarded lab action and rollback | Audit log and recovery evidence |

## Project-specific scenarios

- [ ] A correctly authorised API request must succeed without a security alert.
- [ ] A test user attempting to access another user's object must be detected and denied by the lab application.
- [ ] A low-privilege user invoking an administrative function must be detected.
- [ ] Expired, invalid-signature and wrong-audience JWT cases must be distinguished.
- [ ] Rate limiting must trigger at the documented threshold and reset correctly.
- [ ] Correlation must not combine different users, tokens, tenants or object IDs.

## Safety

- Test only in the isolated lab or against explicitly authorised systems.
- Use dedicated test identities, endpoints and resources.
- Do not use real credentials, production data or destructive payloads.
- A synthetic rule match is not live telemetry proof.
- Do not enable response until negative, boundary, malformed-input and recovery tests pass.
- Preserve existing Projects 00–05 and the unrelated Manager/Agent configuration.
