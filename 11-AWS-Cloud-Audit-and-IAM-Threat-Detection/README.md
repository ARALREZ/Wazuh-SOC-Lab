# Project 11 — AWS Cloud Audit and IAM Threat Detection

**Status:** PLANNED — implementation and validation have not started.
**Domain:** Cloud control-plane and identity security

## Objective

Detect suspicious AWS API activity, IAM trust and policy changes, access-key lifecycle events, S3 exposure changes and security-group modifications.

## Telemetry and technology

AWS CloudTrail, IAM, S3, EventBridge, CloudWatch and Wazuh integration.

## Detection scope

Detection requirements, event fields, custom decoder requirements and the project-specific Rule ID allocation must be documented here before implementation.

## Automated response and recovery

Use least-privilege automation. High-impact IAM changes, key revocation and resource isolation should be approval-gated; automatic changes must be reversible and logged with the CloudTrail event ID.

The response remains disabled until its trigger conditions, input validation, idempotency, audit trail, negative tests and recovery procedure pass review.

## Validation and evidence

Required: positive, negative, boundary and regression tests; live endpoint-to-Manager evidence; response dry-run; controlled live response; recovery verification; sanitised evidence register.

## Security boundaries

Never treat an alert field as trusted input. Use explicit allow-lists, least privilege and approval gates for disruptive actions. Do not claim completion from configuration presence or synthetic logtest output alone.
