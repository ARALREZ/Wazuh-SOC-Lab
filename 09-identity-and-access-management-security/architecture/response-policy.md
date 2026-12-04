# Project 09 — Response Policy

## 1. Current policy

Status: **PLANNED — response disabled**. No response command, Wazuh Active Response block or external automation is authorised by this template.

## 2. Domain-specific response boundary

Use detection and analyst approval by default. Automated action may invalidate a dedicated test session or disable a disposable lab account only after validating the immutable account/client ID. Privileged-account disablement, signing-key rotation and global session revocation require explicit approval and recovery planning.

## 3. Response tiers

| Tier | Behaviour | Acceptance requirement |
|---|---|---|
| 0 — Detect | Alert, enrich and preserve evidence; no state change | Required default during initial implementation |
| 1 — Guarded lab automation | Narrow, reversible action against an allow-listed test object | Strict validation, idempotency, audit and tested rollback |
| 2 — Approval-gated containment | Prepare a proposed disruptive action for an analyst | Explicit approval, least privilege and recovery plan |
| 3 — Recovery | Restore the previous known-good state | Independent recovery test and evidence |

## 4. Mandatory safeguards

- Validate the triggering rule ID and complete input schema.
- Use immutable allow-lists for accounts, hosts, addresses, workloads, resources or artifacts.
- Reject malformed, stale, duplicated, replayed and out-of-scope events.
- Apply least privilege; do not execute arbitrary shell content from alert fields.
- Make stateful actions idempotent and define add/delete or equivalent recovery semantics.
- Write structured audit records with timestamp, test/case ID, target, action and result.
- Test positive, negative, boundary, failure and recovery paths.
- Keep production-impacting actions approval-gated.

## 5. Prohibited until separately accepted

No broad firewall changes, arbitrary account changes, destructive file actions, production workload termination, cloud IAM mutation or production release operations may be enabled from this template.
