# Project 00 — Dashboard Verification

**Date:** 2026-12-04
**Test ID:** `p00-fim-live-20261204T091554Z`

The operator confirmed visibility of all three FIM events in Wazuh Dashboard.

| Operation | Event |
|---|---|
| CREATE | `added` |
| MODIFY | `modified` |
| DELETE | `deleted` |

Agent: `001` — `my-agent`
Rule ID: `100030`
Mode: `whodata`

The events originated from real file operations on the Agent.
They were received by the Manager and confirmed visible in Dashboard.

**Screenshot:** Not included in this archive. Dashboard visibility is
documented based on the operator's confirmation.
