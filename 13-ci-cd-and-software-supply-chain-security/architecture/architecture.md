# Project 13 — Architecture

## Purpose

Secure the software build and release lifecycle by detecting unsafe pipeline permissions, exposed secrets, vulnerable dependencies, untrusted build steps and artifacts whose integrity or provenance cannot be verified.

## Telemetry sources

GitHub Actions, Trivy, dependency/SCA scanners, secret scanning, SBOM (CycloneDX/SPDX), artifact signing and provenance attestations.

The initial implementation must define the event source, transport, parser/decoder, required fields, timestamp semantics, source identity and failure behaviour. Retain representative sanitised raw events before writing custom rules.

## Logical components

```text
Domain / lab activity
        |
        v
Native telemetry source / sensor
        |  structured events
        v
Collector or Wazuh Agent
        |  authenticated event forwarding
        v
Wazuh Manager
        |
        +--> built-in decoders and rules
        +--> project decoder/rules (100140–100149)
        +--> alerts and Dashboard
        |
        v
Analyst triage and evidence collection
        |
        +--> optional, separately validated response
```

## Detection scope

- Overly broad GitHub Actions token permissions and unsafe workflow triggers.
- Secret exposure in repository content, workflow output or build logs (using synthetic canary secrets only).
- Vulnerable or unpinned dependencies and compromised/untrusted third-party actions.
- Container image findings and SBOM generation/validation.
- Artifact digest mismatch, missing signature or invalid provenance attestation.
- Policy-gate failures and auditable promotion/rollback of release artifacts.

## Scope boundaries

Project 13 evaluates the software delivery pipeline and build artifacts. Project 11 covers vulnerability posture of deployed endpoint software. Do not store real credentials in fixtures; use fake canary values and dedicated test repositories/workflows.

## Data quality and security

- Validate timestamps, source identity and required event fields.
- Treat every alert field as untrusted input for response actions.
- Normalise identifiers consistently and document any lossy transformation.
- Bound event size, correlation windows and retained test data.
- Keep secrets, tokens, private keys and unredacted personal data out of Git.
- Preserve the Project 00 platform baseline and unrelated project configuration.

## Dependencies

Pin tool versions and document operating-system support before deployment. Separate required components from optional enrichment sources. A sensor or integration being installed is not proof that events reach the Manager.
