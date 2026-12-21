# Wazuh SOC & XDR Engineering Lab

A practical, multi-domain security operations lab built around Wazuh. The repository documents infrastructure deployment, detection engineering, threat hunting, endpoint monitoring, cloud security, incident response, and controlled automated containment.

The lab is designed to demonstrate verified engineering work rather than a collection of untested rules. A project is not marked `COMPLETE` merely because its configuration or scripts exist.

## Project status

Status snapshot: 2026-12-21. Project 03 documentation now reflects its 2026-12-20 canary-scoped Active Response live run; extended boundary, fault-injection and cross-project evidence gaps remain explicitly open. Other project entries retain their previously documented status. Status labels describe the repository evidence currently available; they are not a claim that every test can be reproduced on a fresh machine without following the runbooks.

| ID | Project | Domain | Current status |
|---:|---|---|---|
| 00 | [Wazuh Installation and Agent Deployment](00-wazuh-installation-and-agent-deployment/README.md) | SOC infrastructure, manager/agent deployment, version control and baseline telemetry | Baseline validated; historical FIM evidence is explicitly qualified |
| 01 | [SSH Brute Force Detection](01-ssh-brute-force/README.md) | SSH authentication, brute force, password spraying and IP response | **DONE** — accepted validation scope; regression and documentation closeout recorded in Project 01 |
| 02 | [Web Attack Detection](02-web-attack-detection/README.md) | HTTP attack-pattern detection, correlation and endpoint firewall response | Lab validation recorded; final evidence/documentation reconciliation remains |
| 03 | [FIM and System Tampering](03-fim-system-tampering/README.md) | File integrity, Who-data, persistence detection and controlled quarantine | Core FIM/manual quarantine validated; canary-only rule `100038` Active Response live path validated 2026-12-20; extended acceptance gaps remain |
| 04 | [Linux Credential Access](04-Linux-Credential-Access/README.md) | Auditd, `/etc/shadow` access detection and constrained account response | Live lab validation and 8/8 regression recorded |
| 05 | [Malware Detection and Threat Intelligence](05-malware-detection-threat-intelligence/README.md) | FIM intake, YARA, VirusTotal, structured telemetry and threat correlation | IN PROGRESS; live components and local regressions recorded; correlation acceptance and quarantine response remain |
| 06 | [Network Security Monitoring and Intrusion Detection](06-network-security-monitoring/README.md) | Zeek, Suricata, DNS/HTTP/TLS telemetry and network threat hunting | IN PROGRESS; rules 100062–100064 have synthetic and live validation; protocol coverage, correlation and response acceptance remain |
| 07 | [Linux Privilege Escalation Detection](07-linux-privilege-escalation-detection/README.md) | sudo, Auditd, SUID/SGID, capabilities and Linux privilege-boundary monitoring | PLANNED |
| 08 | [Container and Runtime Security](08-container-and-runtime-security/README.md) | Docker/Podman runtime telemetry, Falco and container behaviour | PLANNED |
| 09 | [Identity and Access Management Security](09-identity-and-access-management-security/README.md) | Keycloak, OAuth 2.0/OIDC, MFA, roles, tokens and central identity events | PLANNED |
| 10 | [Cloud Security Monitoring and Audit](10-cloud-security-monitoring-and-audit/README.md) | CloudTrail, IAM, S3, cloud control-plane activity and audit | PLANNED |
| 11 | [Vulnerability Management and Patch Compliance](11-vulnerability-management-and-patch-compliance/README.md) | CVE exposure, endpoint inventory, prioritisation and remediation verification | PLANNED |
| 12 | [API Security and Detection](12-api-security-and-detection/README.md) | API authentication, authorisation, JWT, BOLA/IDOR and abuse detection | PLANNED |
| 13 | [CI/CD and Software Supply-Chain Security](13-ci-cd-and-software-supply-chain-security/README.md) | Pipeline integrity, dependencies, SBOM, artifact signing and provenance | PLANNED |


