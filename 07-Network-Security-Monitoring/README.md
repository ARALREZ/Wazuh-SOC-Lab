# Project 07 — Network Security Monitoring

**Status:** PLANNED — implementation and validation have not started.
**Domain:** Network metadata and protocol analysis

## Objective

Detect suspicious network behaviour through protocol metadata, DNS patterns, unusual connections and TLS characteristics without duplicating endpoint FIM or HTTP attack-pattern projects.

## Telemetry and technology

Zeek, conn.log, dns.log, http.log, ssl.log, JSON telemetry and Wazuh.

## Detection scope

Detection requirements, event fields, custom decoder requirements and the project-specific Rule ID allocation must be documented here before implementation.

## Automated response and recovery

Automate only bounded actions such as a temporary block for a validated source indicator. Preserve allow-lists, avoid broad firewall changes and verify automatic expiry or manual rollback.

The response remains disabled until its trigger conditions, input validation, idempotency, audit trail, negative tests and recovery procedure pass review.

## Validation and evidence

Required: positive, negative, boundary and regression tests; live endpoint-to-Manager evidence; response dry-run; controlled live response; recovery verification; sanitised evidence register.

## Security boundaries

Never treat an alert field as trusted input. Use explicit allow-lists, least privilege and approval gates for disruptive actions. Do not claim completion from configuration presence or synthetic logtest output alone.
