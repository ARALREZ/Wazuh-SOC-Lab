# Project 09 — Identity and Access Management Security

**Status:** PLANNED — implementation and live validation have not started.  
**Reserved Wazuh Rule IDs:** `100100–100109`  
**Domain:** Centralised identity, authentication, authorisation and session security

## 1. Objective

Detect suspicious identity lifecycle and access-control activity in a central identity provider. The project uses a lab IdP such as Keycloak to study authentication anomalies, role changes, token/session abuse indicators and administrative actions.

## 2. Scope and detection scenarios

- Repeated authentication failures, credential-stuffing indicators and unusual login patterns.
- MFA enrolment, reset or bypass-related administrative events.
- Unexpected assignment of privileged roles or changes to client/service-account permissions.
- Unusual token issuance, refresh, revocation or client-credential activity where audit fields permit detection.
- Creation, disablement or privilege changes to users and service accounts.
- Correlation of identity-provider events with reverse-proxy or protected-application logs.

## 3. Telemetry and technology

Keycloak audit/events, OAuth 2.0 and OpenID Connect flow metadata, MFA events, reverse-proxy logs and Wazuh.

The exact source products, fields and collection method must be pinned in `architecture/architecture.md` before implementation. Do not assume a log source is available until a live sample has been captured and its schema reviewed.

## 4. Scope boundaries

Project 09 is provider-neutral in concept but initially uses a Linux-hosted lab identity provider such as Keycloak. It does not depend on Windows, Active Directory or Kerberos. Project 01 covers host SSH authentication; Project 09 covers central identity and application access policy.

## 5. Wazuh integration

- Domain-native configuration and sample data belong under `configs/`.
- Wazuh integration fragments belong under `wazuh/configs/`.
- Custom decoders belong under `wazuh/decoders/` only when the built-in decoders are insufficient.
- Custom rules belong under `wazuh/rules/` and must use only this project's reserved ID range `100100–100109`.
- Do not replace a complete Manager or Agent `ossec.conf` with a project fragment.

## 6. Automated response and recovery

Use detection and analyst approval by default. Automated action may invalidate a dedicated test session or disable a disposable lab account only after validating the immutable account/client ID. Privileged-account disablement, signing-key rotation and global session revocation require explicit approval and recovery planning.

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
