# Project 06 — Windows Endpoint Detection and Response

**Status:** PLANNED — implementation and validation have not started.
**Domain:** Windows endpoint detection and response

## Objective

Detect suspicious Windows process execution, script activity, persistence changes and endpoint security tampering using native Windows telemetry.

## Telemetry and technology

Sysmon, Windows Security Event Log, PowerShell Operational logs, Wazuh Windows Agent and selected Windows Event IDs.

## Detection scope

Detection requirements, event fields, custom decoder requirements and the project-specific Rule ID allocation must be documented here before implementation.

## Automated response and recovery

Use a narrowly scoped, reversible response such as terminating a verified test process or disabling a lab-only test account. Host isolation requires analyst approval and a recovery path.

The response remains disabled until its trigger conditions, input validation, idempotency, audit trail, negative tests and recovery procedure pass review.

## Validation and evidence

Required: positive, negative, boundary and regression tests; live endpoint-to-Manager evidence; response dry-run; controlled live response; recovery verification; sanitised evidence register.

## Security boundaries

Never treat an alert field as trusted input. Use explicit allow-lists, least privilege and approval gates for disruptive actions. Do not claim completion from configuration presence or synthetic logtest output alone.
