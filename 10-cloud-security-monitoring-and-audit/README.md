# Project 10 — Cloud Security Monitoring and Audit

**Status:** PLANNED — implementation and live validation have not started.  
**Reserved Wazuh Rule IDs:** `100110–100119`  
**Domain:** Cloud control-plane activity, cloud identities and resource configuration

## 1. Objective

Monitor cloud control-plane activity and identify suspicious API calls, identity and access-policy changes, exposed storage, security-group modifications and unusual administrative operations.

## 2. Scope and detection scenarios

- CloudTrail logging disabled, modified or made inaccessible.
- IAM policy, trust relationship, role or access-key lifecycle changes.
- S3 bucket public-access or encryption-policy changes.
- Security-group rules opened to broad or unexpected network ranges.
- Unusual regions, principals, API operations or failed authorisation patterns.
- Correlation of related cloud events using principal, account, resource and event identifiers.

## 3. Telemetry and technology

AWS CloudTrail, IAM, S3, security groups, CloudWatch/EventBridge and Wazuh integration.

The exact source products, fields and collection method must be pinned in `architecture/architecture.md` before implementation. Do not assume a log source is available until a live sample has been captured and its schema reviewed.

## 4. Scope boundaries

Project 10 focuses on cloud control-plane audit and configuration activity. Project 11 focuses on vulnerability and patch posture of assets. Use a dedicated low-privilege lab account; do not connect production cloud credentials to this lab.

## 5. Wazuh integration

- Domain-native configuration and sample data belong under `configs/`.
- Wazuh integration fragments belong under `wazuh/configs/`.
- Custom decoders belong under `wazuh/decoders/` only when the built-in decoders are insufficient.
- Custom rules belong under `wazuh/rules/` and must use only this project's reserved ID range `100110–100119`.
- Do not replace a complete Manager or Agent `ossec.conf` with a project fragment.

## 6. Automated response and recovery

Cloud response remains approval-gated by default. Automatic changes must use least-privilege roles, account/region/resource allow-lists, idempotency and CloudTrail-correlated audit records. IAM key revocation, public-resource changes and network isolation require an explicit recovery plan and operator approval.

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
