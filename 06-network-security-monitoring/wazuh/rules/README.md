# Wazuh Rules — Project 06

A verified complete export of the live Manager file /var/ossec/etc/rules/network_rules.xml is not yet committed here. The closeout recorded its hash and validation outcome, but a full portable copy must be exported from the Manager, sanitised and compared before adding it.

| Rule ID | Function | Level / type |
|---:|---|---|
| 100062 | Suricata SID 1001001 — SSH SYN burst | 7 |
| 100063 | Suricata SID 2001219 — potential SSH scan | 5 |
| 100064 | Suricata SID 1001004 — high-rate SSH activity | 6 |
| 100065 | Zeek DNS NXDOMAIN base | 1, no_log |
| 100066 | Zeek DNS frequency 8 / 120 s | 8 |
| 100067 | Zeek HTTP GET 404 base | 1, no_log |
| 100068 | Zeek HTTP distinct-URI 404 frequency 8 / 120 s | 9 |
| 100070 | Zeek SSH connection base | 1, no_log |
| 100071 | Suricata SSH event base | 1, no_log |
| 100069 | Zeek + Suricata Community ID correlation | 5; live pending |

Correlation block order: 100070, 100071, 100069. Rule 100069 uses if_sid=100071, if_matched_sid=100070, same_field=community_id, frequency=2 and timeframe=120.

P05 owns 100050–100061. Do not reuse those IDs in P06 or edit factory rules. Keep Active Response disabled.
