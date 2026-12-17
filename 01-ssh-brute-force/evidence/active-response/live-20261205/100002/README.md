# Active Response 100002 — live test

Date: 2026-12-05
Source: Kali 192.168.122.112
Agent: my-agent 192.168.122.208
Account: wazuhlab-brute
Alert ID: 1796510098.371969

Confirmed:
- Alert 100002 level 10.
- Fresh Active Response add.
- iptables INPUT/FORWARD DROP.
- nftables DROP.
- New SSH connection from Kali timed out.

Pending:
- Automatic delete after 600 seconds.
- Removal of firewall rules.
- SSH recovery.

Do not mark this cycle COMPLETE until all pending steps are evidenced.

## Follow-up verification — 2026-12-06

The pending items above describe the state recorded for the
specific test cycle at the time this file was originally created
on 5 December 2026.

A subsequent live validation confirmed the complete response
and recovery path for rule `100002`:

- Active Response `add`.
- Actual firewall DROP.
- New SSH connection blocked from Kali.
- Automatic `delete` after the configured 600-second timeout.
- Firewall rule removal.
- TCP/22 availability restored.
- Successful SSH authentication from Kali after recovery.

The final operational result is recorded in
`reports/test-results.md`.

The original 5 December observations are retained as historical
evidence and are not rewritten as though they were captured
during the later recovery test.


## Evidence linkage — repository review 2026-12-17

The root-level screenshots contain a separate, rule-identifiable
capture from 2026-11-12:

- [`100002_brute_force.png`](../../../100002_brute_force.png)
  shows the rule `100002` alert at approximately 18:43:09 and the
  subsequent Wazuh `651` Active Response event.
- [`active_responses_log.png`](../../../active_responses_log.png)
  includes Active Response `add` and `delete` payloads whose alert
  rule ID is `100002`.
- [`iptables_drop.png`](../../../iptables_drop.png) shows the
  `100002` firewall-drop execution, firewall DROP state and the
  later delete/cleanup record.

These 2026-11-12 screenshots are not the same capture set as the
2026-12-05 test-cycle record described above. They are retained as
a separate historical response trace and are not assigned the
2026-12-05 test date.

[`ar_blocked_ip.png`](../../../ar_blocked_ip.png) is not used as
rule-specific proof because it does not display a trigger ID or
test timestamp.

The accepted overall result remains recorded in
[`reports/test-results.md`](../../../../reports/test-results.md).
No operational test was rerun during this documentation review.
