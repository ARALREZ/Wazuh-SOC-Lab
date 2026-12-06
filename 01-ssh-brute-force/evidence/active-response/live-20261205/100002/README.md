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
