# Project 07 — Linux Privilege Escalation Detection

**Status:** PLANNED — implementation and live validation have not started.  
**Reserved Wazuh Rule IDs:** `100080–100089`  
**Domain:** Linux privilege boundaries, privileged execution and local escalation indicators

## 1. Objective

Detect suspicious attempts to cross Linux privilege boundaries, including unexpected privileged execution, abuse of sudo, changes to SUID/SGID state, capability changes and modifications to sensitive privilege-control files.

## 2. Scope and detection scenarios

- Repeated sudo authentication failures and unusual privileged command execution.
- Unexpected changes to SUID/SGID bits or file ownership on monitored paths.
- Changes to Linux file capabilities using privileged administration tools.
- Unexpected membership changes in privileged groups or edits to sudoers policy.
- Suspicious execution context transitions, including unexpected UID/EUID changes where telemetry supports them.
- Correlation of multiple privilege-related events for the same account/process within a bounded interval.

## 3. Telemetry and technology

Auditd, journald, sudo logs, process/account metadata, file permissions, SUID/SGID and Linux capabilities.

The exact source products, fields and collection method must be pinned in `architecture/architecture.md` before implementation. Do not assume a log source is available until a live sample has been captured and its schema reviewed.

## 4. Scope boundaries

Project 07 focuses on privilege-boundary transitions and local privilege-escalation indicators. Project 04 remains responsible for credential-access detection around /etc/shadow. File-integrity baselines belong to Project 03; Project 07 consumes only the telemetry needed for privilege analysis.

## 5. Wazuh integration

- Domain-native configuration and sample data belong under `configs/`.
- Wazuh integration fragments belong under `wazuh/configs/`.
- Custom decoders belong under `wazuh/decoders/` only when the built-in decoders are insufficient.
- Custom rules belong under `wazuh/rules/` and must use only this project's reserved ID range `100080–100089`.
- Do not replace a complete Manager or Agent `ossec.conf` with a project fragment.

## 6. Automated response and recovery

Default to alerting and evidence preservation. Automated account or process actions must be limited to disposable lab identities/processes, validated against immutable allow-lists and supported by a recovery path. Do not kill arbitrary PIDs or modify production sudoers, ownership or capabilities automatically.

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
