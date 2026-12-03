# Project 13 — CI/CD and Software Supply-Chain Security

**Status:** PLANNED — implementation and validation have not started.
**Domain:** Build pipeline, dependencies and artifact provenance

## Objective

Detect vulnerable dependencies, exposed secrets, unsafe pipeline permissions, compromised build steps and untrusted release artifacts.

## Telemetry and technology

GitHub Actions, Trivy, SBOM (CycloneDX/SPDX), dependency scanning, secret scanning, artifact signing and provenance metadata.

## Detection scope

Detection requirements, event fields, custom decoder requirements and the project-specific Rule ID allocation must be documented here before implementation.

## Automated response and recovery

Automate pipeline gates and quarantine of untrusted artifacts. Do not delete repositories or revoke production credentials automatically; use approval-gated remediation with auditable rollback.

The response remains disabled until its trigger conditions, input validation, idempotency, audit trail, negative tests and recovery procedure pass review.

## Validation and evidence

Required: positive, negative, boundary and regression tests; live endpoint-to-Manager evidence; response dry-run; controlled live response; recovery verification; sanitised evidence register.

## Security boundaries

Never treat an alert field as trusted input. Use explicit allow-lists, least privilege and approval gates for disruptive actions. Do not claim completion from configuration presence or synthetic logtest output alone.
