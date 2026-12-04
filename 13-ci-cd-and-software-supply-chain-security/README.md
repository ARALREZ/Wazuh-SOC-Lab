# Project 13 — CI/CD and Software Supply-Chain Security

**Status:** PLANNED — implementation and live validation have not started.  
**Reserved Wazuh Rule IDs:** `100140–100149`  
**Domain:** Build pipeline integrity, dependency risk and artifact provenance

## 1. Objective

Secure the software build and release lifecycle by detecting unsafe pipeline permissions, exposed secrets, vulnerable dependencies, untrusted build steps and artifacts whose integrity or provenance cannot be verified.

## 2. Scope and detection scenarios

- Overly broad GitHub Actions token permissions and unsafe workflow triggers.
- Secret exposure in repository content, workflow output or build logs (using synthetic canary secrets only).
- Vulnerable or unpinned dependencies and compromised/untrusted third-party actions.
- Container image findings and SBOM generation/validation.
- Artifact digest mismatch, missing signature or invalid provenance attestation.
- Policy-gate failures and auditable promotion/rollback of release artifacts.

## 3. Telemetry and technology

GitHub Actions, Trivy, dependency/SCA scanners, secret scanning, SBOM (CycloneDX/SPDX), artifact signing and provenance attestations.

The exact source products, fields and collection method must be pinned in `architecture/architecture.md` before implementation. Do not assume a log source is available until a live sample has been captured and its schema reviewed.

## 4. Scope boundaries

Project 13 evaluates the software delivery pipeline and build artifacts. Project 11 covers vulnerability posture of deployed endpoint software. Do not store real credentials in fixtures; use fake canary values and dedicated test repositories/workflows.

## 5. Wazuh integration

- Domain-native configuration and sample data belong under `configs/`.
- Wazuh integration fragments belong under `wazuh/configs/`.
- Custom decoders belong under `wazuh/decoders/` only when the built-in decoders are insufficient.
- Custom rules belong under `wazuh/rules/` and must use only this project's reserved ID range `100140–100149`.
- Do not replace a complete Manager or Agent `ossec.conf` with a project fragment.

## 6. Automated response and recovery

A pipeline may fail a build or quarantine a specific untrusted artifact when the rule is deterministic and reversible. Repository deletion, production secret revocation and release rollback require approval. Record workflow run ID, commit SHA, artifact digest and provenance evidence.

No Active Response or external automation is enabled in the planned project. Define a response contract, dry-run, allow-list, audit trail and recovery procedure before any live action.

## 7. Validation requirements

1. Validate source configuration and Wazuh syntax.
2. Add positive, negative and boundary fixtures for each detection.
3. Run regression tests and retain the complete command output and exit code.
4. Verify live telemetry at the source and Wazuh Manager; distinguish this from synthetic `wazuh-logtest` evidence.
5. Test response in dry-run first; run a controlled lab response only after safety review.
6. Verify rollback/recovery and reconcile README, STATUS, report and evidence register.

## 8. Repository contents

- `architecture/` — architecture, event flow and response policy.
- `configs/` — source-tool or domain-native configuration.
- `wazuh/` — Wazuh configuration fragments, decoders and rules.
- `scripts/` — collectors, parsers, test drivers and optional response tools.
- `tests/` — positive, negative, boundary and regression cases.
- `evidence/` — sanitised evidence and its register.
- `reports/` — test results and investigation reports.

## 9. Current status

This project is **PLANNED**. No detections, test passes, live events or automated responses are claimed. Update `STATUS.md` only after retaining evidence from the corresponding activity.

## 10. Related projects

- [Project 00 — Wazuh Installation and Agent Deployment](../00-wazuh-installation-and-agent-deployment/README.md)
- [Repository overview](../README.md)