Active scenario scope: Projects 01–06, supported by the shared Project 00 infrastructure baseline. Projects 07–13 are deferred and are not part of the current six-scenario delivery or its completion criteria.

## Lab architecture

The currently documented core lab contains:

| System | Role | Address recorded in the lab |
|---|---|---|
| `my-server` | Wazuh Manager, Indexer and Dashboard | `192.168.122.178` |
| `my-agent` | Ubuntu monitored endpoint, Wazuh Agent 001 | `192.168.122.208` |
| `kali` | Authorised attack and validation workstation | `192.168.122.112` |
| Fedora workstation | Repository and administration host | `172.16.62.231` (observed) |
| VM gateway / selected trusted source | Source address observed by VMs in selected tests | `192.168.122.1` |

The recorded Wazuh baseline is `4.14.10-1` on Manager, Indexer, Dashboard and Agent. Filebeat uses its own version scheme (`7.10.2-2` in the recorded baseline). See Project 00 for the authoritative platform status and caveats.

## Cross-project automation and response model

There is intentionally **no standalone SOAR project**. Automation is an engineering requirement inside each applicable project because the response must understand the telemetry, detection confidence, asset role and failure modes of that domain.

Each project must document its own response policy, even when the safe result is `alert only` or `analyst approval required`.

| Response tier | Behaviour | Typical use |
|---|---|---|
| Tier 0 — Detect | Generate and enrich an alert; no state change | Low-confidence indicators, unfamiliar events or incomplete context |
| Tier 1 — Guarded automation | Perform a narrowly scoped, reversible action with validation and audit | Temporary IP block, test-account lock or isolated test-file quarantine |
| Tier 2 — Approval-gated containment | Prepare a proposed action and require analyst approval | Host isolation, production account disablement, pod/network isolation, cloud IAM changes |
| Tier 3 — Recovery | Restore the prior state using a verified rollback procedure | Unblock, unlock, restore file, re-enable workload or revert a cloud change |

Automation acceptance requirements:

1. Explicit trigger rule IDs and documented confidence conditions.
2. Strict input validation; never trust a path, IP, username, container ID or cloud resource identifier merely because it appears in an alert.
3. Least privilege and an allow-list of permitted targets.
4. Idempotency and duplicate/replay handling.
5. A documented `add`/`delete` contract when the action is stateful; otherwise an explicit stateless design and recovery procedure.
6. Structured audit output with timestamps, action, target, result and correlation/test ID.
7. A rollback or recovery procedure, including failure handling.
8. Positive, negative, boundary, regression and live validation. Synthetic `wazuh-logtest` evidence must not be presented as proof of live response.
9. Dry-run or canary testing before enabling a production-impacting response.
10. A documented reason when automated response is intentionally disabled.

High-impact actions such as host isolation, destructive file operations, domain account disablement and cloud IAM mutation must be approval-gated until their safety and recovery paths have been independently validated.

## Rule ID registry

Custom rule IDs are reserved by project. Do not copy a rule ID from an old scenario into a new project. Before adding a rule, check the project XML and this registry.

| Project | Reserved range | Existing / planned use |
|---|---:|---|
| 01 — SSH | `100001–100019` | Existing rules `100001–100005`, `100010`; internal `no_log` correlation anchor `100011` |
| 02 — Web | `100020–100029` | Existing rules `100020–100029` |
| 03 — FIM | `100030–100039` | Existing rules `100030–100038`; `100038` is restricted to a canary-only Active Response on Agent 001; `100039` remains unused |
| 04 — Linux Credential Access | `100040–100049` | Existing rules `100040–100042` |
| 05 — Malware | `100050–100061` | Existing rules `100050–100059`; P05 response rule `100061` remains in the P05 namespace |
| 06 — Network Security Monitoring and Intrusion Detection | `100062–100069` | Installed and tested: `100062–100064`; `100065–100068` reserved for alert-only detections; `100069` is a future high-confidence response candidate only |
| 07 — Linux Privilege Escalation Detection | `100080–100089` | Reserved |
| 08 — Container and Runtime Security | `100090–100099` | Reserved |
| 09 — Identity and Access Management Security | `100100–100109` | Reserved |
| 10 — Cloud Security Monitoring and Audit | `100110–100119` | Reserved |
| 11 — Vulnerability Management and Patch Compliance | `100120–100129` | Reserved |
| 12 — API Security and Detection | `100130–100139` | Reserved |
| 13 — CI/CD and Software Supply-Chain Security | `100140–100149` | Reserved |

