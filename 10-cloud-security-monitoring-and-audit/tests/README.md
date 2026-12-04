# Project 10 — Test Strategy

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

- [ ] A normal API operation must be ingested with its principal and event ID.
- [ ] A test IAM policy or role change must generate the intended alert.
- [ ] A controlled S3 public-access setting change must be detected and reverted.
- [ ] A test security-group exposure change must be detected and safely reverted.
- [ ] Events from another account/region must not be mixed into the lab correlation.
- [ ] Response code must reject unknown account, region, resource and principal identifiers.

## Safety

- Test only in the isolated lab or against explicitly authorised systems.
- Use dedicated test identities, endpoints and resources.
- Do not use real credentials, production data or destructive payloads.
- A synthetic rule match is not live telemetry proof.
- Do not enable response until negative, boundary, malformed-input and recovery tests pass.
- Preserve existing Projects 00–05 and the unrelated Manager/Agent configuration.
