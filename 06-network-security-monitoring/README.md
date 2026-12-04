# Project 06 — Network Security Monitoring and Intrusion Detection

**Status:** PLANNED — implementation and live validation have not started.  
**Reserved Wazuh Rule IDs:** `100070–100079`  
**Domain:** Network telemetry, intrusion detection and network threat hunting

## 1. Objective

Detect suspicious network behaviour by analysing protocol metadata and network security alerts. The project focuses on scanning, unusual connections, DNS anomalies, suspicious HTTP/TLS patterns and indicators associated with command-and-control or lateral movement.

## 2. Scope and detection scenarios

- Port/service reconnaissance patterns and repeated connection attempts.
- DNS anomalies, unusual query volume and suspicious domain indicators.
- Suspicious HTTP methods, URI patterns and unusual user-agent behaviour.
- TLS certificate, SNI and connection metadata anomalies.
- Suricata signature alerts correlated with Zeek connection and protocol metadata.
- Repeated or multi-stage activity grouped by a validated source/destination pair.

## 3. Telemetry and technology

Zeek, Suricata, DNS, HTTP, TLS, connection metadata and Wazuh Agent/Manager telemetry.

The exact source products, fields and collection method must be pinned in `architecture/architecture.md` before implementation. Do not assume a log source is available until a live sample has been captured and its schema reviewed.

## 4. Scope boundaries

Project 06 analyses network-side telemetry. It does not replace Project 01 SSH authentication detection, Project 02 application request-pattern detection, or Project 05 file-based malware analysis. Do not equate an IDS signature with proof of compromise.

## 5. Wazuh integration

- Domain-native configuration and sample data belong under `configs/`.
- Wazuh integration fragments belong under `wazuh/configs/`.
- Custom decoders belong under `wazuh/decoders/` only when the built-in decoders are insufficient.
- Custom rules belong under `wazuh/rules/` and must use only this project's reserved ID range `100070–100079`.
- Do not replace a complete Manager or Agent `ossec.conf` with a project fragment.

## 6. Automated response and recovery

Start with alerting and analyst enrichment. A temporary source block may be considered only for a high-confidence, allow-listed lab indicator with bounded expiry and tested unblocking. Never automatically block internal infrastructure, DNS resolvers, management systems or broad address ranges.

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
