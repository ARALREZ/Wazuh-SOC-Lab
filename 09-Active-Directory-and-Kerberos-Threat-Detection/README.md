# Project 09 — Active Directory and Kerberos Threat Detection

**Status:** PLANNED — implementation and validation have not started.
**Domain:** Domain identity and authentication

## Objective

Detect suspicious domain authentication, Kerberos ticket abuse indicators, privileged group changes, account lifecycle anomalies and domain policy changes.

## Telemetry and technology

Active Directory Domain Services, Windows Security Events, Kerberos event IDs, PowerShell auditing and Wazuh.

## Detection scope

Detection requirements, event fields, custom decoder requirements and the project-specific Rule ID allocation must be documented here before implementation.

## Automated response and recovery

Allow automatic containment only for dedicated lab accounts or tightly defined conditions. Privileged account disablement, password resets and domain-wide changes require analyst approval and tested recovery.

The response remains disabled until its trigger conditions, input validation, idempotency, audit trail, negative tests and recovery procedure pass review.

## Validation and evidence

Required: positive, negative, boundary and regression tests; live endpoint-to-Manager evidence; response dry-run; controlled live response; recovery verification; sanitised evidence register.

## Security boundaries

Never treat an alert field as trusted input. Use explicit allow-lists, least privilege and approval gates for disruptive actions. Do not claim completion from configuration presence or synthetic logtest output alone.
