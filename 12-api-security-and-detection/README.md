# Project 12 — API Security and Detection

**Status:** PLANNED — implementation and live validation have not started.  
**Reserved Wazuh Rule IDs:** `100130–100139`  
**Domain:** REST API authentication, authorisation, business logic and abuse detection

## 1. Objective

Detect abuse of API authentication and authorisation boundaries, object-level access controls, function-level permissions, input validation and resource-consumption limits using API-aware telemetry.

## 2. Scope and detection scenarios

- Broken Object Level Authorization (BOLA/IDOR) indicators using controlled test object identities.
- Broken Function Level Authorization and privilege boundary violations.
- JWT validation failures, expired tokens, incorrect issuer/audience and suspicious token reuse indicators.
- Mass assignment and unexpected writable-field patterns.
- Unrestricted resource-consumption indicators such as repeated expensive requests or pagination abuse.
- Sensitive API endpoint discovery, excessive errors and anomalous request sequences.

## 3. Telemetry and technology

API gateway/reverse-proxy logs, application audit events, JWT/OIDC metadata, rate-limit telemetry and Wazuh.

The exact source products, fields and collection method must be pinned in `architecture/architecture.md` before implementation. Do not assume a log source is available until a live sample has been captured and its schema reviewed.

## 4. Scope boundaries

Project 12 focuses on API-specific semantics, identity and object/function authorisation. Project 02 covers general web request attack patterns such as SQLi, XSS and path traversal. A suspicious request is not proof that data was accessed or an operation succeeded.

## 5. Wazuh integration

- Domain-native configuration and sample data belong under `configs/`.
- Wazuh integration fragments belong under `wazuh/configs/`.
- Custom decoders belong under `wazuh/decoders/` only when the built-in decoders are insufficient.
- Custom rules belong under `wazuh/rules/` and must use only this project's reserved ID range `100130–100139`.
- Do not replace a complete Manager or Agent `ossec.conf` with a project fragment.

## 6. Automated response and recovery

Begin with alerting, rate-limit telemetry and analyst review. Temporary throttling may be tested on a dedicated API lab route/client. Do not automatically delete data, revoke global credentials or block shared NAT addresses based on a single request pattern.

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
