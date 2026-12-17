# Project 00 — FIM Evidence Manifest

Date: 2026-12-17

Test ID: p00-fim-dashboard-20261217T083700Z

## Environment

Manager: my-server
Agent: 001 / my-agent
Agent IP: 192.168.122.208
Rule: 100030
Mode: Whodata

Monitored file:

/opt/wazuh-fim-lab/watch/p00-fim-dashboard-20261217T083700Z.txt

## Results

| Operation | UTC | Manager event | Result |
|---|---|---|---|
| CREATE | 08:37:03 | added | PASS |
| MODIFY | 08:37:08 | modified | PASS |
| DELETE | 08:43:29 | deleted | PASS |

Manager JSONL contains all three events.
Agent deletion verification confirms the file no longer exists.

## Whodata evidence

All three Manager events identify Agent 001.
The audit records identify user aralrez.
The modification event records a SHA256 transition.
The deletion event retains the final SHA256.

## Dashboard evidence limitation

Dashboard screenshots were intentionally excluded.

Manager-side alert generation is confirmed by retained JSONL records.

Authenticated Dashboard UI and Wazuh API plugin integration
are not claimed as verified.

HTTP 302 confirms endpoint reachability only.

## Integrity

SHA256SUMS covers all evidence files in this directory,
including this manifest.

Verification:

sha256sum -c SHA256SUMS
