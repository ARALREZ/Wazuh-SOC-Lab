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
