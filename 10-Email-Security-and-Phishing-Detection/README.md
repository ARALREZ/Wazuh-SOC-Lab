# Project 10 — Email Security and Phishing Detection

**Status:** PLANNED — implementation and validation have not started.
**Domain:** Mail gateway and phishing investigation

## Objective

Correlate mail authentication failures, suspicious sender infrastructure, phishing indicators, message delivery metadata and user-reported email events.

## Telemetry and technology

Mail gateway logs, Postfix or equivalent MTA, SPF, DKIM, DMARC, message headers, URL analysis metadata and Wazuh.

## Detection scope

Detection requirements, event fields, custom decoder requirements and the project-specific Rule ID allocation must be documented here before implementation.

## Automated response and recovery

Automate quarantine of a specific message or sender only after strong validation and deduplication. Never delete mailboxes or block broad domains based on a single weak indicator.

The response remains disabled until its trigger conditions, input validation, idempotency, audit trail, negative tests and recovery procedure pass review.

## Validation and evidence

Required: positive, negative, boundary and regression tests; live endpoint-to-Manager evidence; response dry-run; controlled live response; recovery verification; sanitised evidence register.

## Security boundaries

Never treat an alert field as trusted input. Use explicit allow-lists, least privilege and approval gates for disruptive actions. Do not claim completion from configuration presence or synthetic logtest output alone.
