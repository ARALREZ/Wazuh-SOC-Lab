# Project 08 — Container and Runtime Security

**Status:** PLANNED — implementation and live validation have not started.  
**Reserved Wazuh Rule IDs:** `100090–100099`  
**Domain:** Container runtime, workload behaviour and host/container boundaries

## 1. Objective

Monitor container runtime behaviour and identify risky container configuration, unexpected process execution, privilege misuse, namespace or mount anomalies, and suspicious access to host resources.

## 2. Scope and detection scenarios

- Privileged containers and dangerous Linux capabilities.
- Unexpected shells, package managers or administrative tools executed inside containers.
- Access to sensitive host paths, runtime sockets or mounted credentials.
- Unexpected container creation, execution, stop or restart activity.
- Suspicious changes to container runtime configuration and security options.
- Falco/runtime events correlated with host-side Wazuh telemetry.

## 3. Telemetry and technology

Docker or Podman events, container runtime logs, Falco, Linux audit telemetry and Wazuh.

The exact source products, fields and collection method must be pinned in `architecture/architecture.md` before implementation. Do not assume a log source is available until a live sample has been captured and its schema reviewed.

## 4. Scope boundaries

Project 08 covers runtime and workload behaviour. Image composition, dependency vulnerabilities and build provenance belong to Project 13; host-level privilege escalation belongs to Project 07. Kubernetes-specific control-plane detection is not assumed unless a Kubernetes environment is explicitly added and documented.

## 5. Wazuh integration

- Domain-native configuration and sample data belong under `configs/`.
- Wazuh integration fragments belong under `wazuh/configs/`.
- Custom decoders belong under `wazuh/decoders/` only when the built-in decoders are insufficient.
- Custom rules belong under `wazuh/rules/` and must use only this project's reserved ID range `100090–100099`.
- Do not replace a complete Manager or Agent `ossec.conf` with a project fragment.

## 6. Automated response and recovery

Begin with detection-only mode. Any automated container stop, pause or isolation must be limited to a named disposable lab workload, verified by runtime ID and namespace/project, and followed by a tested recreation/recovery procedure. Never act on an unvalidated container name or ID from an alert.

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
