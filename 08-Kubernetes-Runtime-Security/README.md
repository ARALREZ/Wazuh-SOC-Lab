# Project 08 — Kubernetes Runtime Security

**Status:** PLANNED — implementation and validation have not started.
**Domain:** Kubernetes control plane and workload runtime

## Objective

Monitor Kubernetes audit activity and container runtime behaviour, including privileged workloads, unexpected exec sessions, dangerous capabilities and suspicious service-account use.

## Telemetry and technology

Kubernetes Audit Logs, Falco, container runtime events, Kubernetes API audit policy and Wazuh.

## Detection scope

Detection requirements, event fields, custom decoder requirements and the project-specific Rule ID allocation must be documented here before implementation.

## Automated response and recovery

Start with alerting and evidence collection. Automated pod isolation or workload termination must be namespace-scoped, allow-listed, idempotent and recoverable; production actions require approval.

The response remains disabled until its trigger conditions, input validation, idempotency, audit trail, negative tests and recovery procedure pass review.

## Validation and evidence

Required: positive, negative, boundary and regression tests; live endpoint-to-Manager evidence; response dry-run; controlled live response; recovery verification; sanitised evidence register.

## Security boundaries

Never treat an alert field as trusted input. Use explicit allow-lists, least privilege and approval gates for disruptive actions. Do not claim completion from configuration presence or synthetic logtest output alone.
