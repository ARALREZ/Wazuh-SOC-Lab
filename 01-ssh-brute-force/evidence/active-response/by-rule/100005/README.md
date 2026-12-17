# Project 01 — Active Response 100005: Successful login after failures

- **Trigger rule:** `100005` (level 14)
- **Scenario:** three failed SSH attempts followed by a successful
  authentication for the same source and username
- **Response:** `firewall-drop`, `location=local`, 600-second timeout
- **Source shown in the retained capture:** Kali `192.168.122.112`

## Scenario and trigger

The accepted live scenario used three failed SSH attempts followed
by a valid login. Rule `100005` correlates the successful
authentication with an earlier rule `100001` soft-detection event
for the same source IP and username. The configured Active Response
block for rule `100005` is present in
[the Project 01 response configuration](../../../../wazuh/configs/active-response.xml).

## Directly retained evidence

[Critical detection screenshot](../../../100005_critical.png)

The screenshot visibly contains the rule `100005` critical
successful-login alert and a subsequent rule `651` event described
as `Host Blocked by firewall-drop Active Response`.

[Active Response log screenshot](../../../active_responses_log.png)

The retained log capture includes an Active Response `add` payload
whose alert rule ID is `100005`.

[Firewall DROP screenshot](../../../iptables_drop_kali.png)

This capture includes the `100005` Active Response `add` payload
and the firewall DROP state for source `192.168.122.112`.

## Accepted end-to-end result

[Project 01 test report — Active Response and Firewall](../../../../reports/test-results.md#6-active-response-and-firewall)

The report records PASS for Manager alert, Agent `add`, actual
firewall DROP, blocked new TCP/22 connection, automatic `delete`,
firewall rule removal, and restored TCP/22/SSH access for rule
`100005`.

## Evidence boundary

The retained material directly links rule `100005` to the critical
alert, an Active Response `add`, and the source-IP firewall DROP
state. It does **not** contain a dedicated `100005` `delete`
record or a post-expiry SSH recovery capture. The shared
`active_responses_log.png` view shows the `100005` add payload,
not a matching delete payload.

Accordingly, the full operational result is reported as PASS in the
accepted test report, while the independently inspectable
per-trigger deletion/recovery artifacts remain incomplete. Evidence
from rule `100002` is not substituted for the missing
`100005` recovery record.

This file is an evidence index created during the 2026-12-17
repository documentation review. It does not represent a new
operational test or a new capture.