The registry is a reservation, not permission to create every listed rule. Use only IDs required by a tested detection design.

## Repository layout convention

Project 00 is the infrastructure baseline and intentionally uses an infrastructure-specific structure:

```text
00-wazuh-installation-and-agent-deployment/
├── README.md
├── STATUS.md
├── config/
├── docs/
├── improvement-plan/
├── scripts/
├── tests/
├── evidence/
└── reports/
```

Scenario Projects 01–13 follow a shared evidence-oriented structure. Only create optional directories when the implementation needs them; domain-specific additions such as `sample-logs/`, `yara-rules/` or `archive/` are valid when documented.

```text
PROJECT/
├── README.md
├── architecture/
├── configs/                  # domain-native tool/service configuration
├── wazuh/
│   ├── configs/              # Wazuh Agent/Manager fragments
│   ├── decoders/             # only when custom parsing is required
│   └── rules/
├── scripts/
│   └── response/             # optional, reviewed response tools
├── tests/
│   ├── positive/
│   ├── negative/
│   ├── boundary/
│   └── regression/
├── evidence/
└── reports/
```

`configs/` and `wazuh/configs/` have different responsibilities and must not be conflated. Empty directories may use `.gitkeep`; an empty directory or template is not evidence of an implemented capability.

## Definition of done

A project may be labelled `COMPLETE` only when:

- its scope, architecture, dependencies and security boundaries are documented;
- configurations pass the relevant Wazuh syntax/configuration checks;
- detections have positive, negative and boundary tests;
- regression tests have a retained, reproducible result;
- live telemetry has been observed at the intended endpoint and Manager;
- automated response has a safe trigger, input validation, audit trail and tested recovery, or is explicitly documented as approval-gated / not enabled;
- evidence is sanitised, named, registered and tied to a test run;
- README, STATUS and test report agree;
- secrets and private credentials are excluded;
- the staged Git diff has been reviewed before commit.

## Repository safety rules

- Run attack simulations only in the isolated lab or against systems for which testing is authorised.
- Never commit API keys, service-account keys, passwords, private keys, agent keys, certificates or unredacted credential material.
- Do not replace a complete `ossec.conf` with a project fragment. Merge only the required blocks and preserve unrelated configuration.
- Do not enable a custom Active Response before testing malformed input, wrong rule IDs, wrong agents, out-of-scope targets, duplicate events and recovery.
- Do not use global firewall flushes or broad Docker cleanup as a containment shortcut.
- Preserve the existing Tracecat/Temporal/PostgreSQL/Redis/MinIO/Caddy stack on `my-server` during Wazuh maintenance.
- Do not use destructive Git commands (`reset --hard`, broad `clean`, indiscriminate stash) to resolve project changes.

## Recommended implementation order

1. Finish Project 05 correlation acceptance and controlled manual quarantine; keep Active Response disabled until safety gates pass.
2. Close the remaining Project 03 boundary, fault-injection and cross-project evidence gaps; keep the `100038` response canary-only.
3. Reconcile the remaining Project 02 regression/evidence documentation; Project 01 is closed within its accepted validation scope.
4. Build Project 06 Network Security Monitoring, then Project 07 Linux Privilege Escalation Detection.
5. Continue with Project 08 Container and Runtime Security and Project 09 Identity and Access Management Security.
6. Build Project 10 Cloud Security Monitoring, Project 11 Vulnerability Management and Project 12 API Security.
7. Finish with Project 13 CI/CD and Software Supply-Chain Security.
